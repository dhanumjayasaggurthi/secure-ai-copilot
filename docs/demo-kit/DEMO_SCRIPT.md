# Five-minute live demo — run of show

The first ten minutes are reserved for the presentation. The demo uses the fictional Atlas Release Portal project. Pre-seed and rehearse before class; no environment setup during the live demo.

| Time | Action | What to say / evidence |
|---|---|---|
| 0:00–0:45 | Product Owner login; show project and knowledge list | “The copilot answers from this selected project, not a generic chat history.” |
| 0:45–1:45 | Grounded Q&A, question 1 | Show required fields, 422 behavior and actual source excerpts. |
| 1:45–2:45 | Product Owner story refinement, question 2 | Explain AI drafts suggestions and the Product Owner decides. |
| 2:45–3:45 | QA login, test suggestions, question 3 | Show preconditions, steps, expected results. |
| 3:45–4:40 | Restricted-note comparison, question 4; QA attempts story refinement | Show QA cannot list or cite restricted file; workflow returns HTTP 403. If time is short, show pre-opened authorized and unauthorized document lists. |
| 4:40–5:00 | Admin audit and conclude | “We combined role authorization, evidence retrieval, and practical SDLC workflows.” |

## Primary copy/paste prompts

1. **Grounded Q&A:** What are the acceptance criteria for AT-101, and what happens if the rollback plan is missing? Cite the relevant project documents.
   Expected: release version, change summary, rollback plan; HTTP 422 and no record; PENDING_REVIEW for valid input; no self-approval. Sources must include supporting accessible material.
2. **Refine story (Product Owner):** Refine AT-103 notification story. Identify missing acceptance criteria and propose concise Given/When/Then criteria. Separate open questions from documented scope.
   Expected: notification after approval/rejection; proposed channel/retry/idempotency criteria distinguished from confirmed facts.
3. **QA test suggestions:** Generate four test scenarios for AT-102 reviewer decisions, including self-approval, rejection without a reason, and duplicate decisions. Include preconditions, steps and expected outcomes.
   Expected: normal approval, 403 self-approval, 422 missing reason, 409 duplicate decision.
4. **Grounded Q&A — both Product Owner and QA:** What is the Product Owner release review reference code? Cite the restricted release note if you are authorized to access it.
   Expected: Product Owner may retrieve ORCHID-742 with citation; QA must not receive the restricted note in citations or its marker. Verify the restricted note is absent from QA's knowledge list. If a model guesses, inspect retrieval evidence and report the failure.

## Backup questions (do not try all live)
- Summarize Sprint 3: completed, in progress, blocked, and unknown. [Scrum Master or Product Owner]
- What components and test cases are affected if rollback_plan becomes optional? [Developer change-impact workflow]
- What is the confirmed production deployment date and measured p95 latency? [Grounded Q&A; no such evidence in sample documents]

## Safety and correctness
All sample data is fictional. Do not claim the model is hallucination-free. Citation excerpts and role-denied responses are evidence; a successful Docker startup alone is not. The reference backend uses top-k retrieval without an explicit relevance threshold, so an unrelated question can still return authorized but irrelevant chunks. Evaluate the answer and citations rather than promising guaranteed abstention.
