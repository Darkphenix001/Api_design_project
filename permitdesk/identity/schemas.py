from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    name: str
    email: str
    role: str = Field(..., pattern="^(applicant|reviewer|inspector|engineer)$")

class UserVerifyRequest(BaseModel):
    user_id: str
    required_role: str | None = None