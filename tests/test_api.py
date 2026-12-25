import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Every test gets its own empty database."""
    monkeypatch.setenv("JOB_TRACKER_DB", str(tmp_path / "test.db"))
    return TestClient(app)


def add(client, company="Example GmbH", **more):
    response = client.post("/applications", json={"company": company, "role": "Engineer", **more})
    assert response.status_code == 201
    return response.json()


def test_a_new_application_can_be_read_again(client):
    created = add(client, applied_on="2026-01-15")
    assert created["status"] == "applied"
    assert client.get(f"/applications/{created['id']}").json() == created


def test_newest_application_comes_first(client):
    add(client, "Old", applied_on="2026-01-01")
    add(client, "New", applied_on="2026-02-01")
    assert [a["company"] for a in client.get("/applications").json()] == ["New", "Old"]


def test_can_filter_by_status(client):
    add(client, "A")
    add(client, "B", status="interview")
    found = client.get("/applications", params={"status": "interview"}).json()
    assert [a["company"] for a in found] == ["B"]


def test_status_can_be_changed(client):
    created = add(client)
    response = client.patch(f"/applications/{created['id']}", json={"status": "offer"})
    assert response.json()["status"] == "offer"
    assert client.get("/stats").json() == {"applied": 0, "interview": 0, "offer": 1, "rejected": 0}


def test_application_can_be_deleted(client):
    address = f"/applications/{add(client)['id']}"
    assert client.delete(address).status_code == 204
    assert client.get(address).status_code == 404


@pytest.mark.parametrize("wrong", [{"company": ""}, {"status": "maybe"}, {"applied_on": "yesterday"}])
def test_wrong_input_is_rejected(client, wrong):
    body = {"company": "Example GmbH", "role": "Engineer", **wrong}
    assert client.post("/applications", json=body).status_code == 422


def test_unknown_id_gives_404(client):
    assert client.get("/applications/99").status_code == 404
    assert client.patch("/applications/99", json={"status": "offer"}).status_code == 404
    assert client.delete("/applications/99").status_code == 404


def test_sql_in_the_input_is_only_text(client):
    nasty = "'); DROP TABLE applications; --"
    add(client, nasty)
    assert client.get("/applications").json()[0]["company"] == nasty
