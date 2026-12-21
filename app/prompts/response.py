
"""Structured response schema for the Customer Complaint & Refund Agent."""

from typing import Any, Literal

from pydantic import BaseModel, Field


class AgentResponse(BaseModel):
    """Standard response returned by the customer support agent."""

    status: Literal[
        "success",
        "needs_approval",
        "not_found",
        "error",
    ] = Field(description="Current status of the agent's task.")

    message: str = Field(
        description="Clear response written in simple English."
    )

    order_id: str | None = Field(
        default=None,
        description="Related order ID, if available."
    )

    next_action: str | None = Field(
        default=None,
        description="Suggested next step for customer support staff."
    )

    data: dict[str, Any] | None = Field(
        default=None,
        description="Verified information retrieved from tools, if available."
    )
