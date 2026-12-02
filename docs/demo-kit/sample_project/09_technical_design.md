# Atlas Release Portal — technical architecture
Synthetic design | Shared project access

Client UI → REST API → ReleaseService → PostgreSQL. POST /release-requests validates release_version, change_summary and rollback_plan; POST /release-requests/{id}/decision checks authenticated reviewer role, project membership and pending status. ReleaseService.submit creates PENDING_REVIEW. ReleaseService.decide records APPROVED or REJECTED, reviewer ID, timestamp and audit event. Current model has one final decision.

Cross-project access is denied by the API authorization layer. UI displays submission and review screens; validation is also enforced on the server. For change requests, assess API schema, database migrations, service state transitions, review UI, audit records and QA regression tests. Proposed two-level approvals would require review of existing state and data model; no implementation is confirmed.
