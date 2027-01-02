
"""Picks the language model (Day 8).

With LLM_MODEL set, the real model is used.
Without it, OfflineLLM provides rule-based tool calling for local testing.
"""

import json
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

        # Continue the refund workflow after a calculator result.
        if isinstance(last, ToolMessage):
            if last.name == "calculate_refund":
                return self._handle_refund_result(messages, last)

            if last.name == "create_complaint_ticket":
                return self._handle_ticket_result(last)

            return AIMessage(
                content=f"Here is what I found: {last.content}"
            )

        text = last.content if isinstance(last, HumanMessage) else ""
        text = text if isinstance(text, str) else str(text)
        lower = text.lower()

        # Refund calculation must be checked before generic complaint search.
        complaint_id = re.search(r"\bCOMP\d+\b", text, re.I)

        if complaint_id and any(
            word in lower
            for word in ["refund", "compensation", "calculate"]
        ):
            item_name, quantity = self._parse_refund_details(text)

            return _call(
                "calculate_refund",
                {
                    "complaint_id": complaint_id.group(0),
                    "item_name": item_name,
                    "affected_quantity": quantity,
                },
            )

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

        # Identify document-related requests before complaint search.
        is_document_search = any(
            word in lower
            for word in [
                "document",
                "documents",
                "policy",
                "documentation",
            ]
        )

        # Complaint search must run before customer lookup because
        # complaint queries may also contain a customer ID.
        # Document searches are excluded from this condition.
        if "complaint" in lower and not is_document_search:
            query = re.sub(
                r"\b(complaint|complaints|search|find|about)\b",
                "",
                text,
                flags=re.I,
            )

            return _call(
                "search_complaints",
                {"query": query.strip(" :,.?!") or text},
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

        # Project document search.
        if is_document_search:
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

    @staticmethod
    def _parse_refund_details(text: str) -> tuple[str, int]:
        """Extract only explicitly stated item names and quantities."""

        complaint_match = re.search(r"\bCOMP\d+\b", text, re.I)

        if not complaint_match:
            return "", 0

        remaining = text[complaint_match.end():].strip()

        patterns = [
            r"\b(?:item|for)\s+(.+?)\s+(?:quantity|qty)\s*[:=]?\s*(\d+)\b",
            r"\bitem\s*[:=]\s*(.+?)\s*,?\s*(?:quantity|qty)\s*[:=]?\s*(\d+)\b",
        ]

        for pattern in patterns:
            match = re.search(pattern, remaining, re.I)

            if match:
                return match.group(1).strip(" ,.:;"), int(match.group(2))

        return "", 0

    def _handle_refund_result(
        self,
        messages: list[BaseMessage],
        tool_message: ToolMessage,
    ) -> AIMessage:
        """Create a ticket only for a proposed refund or human escalation."""

        try:
            result = json.loads(tool_message.content)
        except (TypeError, ValueError):
            return AIMessage(
                content="The refund calculator returned an unreadable result. "
                "No ticket was created."
            )

        if not isinstance(result, dict):
            return AIMessage(
                content="The refund calculator returned an invalid result. "
                "No ticket was created."
            )

        status = result.get("status")
        complaint_id = result.get("complaint_id", "")

        if status == "proposed":
            amount = result.get("refund_amount")

            if not isinstance(amount, (int, float)) or isinstance(amount, bool):
                return AIMessage(
                    content="The proposed refund amount is invalid. "
                    "No ticket was created."
                )

            resolution = (
                f"Proposed {result.get('resolution_type', 'refund')}: "
                f"{amount:.2f} {result.get('currency', 'INR')}. "
                "Manager approval is required before processing."
            )

            return _call(
                "create_complaint_ticket",
                {
                    "complaint_id": complaint_id,
                    "proposed_resolution": resolution,
                    "refund_coupon_amount": amount,
                    "human_review_required": False,
                },
            )

        if status == "human_review_required":
            return _call(
                "create_complaint_ticket",
                {
                    "complaint_id": complaint_id,
                    "proposed_resolution": (
                        "Escalated for human review. "
                        "No automatic compensation is proposed."
                    ),
                    "refund_coupon_amount": 0,
                    "human_review_required": True,
                },
            )

        message = result.get(
            "message",
            "The refund could not be calculated.",
        )

        return AIMessage(content=f"{message} No ticket was created.")

    @staticmethod
    def _handle_ticket_result(tool_message: ToolMessage) -> AIMessage:
        """Explain ticket creation without claiming a refund was processed."""

        try:
            result = json.loads(tool_message.content)
        except (TypeError, ValueError):
            return AIMessage(
                content="The ticket tool returned an unreadable result."
            )

        if not isinstance(result, dict):
            return AIMessage(
                content="The ticket tool returned an invalid result."
            )

        if result.get("status") != "created":
            return AIMessage(
                content=result.get(
                    "message",
                    "The complaint ticket could not be created.",
                )
            )

        ticket = result.get("ticket", {})

        if not isinstance(ticket, dict):
            return AIMessage(
                content="The ticket was created, but its details are invalid."
            )

        ticket_id = ticket.get("ticket_id", "Unknown")

        if ticket.get("approval_status") == "pending":
            amount = ticket.get("refund_coupon_amount", 0)

            return AIMessage(
                content=(
                    f"Complaint ticket {ticket_id} was created. "
                    f"The proposed amount is ₹{amount:.2f}. "
                    "Manager approval is pending. "
                    "No refund has been processed."
                )
            )

        if ticket.get("complaint_status") == "human_review_required":
            return AIMessage(
                content=(
                    f"Human-review ticket {ticket_id} was created. "
                    "It is saved for human handling. "
                    "No compensation was issued and no refund was processed."
                )
            )

        return AIMessage(
            content=f"Complaint ticket {ticket_id} was created."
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
