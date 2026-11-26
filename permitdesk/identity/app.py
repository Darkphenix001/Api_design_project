import uuid
from fastapi import FastAPI, HTTPException, status
from identity.schemas import UserCreate, UserVerifyRequest
from identity.states import is_role_allowed
from identity.store import find_user, get_users, save_user

app = FastAPI(title="Identity Service", version="1.0")

@app.post("/users", status_code=status.HTTP_201_CREATED)
def register_user(payload: UserCreate):
    user = {
        "id": str(uuid.uuid4())[:8],
        "name": payload.name,
        "email": payload.email,
        "role": payload.role,
        "active": True,
    }
    save_user(user)
    return {"user": user}

@app.get("/users")
def list_users():
    return {"users": get_users()}

@app.post("/identity/verify")
def verify_user(payload: UserVerifyRequest):
    user = find_user(payload.user_id)
    if not user or not user.get("active", False):
        raise HTTPException(status_code=404, detail="User not found or inactive")
    if not is_role_allowed(user["role"], payload.required_role):
        raise HTTPException(status_code=403, detail="User role is not authorized")
    return {"valid": True, "user": user}