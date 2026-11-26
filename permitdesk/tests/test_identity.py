from fastapi.testclient import TestClient
from identity.app import app
from identity import store as identity_store

client = TestClient(app)


def _use_temp_users_file(monkeypatch, tmp_path):
    temp_file = tmp_path / "users.json"
    monkeypatch.setattr(identity_store, "DATA_FILE", str(temp_file))


def test_register_and_list_users(monkeypatch, tmp_path):
    _use_temp_users_file(monkeypatch, tmp_path)

    create_res = client.post("/users", json={
        "name": "Nadia Tchoumi",
        "email": "nadia@permitdesk.cm",
        "role": "inspector",
    })
    assert create_res.status_code == 201
    user = create_res.json()["user"]
    assert user["role"] == "inspector"
    assert user["active"] is True

    list_res = client.get("/users")
    assert list_res.status_code == 200
    assert len(list_res.json()["users"]) == 1


def test_verify_user_role_allowed_and_forbidden(monkeypatch, tmp_path):
    _use_temp_users_file(monkeypatch, tmp_path)

    create_res = client.post("/users", json={
        "name": "Paul Biya-Test",
        "email": "paul@permitdesk.cm",
        "role": "reviewer",
    })
    user_id = create_res.json()["user"]["id"]

    ok_res = client.post("/identity/verify", json={
        "user_id": user_id,
        "required_role": "reviewer",
    })
    assert ok_res.status_code == 200
    assert ok_res.json()["valid"] is True

    forbidden_res = client.post("/identity/verify", json={
        "user_id": user_id,
        "required_role": "engineer",
    })
    assert forbidden_res.status_code == 403


def test_verify_unknown_user_not_found(monkeypatch, tmp_path):
    _use_temp_users_file(monkeypatch, tmp_path)

    res = client.post("/identity/verify", json={
        "user_id": "missing-id",
        "required_role": "inspector",
    })
    assert res.status_code == 404