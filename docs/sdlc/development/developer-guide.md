# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `dbefa16` · model `auto`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
DiagnosAI v2.0 is the axSpA proof of concept for a Diagnostic Odyssey Copilot, kept in one repository with two apps. The backend is a FastAPI service (SQLAlchemy 2, Alembic, Pydantic 2) that loads synthetic FHIR bundles and claims for six hero patients. It extracts findings, applies axSpA rule packs to produce risk-tier assessments with cited criteria, and serves persona-based sessions with opaque server-side tokens and clinician-only endpoints. It uses SQLite by default, and the tests need PostgreSQL. The frontend is a Vite + React 19 + TypeScript SPA (Tailwind 4, react-router, openapi-fetch) with screens for the persona picker, patient timeline, clinician patient list, case summary and axSpA code lists. Its API client is generated from the backend's OpenAPI document. Deployment is a GitHub Actions workflow that pushes the backend Docker image to ECR and publishes the frontend build to AWS Amplify. The frontend README says some screens still run on seeded sample data.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Python 3.12 (the version the backend Dockerfile uses)
- Node.js with npm (a current LTS release)
- Docker with Docker Compose (for the local PostgreSQL 16 database the tests need, and for building the backend image)
- Git
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. Check .env.example at the repository root for the environment variables the project expects.
2. cd backend && python -m venv .venv && .venv/bin/pip install -r requirements.txt
3. cd frontend && npm install
4. Optional, for the test suite: start PostgreSQL from the repository root with: docker compose up -d db
5. Optional, for tests or a non-default database: set DATABASE_URL to <database-url> pointing at your PostgreSQL instance. Without it the backend uses the SQLite file ./app.db.
6. Start the backend (see run_commands). It runs `alembic upgrade head` and seeds data on startup, so there is no separate migration step.
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev | `cd backend && .venv/bin/python -m uvicorn app.main:app --reload` | Runs the FastAPI service on port 8000 with auto-reload. Health check: GET /health. |
| frontend dev | `cd frontend && npm run dev` | Starts the Vite dev server (the backend allows http://localhost:5173 by default via CORS). |
| frontend build | `cd frontend && npm run build` | Bundles the SPA with Vite. It does not typecheck. |
| frontend preview | `cd frontend && npm run preview` | Serves the built bundle locally. |
| frontend typecheck | `cd frontend && npm run typecheck` | Runs tsc --noEmit. |
| regenerate API client | `cd frontend && npm run gen:api` | Exports the backend OpenAPI document to src/api/openapi.json and regenerates src/api/schema.ts. Uses backend/.venv/bin/python unless PYTHON is set. |
| backend image | `docker build -t diagnosai-backend ./backend` | Builds the backend container image, which serves uvicorn on port 8000 as a non-root user. |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `.devcontainer/` | Dev container configuration. |
| `.github/workflows/` | deploy.yml: on push to main, builds and pushes the API image to ECR and publishes the frontend build to AWS Amplify. |
| `.quorq/` | Platform metadata (handoff.json, project-start.json). |
| `backend/` | FastAPI service: Dockerfile, alembic.ini, requirements.txt, pytest.ini, ruff.toml. |
| `backend/app/` | Application package: main.py (app, lifespan, CORS), auth.py, database.py, models.py, schemas.py, errors.py, seed.py. |
| `backend/app/routers/` | HTTP routers: personas.py (/personas, /patients/risk) and sessions.py (/sessions). |
| `backend/app/assessment/` | Risk-tier assessment service, rules, and the 'what we need' guidance. |
| `backend/app/engine/` | Assessment engine and look-alike condition logic. |
| `backend/app/evidence/` | Evidence rules, sources and service. |
| `backend/app/extraction/` | Finding extraction from FHIR resources. |
| `backend/app/fhir/` | FHIR bundle loader and validation. |
| `backend/app/personas/` | Loader for the six hero patients and the clinician roles. |
| `backend/app/rules/` | axSpA rule pack, code lists and rules engine. |
| `backend/app/data/` | Synthetic persona data (FHIR bundles and claims CSVs) and axspa_codes.json. |
| `backend/alembic/` | Alembic environment and migration scripts in versions/. The schema comes from these, not create_all. |
| `backend/scripts/` | export_openapi.py (feeds the frontend client generator) and smoke.py. |
| `backend/tests/` | pytest suite: unit/ and integration/, plus shared conftest.py, helpers.py and quorq_fakes.py. |
| `frontend/` | Vite + React SPA with its own package.json, ESLint, Prettier, Vitest and Playwright config. |
| `frontend/src/screens/` | One module per screen (PersonaPicker, Timeline, Patients, Case, CodeLists), with Vitest tests beside them. |
| `frontend/src/api/` | Generated OpenAPI client and types (client.ts, schema.ts, openapi.json) and test-responses.ts. |
| `frontend/src/blocks/` | Reusable page and form building blocks (auth, data table/list/form, dashboard, theme). |
| `frontend/src/lib/` | api.ts (base URL and session token storage), brand tokens, icons, navigation helpers and UI components. |
| `frontend/e2e/` | Playwright acceptance specs and support helpers. |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- The database schema is managed only by Alembic migrations. The app runs `alembic upgrade head` on startup (prepare_database in app/main.py).
- All Pydantic schemas inherit ApiModel (app/api_model.py), so JSON fields use camelCase.
- Routers use `Annotated[..., Depends(...)]` for dependencies. The per-request DB session comes from `get_db`, and clinician-only routes use `require_clinician`.
- Errors are declared as ErrorCode objects in app/errors.py and raised as HTTPException with the matching status and message.
- Persona sessions use opaque tokens, and only the SHA-256 hash is stored in the session table. Patient data is synthetic only, enforced by a DB check constraint on is_synthetic.
- Importing the app never opens a database connection. Migrations and seeding happen in the FastAPI lifespan.
- The frontend calls the API only through the generated client in src/api/client.ts. After backend API changes, regenerate it with `npm run gen:api`.
- The frontend imports from src/ with the `@/` alias, and component tests sit beside their components as *.test.tsx.
- Backend linting and formatting use ruff. Frontend uses ESLint and Prettier.
- A backend test for test case TC-102 has `tc102` in its name (see TESTING.md). Test runs write JUnit XML to reports/junit/.
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `cd backend && pytest` | Runs the unit and integration suites and writes reports/junit/pytest.xml. The tests need PostgreSQL (see tests/conftest.py and TESTING.md). |
| backend lint | `cd backend && ruff check .` | Lints the backend. |
| backend format | `cd backend && ruff format .` | Formats the backend code. |
| frontend unit tests | `cd frontend && npm test` | Runs the Vitest component tests under src/ and writes reports/junit/vitest.xml. |
| frontend lint | `cd frontend && npm run lint` | Runs ESLint over the frontend. Use `npm run lint:fix` to apply automatic fixes. |
| frontend format check | `cd frontend && npm run format:check` | Checks Prettier formatting. `npm run format` rewrites files. |
| e2e browser install | `cd frontend && npm run test:e2e:install` | Installs the Chromium browser Playwright needs. |
| e2e tests | `cd frontend && npm run test:e2e` | Runs the Playwright specs. Without E2E_BASE_URL it starts the backend from backend/.venv and a built preview of the frontend, so create the backend venv first. With E2E_BASE_URL set it tests that deployed URL. |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Backend tests fail to connect or are skipped because there is no PostgreSQL database. | Start the database with `docker compose up -d db`, set DATABASE_URL to <database-url> for it, and re-run `pytest` from backend/. See TESTING.md. |
| The backend fails on startup with 'alembic.ini is missing beside app/'. | Restore backend/alembic.ini and backend/alembic/. Run from the backend directory, and make sure the Docker image copies both. |
| Backend startup fails with a database connection error. | The migrations run at startup. Check that DATABASE_URL points at a running server, or unset it to use the local SQLite file ./app.db. |
| The browser blocks API calls with a CORS error. | By default only http://localhost:5173 and http://127.0.0.1:5173 are allowed. For another origin, set ALLOWED_ORIGINS to a comma-separated list of origins when starting the backend. |
| The frontend calls the wrong API host. | The base URL is read from VITE_API_BASE_URL at build time and falls back to http://localhost:8000. Set it before `npm run dev` or `npm run build`. |
| `npm run build` succeeds but `npm run typecheck` reports errors. | This is expected. The build does not typecheck, and generated screens may have untyped state. Fix the reported errors before treating the code as production-ready. |
| `npm run gen:api` fails because it cannot find Python. | It defaults to backend/.venv/bin/python. Create that virtualenv and install requirements.txt, or set PYTHON to another interpreter that has them installed. |
| Playwright e2e tests cannot start the backend. | The config runs backend/.venv/bin/python -m uvicorn. Create backend/.venv and install requirements first, and run `npm run test:e2e:install` for the browser. |
<!-- sdlc:auto:end troubleshooting -->
