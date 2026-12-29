
import json

import app.tools.compensation as compensation


def setup_compensation_test(monkeypatch, tmp_path):
    complaint = {
        "complaint_id": "COMP_TEST",
        "customer_id": "CUST_TEST",
        "order_id": "ORD_TEST",
        "complaint_type": "missing_item",
        "description": "One item was missing.",
    }

    order = {
        "order_id": "ORD_TEST",
        "order_type": "delivery",
        "order_date": "2026-12-28 10:00:00",
        "total_amount": 500,
    }

    items = [
        {
            "item_id": "ITEM_TEST",
            "order_id": "ORD_TEST",
            "item_name": "Chicken Biryani",
            "quantity": 2,
            "unit_price": 250,
        }
    ]

    records = {
        "complaints.json": [complaint],
        "orders.json": [order],
        "order_items.json": items,
    }

    monkeypatch.setattr(
        compensation,
        "_load_records",
        lambda filename: records.get(filename, []),
    )

    monkeypatch.setattr(
        compensation,
        "POLICY_PATH",
        tmp_path / "REFUND_POLICY.md",
    )

    compensation.POLICY_PATH.write_text(
        """
Expected delivery time is 50 minutes.
Price paid for the originally ordered item.
Verified price of the missing food item.
""",
        encoding="utf-8",
    )

    return complaint, order, items


def test_late_delivery_over_50_minutes_proposes_full_order_refund(
    monkeypatch, tmp_path
):
    complaint, order, _ = setup_compensation_test(
        monkeypatch, tmp_path
    )

    complaint["complaint_type"] = "delayed_delivery"
    order["delivered_at"] = "2026-12-28 10:51:00"

    result = json.loads(
        compensation.calculate_refund.invoke({
            "complaint_id": "COMP_TEST"
        })
    )

    assert result["status"] == "proposed"
    assert result["refund_amount"] == 500
    assert result["approval_status"] == "pending"


def test_late_delivery_at_50_minutes_is_not_eligible(
    monkeypatch, tmp_path
):
    complaint, order, _ = setup_compensation_test(
        monkeypatch, tmp_path
    )

    complaint["complaint_type"] = "delayed_delivery"
    order["delivered_at"] = "2026-12-28 10:50:00"

    result = json.loads(
        compensation.calculate_refund.invoke({
            "complaint_id": "COMP_TEST"
        })
    )

    assert result["status"] == "not_eligible"


def test_late_delivery_requires_restaurant_timestamp(
    monkeypatch, tmp_path
):
    complaint, _, _ = setup_compensation_test(
        monkeypatch, tmp_path
    )

    complaint["complaint_type"] = "delayed_delivery"

    result = json.loads(
        compensation.calculate_refund.invoke({
            "complaint_id": "COMP_TEST"
        })
    )

    assert result["status"] == "needs_information"
    assert "delivered_at" in result["message"]


def test_wrong_item_refund_uses_original_item_price(
    monkeypatch, tmp_path
):
    complaint, _, _ = setup_compensation_test(
        monkeypatch, tmp_path
    )

    complaint["complaint_type"] = "wrong_item"

    result = json.loads(
        compensation.calculate_refund.invoke({
            "complaint_id": "COMP_TEST",
            "item_name": "Chicken Biryani",
            "affected_quantity": 1,
        })
    )

    assert result["status"] == "proposed"
    assert result["refund_amount"] == 250
    assert result["resolution_type"] == "wrong_item_refund"
    assert result["approval_status"] == "pending"


def test_missing_item_refund_uses_verified_item_price(
    monkeypatch, tmp_path
):
    complaint, _, _ = setup_compensation_test(
        monkeypatch, tmp_path
    )

    complaint["complaint_type"] = "missing_item"

    result = json.loads(
        compensation.calculate_refund.invoke({
            "complaint_id": "COMP_TEST",
            "item_name": "Chicken Biryani",
            "affected_quantity": 2,
        })
    )

    assert result["status"] == "proposed"
    assert result["refund_amount"] == 500
    assert result["resolution_type"] == "missing_item_refund"


def test_excessive_item_quantity_is_rejected(
    monkeypatch, tmp_path
):
    setup_compensation_test(monkeypatch, tmp_path)

    result = json.loads(
        compensation.calculate_refund.invoke({
            "complaint_id": "COMP_TEST",
            "item_name": "Chicken Biryani",
            "affected_quantity": 3,
        })
    )

    assert result["status"] == "needs_information"


def test_food_safety_complaint_requires_human_review(
    monkeypatch, tmp_path
):
    complaint, _, _ = setup_compensation_test(
        monkeypatch, tmp_path
    )

    complaint["complaint_type"] = "food_safety"
    complaint["description"] = "Food poisoning reported."

    result = json.loads(
        compensation.calculate_refund.invoke({
            "complaint_id": "COMP_TEST"
        })
    )

    assert result["status"] == "human_review_required"


def test_cold_food_complaint_requires_human_review(
    monkeypatch, tmp_path
):
    complaint, _, _ = setup_compensation_test(
        monkeypatch, tmp_path
    )

    complaint["complaint_type"] = "cold_food"

    result = json.loads(
        compensation.calculate_refund.invoke({
            "complaint_id": "COMP_TEST"
        })
    )

    assert result["status"] == "human_review_required"
