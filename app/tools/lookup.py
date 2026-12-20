
"""Read-only lookup tools for restaurant customer and order records."""

import json
from pathlib import Path

from langchain_core.tools import tool

# Locate the project's data folder.
DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def _load_records(filename: str) -> list[dict]:
    """Load records from a JSON file."""
    file_path = DATA_DIR / filename

    if not file_path.exists():
        return []

    with file_path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError(f"{filename} must contain a JSON list")

    return records


@tool
def get_customer(customer_id: str) -> str:
    """Find a customer using their exact customer ID."""
    customer_id = customer_id.strip().upper()

    if not customer_id:
        return "{}"

    for customer in _load_records("customers.json"):
        if customer.get("customer_id", "").upper() == customer_id:
            return json.dumps(customer, ensure_ascii=False)

    return "{}"


@tool
def get_order(order_id: str) -> str:
    """Find an order using its exact order ID."""
    order_id = order_id.strip().upper()

    if not order_id:
        return "{}"

    for order in _load_records("orders.json"):
        if order.get("order_id", "").upper() == order_id:
            return json.dumps(order, ensure_ascii=False)

    return "{}"


@tool
def get_order_items(order_id: str) -> str:
    """Find all items belonging to an exact order ID."""
    order_id = order_id.strip().upper()

    if not order_id:
        return "[]"

    matches = [
        item
        for item in _load_records("order_items.json")
        if item.get("order_id", "").upper() == order_id
    ]

    return json.dumps(matches, ensure_ascii=False)
