# Atlas Release Portal — requirements specification
Synthetic requirements | Shared project access

AT-101 Release submission: require release version, change summary and rollback plan. Missing required field returns HTTP 422, creates no record. Valid submission returns HTTP 201 and PENDING_REVIEW. Submitter cannot approve own request.

AT-102 Reviewer decision: only authorized reviewer in same project may approve or reject a pending request. Valid approval returns HTTP 200, status APPROVED, reviewer ID and timestamp. Self-approval returns HTTP 403. Rejection without reason returns HTTP 422. Duplicate decision returns HTTP 409. Cross-project access returns HTTP 403.

AT-103 Notifications (draft): notify request owner after approval/rejection. Open decisions: channel, retries, duplicate prevention, failure visibility.

AT-104 Audit: record actor, action, request ID and timestamp for submission and decisions. Existing baseline supports a single decision; CR-014 is proposed, not approved.
