# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| POST | /auth/login | login | `backend/app/auth.py:172` | — |
| GET | /auth/me | me | `backend/app/auth.py:180` | — |
| GET | /clinician/condition-packs/axspa/code-lists | get_axspa_code_lists | `backend/app/routers/clinician.py:39` | — |
| GET | /clinician/patients | list_clinician_patients | `backend/app/routers/clinician.py:24` | — |
| GET | /clinician/patients/{patient_id}/case | get_case | `backend/app/routers/clinician.py:68` | — |
| GET | /health | health | `backend/app/main.py:95` | Liveness probe, and the only route here that is not a stub. |
| GET | /patients/risk | list_patient_risk | `backend/app/routers/personas.py:50` | — |
| GET | /patients/{patient_id}/timeline | get_timeline | `backend/app/routers/patients.py:19` | — |
| GET | /personas | list_personas | `backend/app/routers/personas.py:29` | Six hero patients with availability, and the two clinician roles. |
| POST | /sessions | create_session | `backend/app/routers/sessions.py:32` | Start a session from a persona. 400: unknown or unavailable persona. |
| DELETE | /sessions/current | end_session | `backend/app/routers/sessions.py:89` | — |
| GET | /sessions/current | current_session | `backend/app/routers/sessions.py:73` | — |
<!-- sdlc:auto:end endpoints -->

<!-- sdlc:auto:start drift -->
**Code only:**

- GET /auth/me
- GET /patients/risk
- POST /auth/login
<!-- sdlc:auto:end drift -->

<!-- sdlc:auto:start source -->
Generated from commit `77b8880`
<!-- sdlc:auto:end source -->
