
"""The agent graph with structured responses and approval support."""

import json
from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import RetryPolicy

from app.client_config import load_client_config
from app.llm import get_llm
from app.prompts.response import AgentResponse
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS


SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")


def build_graph(llm=None, checkpointer=None, client_config=None):
    """Build the agent graph using the selected client's configuration."""

    client = client_config or load_client_config()

    effective_needs_approval = (
        set(NEEDS_APPROVAL)
        | set(client.get("needs_approval", []))
        | {"send_message"}
    )

    client_context = f"""
CLIENT CONFIGURATION
Client name: {client['client_name']}
Business type: {client['business_type']}
City: {client['city']}
Language: {client['language']}
Timezone: {client['timezone']}
Contact hours: {client['contact_hours']}
Currency: {client['currency']}

Follow this client's configuration when responding.
Never invent client, customer, order, payment, or refund information.
Existing refund policies and human approval safeguards must always be followed.
"""

    model = (llm or get_llm()).bind_tools(TOOLS)

    def agent(state: AgentState):
        reply = model.invoke(
            [
                SystemMessage(
                    content=SYSTEM_PROMPT + "\n\n" + client_context
                ),
                *state["messages"],
            ]
        )
        return {"messages": [reply]}

    def after_agent(state: AgentState):
        last = state["messages"][-1]

        if isinstance(last, AIMessage) and last.tool_calls:
            return "approval"

        return "format_response"

    def approval(state: AgentState):
        calls = state["messages"][-1].tool_calls

        risky = [
            call for call in calls
            if call["name"] in effective_needs_approval
        ]

        if risky and not state.get("approved"):
            action = risky[0]

            response = AgentResponse(
                status="needs_approval",
                message=(
                    "This action requires human approval "
                    "before it can continue."
                ),
                next_action="Review and approve or reject the action.",
                data={
                    "action": action["name"],
                    "arguments": action["args"],
                },
            )

            return {
                "pending_action": action,
                "structured_response": response.model_dump(),
            }

        return {
            "pending_action": None,
            "approved": False,
        }

    def after_approval(state: AgentState):
        return END if state.get("pending_action") else "tools"

    def format_response(state: AgentState):
        messages = state["messages"]
        last = messages[-1]

        message = str(last.content).strip()

        tool_result = next(
            (
                item
                for item in reversed(messages)
                if isinstance(item, ToolMessage)
            ),
            None,
        )

        data = None
        status = "success"
        order_id = None
        pending_action = None

        if tool_result is not None:
            raw = tool_result.content

            try:
                parsed = json.loads(raw) if isinstance(raw, str) else raw

                if isinstance(parsed, dict):
                    data = parsed
                    order_id = parsed.get("order_id")

                    if (
                        parsed.get("status") == "created"
                        and isinstance(parsed.get("ticket"), dict)
                    ):
                        ticket = parsed["ticket"]

                        if ticket.get("approval_status") == "pending":
                            pending_action = {
                                "type": "ticket_approval",
                                "ticket_id": ticket.get("ticket_id"),
                                "refund_coupon_amount": ticket.get(
                                    "refund_coupon_amount", 0
                                ),
                                "proposed_resolution": ticket.get(
                                    "proposed_resolution", ""
                                ),
                            }

                elif isinstance(parsed, list):
                    data = {"results": parsed}

                else:
                    data = {"result": parsed}

                if not parsed:
                    status = "not_found"

            except (TypeError, ValueError):
                data = {"result": str(raw)}

                if not str(raw).strip():
                    status = "not_found"

        response = AgentResponse(
            status=status,
            message=message or "The request has been completed.",
            order_id=order_id,
            data=data,
        )

        return {
            "structured_response": response.model_dump(),
            "pending_action": pending_action,
        }

    graph = StateGraph(AgentState)

    graph.add_node(
        "agent",
        agent,
        retry_policy=RetryPolicy(
            max_attempts=3,
            initial_interval=0.1,
            backoff_factor=2.0,
            max_interval=1.0,
            jitter=False,
            retry_on=RuntimeError,
        ),
    )

    graph.add_node("approval", approval)
    graph.add_node("tools", ToolNode(TOOLS))
    graph.add_node("format_response", format_response)

    graph.add_edge(START, "agent")

    graph.add_conditional_edges(
        "agent",
        after_agent,
        ["approval", "format_response"],
    )

    graph.add_conditional_edges(
        "approval",
        after_approval,
        ["tools", END],
    )

    graph.add_edge("tools", "agent")
    graph.add_edge("format_response", END)

    return graph.compile(
        checkpointer=checkpointer or MemorySaver()
    )


if __name__ == "__main__":
    from dotenv import load_dotenv
    from langchain_core.messages import HumanMessage

    from app.tools.tickets import update_ticket_approval

    load_dotenv()

    graph = build_graph()
    config = {"configurable": {"thread_id": "cli"}}

    print("Type a message (Ctrl+C to stop).")

    while True:
        out = graph.invoke(
            {"messages": [HumanMessage(content=input("> "))]},
            config,
        )

        pending_action = out.get("pending_action")

        if pending_action:
            print(f"Needs your approval: {pending_action}")

            if pending_action.get("type") == "ticket_approval":
                decision = (
                    input("Approve proposed resolution? (y/n) ")
                    .strip()
                    .lower()
                )

                approved = decision == "y"

                result = update_ticket_approval(
                    pending_action["ticket_id"],
                    approved,
                )

                print("Ticket decision:", result)

                graph.update_state(
                    config,
                    {"pending_action": None},
                )

                print("A manager decision was recorded.")
                print("No refund was processed.")

            else:
                if input("Approve? (y/n) ").strip().lower() == "y":
                    graph.update_state(
                        config,
                        {"approved": True},
                        as_node="agent",
                    )
                    out = graph.invoke(None, config)
                else:
                    graph.update_state(
                        config,
                        {"pending_action": None},
                    )
                    print("Okay, cancelled.")
                    continue

        print(out["messages"][-1].content)
        print("Structured response:", out.get("structured_response"))
