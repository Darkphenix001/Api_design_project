from pydantic import BaseModel, Field
from typing import Dict, Optional

class DocumentItem(BaseModel):
    name: str
    received: bool = False

class ApplicationCreate(BaseModel):
    applicant_name: str
    floor_area_sqm: float = Field(..., gt=0, description="Property floor area in square meters")
    tier: str = Field("residential", description="Tariff tier: residential or commercial")
    documents: Dict[str, DocumentItem]

class DocumentVerifyRequest(BaseModel):
    documents: Dict[str, DocumentItem]

class InspectionSchedulePayload(BaseModel):
    inspector_id: str
    scheduled_date: str
    
class PermitDecisionRequest(BaseModel):
    decision: str = Field(..., pattern="^(APPROVED|REJECTED)$")
    engineer_notes: Optional[str] = None