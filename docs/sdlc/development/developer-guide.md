# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `a36cf54` · model `auto`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
DiagnosAI v2.0 is a proof-of-concept 'Diagnostic Odyssey Copilot' for axial spondyloarthritis (axSpA), built as two apps in one repository. The backend is a FastAPI service (SQLAlchemy 2, Alembic migrations, Pydantic models with camelCase JSON). It loads synthetic FHIR bundles and insurance claims for six hero patient personas. It extracts findings, runs a rules engine that assigns a risk tier, and serves a patient timeline and a clinician case summary. Sign-in is by persona with opaque server-side session tokens. The frontend is a Vite + React 19 SPA (React Router, Tailwind 4, openapi-fetch client generated from the backend's OpenAPI document) with screens for the persona picker, timeline, clinician patient list, case summary and axSpA code lists. The backend defaults to SQLite and also supports PostgreSQL 16 via DATABASE_URL. Deployment is a GitHub Actions workflow that pushes the API image to ECR and publishes the frontend to AWS Amplify.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Python 3.12 (matches backend/Dockerfile)
- Node.js and npm (the repo pins no version; use a current LTS that supports Vite 6 and React 19)
- Docker and Docker Compose (optional: PostgreSQL 16 for the backend tests or a Postgres-backed run)
- Playwright's Chromium browser (only for end-to-end tests)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. cd backend && python -m venv .venv && .venv/bin/pip install -r requirements.txt
2. (Optional) Start PostgreSQL 16: docker compose up -d db   (run from the repository root)
3. (Optional) To use PostgreSQL instead of the default SQLite file ./app.db, export DATABASE_URL=postgresql+psycopg://<db-user>:<database-password>@localhost:5432/<db-name>, using the values from docker-compose.yml. See .env.example for other variables.
4. Start the API: cd backend && .venv/bin/python -m uvicorn app.main:app --reload. On startup it runs `alembic upgrade head` and seeds first users from the environment.
5. In a second terminal: cd frontend && npm install
6. cd frontend && npm run dev. The Vite dev server on http://localhost:5173 is already an allowed CORS origin, and the API URL defaults to http://localhost:8000.
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| frontend dev | `cd frontend && npm run dev` | Starts the Vite dev server for the React SPA. |
| frontend build | `cd frontend && npm run build` | Bundles the app with Vite. It does not typecheck. |
| frontend preview | `cd frontend && npm run preview` | Serves the production build locally. |
| frontend typecheck | `cd frontend && npm run typecheck` | Runs tsc --noEmit. |
| frontend format | `cd frontend && npm run format` | Formats the frontend with Prettier (npm run format:check only checks). |
| regenerate API client | `cd frontend && npm run gen:api` | Exports the backend OpenAPI document to src/api/openapi.json and regenerates src/api/schema.ts. It uses backend/.venv/bin/python unless the PYTHON env var is set. |
| backend dev | `cd backend && uvicorn app.main:app --reload` | Runs the FastAPI service with auto-reload. Health check at GET /health. |
| backend lint | `cd backend && ruff check .` | Lints the backend (ruff format . formats it). |
| backend image | `docker build ./backend` | Builds the API container image from backend/Dockerfile. It serves on port 8000 and runs as an unprivileged user. |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `.devcontainer/` | Dev container configuration. |
| `.github/workflows/` | deploy.yml: on push to main, builds and pushes the API image and publishes the frontend to Amplify. |
| `.quorq/` | Platform metadata (handoff.json, project-start.json). |
| `backend/` | FastAPI service: Dockerfile, requirements.txt, pytest.ini, ruff.toml, alembic.ini. |
| `backend/alembic/` | Alembic environment and migration scripts in versions/. They are the only source of the schema. |
| `backend/app/` | Application code: main.py, auth.py, database.py, models.py, schemas.py, errors.py, seed.py, plus packages for assessment, engine, evidence, extraction, fhir, personas, rules, timeline and routers. |
| `backend/app/routers/` | HTTP routers: clinician, patients, personas, sessions. |
| `backend/app/data/` | Synthetic FHIR bundles, persona bundles and claims CSVs, and the axSpA code list JSON. |
| `backend/scripts/` | export_openapi.py (used by gen:api) and smoke.py. |
| `backend/tests/` | pytest suites: unit/ and integration/, with shared fixtures and helpers. |
| `frontend/` | Vite + React SPA with its own package.json, ESLint, Prettier, Vitest and Playwright configs. |
| `frontend/e2e/` | Playwright acceptance specs and support helpers. |
| `frontend/src/` | App source: App.tsx (nav shell and routes), main.tsx, index.css, test-setup.ts. |
| `frontend/src/api/` | Generated OpenAPI client files (openapi.json, schema.ts), the client.ts wrapper and test-responses.ts. |
| `frontend/src/screens/` | One module per screen (PersonaPicker, Timeline, Patients, Case, CodeLists) with Vitest tests beside them. |
| `frontend/src/blocks/` | Reusable page and UI building blocks (forms, tables, lists, theme). |
| `frontend/src/lib/` | API base URL and session-token helpers, brand tokens, icons, UI components, navigation. |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- Backend JSON uses camelCase. All Pydantic models inherit ApiModel (app/api_model.py), and Python attributes stay snake_case.
- One router per area under app/routers/, registered in app/main.py. Error codes (status and message) are defined in app/errors.py and documented in each route's `responses`.
- The schema changes only through Alembic migrations in backend/alembic/versions/. The app runs `alembic upgrade head` on startup, and create_all is never used.
- Database and seeding run in the FastAPI lifespan, not at import, so tests can override `get_db`.
- Sessions are opaque tokens whose SHA-256 hash is stored server-side. The frontend keeps the token in localStorage ('session_token') and sends it as a bearer.
- Clinician-only endpoints use the `require_clinician` dependency, and patient data is guarded with `check_patient_access`.
- The frontend calls the API only through the generated openapi-fetch client (src/api/client.ts). Regenerate it with `npm run gen:api` instead of editing schema.ts.
- Frontend imports use the `@/` alias for src/. Styling uses Tailwind with `--brand-*` CSS variables. Component tests sit beside their components as *.test.tsx.
- Backend lint and format use ruff. Frontend lint uses ESLint and formatting uses Prettier.
- A test for test case TC-102 includes `tc102` in its name (see TESTING.md), and JUnit XML reports go to reports/junit/.
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `cd backend && pytest` | Runs the unit and integration suites and writes reports/junit/pytest.xml. The backend tests expect PostgreSQL (see backend/tests/conftest.py and TESTING.md); `docker compose up -d db` provides a local server. |
| frontend unit tests | `cd frontend && npm test` | Runs the Vitest component tests under src/ and writes reports/junit/vitest.xml. |
| frontend lint | `cd frontend && npm run lint` | Runs ESLint over the frontend. The platform uses it as a development gate. |
| install e2e browser | `cd frontend && npm run test:e2e:install` | Installs Chromium for Playwright. Run once before the e2e tests. |
| e2e tests | `cd frontend && npm run test:e2e` | Runs the Playwright specs in e2e/. Without E2E_BASE_URL it starts the backend from backend/.venv and builds and serves the frontend on port 4173. With E2E_BASE_URL set it tests that deployed URL. |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| `pytest` fails at setup or cannot connect to a database. | The backend tests need PostgreSQL. Start one with `docker compose up -d db` and follow TESTING.md and backend/tests/conftest.py for how the test database is configured. |
| The app fails at startup with an alembic.ini error or a database connection error. | Run uvicorn from backend/ so alembic.ini and alembic/ are found beside app/. If DATABASE_URL is set, check that the server is running. Unset it to use the default SQLite file ./app.db. |
| The browser blocks API calls with a CORS error. | The API only allows http://localhost:5173 and http://127.0.0.1:5173 by default. Run the frontend on that port, or set ALLOWED_ORIGINS to a comma-separated list of origins. |
| The frontend calls the wrong API host. | The frontend reads VITE_API_BASE_URL at build time and falls back to http://localhost:8000. Set it before `npm run dev` or `npm run build` to target another API. |
| `npm run build` succeeds but `npm run typecheck` reports errors. | This is expected: the build does not typecheck, and some generated screens have loosely typed state. Fix the reported types before relying on tsc. |
| `npm run gen:api` cannot find Python. | It defaults to backend/.venv/bin/python. Create that virtualenv and install requirements.txt, or set the PYTHON env var to your interpreter. |
| Playwright cannot launch a browser, or the e2e backend fails to start. | Run `npm run test:e2e:install` first and make sure backend/.venv exists with the requirements installed, since the e2e config starts the API from it. |
<!-- sdlc:auto:end troubleshooting -->
