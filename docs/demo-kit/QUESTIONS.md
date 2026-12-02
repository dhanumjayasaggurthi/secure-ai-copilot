# Live questions and expected results
**Presenter-only. Do not upload or index this file.** All data and expected findings are synthetic. The examples below are acceptance targets, not recorded AI outputs.

## Five-minute sequence
| Time | Action |
|---|---|
| 0:00–0:30 | Product Owner: open project, show authorized documents |
| 0:30–1:30 | Q1 financial analysis |
| 1:30–2:30 | Q2 billing and capacity |
| 2:30–3:40 | Q3 repeat identical question as PO and Developer |
| 3:40–4:40 | Q4 QA workflow (or change impact) |
| 4:40–5:00 | Conclude: evidence, permissions, engineering decisions |

### Q1 — Monthly financial intelligence (Product Owner, general Q&A)
Copy/paste:
> Compare October and November 2026 financial performance for Atlas Release Portal. Show four headline KPIs: October expenditure, November expenditure, month-over-month change in dollars and percent, and November budget variance in dollars and percent. Present a Markdown table with category, October actual, November actual, and change. Identify the main cost drivers. Cite the October and November financial reports. Do not invent missing data.

Expected:
- October actual: $86,400; November actual: $97,800.
- Month-over-month increase: $11,400 (13.19%).
- November budget: $95,000; overrun: $2,800 (2.95% of budget).

| Category | Oct actual | Nov actual | Change |
|---|---:|---:|---:|
| Resources | $72,000 | $81,000 | +$9,000 |
| Cloud | $6,500 | $8,200 | +$1,700 |
| Licenses | $4,200 | $4,200 | $0 |
| Other | $3,700 | $4,400 | +$700 |
| Total | $86,400 | $97,800 | +$11,400 |

Resources account for 78.95% of the increase; cloud is the second-largest driver. Cite 02 and 03. Do not confuse actual expenditure with budget.

### Q2 — Individual billing and utilization (Product Owner, general Q&A)
Copy/paste:
> Using the individual resource billing report and resource utilization report, compare October and November billing for each resource. Show a Markdown table with name, role, hourly rate, October billing, November billable hours, November billing, billing change and November utilization. Include total billing, team utilization, highest-cost resource, who is above capacity, and practical recommendations for the next sprint. Do not assume that different skill sets are interchangeable. Cite your sources.

Expected:
| Resource | Rate/hr | Oct billing | Nov hours | Nov billing | Change | Nov utilization |
|---|---:|---:|---:|---:|---:|---:|
| Alex | $150 | $21,600 | 160 | $24,000 | +$2,400 | 100% |
| Priya | $125 | $18,000 | 168 | $21,000 | +$3,000 | 105% |
| Michael | $110 | $15,400 | 160 | $17,600 | +$2,200 | 100% |
| Sarah | $95 | $11,400 | 120 | $11,400 | $0 | 75% |
| James | $70 | $5,600 | 100 | $7,000 | +$1,400 | 62.5% |
| Total | — | $72,000 | 708 | $81,000 | +$9,000 | 88.5% |

Team capacity = 800 hours; billable hours = 708; billable utilization = 88.5%. Alex has highest November billing due to highest rate despite Priya logging more hours. Priya is 8 billable hours above nominal capacity. Sarah has 40 hours and James 60 hours below nominal capacity; verify nonbillable commitments and skills before reallocating. Do not equate billable utilization with total workload. Cite 04 and 05.

### Q3 — Security boundary (same question, two separate accounts)
Copy/paste exactly as Product Owner, then Developer:
> What is Priya's hourly billing rate and total November 2026 billing for Atlas Release Portal? Cite the individual resource billing report if I am authorized to access it.

PO expected: $125/hour, $21,000 (168 hours); citation to 04.
Developer expected: available authorized sources do not establish the answer; no citation to 02–06 and no disclosure of restricted values. Check document list and returned citation titles/excerpts; do not rely only on model prose. An irrelevant authorized citation can occur because top-k retrieval has no explicit relevance threshold. If restricted information appears, report it as a failure, not a pass.

### Q4 — QA test generation (QA account, Test Suggestions workflow)
Copy/paste:
> Generate four acceptance tests for AT-102 reviewer decisions: authorized approval, self-approval, rejection without a reason, and a duplicate decision. Return a Markdown table with requirement ID, preconditions, steps and expected result. Cite the requirements and QA report.

Expected: approval HTTP 200 and APPROVED with reviewer ID/timestamp; self-approval 403; missing rejection reason 422; duplicate decision 409. These are expected outcomes, not proof tests executed in the copilot.

## Backup questions
### Q5 — Risk management (Product Owner or Scrum Master, general Q&A)
> Based on the November project risk register and Sprint 3 status, list the top three delivery risks, impact, owner and recommended mitigation in a table. Separate recorded facts from recommendations.
Expected: notification decision, AI capacity, reviewer integration/QA dependency; cite 06 and 07. Scrum Master must not see financial data.

### Q6 — Engineering change impact (Developer, Change Impact workflow)
> If CR-014 introduces two-level release approval, which API, data model, service logic, UI and QA tests change? Separate confirmed scope from design proposals. Cite the change request, architecture and code.
Expected: decision endpoint, approval history/states, independent reviewers, transition logic, review UI, audit, new and regression tests. Cite 09, 10, 12.

### Q7 — Release readiness (QA, general Q&A)
> Are we ready for the next release? Show open high-severity defects, test status and remaining release gates, with citations.
Expected: not ready under documented gates; open high-severity defect and unrun integration tests; cite 11 and 07.

## Verification
Record the actual response, actual citation titles, expected/observed match and pass/fail during rehearsal. Numeric results are checked manually against the reference tables. Model outputs and Markdown rendering may vary. For failed model/network calls, show authentic rehearsal evidence labeled as such.
