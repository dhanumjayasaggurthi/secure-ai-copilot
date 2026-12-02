"""Synthetic illustrative Atlas source; not the copilot implementation."""
from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass
class ReleaseRequest:
    release_version: str
    change_summary: str
    rollback_plan: str
    owner_id: str
    status: str = "PENDING_REVIEW"
    reviewer_id: str | None = None
    reviewed_at: str | None = None

def submit(version, summary, rollback, owner_id):
    if not all(x.strip() for x in (version, summary, rollback)):
        raise ValueError("Required field missing; HTTP 422")
    return ReleaseRequest(version, summary, rollback, owner_id)

def decide(request, reviewer_id, authorized, same_project, approve, reason=""):
    if not authorized or not same_project or reviewer_id == request.owner_id:
        raise PermissionError("Forbidden; HTTP 403")
    if request.status != "PENDING_REVIEW":
        raise RuntimeError("Already decided; HTTP 409")
    if not approve and not reason.strip():
        raise ValueError("Rejection reason required; HTTP 422")
    request.status = "APPROVED" if approve else "REJECTED"
    request.reviewer_id = reviewer_id
    request.reviewed_at = datetime.now(timezone.utc).isoformat()
    return request
