
"""Picks the language model (Day 8).

With LLM_MODEL set, the real model is used.
Without it, OfflineLLM provides rule-based tool calling for local testing.
"""

import os
import re
import uuid

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    ToolMessage,
)


class OfflineLLM:
    """Rule-based stand-in for an LLM to test tool calling."""

    def bind_tools(self, _tools):
        return self

    def invoke(self, messages: list[BaseMessage]) -> AIMessage:
        last = messages[-1]

        if isinstance(last, ToolMessage):
            return AIMessage(
                content=f"Here is what I found: {last.content}"
            )

        text = last.content if isinstance(last, HumanMessage) else ""
        text = text if isinstance(text, str) else str(text)
        lower = text.lower()

        # Send a demo customer message (approval required).
        sent = re.search(
            r"(?:send|message)\s+(\w+)\s*[:,-]\s*(.+)",
            text,
            re.I,
        )

        if sent:
            return _call(
                "send_message",
                {
                    "to": sent.group(1),
                    "text": sent.group(2).strip(),
                },
            )

        # Customer lookup.
        customer_id = re.search(r"\bCUST\d+\b", text, re.I)

        if customer_id and any(
            word in lower
            for word in ["customer", "find", "lookup", "look up"]
        ):
            return _call(
                "get_customer",
                {"customer_id": customer_id.group(0)},
            )

        # Order-related tools.
        order_id = re.search(r"\bORD\d+\b", text, re.I)

        if order_id:
            value = order_id.group(0)

            if "item" in lower:
                return _call(
                    "get_order_items",
                    {"order_id": value},
                )

            if "payment" in lower:
                return _call(
                    "check_payment",
                    {"order_id": value},
                )

            if any(
                word in lower
                for word in ["order", "find", "lookup", "look up"]
            ):
                return _call(
                    "get_order",
                    {"order_id": value},
                )

        # Refund status lookup.
        refund_id = re.search(r"\bREF\d+\b", text, re.I)

        if refund_id:
            return _call(
                "get_refund_status",
                {"refund_id": refund_id.group(0)},
            )

        # Complaint search.
        if "complaint" in lower:
            query = re.sub(
                r"\b(complaint|search|find|about)\b",
                "",
                text,
                flags=re.I,
            )

            return _call(
                "search_complaints",
                {"query": query.strip(" :,.?!") or text},
            )

        # Calendar demo availability.
        if any(
            word in lower
            for word in [
                "calendar",
                "availability",
                "appointment",
                "slots",
            ]
        ):
            date = re.search(
                r"\b\d{4}-\d{2}-\d{2}\b",
                text,
            )

            if date:
                return _call(
                    "check_calendar_availability",
                    {"date": date.group(0)},
                )

        # Project document search.
        if any(
            word in lower
            for word in [
                "document",
                "documents",
                "policy",
                "documentation",
            ]
        ):
            match = re.search(
                r"(?:search|find)\s+(?:project\s+)?documents?\s+for\s+(.+)",
                text,
                re.I,
            )

            query = (
                match.group(1).strip(" :,.?!")
                if match
                else text
            )

            return _call(
                "search_documents",
                {"query": query},
            )

        # General record lookup.
        found = re.search(
            r"(?:find|look ?up|search)\s+(.+)",
            text,
            re.I,
        )

        if found:
            return _call(
                "lookup_record",
                {"query": found.group(1).strip(" .?!")},
            )

        return AIMessage(
            content=(
                "I can look up customers, orders, order items, payments, "
                "complaints, refunds, demo calendar slots, and project "
                "documents. Please provide the relevant ID or search details."
            )
        )


def _call(name: str, args: dict) -> AIMessage:
    return AIMessage(
        content="",
        tool_calls=[
            {
                "name": name,
                "args": args,
                "id": f"call_{uuid.uuid4().hex[:8]}",
            }
        ],
    )


def get_llm():
    model = os.getenv("LLM_MODEL", "").strip()

    if not model:
        return OfflineLLM()

    from langchain.chat_models import init_chat_model

    return init_chat_model(model, temperature=0)
