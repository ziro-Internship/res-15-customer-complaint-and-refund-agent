
import json

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.graph import build_graph
from app.llm import OfflineLLM


def run(graph, thread, text):
    return graph.invoke(
        {"messages": [HumanMessage(content=text)]},
        {"configurable": {"thread_id": thread}},
    )


def test_lookup_runs_end_to_end():
    out = run(build_graph(OfflineLLM()), "t1", "find Hyderabad")
    assert "Here is what I found" in out["messages"][-1].content
    assert not out.get("pending_action")


def test_risky_tool_waits_for_approval():
    graph = build_graph(OfflineLLM())
    out = run(graph, "t2", "send Ravi: your order is ready")
    assert out["pending_action"]["name"] == "send_message"

    config = {"configurable": {"thread_id": "t2"}}
    graph.update_state(config, {"approved": True}, as_node="agent")
    out = graph.invoke(None, config)
    assert not out.get("pending_action")
    assert "(demo) message to Ravi" in out["messages"][-1].content


def test_plain_question_gets_an_answer():
    out = run(build_graph(OfflineLLM()), "t3", "hello")
    assert out["messages"][-1].content


def test_agent_retries_after_temporary_error():
    class TemporaryFailureLLM:
        def __init__(self):
            self.calls = 0

        def bind_tools(self, tools):
            return self

        def invoke(self, messages):
            self.calls += 1

            if self.calls == 1:
                raise RuntimeError("Temporary model failure")

            return AIMessage(content="Recovered after retry.")

    model = TemporaryFailureLLM()
    graph = build_graph(model)

    out = run(graph, "retry-test", "hello")

    assert model.calls == 2
    assert out["messages"][-1].content == "Recovered after retry."


def test_refund_request_calls_calculator_with_explicit_item_details():
    model = OfflineLLM()

    out = model.invoke([
        HumanMessage(
            content=(
                "Please calculate refund for COMP0001 "
                "for Chicken Biryani quantity 1"
            )
        )
    ])

    assert out.tool_calls[0]["name"] == "calculate_refund"
    assert out.tool_calls[0]["args"] == {
        "complaint_id": "COMP0001",
        "item_name": "Chicken Biryani",
        "affected_quantity": 1,
    }


def test_proposed_refund_creates_ticket_pending_approval():
    model = OfflineLLM()

    calculator_result = {
        "status": "proposed",
        "complaint_id": "COMP0001",
        "refund_amount": 250,
        "currency": "INR",
        "resolution_type": "refund",
    }

    out = model.invoke([
        HumanMessage(content="Calculate refund for COMP0001"),
        ToolMessage(
            content=json.dumps(calculator_result),
            tool_call_id="calc1",
            name="calculate_refund",
        ),
    ])

    assert out.tool_calls[0]["name"] == "create_complaint_ticket"
    assert out.tool_calls[0]["args"]["complaint_id"] == "COMP0001"
    assert out.tool_calls[0]["args"]["refund_coupon_amount"] == 250
    assert out.tool_calls[0]["args"]["human_review_required"] is False
    assert "Manager approval is required" in (
        out.tool_calls[0]["args"]["proposed_resolution"]
    )


def test_food_safety_result_creates_human_review_ticket():
    model = OfflineLLM()

    calculator_result = {
        "status": "human_review_required",
        "complaint_id": "COMP0003",
        "message": "Food-safety complaint requires human review.",
    }

    out = model.invoke([
        HumanMessage(content="Calculate refund for COMP0003"),
        ToolMessage(
            content=json.dumps(calculator_result),
            tool_call_id="calc2",
            name="calculate_refund",
        ),
    ])

    assert out.tool_calls[0]["name"] == "create_complaint_ticket"
    assert out.tool_calls[0]["args"]["complaint_id"] == "COMP0003"
    assert out.tool_calls[0]["args"]["refund_coupon_amount"] == 0
    assert out.tool_calls[0]["args"]["human_review_required"] is True


def test_unavailable_refund_does_not_create_ticket():
    model = OfflineLLM()

    calculator_result = {
        "status": "missing_information",
        "complaint_id": "COMP0001",
        "message": "The item name and quantity are required.",
    }

    out = model.invoke([
        HumanMessage(content="Calculate refund for COMP0001"),
        ToolMessage(
            content=json.dumps(calculator_result),
            tool_call_id="calc3",
            name="calculate_refund",
        ),
    ])

    assert not out.tool_calls
    assert "No ticket was created" in out.content


def test_pending_ticket_response_does_not_claim_refund_processed():
    model = OfflineLLM()

    ticket_result = {
        "status": "created",
        "ticket": {
            "ticket_id": "TICK0001",
            "refund_coupon_amount": 250,
            "approval_status": "pending",
            "complaint_status": "open",
        },
    }

    out = model.invoke([
        ToolMessage(
            content=json.dumps(ticket_result),
            tool_call_id="ticket1",
            name="create_complaint_ticket",
        ),
    ])

    assert "TICK0001" in out.content
    assert "Manager approval is pending" in out.content
    assert "No refund has been processed" in out.content


def test_human_review_ticket_response_does_not_claim_compensation():
    model = OfflineLLM()

    ticket_result = {
        "status": "created",
        "ticket": {
            "ticket_id": "TICK0002",
            "refund_coupon_amount": 0,
            "approval_status": "not_required",
            "complaint_status": "human_review_required",
        },
    }

    out = model.invoke([
        ToolMessage(
            content=json.dumps(ticket_result),
            tool_call_id="ticket2",
            name="create_complaint_ticket",
        ),
    ])

    assert "TICK0002" in out.content
    assert "human handling" in out.content
    assert "No compensation was issued" in out.content
    assert "no refund was processed" in out.content.lower()


def test_complaint_search_takes_priority_over_customer_lookup():
    model = OfflineLLM()

    out = model.invoke([
        HumanMessage(
            content="Search complaints for customer CUST0001"
        )
    ])

    assert out.tool_calls[0]["name"] == "search_complaints"
    assert "CUST0001" in out.tool_calls[0]["args"]["query"]
