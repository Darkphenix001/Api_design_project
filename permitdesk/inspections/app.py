import os
import uuid
import requests
from fastapi import FastAPI, HTTPException, status
from inspections.schemas import InspectionResultRequest, InspectionScheduleRequest
from inspections.states import InspectionState
from inspections.store import find_inspection, get_inspections, save_inspection, update_inspection

IDENTITY_URL = os.getenv("IDENTITY_SERVICE_URL", "http://127.0.0.1:8004")

app = FastAPI(title="Inspection Service", version="1.0")

@app.post("/inspections", status_code=status.HTTP_201_CREATED)
def schedule_inspection(payload: InspectionScheduleRequest):
    # Optional cross-service check with Identity Service
    try:
        resp = requests.post(
            f"{IDENTITY_URL}/identity/verify",
            json={"user_id": payload.inspector_id, "required_role": "inspector"},
            timeout=2,
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Invalid or unauthorized inspector")
    except requests.RequestException:
        # Allows standalone local testing if Identity Service isn't running yet
        pass

    record = {
        "id": str(uuid.uuid4())[:8],
        "application_id": payload.application_id,
        "inspector_id": payload.inspector_id,
        "scheduled_date": payload.scheduled_date,
        "status": InspectionState.SCHEDULED,
        "notes": None,
    }
    save_inspection(record)
    return {"inspection": record}

@app.get("/inspections")
def list_inspections():
    return {"inspections": get_inspections()}

@app.patch("/inspections/{inspection_id}/complete")
def complete_inspection(inspection_id: str, payload: InspectionResultRequest):
    record = find_inspection(inspection_id)
    if not record:
        raise HTTPException(status_code=404, detail="Inspection not found")

    record["status"] = payload.outcome
    record["notes"] = payload.notes
    update_inspection(inspection_id, record)
    return {"inspection": record}