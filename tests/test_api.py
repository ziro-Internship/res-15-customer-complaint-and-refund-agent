
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import api
from app.tools import tickets


client = TestClient(api.app)


class FakeGraph:
    """Isolated graph state for API approval tests."""

    def __init__(self, pending_action):
        self.values = {"pending_action": pending_action}

    def get_state(self, config):
        return SimpleNamespace(values=self.values)

    def update_state(self, config, values, as_node=None):
        self.values.update(values)


def create_pending_ticket_file(path):
    """Create a temporary ticket awaiting manager approval."""

    ticket = {
        "ticket_id": "TICKTEST",
        "complaint_id": "COMP0001",
        "customer_id": "CUST0001",
        "order_id": "ORD0001",
        "complaint_type": "wrong_item",
        "complaint_description": "The customer received the wrong item.",
        "proposed_resolution": "Refund the verified original item price.",
        "refund_coupon_amount": 90.0,
        "approval_status": "pending",
        "complaint_status": "open",
    }

    path.write_text(
        json.dumps([ticket], indent=2),
        encoding="utf-8",
    )

    return ticket


def test_health():
    assert client.get("/health").json() == {"ok": True}


def test_chat_and_approve():
    r = client.post(
        "/chat",
        json={"thread_id": "api1", "message": "send Asha: meeting at 5"},
    )
    assert r.status_code == 200
    assert r.json()["pending_action"]["name"] == "send_message"

    r = client.post(
        "/approve",
        json={"thread_id": "api1", "approve": True},
    )
    assert r.status_code == 200
    assert "(demo) message to Asha" in r.json()["reply"]


def test_chat_rejects_empty_message():
    r = client.post(
        "/chat",
        json={"thread_id": "api2", "message": ""},
    )
    assert r.status_code == 422


def test_chat_rejects_empty_thread_id():
    r = client.post(
        "/chat",
        json={"thread_id": "", "message": "Hello"},
    )
    assert r.status_code == 422


def test_chat_rejects_missing_fields():
    r = client.post("/chat", json={})
    assert r.status_code == 422


def test_chat_rejects_message_over_4000_characters():
    r = client.post(
        "/chat",
        json={"thread_id": "api3", "message": "a" * 4001},
    )
    assert r.status_code == 422


def test_approval_rejection():
    r = client.post(
        "/chat",
        json={"thread_id": "api4", "message": "send Ravi: order ready"},
    )
    assert r.status_code == 200
    assert r.json()["pending_action"]["name"] == "send_message"

    r = client.post(
        "/approve",
        json={"thread_id": "api4", "approve": False},
    )
    assert r.status_code == 200
    assert r.json()["reply"] == "Okay, I won't do that."
    assert r.json()["pending_action"] is None


def test_approval_rejects_missing_fields():
    r = client.post("/approve", json={})
    assert r.status_code == 422


@pytest.mark.parametrize(
    ("approve", "expected_status", "expected_word"),
    [
        (True, "approved", "approved"),
        (False, "rejected", "rejected"),
    ],
)
def test_ticket_approval_and_rejection(
    tmp_path,
    monkeypatch,
    approve,
    expected_status,
    expected_word,
):
    temporary_ticket_file = tmp_path / "complaint_tickets.json"
    create_pending_ticket_file(temporary_ticket_file)

    monkeypatch.setattr(
        tickets,
        "TICKETS_PATH",
        temporary_ticket_file,
    )

    fake_graph = FakeGraph(
        {
            "type": "ticket_approval",
            "ticket_id": "TICKTEST",
            "refund_coupon_amount": 90.0,
            "proposed_resolution": "Refund the verified original item price.",
        }
    )

    monkeypatch.setattr(api, "graph", fake_graph)

    response = client.post(
        "/approve",
        json={
            "thread_id": "ticket-api-test",
            "approve": approve,
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["ticket"]["ticket_id"] == "TICKTEST"
    assert result["ticket"]["approval_status"] == expected_status
    assert result["refund_processed"] is False
    assert expected_word in result["reply"].lower()
    assert "no refund has been processed" in result["reply"].lower()
    assert result["pending_action"] is None
    assert fake_graph.values["pending_action"] is None

    saved_tickets = json.loads(
        temporary_ticket_file.read_text(encoding="utf-8")
    )

    assert saved_tickets[0]["approval_status"] == expected_status


def test_approval_without_pending_action_returns_conflict(monkeypatch):
    fake_graph = FakeGraph(None)
    monkeypatch.setattr(api, "graph", fake_graph)

    response = client.post(
        "/approve",
        json={
            "thread_id": "no-pending-action",
            "approve": True,
        },
    )

    assert response.status_code == 409
    assert "no pending action" in response.json()["detail"].lower()


def test_ticket_approval_without_ticket_id_returns_bad_request(monkeypatch):
    fake_graph = FakeGraph(
        {
            "type": "ticket_approval",
            "ticket_id": None,
        }
    )
    monkeypatch.setattr(api, "graph", fake_graph)

    response = client.post(
        "/approve",
        json={
            "thread_id": "missing-ticket-id",
            "approve": True,
        },
    )

    assert response.status_code == 400
    assert "no ticket id" in response.json()["detail"].lower()
