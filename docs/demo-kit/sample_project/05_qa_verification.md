# Atlas Release Portal — QA verification plan
DEMO FIXTURE | Planned tests; not executed test evidence

| Test | Requirement | Preconditions and steps | Expected result |
|---|---|---|---|
| T-101A | AT-101 | Developer submits a valid version, summary and rollback plan | HTTP 201; PENDING_REVIEW |
| T-101B | AT-101 | Developer omits rollback plan | HTTP 422; no record created |
| T-102A | AT-102 | Authorized reviewer approves a pending request | APPROVED; reviewer and timestamp recorded |
| T-102B | AT-102 | Request owner attempts self-approval | HTTP 403 |
| T-102C | AT-102 | Reviewer rejects without a reason | HTTP 422 |
| T-102D | AT-102 | Reviewer attempts second decision | HTTP 409 |
| T-SEC1 | Security | User requests another project's release request | HTTP 403 |
