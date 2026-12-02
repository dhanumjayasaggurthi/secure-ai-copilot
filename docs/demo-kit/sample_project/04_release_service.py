"""DEMO FIXTURE: fictional illustrative source code, not production code."""
from dataclasses import dataclass

@dataclass
class ReleaseRequest:
    release_version: str
    change_summary: str
    rollback_plan: str
    owner_id: str
    status: str = "PENDING_REVIEW"

def submit(release_version, change_summary, rollback_plan, owner_id):
    if not release_version.strip() or not change_summary.strip() or not rollback_plan.strip():
        raise ValueError("All three fields are required (HTTP 422 at API boundary)")
    return ReleaseRequest(release_version, change_summary, rollback_plan, owner_id)

def decide(request, reviewer_id, is_authorized_reviewer, approve, reason=""):
    if not is_authorized_reviewer or request.owner_id == reviewer_id:
        raise PermissionError("Reviewer is not permitted (HTTP 403)")
    if request.status != "PENDING_REVIEW":
        raise RuntimeError("Already decided (HTTP 409)")
    if not approve and not reason.strip():
        raise ValueError("Rejection reason required (HTTP 422)")
    request.status = "APPROVED" if approve else "REJECTED"
    return request
