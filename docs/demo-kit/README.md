# Atlas Release Portal — business scenario demonstration
Secure AI Software Project Copilot | Group 1 | Software Engineering

Atlas is a fictional enterprise software delivery project. All amounts, names, dates and delivery records in this folder are synthetic, not real financial or employee information. October and November 2026 are closed reporting periods. All amounts are USD.

## Start the existing application before class
From the repository root, enter backend. Copy .env.example to .env, configure an approved model provider and a strong random JWT secret, and keep EMBEDDING_DIMENSION=1536 for the default migration. Do not commit credentials. Use local-only Docker ports for a classroom environment.
```sh
cd backend
docker compose up --build -d
docker compose ps
docker compose exec api python -m scripts.bootstrap_admin
docker compose exec db psql -U copilot -d copilot -c "SELECT extname, extversion FROM pg_extension WHERE extname='vector';"
```
Check http://localhost:8000/api/v1/health/ready and http://localhost:8000/docs. Database readiness does not verify the model provider. Rehearse uploads and queries.

## Upload only sample_project/ files
Create a NEW project named Atlas Release Portal — Business Intelligence using a system administrator. Create or assign separate Product Owner, Scrum Master, Developer and QA accounts. Upload all 12 files as the administrator; do not use the administrator for the restricted-user comparison. Set access_scope and grant roles as follows.

| Files | Scope | Explicit role grants |
|---|---|---|
| 01, 07–12 | project | none |
| 02, 03, 04 | restricted | product_owner |
| 05, 06 | restricted | product_owner, scrum_master (separate grant per role) |

Administrators and uploaders have privileged visibility under the current backend. The role grants use POST /api/v1/documents/{project_id}/{document_id}/permissions with {"role":"product_owner"} or {"role":"scrum_master"}. Upload via POST /api/v1/documents/{project_id} with file and access_scope multipart fields. Confirm each account's GET /api/v1/documents/{project_id} response before asking questions.

**Do not ingest README.md or QUESTIONS.md:** these are presenter-only instructions and answer keys, including restricted numbers. Do not import the entire GitHub repository into the demonstration project. These synthetic restricted fixtures are visible to repository readers; the demonstration tests application permissions, not GitHub confidentiality.

Use a fresh project rather than reusing an old seeded project: old indexed documents will otherwise remain in PostgreSQL even after their GitHub files are removed. The earlier seed script and UI ZIP are not included in this folder and may still reference the superseded data; use the application interface or Swagger for manual ingestion.

## Presenter flow
Open QUESTIONS.md. Use Q1, Q2, Q3 security comparison, and Q4 in that order. Q5–Q7 are backup. Have PO, Developer and QA sessions prepared separately. Ask for Markdown tables to make the answers readable; if the UI renders plain text, use the returned JSON or readable source excerpts. Do not promise interactive charts or a dedicated financial calculation engine: the existing backend retrieves documents and generates text. Independently verify arithmetic and citations before class. No live integration run is claimed here.
