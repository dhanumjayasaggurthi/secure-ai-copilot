# Atlas Release Portal — QA status and release gates
Synthetic test evidence for fictional Atlas only | Shared project access

| Test | Expected | Recorded status |
|---|---|---|
| T-101A valid submission | 201 PENDING_REVIEW | Pass |
| T-101B missing rollback | 422, no record | Pass |
| T-102A authorized approval | 200 APPROVED, reviewer and timestamp | Not run |
| T-102B self-approval | 403 | Pass |
| T-102C rejection without reason | 422 | Pass |
| T-102D duplicate decision | 409 | Fail |
| T-SEC1 cross-project access | 403 | Not run |

Open defect DEF-21, High: duplicate decision handling failed in fictional integration testing. Owner: Backend Engineer. Release gate: no unresolved high/critical defects and all mandatory reviewer/security tests pass. Current result: 4 pass, 1 fail, 2 not run, 7 total. Release is not ready under these gates. These are fictional recorded test outcomes, not results of executing the copilot or illustrative code.
