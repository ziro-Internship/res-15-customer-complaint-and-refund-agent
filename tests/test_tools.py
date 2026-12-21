
import json

from app.tools.example_tool import lookup_record, send_message
from app.tools.lookup import get_customer, get_order, get_order_items
from app.tools.search import search_complaints
from app.tools.operations import (
    check_payment,
    get_refund_status,
    check_calendar_availability,
    search_documents,
)


# Day 6: Existing tool tests

def test_lookup_finds_by_city():
    hits = json.loads(lookup_record.invoke({"query": "Hyderabad"}))
    assert hits, "expected at least one record in Hyderabad"
    assert all(h["city"] == "Hyderabad" for h in hits)
    assert len(hits) <= 5


def test_lookup_empty_query_returns_nothing():
    assert lookup_record.invoke({"query": "  "}) == "[]"


def test_send_message_is_demo_only():
    assert "(demo)" in send_message.invoke({"to": "Ravi", "text": "hello"})


def test_get_customer_finds_customer():
    customer = json.loads(
        get_customer.invoke({"customer_id": "CUST0001"})
    )
    assert customer["customer_id"] == "CUST0001"
    assert customer["customer_name"] == "Aryan Maharaj"


def test_get_customer_not_found():
    assert get_customer.invoke({"customer_id": "CUST9999"}) == "{}"


def test_get_order_finds_order():
    order = json.loads(
        get_order.invoke({"order_id": "ORD0001"})
    )
    assert order["order_id"] == "ORD0001"
    assert order["customer_id"] == "CUST0015"


def test_get_order_items_finds_items():
    items = json.loads(
        get_order_items.invoke({"order_id": "ORD0001"})
    )
    assert items
    assert all(item["order_id"] == "ORD0001" for item in items)


def test_search_complaints_finds_matching_records():
    complaints = json.loads(
        search_complaints.invoke({"query": "wrong_item"})
    )
    assert complaints
    assert all(c["complaint_type"] == "wrong_item" for c in complaints)
    assert len(complaints) <= 10


def test_search_complaints_empty_query():
    assert search_complaints.invoke({"query": "  "}) == "[]"


# Day 7: Payment, refund, calendar and document tool tests

def test_check_payment_finds_order():
    payment = json.loads(
        check_payment.invoke({"order_id": "ORD0001"})
    )
    assert payment["order_id"] == "ORD0001"
    assert payment["payment_status"] == "paid"


def test_get_refund_status_finds_refund():
    refund = json.loads(
        get_refund_status.invoke({"refund_id": "REF0001"})
    )
    assert refund["refund_id"] == "REF0001"
    assert refund["approval_status"] == "pending"


def test_check_calendar_availability_returns_demo_slots():
    result = json.loads(
        check_calendar_availability.invoke({"date": "2026-12-22"})
    )
    assert result["mode"] == "demo"
    assert result["slots"]
    assert all(slot["status"] == "available" for slot in result["slots"])


def test_search_documents_finds_matching_content():
    results = json.loads(
        search_documents.invoke({"query": "refund"})
    )
    assert results
    assert all("refund" in item["snippet"].lower() for item in results)
    
