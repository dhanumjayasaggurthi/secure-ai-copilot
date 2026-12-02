# Atlas Release Portal — CR-014 two-level approval
Synthetic proposed change | Shared project access | Status: proposed, not approved

Business request: require a technical reviewer followed by a release manager before final approval. Two distinct reviewers are required; submitter cannot act as either reviewer. Rejection at either stage ends the request. Keep a timestamped audit record for each decision. Existing single-stage behavior is documented in AT-102 and the release service.

Design questions: approval-stage states, decision history schema, migration of pending requests, API compatibility, notification behavior, reviewer role mapping, concurrency and duplicate decision handling. These are questions, not approved technical decisions.

Acceptance-test candidates: first approval advances to second review; second authorized approval completes release; same reviewer cannot perform both stages; rejection ends workflow; unauthorized and duplicate decisions rejected; existing submissions and project isolation regressions pass.
