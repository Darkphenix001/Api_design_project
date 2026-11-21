import uuid
from fastapi import FastAPI, HTTPException, status
from applications.schemas import ApplicationCreate, DocumentVerifyRequest, PermitDecisionRequest
from applications.states import ApplicationState, validate_document_checklist
from applications.store import (
    get_all_applications,
    save_application,
    find_application_by_id,
    update_application_in_store
)

app = FastAPI(title="Application Service", version="1.0")

@app.post("/applications", status_code=status.HTTP_201_CREATED)
def create_application(payload: ApplicationCreate):
    app_id = str(uuid.uuid4())[:8]
    
    # Convert incoming document models to dictionaries
    docs_dict = {k: v.dict() for k, v in payload.documents.items()}
    
    new_app = {
        "id": app_id,
        "applicant_name": payload.applicant_name,
        "floor_area_sqm": payload.floor_area_sqm,
        "documents": docs_dict,
        "status": ApplicationState.SUBMITTED,
        "permit_number": None,
        "engineer_notes": None
    }
    
    save_application(new_app)
    return {"message": "Application submitted successfully", "application": new_app}

@app.get("/applications")
def list_applications():
    return {"applications": get_all_applications()}

@app.get("/applications/{app_id}")
def get_application(app_id: str):
    app_record = find_application_by_id(app_id)
    if not app_record:
        raise HTTPException(status_code=404, detail="Application not found")
    return {"application": app_record}

@app.patch("/applications/{app_id}/verify-docs")
def verify_documents(app_id: str, payload: DocumentVerifyRequest):
    app_record = find_application_by_id(app_id)
    if not app_record:
        raise HTTPException(status_code=404, detail="Application not found")
    
    docs_dict = {k: v.dict() for k, v in payload.documents.items()}
    app_record["documents"] = docs_dict
    
    # Enforce Business Rule: Check if all required docs are received
    if validate_document_checklist(docs_dict):
        app_record["status"] = ApplicationState.VERIFIED
    else:
        # Returns 409 Conflict if documents are incomplete
        raise HTTPException(
            status_code=409, 
            detail="Document checklist is incomplete. All required documents must be received."
        )
    
    update_application_in_store(app_id, app_record)
    return {"message": "Documents verified successfully. Status updated to VERIFIED.", "application": app_record}

@app.post("/applications/{app_id}/decision")
def record_decision(app_id: str, payload: PermitDecisionRequest):
    app_record = find_application_by_id(app_id)
    if not app_record:
        raise HTTPException(status_code=404, detail="Application not found")
    
    if app_record["status"] not in [ApplicationState.VERIFIED, ApplicationState.INSPECTED]:
        raise HTTPException(
            status_code=400, 
            detail="Application must be verified or inspected before a final decision can be made."
        )
    
    app_record["status"] = payload.decision
    app_record["engineer_notes"] = payload.engineer_notes
    
    if payload.decision == ApplicationState.APPROVED:
        app_record["permit_number"] = f"PERMIT-{uuid.uuid4().hex[:6].upper()}"
        
    update_application_in_store(app_id, app_record)
    return {"message": f"Application {payload.decision.lower()} successfully.", "application": app_record}