
import json

import app.tools.tickets as tickets


def setup_ticket_test(monkeypatch, tmp_path):
    complaint = {
        "complaint_id": "COMP_TEST",
        "customer_id": "CUST_TEST",
        "order_id": "ORD_TEST",
        "complaint_type": "missing_item",
        "description": "One item was missing.",
    }

    monkeypatch.setattr(
        tickets,
        "_load_records",
        lambda filename: [complaint] if filename == "complaints.json" else [],
    )

    ticket_path = tmp_path / "complaint_tickets.json"
    monkeypatch.setattr(tickets, "TICKETS_PATH", ticket_path)
    return ticket_path


def test_approval_updates_ticket_without_processing_refund(
    monkeypatch, tmp_path
):
    ticket_path = setup_ticket_test(monkeypatch, tmp_path)

    tickets.create_complaint_ticket.invoke({
        "complaint_id": "COMP_TEST",
        "proposed_resolution": "Refund verified missing item.",
        "refund_coupon_amount": 250,
    })

    result = json.loads(
        tickets.update_ticket_approval("TICK0001", True)
    )

    assert result["status"] == "updated"
    assert result["ticket"]["approval_status"] == "approved"
    assert result["ticket"]["complaint_status"] == "open"
    assert result["refund_processed"] is False

    saved = json.loads(ticket_path.read_text(encoding="utf-8"))
    assert saved[0]["approval_status"] == "approved"


def test_rejected_ticket(monkeypatch, tmp_path):
    setup_ticket_test(monkeypatch, tmp_path)

    tickets.create_complaint_ticket.invoke({
        "complaint_id": "COMP_TEST",
        "proposed_resolution": "Refund verified missing item.",
    })

    result = json.loads(
        tickets.update_ticket_approval("TICK0001", False)
    )

    assert result["status"] == "updated"
    assert result["ticket"]["approval_status"] == "rejected"
    assert result["refund_processed"] is False


def test_unknown_ticket_approval(monkeypatch, tmp_path):
    setup_ticket_test(monkeypatch, tmp_path)

    result = json.loads(
        tickets.update_ticket_approval("TICK9999", True)
    )

    assert result["status"] == "not_found"


def test_ticket_cannot_be_decided_twice(monkeypatch, tmp_path):
    setup_ticket_test(monkeypatch, tmp_path)

    tickets.create_complaint_ticket.invoke({
        "complaint_id": "COMP_TEST",
        "proposed_resolution": "Refund verified missing item.",
    })

    tickets.update_ticket_approval("TICK0001", True)

    result = json.loads(
        tickets.update_ticket_approval("TICK0001", False)
    )

    assert result["status"] == "already_decided"
    assert result["approval_status"] == "approved"


def test_invalid_approval_decision(monkeypatch, tmp_path):
    setup_ticket_test(monkeypatch, tmp_path)

    result = json.loads(
        tickets.update_ticket_approval("TICK0001", "yes")
    )

    assert result["status"] == "error"


def test_human_review_ticket_does_not_require_manager_approval(
    monkeypatch, tmp_path
):
    ticket_path = setup_ticket_test(monkeypatch, tmp_path)

    result = json.loads(
        tickets.create_complaint_ticket.invoke({
            "complaint_id": "COMP_TEST",
            "proposed_resolution": "Escalate food-safety complaint to human review.",
            "refund_coupon_amount": 0,
            "human_review_required": True,
        })
    )

    assert result["status"] == "created"
    assert result["ticket"]["approval_status"] == "not_required"
    assert result["ticket"]["complaint_status"] == "human_review_required"

    saved = json.loads(ticket_path.read_text(encoding="utf-8"))
    assert saved[0]["complaint_status"] == "human_review_required"


def test_human_review_ticket_cannot_be_manager_approved(
    monkeypatch, tmp_path
):
    setup_ticket_test(monkeypatch, tmp_path)

    tickets.create_complaint_ticket.invoke({
        "complaint_id": "COMP_TEST",
        "proposed_resolution": "Escalate food-safety complaint to human review.",
        "human_review_required": True,
    })

    result = json.loads(
        tickets.update_ticket_approval("TICK0001", True)
    )

    assert result["status"] == "already_decided"
    assert result["approval_status"] == "not_required"
    assert result["refund_processed"] is False


def test_human_review_ticket_cannot_include_compensation(
    monkeypatch, tmp_path
):
    setup_ticket_test(monkeypatch, tmp_path)

    result = json.loads(
        tickets.create_complaint_ticket.invoke({
            "complaint_id": "COMP_TEST",
            "proposed_resolution": "Escalate food-safety complaint.",
            "refund_coupon_amount": 100,
            "human_review_required": True,
        })
    )

    assert result["status"] == "error"
    assert "complaint_tickets.json" == tickets.TICKETS_PATH.name
    assert not tickets.TICKETS_PATH.exists()
