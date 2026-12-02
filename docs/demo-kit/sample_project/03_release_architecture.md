# Atlas Release Portal — Technical design
DEMO FIXTURE | Synthetic design notes

Client → REST API → ReleaseService → PostgreSQL.

The release submission endpoint is POST /release-requests. The API validates release_version, change_summary and rollback_plan before calling ReleaseService.submit. ReleaseService persists PENDING_REVIEW and writes request.created audit events. The review endpoint calls ReleaseService.decide and checks the reviewer role, project membership and current request status.

Change-impact note: Changing rollback_plan from required to optional affects the API schema, ReleaseService.submit validation, submission form validation, AT-101 acceptance criteria, integration tests and user documentation. No database schema change is required if the existing field is nullable; verify the migration before making that claim.
