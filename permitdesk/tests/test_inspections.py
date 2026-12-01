from fastapi.testclient import TestClient
from inspections.app import app
from inspections import store as inspection_store

client = TestClient(app)




def test_schedule_and_list_inspections():

    res = client.post("/inspections", json={
        "application_id": "app-101",
        "inspector_id": "insp-01",
        "scheduled_date": "2026-12-05",
    })
    assert res.status_code == 201
    inspection = res.json()["inspection"]
    assert inspection["status"] == "SCHEDULED"
    assert inspection["application_id"] == "app-101"

    list_res = client.get("/inspections")
    assert list_res.status_code == 200
    assert len(list_res.json()["inspections"]) == 1


def test_complete_inspection_passed():

    create_res = client.post("/inspections", json={
        "application_id": "app-102",
        "inspector_id": "insp-02",
        "scheduled_date": "2026-12-08",
    })
    inspection_id = create_res.json()["inspection"]["id"]

    done_res = client.patch(f"/inspections/{inspection_id}/complete", json={
        "outcome": "PASSED",
        "notes": "Foundation and setbacks match plans",
    })
    assert done_res.status_code == 200
    assert done_res.json()["inspection"]["status"] == "PASSED"


def test_complete_unknown_inspection_not_found():

    res = client.patch("/inspections/unknown-999/complete", json={
        "outcome": "FAILED",
        "notes": "Missing site signage",
    })
    assert res.status_code == 404