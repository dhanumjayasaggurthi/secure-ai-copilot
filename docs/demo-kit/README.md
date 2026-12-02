# Secure AI Software Project Copilot — Demo kit
Group 1 | Software Engineering

This is a **demo overlay**, not a replacement for the course repository. The backend remains the actual `feature_dhanu` branch. The lightweight static UI is newly prepared specifically for the presentation; the React/TypeScript frontend planned in the course repository was not present on the reviewed branch. All Atlas documents are synthetic fixtures, not the team's actual course deliverables. No mock AI output or fake database is included.

**Repository folder scope:** This folder contains the documentation and sample upload files from the demo kit. The optional `seed_demo.py` and `ui/` files referenced below are in the separately supplied full demo kit ZIP, not in this documentation folder. You can also upload these fixtures manually through the existing application or FastAPI Swagger UI.

## 1. Start the existing backend (before the presentation)

Prerequisites: Git, Docker Desktop with Compose v2, Python 3.10+, repository access, and an approved OpenAI-compatible provider supporting chat completions and 1536-dimensional embeddings.

```sh
git clone --branch feature_dhanu https://github.com/dhanumjayasaggurthi/secure-ai-copilot.git
cd secure-ai-copilot/backend
```

Copy `.env.example` to `.env` (`cp .env.example .env` on macOS/Linux, `Copy-Item .env.example .env` on PowerShell). Replace the JWT secret with a random 32+ character value (generate using `python -c "import secrets; print(secrets.token_urlsafe(48))"`). Configure MODEL_BASE_URL, MODEL_API_KEY, CHAT_MODEL and EMBEDDING_MODEL for your approved provider. Keep EMBEDDING_DIMENSION=1536 for the default migration. Never commit `.env`. The supplied compose config uses local demo database credentials; do not expose these services to the network. Bind ports to 127.0.0.1 in docker-compose.yml if the environment is shared (use `127.0.0.1:8000:8000` and `127.0.0.1:5432:5432`).

```sh
docker compose up --build -d
docker compose ps
docker compose logs --tail 60 api
docker compose exec api python scripts/bootstrap_admin.py
```

If the bootstrap import fails, use `docker compose exec api python -m scripts.bootstrap_admin` from the backend working directory. Choose a demo-only admin email and strong password. Open http://localhost:8000/api/v1/health/ready and http://localhost:8000/docs. Readiness tests the database connection, not the model. A successful seed validates embeddings via actual ingestion.

Verify PostgreSQL/pgvector independently:

```sh
docker compose exec db psql -U copilot -d copilot -c "SELECT extname, extversion FROM pg_extension WHERE extname='vector';"
docker compose exec db psql -U copilot -d copilot -c "SELECT count(*) AS indexed_chunks FROM chunks;"
```

## 2. Seed sample project and roles

In a separate terminal, change into the extracted demo kit directory and run:

```sh
python seed_demo.py
```

Enter the administrator email/password and choose a strong demo-only password for the three newly created demo users. The script creates a unique Atlas project, accounts for Product Owner, Developer, and QA, assigns project memberships, uploads five shared sources and one restricted note as the administrator, grants the restricted note to Product Owners, and checks document visibility and forbidden workflow access. It prints usernames and project ID but never prints passwords. Reruns create a new project/accounts rather than altering existing project data. Keep the output available for the presentation. The seed script depends on working model embeddings; no data is faked if the provider fails.

## 3. Launch the visual demo UI

In the extracted demo kit directory:

```sh
python -m http.server 5173 --bind 127.0.0.1 --directory ui
```

Open http://localhost:5173. Sign in with the newly seeded Product Owner account, select the Atlas project, and open the knowledge panel. Switch to the Developer and QA accounts using Sign out / Sign in; alternatively open different browser tabs so each tab retains its own memory-only access token. Use the admin account separately for the audit history. The default CORS origins in the repository include http://localhost:5173; use localhost rather than 127.0.0.1 in the browser URL. If using the original team frontend, retain it instead and use the same fixtures and questions.

## 4. Rehearse; do not build live

- Confirm database and pgvector health, nonzero chunk count, working provider credentials and browser login.
- Ask the primary Q&A prompt and verify citations manually; do not claim numerical accuracy or latency without measurement.
- Verify the unique restricted marker is visible to the Product Owner but not QA. The QA document list must omit the restricted file and the citation list must not include it. Model prose alone is not proof.
- On QA login, deliberately try the Product Owner workflow; expect HTTP 403.
- Use Swagger at http://localhost:8000/docs as fallback if the UI is unavailable. If provider/network fails, show previously captured **real rehearsal evidence**, clearly labeled as such; do not present prerecorded output as live.
- Do not upload real confidential data. Do not reset/delete Docker volumes before the demo.

See DEMO_SCRIPT.md for exact timing and prompts. The UI and seed script were prepared against the reviewed API contracts but were not integration-tested against a live Docker stack in this environment.
