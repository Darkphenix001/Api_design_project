from pydantic import BaseModel, Field

class InspectionScheduleRequest(BaseModel):
    application_id: str
    inspector_id: str
    scheduled_date: str

class InspectionResultRequest(BaseModel):
    outcome: str = Field(..., pattern="^(PASSED|FAILED)$")
    notes: str | None = None