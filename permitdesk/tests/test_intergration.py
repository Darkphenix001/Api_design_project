from fastapi.testclient import TestClient
from applications.app import app as app_service
from applications import store as app_store
from fees.app import app as fee_service
from fees import store as fee_store
from inspections.app import app as inspection_service
from inspections import store as inspection_store
from identity.app import app as identity_service
from identity import store as identity_store

app_client = TestClient(app_service)
fee_client = TestClient(fee_service)
insp_client = TestClient(inspection_service)
id_client = TestClient(identity_service)


def test_end_to_end_permit_flow(monkeypatch, tmp_path):
    monkeypatch.setattr(app_store, "DATA_FILE", str(tmp_path / "applications.json"))
    monkeypatch.setattr(fee_store, "DATA_FILE", str(tmp_path / "tariffs.json"))
    monkeypatch.setattr(inspection_store, "DATA_FILE", str(tmp_path / "inspections.json"))
    monkeypatch.setattr(identity_store, "DATA_FILE", str(tmp_path / "users.json"))

    # 1. Register an inspector in Identity Service
    user_res = id_client.post("/users", json={
        "name": "Samuel Ngah",
        "email": "samuel@permitdesk.cm",
        "role": "inspector",
    })
    assert user_res.status_code == 201
    inspector_id = user_res.json()["user"]["id"]

    # 2. Calculate fee in Fee Service
    fee_res = fee_client.post("/fees/calculate", json={
        "floor_area_sqm": 120.0,
        "tier": "residential",
    })
    assert fee_res.status_code == 200
    assert fee_res.json()["fee_fcfa"] == 70000.0

    # 3. Create application
    create_res = app_client.post("/applications", json={
        "applicant_name": "Clarisse Mballa",
        "floor_area_sqm": 120.0,
        "tier": "residential",
        "documents": {
            "land_title": {"name": "Land Title", "received": False},
        },
    })
    assert create_res.status_code == 201
    application = create_res.json()["application"]
    app_id = application["id"]
    assert application["fee_fcfa"] == 70000.0

    # 4. Verify documents -> VERIFIED
    verify_res = app_client.patch(f"/applications/{app_id}/verify-docs", json={
        "documents": {
            "land_title": {"name": "Land Title", "received": True},
        },
    })
    assert verify_res.status_code == 200
    assert verify_res.json()["application"]["status"] == "VERIFIED"

    # 5. Schedule inspection & complete it
    sched_res = app_client.post(f"/applications/{app_id}/schedule-inspection", json={
        "inspector_id": inspector_id,
        "scheduled_date": "2026-12-10",
    })
    assert sched_res.status_code == 200
    assert sched_res.json()["application"]["status"] == "INSPECTION_SCHEDULED"

    insp_create = insp_client.post("/inspections", json={
        "application_id": app_id,
        "inspector_id": inspector_id,
        "scheduled_date": "2026-12-10",
    })
    inspection_id = insp_create.json()["inspection"]["id"]
    done_res = insp_client.patch(f"/inspections/{inspection_id}/complete", json={
        "outcome": "PASSED",
        "notes": "Site complies with zoning rules",
    })
    assert done_res.status_code == 200

    # 6. Approve permit
    approve_res = app_client.post(f"/applications/{app_id}/decision", json={
        "decision": "APPROVED",
        "engineer_notes": "All checks passed",
    })
    assert approve_res.status_code == 200
    final_app = approve_res.json()["application"]
    assert final_app["status"] == "APPROVED"
    assert final_app["permit_number"].startswith("PRM-")