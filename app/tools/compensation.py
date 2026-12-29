
"""Policy-based refund calculation tool. Does not process payments."""

import json
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from langchain_core.tools import tool

from app.tools.lookup import _load_records

POLICY_PATH = Path(__file__).resolve().parents[2] / "data" / "REFUND_POLICY.md"


def _result(status: str, message: str, **details) -> str:
    return json.dumps(
        {"status": status, "message": message, **details},
        ensure_ascii=False,
    )


def _money(value):
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or amount < 0:
            return None
        return amount
    except (InvalidOperation, TypeError, ValueError):
        return None


def _find_item(order_items, item_name):
    return [
        item for item in order_items
        if str(item.get("item_name", "")).strip().casefold()
        == item_name.strip().casefold()
    ]


@tool
def calculate_refund(
    complaint_id: str,
    item_name: str = "",
    affected_quantity: int = 0,
) -> str:
    """Calculate a proposed refund using verified records and policy.

    For wrong_item, item_name is the originally ordered item.
    For missing_item, item_name is the missing item.
    Confirm affected_quantity before calculating.
    Late delivery requires the restaurant-provided delivered_at timestamp.
    This tool proposes refunds only and never processes payments.
    """
    complaint_id = complaint_id.strip().upper()
    item_name = item_name.strip()

    if not complaint_id:
        return _result("needs_information", "A complaint ID is required.")

    if not POLICY_PATH.is_file():
        return _result("error", "The refund policy file is unavailable.")

    policy = POLICY_PATH.read_text(encoding="utf-8").lower()

    complaints = _load_records("complaints.json")
    complaint = next(
        (
            c for c in complaints
            if c.get("complaint_id", "").upper() == complaint_id
        ),
        None,
    )

    if complaint is None:
        return _result("not_found", "Complaint record was not found.")

    complaint_type = str(
        complaint.get("complaint_type", "")
    ).strip().lower()

    order_id = str(
        complaint.get("order_id", "")
    ).strip().upper()

    description = str(
        complaint.get("description", "")
    ).lower()

    if complaint_type in {"cold_food", "food_safety"}:
        return _result(
            "human_review_required",
            "Cold-food or food-safety complaint must be escalated to a human.",
            complaint_id=complaint_id,
        )

    safety_terms = (
        "food poisoning",
        "contaminated",
        "spoiled",
        "allergic reaction",
    )

    if any(term in description for term in safety_terms):
        return _result(
            "human_review_required",
            "Potential food-safety complaint must be escalated to a human.",
            complaint_id=complaint_id,
        )

    orders = _load_records("orders.json")
    order = next(
        (
            o for o in orders
            if o.get("order_id", "").upper() == order_id
        ),
        None,
    )

    if order is None:
        return _result("not_found", "Verified order record was not found.")

    # Late-delivery calculation
    if complaint_type == "delayed_delivery":
        if "expected delivery time is 50 minutes" not in policy:
            return _result("error", "Late-delivery policy could not be verified.")

        if order.get("order_type") != "delivery":
            return _result(
                "not_eligible",
                "Late-delivery policy applies only to delivery orders.",
            )

        delivered_at = order.get("delivered_at")

        if not delivered_at:
            return _result(
                "needs_information",
                "Restaurant-provided delivered_at timestamp is missing.",
                order_id=order_id,
            )

        try:
            start = datetime.strptime(
                order["order_date"], "%Y-%m-%d %H:%M:%S"
            )
            end = datetime.strptime(
                delivered_at, "%Y-%m-%d %H:%M:%S"
            )
        except (KeyError, TypeError, ValueError):
            return _result(
                "needs_information",
                "Valid restaurant timestamps are required.",
            )

        minutes = Decimal(
            str((end - start).total_seconds())
        ) / Decimal("60")

        if minutes < 0:
            return _result(
                "error",
                "Delivery timestamp is earlier than order timestamp.",
            )

        if minutes <= 50:
            return _result(
                "not_eligible",
                "Delivery took 50 minutes or less; no refund applies.",
                delivery_minutes=float(minutes),
            )

        amount = _money(order.get("total_amount"))

        if amount is None:
            return _result("error", "Verified order total is invalid.")

        return _result(
            "proposed",
            "Late-delivery refund calculated. Manager approval is required.",
            complaint_id=complaint_id,
            order_id=order_id,
            refund_amount=float(amount),
            currency="INR",
            approval_status="pending",
            delivery_minutes=float(minutes),
            resolution_type="full_order_refund",
        )

    # Item-based refund calculation
    if complaint_type not in {"wrong_item", "missing_item"}:
        return _result(
            "human_review_required",
            "No automatic refund rule exists for this complaint type.",
            complaint_id=complaint_id,
        )

    if not item_name:
        required_item = (
            "the originally ordered item"
            if complaint_type == "wrong_item"
            else "the missing item"
        )
        return _result(
            "needs_information",
            f"Please identify {required_item}.",
            complaint_id=complaint_id,
        )

    if (
        not isinstance(affected_quantity, int)
        or isinstance(affected_quantity, bool)
        or affected_quantity <= 0
    ):
        return _result(
            "needs_information",
            "Please confirm the affected item quantity.",
        )

    items = [
        item for item in _load_records("order_items.json")
        if item.get("order_id", "").upper() == order_id
    ]

    matches = _find_item(items, item_name)

    if not matches:
        return _result(
            "needs_information",
            "Item could not be verified against this order.",
            order_id=order_id,
        )

    prices = {
        _money(item.get("unit_price"))
        for item in matches
    }

    if None in prices or len(prices) != 1:
        return _result(
            "human_review_required",
            "Item price is missing or inconsistent.",
        )

    quantities = []

    for item in matches:
        quantity = item.get("quantity")

        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            return _result(
                "human_review_required",
                "Recorded item quantity is invalid.",
            )

        quantities.append(quantity)

    ordered_quantity = sum(quantities)

    if affected_quantity > ordered_quantity:
        return _result(
            "needs_information",
            "Affected quantity exceeds the quantity recorded in the order.",
            ordered_quantity=ordered_quantity,
        )

    unit_price = next(iter(prices))
    amount = unit_price * affected_quantity
    order_total = _money(order.get("total_amount"))

    if order_total is None or amount > order_total:
        return _result(
            "human_review_required",
            "Calculated amount failed order-total validation.",
        )

    if complaint_type == "wrong_item":
        required_policy_text = (
            "price paid for the originally ordered item"
        )
        resolution = "wrong_item_refund"
    else:
        required_policy_text = (
            "verified price of the missing food item"
        )
        resolution = "missing_item_refund"

    if required_policy_text not in policy:
        return _result(
            "error",
            "Applicable refund policy could not be verified.",
        )

    return _result(
        "proposed",
        "Refund calculated from verified item records. Manager approval is required.",
        complaint_id=complaint_id,
        order_id=order_id,
        item_name=matches[0]["item_name"],
        affected_quantity=affected_quantity,
        unit_price=float(unit_price),
        refund_amount=float(amount),
        currency="INR",
        approval_status="pending",
        resolution_type=resolution,
    )
