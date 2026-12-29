
"""Complaint ticket creation and manager approval storage."""

import json
from pathlib import Path

from langchain_core.tools import tool

from app.tools.lookup import _load_records


TICKETS_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "complaint_tickets.json"
)


def _load_tickets():
    """Load saved complaint tickets."""
    if not TICKETS_PATH.exists():
        return []

    with TICKETS_PATH.open("r", encoding="utf-8") as file:
        tickets = json.load(file)

    if not isinstance(tickets, list):
        raise ValueError("complaint_tickets.json must contain a JSON list")

    return tickets


def _save_tickets(tickets):
    """Save complaint tickets."""
    TICKETS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with TICKETS_PATH.open("w", encoding="utf-8") as file:
        json.dump(tickets, file, indent=2, ensure_ascii=False)


@tool
def create_complaint_ticket(
    complaint_id: str,
    proposed_resolution: str,
    refund_coupon_amount: float = 0,
    human_review_required: bool = False,
) -> str:
    """Create a complaint ticket for manager approval or human review.

    Normal refund tickets remain pending manager approval.
    Human-review tickets are saved for human handling and do not
    include compensation or require refund approval.
    This tool never processes refunds or issues coupons.
    """
    if not isinstance(complaint_id, str):
        return json.dumps({
            "status": "error",
            "message": "Complaint ID must be text.",
        })

    if not isinstance(proposed_resolution, str):
        return json.dumps({
            "status": "error",
            "message": "Proposed resolution must be text.",
        })

    complaint_id = complaint_id.strip().upper()
    proposed_resolution = proposed_resolution.strip()

    if not complaint_id:
        return json.dumps({
            "status": "needs_information",
            "message": "A complaint ID is required.",
        })

    if not proposed_resolution:
        return json.dumps({
            "status": "needs_information",
            "message": "A proposed resolution is required.",
        })

    if not isinstance(human_review_required, bool):
        return json.dumps({
            "status": "error",
            "message": "human_review_required must be True or False.",
        })

    if (
        isinstance(refund_coupon_amount, bool)
        or not isinstance(refund_coupon_amount, (int, float))
        or refund_coupon_amount < 0
    ):
        return json.dumps({
            "status": "error",
            "message": "Refund or coupon amount must be a non-negative number.",
        })

    if human_review_required and refund_coupon_amount != 0:
        return json.dumps({
            "status": "error",
            "message": (
                "A human-review ticket cannot include compensation. "
                "Verify compensation separately and obtain manager approval."
            ),
        })

    complaints = _load_records("complaints.json")

    complaint = next(
        (
            item for item in complaints
            if item.get("complaint_id", "").upper() == complaint_id
        ),
        None,
    )

    if complaint is None:
        return json.dumps({
            "status": "not_found",
            "message": "Complaint record was not found.",
        })

    tickets = _load_tickets()

    existing = next(
        (
            ticket for ticket in tickets
            if ticket.get("complaint_id") == complaint_id
        ),
        None,
    )

    if existing:
        return json.dumps({
            "status": "already_exists",
            "message": "A ticket already exists for this complaint.",
            "ticket": existing,
        })

    ticket_numbers = []

    for ticket in tickets:
        existing_ticket_id = str(ticket.get("ticket_id", ""))

        if existing_ticket_id.startswith("TICK"):
            try:
                ticket_numbers.append(int(existing_ticket_id[4:]))
            except ValueError:
                continue

    next_number = max(ticket_numbers, default=0) + 1
    ticket_id = f"TICK{next_number:04d}"

    if human_review_required:
        approval_status = "not_required"
        complaint_status = "human_review_required"
    else:
        approval_status = "pending"
        complaint_status = "open"

    ticket = {
        "ticket_id": ticket_id,
        "complaint_id": complaint_id,
        "customer_id": complaint["customer_id"],
        "order_id": complaint["order_id"],
        "complaint_type": complaint["complaint_type"],
        "complaint_description": complaint["description"],
        "proposed_resolution": proposed_resolution,
        "refund_coupon_amount": float(refund_coupon_amount),
        "approval_status": approval_status,
        "complaint_status": complaint_status,
    }

    tickets.append(ticket)
    _save_tickets(tickets)

    if human_review_required:
        message = "Human-review ticket created. No compensation was issued."
    else:
        message = "Complaint ticket created. Manager approval is pending."

    return json.dumps({
        "status": "created",
        "message": message,
        "ticket": ticket,
    }, ensure_ascii=False)


def update_ticket_approval(ticket_id: str, approved: bool) -> str:
    """Record a manager's approval or rejection.

    This function does not process refunds or issue coupons.
    """
    if not isinstance(ticket_id, str):
        return json.dumps({
            "status": "error",
            "message": "Ticket ID must be text.",
        })

    ticket_id = ticket_id.strip().upper()

    if not ticket_id:
        return json.dumps({
            "status": "needs_information",
            "message": "A ticket ID is required.",
        })

    if not isinstance(approved, bool):
        return json.dumps({
            "status": "error",
            "message": "Approval decision must be True or False.",
        })

    tickets = _load_tickets()

    ticket = next(
        (
            item for item in tickets
            if item.get("ticket_id", "").upper() == ticket_id
        ),
        None,
    )

    if ticket is None:
        return json.dumps({
            "status": "not_found",
            "message": "Complaint ticket was not found.",
        })

    if ticket.get("approval_status") != "pending":
        return json.dumps({
            "status": "already_decided",
            "message": (
                "This ticket is not awaiting manager approval. "
                "Human-review tickets must be handled by a human reviewer."
            ),
            "approval_status": ticket.get("approval_status"),
            "ticket": ticket,
            "refund_processed": False,
        })

    ticket["approval_status"] = "approved" if approved else "rejected"

    _save_tickets(tickets)

    return json.dumps({
        "status": "updated",
        "message": (
            "Manager approved the proposed resolution."
            if approved
            else "Manager rejected the proposed resolution."
        ),
        "ticket": ticket,
        "refund_processed": False,
    }, ensure_ascii=False)
