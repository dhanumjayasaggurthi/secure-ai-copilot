# Atlas Release Portal — Requirements specification
DEMO FIXTURE | Synthetic software project | Version 1.0

## Overview
Atlas Release Portal is a fictional internal application that lets a team submit release requests, review release readiness, and record an approval decision. It is deliberately small and contains no real company or customer information.

## AT-101 — Release request submission
As a developer, I want to submit a release request so that the reviewer can decide whether a release is ready.
Acceptance criteria:
- A request requires a release version, change summary, and rollback plan.
- A missing rollback plan must return HTTP 422; no request is created.
- A valid request is created with status PENDING_REVIEW.
- The submitting developer cannot approve their own request.

## AT-102 — Release decision
As a release reviewer, I want to approve or reject a pending release request so that the release decision is recorded.
Acceptance criteria:
- Only an authorized reviewer can approve or reject a pending request.
- A rejection requires a reason; an approval records the reviewer's ID and timestamp.
- A request may be decided only once. A second decision returns HTTP 409.

## AT-103 — Notification (draft story)
As a developer, I want to receive notification when my release request changes state so that I know what to do next.
Draft acceptance criteria: Notify the request owner after approval or rejection.
Open questions: notification delivery channel, retry handling, duplicate prevention, failure visibility.

## Security
All routes require authentication. Release requests are scoped to the caller's project. Reviewers may access requests in their assigned project, but cross-project requests are forbidden. Audit records must include the actor, action, request ID and timestamp.
