from fastapi.testclient import TestClient
from applications.app import app

client = TestClient(app)

def test_create_application():
    response = client.post("/applications", json={
        "applicant_name": "John Doe",
        "floor_area_sqm": 150.0,
        "documents": {
            "blueprint": {"name": "Architectural Blueprint", "received": False},
            "id_card": {"name": "National ID", "received": True}
        }
    })
    assert response.status_code == 201
    data = response.json()
    assert data["application"]["applicant_name"] == "John Doe"
    assert data["application"]["status"] == "SUBMITTED"

def test_verify_documents_incomplete_fails():
    # Create application first
    create_res = client.post("/applications", json={
        "applicant_name": "Jane Doe",
        "floor_area_sqm": 200.0,
        "documents": {
            "blueprint": {"name": "Architectural Blueprint", "received": False}
        }
    })
    app_id = create_res.json()["application"]["id"]

    # Try to verify with incomplete docs (should fail with 409 Conflict)
    verify_res = client.patch(f"/applications/{app_id}/verify-docs", json={
        "documents": {
            "blueprint": {"name": "Architectural Blueprint", "received": False}
        }
    })
    assert verify_res.status_code == 409

def test_verify_documents_success():
    create_res = client.post("/applications", json={
        "applicant_name": "Alice Smith",
        "floor_area_sqm": 100.0,
        "documents": {
            "blueprint": {"name": "Architectural Blueprint", "received": False}
        }
    })
    app_id = create_res.json()["application"]["id"]

    # Verify with all required docs marked received
    verify_res = client.patch(f"/applications/{app_id}/verify-docs", json={
        "documents": {
            "blueprint": {"name": "Architectural Blueprint", "received": True}
        }
    })
    assert verify_res.status_code == 200
    assert verify_res.json()["application"]["status"] == "VERIFIED"