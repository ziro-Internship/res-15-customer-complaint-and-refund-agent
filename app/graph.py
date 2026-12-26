
"""The agent graph with Day 8 structured response support."""

import json
from pathlib import Path

from langchain_core.messages import (
    AIMessage,
    SystemMessage,
    ToolMessage,
)
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import RetryPolicy

from app.llm import get_llm
from app.prompts.response import AgentResponse
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS


SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")


def build_graph(llm=None, checkpointer=None):
    model = (llm or get_llm()).bind_tools(TOOLS)

    def agent(state: AgentState):
        reply = model.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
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
            if call["name"] in NEEDS_APPROVAL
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

        if tool_result is not None:
            raw = tool_result.content

            try:
                parsed = json.loads(raw) if isinstance(raw, str) else raw

                if isinstance(parsed, dict):
                    data = parsed
                    order_id = parsed.get("order_id")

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
            "structured_response": response.model_dump()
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

    load_dotenv()

    graph = build_graph()
    config = {"configurable": {"thread_id": "cli"}}

    print("Type a message (Ctrl+C to stop).")

    while True:
        out = graph.invoke(
            {"messages": [HumanMessage(content=input("> "))]},
            config,
        )

        if out.get("pending_action"):
            print(f"Needs your approval: {out['pending_action']}")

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
