
"""Day 17: Verify that the agent can switch client configurations."""

from langchain_core.messages import AIMessage, HumanMessage

from app.graph import build_graph


class ClientContextLLM:
    """Test model that captures the system prompt for each client."""

    def __init__(self):
        self.system_prompts = []

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.system_prompts.append(messages[0].content)
        return AIMessage(content="Client configuration loaded successfully.")


def test_same_graph_supports_two_different_clients():
    first_client = {
        "client_name": "Spice Garden Restaurant",
        "business_type": "restaurant",
        "city": "Hyderabad",
        "language": "en",
        "timezone": "Asia/Kolkata",
        "contact_hours": "09:00-21:00",
        "currency": "INR",
        "needs_approval": ["send_message"],
    }

    second_client = {
        "client_name": "Blue Orchid Cafe",
        "business_type": "cafe",
        "city": "Bengaluru",
        "language": "en",
        "timezone": "Asia/Kolkata",
        "contact_hours": "08:00-22:00",
        "currency": "INR",
        "needs_approval": ["send_message"],
    }

    first_model = ClientContextLLM()
    second_model = ClientContextLLM()

    first_graph = build_graph(
        llm=first_model,
        client_config=first_client,
    )

    second_graph = build_graph(
        llm=second_model,
        client_config=second_client,
    )

    first_graph.invoke(
        {"messages": [HumanMessage(content="Hello")]},
        {"configurable": {"thread_id": "first-client"}},
    )

    second_graph.invoke(
        {"messages": [HumanMessage(content="Hello")]},
        {"configurable": {"thread_id": "second-client"}},
    )

    first_prompt = first_model.system_prompts[0]
    second_prompt = second_model.system_prompts[0]

    assert "Spice Garden Restaurant" in first_prompt
    assert "Hyderabad" in first_prompt
    assert "Blue Orchid Cafe" not in first_prompt

    assert "Blue Orchid Cafe" in second_prompt
    assert "Bengaluru" in second_prompt
    assert "Spice Garden Restaurant" not in second_prompt


def test_send_message_always_requires_approval():
    client = {
        "client_name": "Test Restaurant",
        "business_type": "restaurant",
        "city": "Hyderabad",
        "language": "en",
        "timezone": "Asia/Kolkata",
        "contact_hours": "09:00-21:00",
        "currency": "INR",
        "needs_approval": [],
    }

    class SendMessageLLM:
        def bind_tools(self, tools):
            return self

        def invoke(self, messages):
            return AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "send_message",
                        "args": {
                            "recipient": "Ravi",
                            "message": "Your order is ready.",
                        },
                        "id": "send1",
                        "type": "tool_call",
                    }
                ],
            )

    graph = build_graph(
        llm=SendMessageLLM(),
        client_config=client,
    )

    out = graph.invoke(
        {"messages": [HumanMessage(content="Send a message")]},
        {"configurable": {"thread_id": "approval-safety-test"}},
    )

    assert out["pending_action"]["name"] == "send_message"
    assert out["structured_response"]["status"] == "needs_approval"
