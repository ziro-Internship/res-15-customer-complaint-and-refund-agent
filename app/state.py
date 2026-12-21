
"""The agent's state: everything the graph remembers while it works (Day 9)."""

from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    # Chat history. add_messages appends messages instead of replacing them.
    messages: Annotated[list[BaseMessage], add_messages]

    # A risky action waiting for a human "yes".
    pending_action: dict[str, Any] | None

    # Set to True when a human approves a pending action.
    approved: bool

    # Validated structured response produced by the agent.
    structured_response: dict[str, Any]
