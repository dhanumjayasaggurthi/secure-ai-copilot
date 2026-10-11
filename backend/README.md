# Backend

FastAPI backend for the Secure AI Software Project Copilot.

## Implemented scope

- User authentication with JWT access tokens
- Project roles: Product Owner, Scrum Master, Developer, QA, Administrator
- Project membership management
- Project and document permissions
- Project and restricted document access scopes
- Administration endpoints for user management and audit history
- PDF, DOCX, text, Markdown, source-code, JSON, YAML, SQL, HTML, CSS and XML ingestion
- Embedding generation and PostgreSQL/pgvector storage
- Permission-filtered vector retrieval before context construction
- Grounded project/code Q&A with source citations
- Product Owner story-refinement support
- Sprint-summary support
- Developer change-impact support
- QA test-suggestion support
- GitHub file and issue import
- User feedback capture
- Retrieval and grounding evaluation records
- Audit events for project, membership, ingestion, permission and GitHub import actions
- Docker, Alembic migrations, health/readiness endpoints and CI checks

## Local setup

1. Change to backend and copy .env.example to .env.
2. Set a strong JWT_SECRET and configure the approved model provider.
3. Run docker compose up --build.
4. Create the first administrator with docker compose exec api python scripts/bootstrap_admin.py.
5. In development, OpenAPI is available at http://localhost:8000/docs.

The configured embedding model must produce the same vector dimension as EMBEDDING_DIMENSION.

## Security model

Protected routes require a valid JWT. Project operations require project membership unless the caller is a system administrator.

Document access is checked before vector search results are returned:
- project documents are available to members of the project;
- restricted documents require an explicit user or role grant;
- document uploaders retain access to their own uploaded documents;
- administrators can access project documents for administration.

Only authorized chunks are selected before context is sent to the configured model provider. The API never trusts a client-supplied role for authorization.

## User administration

Public self-registration is disabled. A system administrator is created with scripts/bootstrap_admin.py. Administrators create users through POST /api/v1/admin/users. The Product Owner or Administrator manages project memberships.

Creating a project automatically assigns the creator the Product Owner role for that project.

## Deployment notes

Terminate TLS at the ingress or reverse proxy. Store secrets in a secret manager. Restrict CORS origins. Use PostgreSQL with pgvector and automated backups. Apply request rate limiting at the ingress or API gateway. Use sample or non-sensitive project data for the course project. Run migrations before deployment. Keep provider keys on the backend only.
