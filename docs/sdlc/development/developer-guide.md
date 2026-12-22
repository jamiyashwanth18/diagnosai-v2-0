# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `77b8880` · model `auto`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
DiagnosAI v2.0 is a proof-of-concept 'Diagnostic Odyssey Copilot' for axial spondyloarthritis (axSpA), built from synthetic data only. It is one repository with two apps. The backend is a FastAPI 0.115 service using SQLAlchemy 2, Alembic migrations and Pydantic 2, with SQLite by default and PostgreSQL for tests and deployment. It exposes persona-based sessions, a patient timeline, clinician patient lists, case summaries and axSpA code lists. The frontend is a Vite + React 19 + TypeScript SPA with Tailwind 4, react-router, and an openapi-fetch client generated from the backend's OpenAPI document. Deployment is via a GitHub Actions workflow that pushes the backend image to ECR and publishes the frontend to AWS Amplify. The frontend README says some screens still run on seeded sample data, so wiring each screen to a real endpoint is ongoing work.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Node.js and npm (a version supported by Vite 6 and React 19)
- Python 3.12 (matches backend/Dockerfile)
- pip, and optionally a virtual environment (Playwright and `npm run gen:api` expect backend/.venv)
- Docker with Docker Compose (optional: runs PostgreSQL 16 from docker-compose.yml for the backend tests)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. cd backend && python -m venv .venv && source .venv/bin/activate
2. pip install -r requirements.txt
3. cd ../frontend && npm install
4. Optional, for PostgreSQL: from the repository root run `docker compose up -d db`, then set DATABASE_URL to <database-connection-string> before starting the backend. Without it the backend uses SQLite at ./app.db.
5. Optional: copy .env.example to .env and fill in the values it lists, using your own placeholders for any secret.
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev | `cd backend && uvicorn app.main:app --reload` | Starts the FastAPI API on port 8000. On startup it runs the Alembic migrations (`alembic upgrade head`), checks the data is synthetic-only, and seeds users. Liveness probe: GET /health. |
| frontend dev | `cd frontend && npm run dev` | Starts the Vite dev server (the backend's default CORS allows http://localhost:5173). |
| frontend build | `cd frontend && npm run build` | Bundles the SPA with `vite build`. It does not typecheck. |
| frontend preview | `cd frontend && npm run preview` | Serves the built bundle locally. |
| typecheck | `cd frontend && npm run typecheck` | Runs `tsc --noEmit` on the frontend. |
| frontend lint | `cd frontend && npm run lint` | Runs ESLint over the frontend (`npm run lint:fix` applies fixes). |
| frontend format | `cd frontend && npm run format` | Formats the frontend with Prettier (`npm run format:check` only checks). |
| backend lint | `cd backend && ruff check .` | Lints the backend with Ruff. |
| backend format | `cd backend && ruff format .` | Formats the backend with Ruff. |
| gen:api | `cd frontend && npm run gen:api` | Exports the backend's OpenAPI document to src/api/openapi.json and regenerates src/api/schema.ts with openapi-typescript. It uses .venv/bin/python unless PYTHON is set. |
| backend container | `docker build -t diagnosai-backend ./backend` | Builds the backend image, which runs uvicorn on port 8000 as an unprivileged user. |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `.devcontainer/` | Dev container configuration. |
| `.github/workflows/` | deploy.yml: on push to main, builds and pushes the API image and deploys the frontend to Amplify. |
| `.quorq/` | Quorq platform metadata (handoff.json, project-start.json). |
| `docs/guides/` | Guides, including the regulatory posture (HIPAA-ready, FDA non-device CDS exemption, US only). |
| `backend/app/` | FastAPI application: main.py, auth.py, database.py, models.py, schemas.py, errors.py, seed.py, synthetic_guard.py. |
| `backend/app/routers/` | HTTP routers: clinician, patients, personas, sessions. |
| `backend/app/assessment/` | Risk-tier assessment service, criteria, case summary, 'what we need' and workup suggestions. |
| `backend/app/rules/` | axSpA condition pack: rules engine, code lists and service. |
| `backend/app/engine/` | Assessment engine and look-alike handling. |
| `backend/app/evidence/` | Evidence rules, service and sources. |
| `backend/app/extraction/` | Extracts findings from FHIR resources into the extracted_finding table. |
| `backend/app/fhir/` | FHIR bundle loader and validation. |
| `backend/app/personas/` | Loader for the demo hero personas and clinician roles. |
| `backend/app/timeline/` | Merges records and insurance claims into the patient timeline. |
| `backend/app/data/` | Synthetic data: axSpA code lists, FHIR bundles and persona bundles with claims CSVs. |
| `backend/alembic/` | Alembic environment; versions/ holds the schema migrations. |
| `backend/scripts/` | export_openapi.py (used by gen:api) and smoke.py. |
| `backend/tests/` | pytest suite, split into unit/ and integration/, with shared fixtures and helpers. |
| `frontend/src/` | SPA source: App.tsx (nav shell and routes) and main.tsx (entry point). |
| `frontend/src/screens/` | One module per screen (PersonaPicker, Timeline, Patients, Case, CodeLists) with Vitest tests beside them. |
| `frontend/src/api/` | Generated OpenAPI client files (client.ts, schema.ts, openapi.json) and test responses. |
| `frontend/src/blocks/` | Reusable page and form building blocks and theme values. |
| `frontend/src/lib/` | API base URL and session-token helpers, brand tokens, icons, UI vocabulary, synthetic-data notice. |
| `frontend/e2e/` | Playwright acceptance specs and support helpers. |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- The database schema comes only from Alembic migrations in backend/alembic/versions/ (never create_all). Migrations run automatically at app startup.
- All API models extend ApiModel (app/api_model.py), so JSON fields use camelCase.
- One router per component under app/routers/, using Annotated dependencies (Depends(get_db), Depends(require_clinician), Depends(current_principal)). Error codes and messages are centralised in app/errors.py.
- Patient-facing endpoints must not expose tier, score or condition. Clinician endpoints require a clinician session, and wording is decision support only.
- Only synthetic data is allowed. The Patient table has an is_synthetic check constraint and the app runs check_synthetic_only() on startup.
- Sessions are opaque server-side tokens (only the SHA-256 hash is stored), sent as a bearer token. The frontend keeps the token in localStorage via src/lib/api.ts.
- The frontend calls the API only through the generated client (src/api/client.ts); regenerate with `npm run gen:api` after backend schema changes. Use the `@` alias for imports from src/.
- Frontend tests sit beside the components they cover (*.test.tsx); Playwright specs live in frontend/e2e/.
- Backend tests for a test case such as TC-102 include `tc102` in the test name (see TESTING.md).
- Formatting is enforced with Ruff (backend) and Prettier plus ESLint (frontend).
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `cd backend && pytest` | Runs the unit and integration suites and writes a JUnit report to reports/junit/pytest.xml. The tests need PostgreSQL (see TESTING.md and backend/tests/conftest.py). |
| frontend unit tests | `cd frontend && npm test` | Runs the Vitest component tests (src/**/*.test.tsx) and writes a JUnit report to reports/junit/vitest.xml. |
| e2e install | `cd frontend && npm run test:e2e:install` | Installs the Chromium browser Playwright needs. |
| e2e | `cd frontend && npm run test:e2e` | Runs the Playwright specs. Without E2E_BASE_URL it starts the backend from backend/.venv and builds and serves the frontend on port 4173; with E2E_BASE_URL set it targets that deployed URL. |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Backend fails at startup with 'alembic.ini is missing beside app/'. | Restore backend/alembic.ini and backend/alembic/. Run uvicorn from the backend/ directory; the Dockerfile copies both into the image. |
| Backend fails at startup with a database connection error. | The database is prepared at startup, not import. Make sure DATABASE_URL points to a running server (for example `docker compose up -d db`), or unset it to use the default SQLite file ./app.db. |
| pytest cannot connect or fails on database setup. | The tests need PostgreSQL. Start it with `docker compose up -d db` and follow TESTING.md for how to point the tests at it. |
| The browser blocks API calls from the frontend with a CORS error. | By default the backend only allows http://localhost:5173 and http://127.0.0.1:5173. Set ALLOWED_ORIGINS (comma separated) to the frontend's origin if it runs elsewhere. |
| The frontend calls the wrong API address. | The API URL is read from VITE_API_BASE_URL at build time and falls back to http://localhost:8000. Set it before `npm run dev` or `npm run build` if the backend runs elsewhere. |
| `npm run build` succeeds but `npm run typecheck` reports errors. | This is expected: the build does not typecheck. Fix the reported types (often an untyped useState({}) read for named fields) before relying on the code. |
| `npm run gen:api` cannot find Python. | Create backend/.venv and install requirements.txt there, or set PYTHON to the interpreter that has the backend dependencies installed. |
| Playwright cannot launch a browser or start the backend. | Run `npm run test:e2e:install` first, and make sure backend/.venv exists with the backend requirements installed, because the config starts the API with backend/.venv/bin/python. |
<!-- sdlc:auto:end troubleshooting -->
