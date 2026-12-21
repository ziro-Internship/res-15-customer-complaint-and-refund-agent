"""Payment, refund, calendar and document tools for the agent."""

import json
from pathlib import Path

from langchain_core.tools import tool

from app.tools.lookup import _load_records


PROJECT_DIR = Path(__file__).resolve().parents[2]


@tool
def check_payment(order_id: str) -> str:
    """Check payment status and payment method using an order ID."""

    order_id = order_id.strip().upper()

    if not order_id:
        return "{}"

    for order in _load_records("orders.json"):
        if order.get("order_id", "").upper() == order_id:
            payment = {
                "order_id": order["order_id"],
                "total_amount": order["total_amount"],
                "payment_status": order["payment_status"],
                "payment_method": order["payment_method"],
            }
            return json.dumps(payment)

    return "{}"


@tool
def get_refund_status(refund_id: str) -> str:
    """Check refund status using a refund ID."""

    refund_id = refund_id.strip().upper()

    if not refund_id:
        return "{}"

    for refund in _load_records("refund_requests.json"):
        if refund.get("refund_id", "").upper() == refund_id:
            return json.dumps(refund, ensure_ascii=False)

    return "{}"


@tool
def check_calendar_availability(date: str) -> str:
    """Show demo appointment slots for a requested date. Not a live calendar."""

    if not date.strip():
        return "[]"

    slots = [
        {"date": date, "time": "10:00 AM", "status": "available"},
        {"date": date, "time": "02:00 PM", "status": "available"},
        {"date": date, "time": "04:00 PM", "status": "available"},
    ]

    return json.dumps({
        "mode": "demo",
        "message": "These are sample slots, not live calendar availability.",
        "slots": slots,
    })


@tool
def search_documents(query: str) -> str:
    """Search project Markdown documents for a keyword."""

    query = query.strip().lower()

    if not query:
        return "[]"

    matches = []

    for file_path in PROJECT_DIR.glob("*.md"):
        content = file_path.read_text(encoding="utf-8")
        lines = content.splitlines()

        for line_number, line in enumerate(lines, start=1):
            if query in line.lower():
                matches.append({
                    "document": file_path.name,
                    "line": line_number,
                    "snippet": line.strip()[:250],
                })

                if len(matches) >= 10:
                    return json.dumps(matches, ensure_ascii=False)

    return json.dumps(matches, ensure_ascii=False)