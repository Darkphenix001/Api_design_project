VALID_ROLES = {"applicant", "reviewer", "inspector", "engineer"}

def is_role_allowed(role: str, required_role: str | None) -> bool:
    if role not in VALID_ROLES:
        return False
    if required_role is None:
        return True
    return role == required_role