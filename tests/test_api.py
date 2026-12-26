from fastapi.testclient import TestClient

from app.api import app

client = TestClient(app)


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