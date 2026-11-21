class ApplicationState:
    SUBMITTED = "SUBMITTED"
    VERIFIED = "VERIFIED"
    INSPECTION_SCHEDULED = "INSPECTION_SCHEDULED"
    INSPECTED = "INSPECTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

def validate_document_checklist(checklist: dict) -> bool:
    """Returns True only if all documents in the checklist are marked received."""
    if not checklist:
        return False
    return all(doc.get("received", False) for doc in checklist.values())