import os
import uuid
import requests
from fastapi import FastAPI, HTTPException, status

from applications.schemas import (
    ApplicationCreate,
    DocumentVerifyRequest,
    InspectionSchedulePayload,
    PermitDecisionRequest,
)
from applications.states import ApplicationState, validate_document_checklist
from applications import store

FEE_SERVICE_URL = os.getenv("FEE_SERVICE_URL", "http://127.0.0.1:8002")
INSPECTION_SERVICE_URL = os.getenv("INSPECTION_SERVICE_URL", "http://127.0.0.1:8003")

app = FastAPI(title="Application Service", version="1.0")


def _calculate_fee_fcfa(floor_area_sqm: float, tier: str) -> float:
    try:
        resp = requests.post(
            f"{FEE_SERVICE_URL}/fees/calculate",
            json={"floor_area_sqm": floor_area_sqm, "tier": tier},
            timeout=2,
        )
        if resp.status_code == 200:
            return float(resp.json()["fee_fcfa"])
    except requests.RequestException:
        pass

    base_fee = 25000.0 if tier == "commercial" else 10000.0
    rate_per_sqm = 1200.0 if tier == "commercial" else 500.0
    return base_fee + (rate_per_sqm * floor_area_sqm)


def _get_app_or_404(app_id: str) -> dict:
    found = store.find_application_by_id(app_id)
    if not found:
        raise HTTPException(status_code=404, detail="Application not found")
    return found


def _save_updated_app(updated: dict) -> None:
    store.update_application_in_store(updated["id"], updated)


@app.post("/applications", status_code=status.HTTP_201_CREATED)
def create_application(payload: ApplicationCreate):
    docs_dict = {k: v.model_dump() for k, v in payload.documents.items()}
    fee_fcfa = _calculate_fee_fcfa(payload.floor_area_sqm, payload.tier)

    record = {
        "id": str(uuid.uuid4())[:8],
        "applicant_name": payload.applicant_name,
        "floor_area_sqm": payload.floor_area_sqm,
        "tier": payload.tier,
        "fee_fcfa": fee_fcfa,
        "currency": "FCFA",
        "documents": docs_dict,
        "status": ApplicationState.SUBMITTED,
        "inspection_id": None,
        "permit_number": None,
        "engineer_notes": None,
    }

    store.save_application(record)
    return {"application": record}


@app.patch("/applications/{app_id}/verify-docs")
def verify_documents(app_id: str, payload: DocumentVerifyRequest):
    record = _get_app_or_404(app_id)
    docs_dict = {k: v.model_dump() for k, v in payload.documents.items()}
    record["documents"] = docs_dict

    if not validate_document_checklist(docs_dict):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Document checklist is incomplete",
        )

    record["status"] = ApplicationState.VERIFIED
    _save_updated_app(record)
    return {"application": record}


@app.post("/applications/{app_id}/schedule-inspection")
def schedule_inspection(app_id: str, payload: InspectionSchedulePayload):
    record = _get_app_or_404(app_id)
    if record["status"] != ApplicationState.VERIFIED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Application must be VERIFIED before scheduling an inspection",
        )

    inspection_id = None
    try:
        resp = requests.post(
            f"{INSPECTION_SERVICE_URL}/inspections",
            json={
                "application_id": app_id,
                "inspector_id": payload.inspector_id,
                "scheduled_date": payload.scheduled_date,
            },
            timeout=2,
        )
        if resp.status_code == 201:
            inspection_id = resp.json().get("inspection", {}).get("id")
    except requests.RequestException:
        pass

    record["inspection_id"] = inspection_id or f"insp-{str(uuid.uuid4())[:6]}"
    record["status"] = ApplicationState.INSPECTION_SCHEDULED
    _save_updated_app(record)
    return {"application": record}


@app.post("/applications/{app_id}/decision")
def decide_permit(app_id: str, payload: PermitDecisionRequest):
    record = _get_app_or_404(app_id)
    record["engineer_notes"] = payload.engineer_notes

    if payload.decision == ApplicationState.APPROVED:
        record["status"] = ApplicationState.APPROVED
        record["permit_number"] = f"PRM-{str(uuid.uuid4())[:8].upper()}"
    else:
        record["status"] = ApplicationState.REJECTED

    _save_updated_app(record)
    return {"application": record}