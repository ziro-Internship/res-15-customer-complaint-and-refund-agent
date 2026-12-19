
"""Generate linked synthetic data for the Customer Complaint & Refund Agent.

Run:
    python scripts/generate_data.py --rows 50 --seed 42

Output:
    data/customers.json
    data/orders.json
    data/order_items.json
    data/complaints.json
    data/refund_requests.json

All records are fictional. No real customer data is used.
"""

import argparse
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from faker import Faker

fake = Faker("en_IN")

CITIES = [
    "Hyderabad", "Secunderabad", "Kukatpally", "Miyapur",
    "Kondapur", "Gachibowli", "Ameerpet", "Madhapur",
    "Vanasthalipuram", "LB Nagar", "Vijayawada",
    "Visakhapatnam", "Bengaluru", "Chennai"
]

FOOD_ITEMS = [
    ("Chicken Biryani", 250),
    ("Veg Biryani", 180),
    ("Paneer Butter Masala", 220),
    ("Butter Naan", 40),
    ("Masala Dosa", 90),
    ("Idli", 40),
    ("Chicken 65", 180),
    ("Veg Fried Rice", 150),
    ("Ice Cream", 100),
    ("Coke", 50),
    ("Gulab Jamun", 60),
    ("Mutton Biryani", 320),
]

COMPLAINTS = {
    "missing_item": [
        "My order arrived, but one item is missing. Please check.",
        "I received the food, but the ice cream I ordered was not included.",
        "One item is missing from my parcel. Can you help me?"
    ],
    "cold_food": [
        "The food arrived cold and was not enjoyable.",
        "My biryani was completely cold when it reached me.",
        "The food was not warm when I received the order."
    ],
    "wrong_item": [
        "I ordered one dish but received a different item.",
        "The item delivered does not match what I ordered.",
        "I received the wrong food item. Please look into this."
    ],
    "delayed_delivery": [
        "My order took much longer than the expected delivery time.",
        "The delivery was delayed. Please check what happened.",
        "I waited a long time for my order to arrive."
    ],
}

CHANNELS = ["WhatsApp", "Phone", "In-person"]
ORDER_TYPES = ["delivery", "dine-in"]
PAYMENT_METHODS = ["UPI", "Cash", "Card"]
COMPLAINT_TYPES = list(COMPLAINTS.keys())


def make_timestamp(days_ago: int = 30) -> str:
    value = datetime.now() - timedelta(
        days=random.randint(0, days_ago),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )
    return value.strftime("%Y-%m-%d %H:%M:%S")


def generate_data(customer_count: int, seed: int) -> dict:
    Faker.seed(seed)
    fake.seed_instance(seed)
    random.seed(seed)

    customers = []
    orders = []
    order_items = []
    complaints = []
    refund_requests = []

    # 1. Customers
    for i in range(1, customer_count + 1):
        customers.append({
            "customer_id": f"CUST{i:04d}",
            "customer_name": fake.name(),
            # Deliberately invalid fictional contact number.
            "phone": f"00000{random.randint(0, 99999):05d}",
            "email": f"customer{i}@example.com",
            "city": random.choice(CITIES),
            "created_at": make_timestamp(180),
        })

    # 2. Orders and 3. Order Items
    for i in range(1, customer_count * 2 + 1):
        customer = random.choice(customers)
        order_id = f"ORD{i:04d}"
        item_count = random.randint(1, 4)
        selected_items = random.choices(FOOD_ITEMS, k=item_count)

        order_total = 0
        for j, (item_name, unit_price) in enumerate(selected_items, start=1):
            quantity = random.randint(1, 2)
            item_status = "delivered"
            item_total = quantity * unit_price
            order_total += item_total

            order_items.append({
                "item_id": f"ITEM{len(order_items) + 1:04d}",
                "order_id": order_id,
                "item_name": item_name,
                "quantity": quantity,
                "unit_price": unit_price,
                "item_status": item_status,
            })

        order_type = random.choice(ORDER_TYPES)
        orders.append({
            "order_id": order_id,
            "customer_id": customer["customer_id"],
            "order_type": order_type,
            "order_status": "completed" if order_type == "dine-in" else "delivered",
            "order_date": make_timestamp(30),
            "total_amount": round(order_total, 2),
            "payment_status": "paid",
            "payment_method": random.choice(PAYMENT_METHODS),
            "delivery_status": "N/A" if order_type == "dine-in" else "delivered",
        })

    # 4. Complaints and 5. Refund Requests
    complaint_number = 0
    refund_number = 0

    for order in orders:
        if random.random() > 0.45:
            continue

        complaint_number += 1
        complaint_id = f"COMP{complaint_number:04d}"
        customer_id = order["customer_id"]
        complaint_type = random.choice(COMPLAINT_TYPES)
        order_id = order["order_id"]

        complaint = {
            "complaint_id": complaint_id,
            "customer_id": customer_id,
            "order_id": order_id,
            "complaint_type": complaint_type,
            "description": random.choice(COMPLAINTS[complaint_type]),
            "complaint_channel": random.choice(CHANNELS),
            "complaint_date": make_timestamp(20),
            "priority": random.choice(["low", "medium", "high"]),
            "complaint_status": random.choice(
                ["open", "in_progress", "resolved"]
            ),
        }
        complaints.append(complaint)

        # Create a refund request for most complaints.
        if random.random() <= 0.80:
            refund_number += 1
            refund_id = f"REF{refund_number:04d}"

            # Illustrative amount only; actual eligibility requires policy checks.
            requested_amount = round(
                random.uniform(1, order["total_amount"]), 2
            )

            refund_requests.append({
                "refund_id": refund_id,
                "complaint_id": complaint_id,
                "refund_amount": requested_amount,
                "resolution_type": random.choice(
                    ["partial_refund", "coupon", "escalation"]
                ),
                "reason": f"Customer reported: {complaint_type}",
                # No automatic approval by the generator.
                "approval_status": "pending",
                "approved_by": None,
                "created_at": make_timestamp(15),
            })

    return {
        "customers": customers,
        "orders": orders,
        "order_items": order_items,
        "complaints": complaints,
        "refund_requests": refund_requests,
    }


def validate_data(data: dict) -> None:
    """Check IDs, relationships and basic amount constraints."""

    def unique_ids(table: list, field: str) -> set:
        ids = [row[field] for row in table]
        assert len(ids) == len(set(ids)), f"Duplicate IDs in {field}"
        return set(ids)

    customer_ids = unique_ids(data["customers"], "customer_id")
    order_ids = unique_ids(data["orders"], "order_id")
    unique_ids(data["order_items"], "item_id")
    complaint_ids = unique_ids(data["complaints"], "complaint_id")
    unique_ids(data["refund_requests"], "refund_id")

    orders_by_id = {o["order_id"]: o for o in data["orders"]}
    order_amounts = {
        o["order_id"]: o["total_amount"] for o in data["orders"]
    }

    for order in data["orders"]:
        assert order["customer_id"] in customer_ids

    for item in data["order_items"]:
        assert item["order_id"] in order_ids

    for complaint in data["complaints"]:
        assert complaint["customer_id"] in customer_ids
        assert complaint["order_id"] in order_ids
        assert (
            orders_by_id[complaint["order_id"]]["customer_id"]
            == complaint["customer_id"]
        )

    for refund in data["refund_requests"]:
        assert refund["complaint_id"] in complaint_ids
        assert refund["refund_amount"] >= 0

        related_complaint = next(
            c for c in data["complaints"]
            if c["complaint_id"] == refund["complaint_id"]
        )
        order_amount = order_amounts[related_complaint["order_id"]]
        assert refund["refund_amount"] <= order_amount

        # Human approval is required; generated requests stay pending.
        assert refund["approval_status"] == "pending"


def save_data(data: dict) -> None:
    output_dir = Path(__file__).resolve().parents[1] / "data"
    output_dir.mkdir(exist_ok=True)

    for table_name, records in data.items():
        output_file = output_dir / f"{table_name}.json"
        output_file.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"{table_name}: {len(records)} records -> {output_file.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=50,
                        help="Number of customers to generate")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.rows < 1:
        parser.error("--rows must be at least 1")

    dataset = generate_data(args.rows, args.seed)
    validate_data(dataset)
    save_data(dataset)

    print("\nValidation successful. All generated records are synthetic.")
