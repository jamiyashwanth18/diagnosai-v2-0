# Architecture

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Overview

### ARCH-OVERVIEW · approved · source: architecture:summary

DiagnosAI v2.0 is a synthetic-data-only proof of concept for the axSpA Diagnostic Odyssey Copilot. It has four parts: a React 19 SPA, a FastAPI 0.115 API with loader, extractor and condition pack, a PostgreSQL 16 store, and a small AWS dev deployment. The design is HIPAA-ready and keeps a later SOC 2/HITRUST effort open without pursuing it.

- Architecture status: approved, version 1.
- Data: synthetic data only.

Web SPA (React 19)
- One codebase serves three views: the persona picker, the mobile-responsive patient timeline, and the clinician patient list with its one-page case summary.

API (FastAPI 0.115)
- Persona-scoped access guard.
- Loader for synthetic FHIR R4 bundles and claims.
- Rules-only extractor for imaging reports and notes.
- Pluggable axSpA condition pack.

Condition pack
- Runs the ASAS/SPARTAN rules deterministically.
- Assigns High, Moderate, Low or a distinct 'Insufficient history' state.
- Its ICD-10 and LOINC code lists live in one provisional YAML file.

Storage (PostgreSQL 16)
- Raw FHIR bundles are stored as JSONB next to the relational claims, timeline, assessment, evidence and audit tables.
- Every evidence item has a non-null foreign key to a source timeline item.

Patient-side safety and sign-in
- Patient-facing API responses structurally exclude all risk data.
- Sign-in is a password-free persona picker that issues an opaque server-side Bearer token.

Hosting
- Single-environment AWS dev deployment: SPA on S3 + CloudFront, API on App Runner, RDS PostgreSQL 16.
- CloudWatch logging.
- Encryption at rest and in transit.

Compliance posture
- HIPAA-ready.
- A later SOC 2/HITRUST effort stays open but is not pursued.

**Related:** ARCH-COMP-WEB-SPA, ARCH-COMP-API, ARCH-COMP-LOADER, ARCH-COMP-EXTRACTOR, ARCH-COMP-CONDITION-PACK, ARCH-COMP-DB, ARCH-DEPLOY, ARCH-DATA-MODEL, ARCH-API-ENDPOINTS

### ARCH-COMP-WEB-SPA · approved · source: architecture:components:web_spa

The DiagnosAI Web App is a React 19 single-page app. It hosts the persona picker, the patient timeline, the clinician patient list and the case summary. It shows a synthetic-data notice on every screen and sends the session token as a Bearer header.

Component: web_spa, DiagnosAI Web App (React 19).

Screens it hosts:
- Persona picker.
- Patient health timeline:
  - mobile-responsive;
  - source tags: Record / Insurance claim / You told us;
  - no risk content.
- Clinician patient list.
- One-page case summary.
- Jump from an evidence item to the timeline.

Behaviour:
- Shows the synthetic-data notice on every screen.
- Stores the opaque session token.
- Sends the token as 'Authorization: Bearer' on every call to VITE_API_BASE_URL.

**Related:** ARCH-COMP-API, ARCH-PATH-001, ARCH-PATH-004, ARCH-TECH-FRONTEND

### ARCH-COMP-API · approved · source: architecture:components:api

The DiagnosAI API (FastAPI 0.115) provides the REST endpoints and enforces persona-scoped access. It builds separate patient-safe and clinician response models and writes the audit log.

Component: api, DiagnosAI API (FastAPI 0.115).

REST endpoints for:
- personas;
- sessions;
- timelines;
- the clinician list;
- the case summary.

Persona-scoped access:
- A patient sees only their own data.
- A patient is refused clinician routes.

Response models:
- Separate patient-safe and clinician response models.

Audit:
- Writes the audit log (audit_event).

**Related:** ARCH-COMP-WEB-SPA, ARCH-COMP-DB, ARCH-PATH-001, ARCH-PATH-004, ARCH-API-ENDPOINTS, ARCH-TECH-BACKEND

### ARCH-COMP-LOADER · approved · source: architecture:components:loader

The Synthetic Data Loader is a CLI and service module in the FastAPI codebase. It validates and loads each hero persona's FHIR R4 bundle and claims file in one transaction. It then builds timeline items and triggers extraction and assessment.

Component: loader, Synthetic Data Loader.
- Technology: FastAPI 0.115 codebase, Python module run as a CLI.

Loading:
- Validates and loads each hero persona's FHIR R4 bundle and claims file inside one transaction.
- Rejects an invalid bundle and creates no partial patient.

Error handling:
- Skips claim rows that have no date and reports their row numbers.
- Marks a persona unavailable, with a reason, when its files are missing or invalid.

After loading:
- Builds the timeline items.
- Triggers extraction and assessment.

**Related:** ARCH-COMP-EXTRACTOR, ARCH-COMP-CONDITION-PACK, ARCH-COMP-DB, ARCH-PATH-002, ARCH-DEPLOY

### ARCH-COMP-EXTRACTOR · approved · source: architecture:components:extractor

The Rules-based Report Extractor is pure Python. It uses regex and phrase rules to pull structured findings from DiagnosticReport text and notes. Each finding is linked to its source resource, and no external AI service is needed.

Component: extractor, Rules-based Report Extractor.
- Technology: FastAPI 0.115 codebase, pure Python.

Method:
- Regex and phrase rules over DiagnosticReport text and notes.

Example findings:
- sacroiliitis;
- iliac-side-only sclerosis;
- bone marrow edema;
- no erosions.

Traceability:
- Each finding is linked to its source resource.
- Stored in extracted_finding with fhir_resource_id, negated, text_span and rule_id.

Dependencies:
- Needs no external AI service.

**Related:** ARCH-COMP-LOADER, ARCH-COMP-CONDITION-PACK, ARCH-PATH-002, ARCH-PATH-003

### ARCH-COMP-CONDITION-PACK · approved · source: architecture:components:condition_pack

The axSpA Condition Pack is a pluggable pure-Python package. It holds the code lists, the ASAS-referral and SPARTAN criteria, the look-alike rules, the conflicting-label explanations, the workup templates and the tiering logic. Given the same input it returns the same output.

Component: condition_pack, axSpA Condition Pack.
- Technology: FastAPI 0.115 codebase, pure Python package.

Contents:
- Code lists in YAML, labelled 'pending clinical review'.
- ASAS-referral and SPARTAN criteria.
- Look-alike counter-evidence rules: osteitis condensans ilii and fibromyalgia.
- Conflicting-label explanations.
- Workup templates.
- Tiering logic, including 'Insufficient history'.

Determinism:
- Given the same input it returns the same output.

**Related:** ARCH-COMP-EXTRACTOR, ARCH-COMP-LOADER, ARCH-PATH-003, ARCH-API-ENDPOINTS

### ARCH-COMP-DB · approved · source: architecture:components:db

The Case Store is PostgreSQL 16. It holds the raw FHIR bundles and resources as JSONB alongside the relational claim, timeline, finding, assessment, evidence, session and audit data. It is encrypted at rest.

Component: db, Case Store (PostgreSQL 16).

Stores:
- Raw FHIR bundles and resources as JSONB.
- Claim lines.
- Timeline items.
- Extracted findings.
- Assessments, criteria and evidence.
- Sessions.
- Audit events.

Security:
- Encrypted at rest.

**Related:** ARCH-DATA-MODEL, ARCH-TECH-DATABASE, ARCH-DEPLOY

### ARCH-PATH-001 · approved · source: architecture:critical_paths:persona-sign-in-and-access-guard

The persona picker issues an opaque server-side token, and every request is scoped to that persona. Patients can read only their own patient and no clinician route. Switching persona revokes the token and clears client state.

Critical path: Persona sign-in and access guard.

Sign-in:
- The persona picker issues an opaque server-side token.
- There is no password.

Access scoping:
- Every request is scoped to the persona.
- A patient persona can read only its own patient.
- A patient persona can reach no clinician route.

Switching persona:
- Revokes the token on the server (DELETE /sessions/current).
- Clears client state.

Covers (per input): US-001, US-026, NFR-004.

**Related:** US-001, US-026, NFR-004, ARCH-COMP-API, ARCH-COMP-WEB-SPA

### ARCH-PATH-002 · approved · source: architecture:critical_paths:load-a-hero-persona

The loader validates a persona's FHIR R4 bundle and claims file and writes everything in one transaction. It then builds timeline items, extracts findings and computes the assessment. If a persona fails, it is marked unavailable and the other personas continue.

Critical path: Load a hero persona.

Validation and write:
- Validates the FHIR R4 bundle and the claims file.
- Writes everything in one transaction.
- An invalid bundle rolls back with a named error and creates no partial patient.

Data handling:
- Unused resources are kept with evidence_eligible=false.
- Claim rows with no date are skipped and reported.

After the write:
1. Build timeline items.
2. Extract findings.
3. Compute the assessment.

Failure isolation:
- A failed persona is marked unavailable.
- The other personas continue.

Covers (per input): US-002 to US-005.

**Related:** US-002, US-003, US-004, US-005, ARCH-COMP-LOADER, ARCH-COMP-EXTRACTOR, ARCH-COMP-CONDITION-PACK

### ARCH-PATH-003 · approved · source: architecture:critical_paths:deterministic-axspa-assessment

A pure function turns the patient's timeline items and findings into an assessment. Short history gives 'Insufficient history', never Low. Otherwise ASAS-style and SPARTAN criteria are scored and look-alike rules are applied. Sorted inputs and a stored input hash make results reproducible.

Critical path: Deterministic axSpA assessment.
- A pure function: timeline items + findings -> assessment.

Steps:
1. Compute the months of reachable history.
2. If history is below the pack threshold:
   - the result is 'Insufficient history' with a what-we-need list;
   - the tier is never Low.
3. Otherwise, evaluate the criteria:
   - the ASAS-style criterion;
   - the SPARTAN points (age 45 or younger, threshold 3);
   - each criterion is recorded as met, not met or missing data, with source refs.
4. Apply the look-alike counter-evidence rules:
   - they cap the tier below High;
   - they name the alternative pattern.
5. Rank evidence for and against.
6. Flag conflicting labels.
7. Emit workup suggestions from templates.

Determinism:
- Inputs are sorted.
- The input hash is stored.
- The same data always gives the same result.

Covers (per input): US-010 to US-014 and US-024.

**Related:** US-010, US-011, US-012, US-013, US-014, US-024, ARCH-COMP-CONDITION-PACK, ARCH-COMP-EXTRACTOR

### ARCH-PATH-004 · approved · source: architecture:critical_paths:clinician-case-summary-and-evidence-jump

A clinician opens a case and the API returns the latest assessment as one payload, with the tier block first. Each evidence item carries a timeline_item_id and opens the timeline focused on that item. The page has no order, schedule, bill or prescribe actions.

Critical path: Clinician case summary and evidence jump.
- A clinician opens a case.
- The API returns the latest assessment as one payload.

Payload order:
1. Tier block.
2. Top 5 evidence items.
3. Evidence for and against, with a 'none found' flag.
4. Conflicting labels.
5. Criteria.
6. Suggested workup.

Evidence jump:
- Each evidence item carries a timeline_item_id.
- Clicking it opens the timeline focused on that item.
- The focused item shows the same date and source tag.

No actions:
- The page has no order, schedule, bill or prescribe actions.

Covers (per input): US-009 and US-015 to US-021.

**Related:** US-009, US-015, US-016, US-017, US-018, US-019, US-020, US-021, ARCH-COMP-API, ARCH-COMP-WEB-SPA

### ARCH-DATA-MODEL · approved · source: architecture:entities

Fifteen entities cover personas and sessions, raw FHIR and claims data, the load runs, the timeline, the extracted findings, the assessment outputs and the audit. Evidence, criteria and conflicting labels link back to timeline items for source traceability.

Personas and sessions
- demo_persona: id, display_name, role, clinician_title, status, unavailable_reason
- session: token_hash, persona_id, created_at, expires_at, revoked_at

Patient and source data
- patient: id, persona_id, birth_date, sex, is_synthetic, loaded_at
- fhir_bundle: id, patient_id, source_file, raw
- fhir_resource: id, bundle_id, patient_id, resource_type, fhir_id, effective_date, evidence_eligible, raw
- claim_line: id, patient_id, source_file, row_number, service_date, provider, diagnosis_code, claim_type, raw
- load_run: id, persona_id, status, messages, ran_at

Timeline and findings
- timeline_item: id, patient_id, source_tag, fhir_resource_id, claim_line_id, item_date, description, provider
- extracted_finding: id, fhir_resource_id, finding_code, negated, text_span, rule_id

Assessment outputs
- assessment: id, patient_id, condition_pack, pack_version, input_hash, tier, one_line_reason, history_months, spartan_points, alternative_pattern, what_we_need, summary_notes, computed_at
- criterion_result: id, assessment_id, framework, criterion_code, status, points, source_timeline_item_id
- evidence_item: id, assessment_id, direction, rank, weight, label, timeline_item_id
- conflicting_label: id, assessment_id, label, explanation, timeline_item_id
- workup_suggestion: id, assessment_id, position, item, reason

Audit
- audit_event: id, persona_id, action, patient_id, occurred_at

Constraints and notes:
- Every evidence item has a non-null foreign key to a source timeline item.
- Sessions store only a token hash.

**Related:** ARCH-COMP-DB, ARCH-PATH-002, ARCH-PATH-003, ARCH-PATH-004

### ARCH-API-ENDPOINTS · approved · source: architecture:endpoints

Nine REST endpoints cover health, personas, sessions, the patient-safe timeline and the clinician list, case summary and code lists. Clinician routes are decision-support only and have no action endpoints.

Health
- GET /health: liveness check.

Personas and sessions
- GET /personas:
  - six hero patients (name, synth-hero id, available/unavailable with reason);
  - the two clinician roles.
- POST /sessions:
  - clinician login stub and persona selection;
  - no password;
  - issues an opaque server-side token.
- GET /sessions/current: returns the current principal so the SPA can restore its view.
- DELETE /sessions/current: switches persona; revokes the token on the server.

Patient timeline
- GET /patients/{patient_id}/timeline:
  - merged timeline of records and claims;
  - query parameters: order=asc|desc, focus=timeline_item_id;
  - the patient-safe schema has no tier, score or condition fields.

Clinician routes
- GET /clinician/patients:
  - the six hero patients;
  - tier or insufficient_history;
  - one-line reason;
  - months of reachable history.
- GET /clinician/patients/{patient_id}/case:
  - one-page case summary from the latest assessment;
  - decision-support wording only;
  - no action endpoints.
- GET /clinician/condition-packs/axspa/code-lists:
  - read-only view of the provisional ICD-10 and LOINC code lists;
  - each labelled 'pending clinical review'.

**Related:** ARCH-COMP-API, ARCH-PATH-001, ARCH-PATH-004, ARCH-COMP-CONDITION-PACK

### ARCH-DEPLOY · approved · source: architecture:deployment_nodes

There is a single AWS dev environment with five nodes: S3 + CloudFront for the SPA, App Runner for the API, a one-off loader task, RDS PostgreSQL 16, and Secrets Manager with CloudWatch Logs and CloudTrail. Encryption is enforced at rest and in transit.

spa_hosting
- Amazon S3 + Amazon CloudFront (SPA origin only).
- Static React 19 build.
- VITE_API_BASE_URL is set at build time.

api_service
- AWS App Runner (separate API origin).
- Container: Python 3.12, FastAPI 0.115 under uvicorn.
- Seed persona files are baked into the image.

loader_task
- Run mechanism is stated in the input as 'AWS App Runner one-off command or ECS run-task'. Both options are listed, so the final choice is not recorded.
- Uses the same image as the API.
- Command: python -m app.loader load-all.
- Runs after migrations at deploy time.

database
- Amazon RDS for PostgreSQL 16.
- db.t4g.micro, single-AZ.
- Storage encrypted with KMS.
- TLS required.

secrets_and_logs
- AWS Secrets Manager + Amazon CloudWatch Logs + AWS CloudTrail.
- Database credentials (<database-password>) are injected at runtime.
- Holds the API and audit logs.

**Related:** ARCH-COMP-WEB-SPA, ARCH-COMP-API, ARCH-COMP-LOADER, ARCH-COMP-DB, ARCH-TECH-CLOUD

### ARCH-TECH-FRONTEND · approved · source: architecture:technology_decisions:frontend

The frontend is React 19, delivered as a TypeScript SPA built with Vite; Vue and Svelte were the alternatives. One responsive codebase serves all views, and separate route trees per role keep risk content off the patient screens.

- Choice: React 19.
- Alternatives considered: Vue, Svelte.
- Build: TypeScript SPA built with Vite.

One responsive codebase serves:
- the patient timeline (phone-first, no sideways scroll);
- the clinician list and case summary;
- the persona picker.

Rationale:
- Separate route trees per role keep risk content out of the patient bundle's screens.

**Related:** ARCH-COMP-WEB-SPA

### ARCH-TECH-BACKEND · approved · source: architecture:technology_decisions:backend

The backend is FastAPI 0.115; Express and Spring Boot were the alternatives. The loader, extractor and condition pack run in the same process family as the API. Separate Pydantic response models make the 'no risk on the patient side' rule structural.

- Choice: FastAPI 0.115.
- Alternatives considered: Express, Spring Boot.

Rationale:
- The loader, extractor and pure-Python condition pack run in the same process family as the API.
- Separate Pydantic response models for patient and clinician make the 'no risk on the patient side' rule structural.

**Related:** ARCH-COMP-API, ARCH-COMP-LOADER, ARCH-COMP-EXTRACTOR, ARCH-COMP-CONDITION-PACK

### ARCH-TECH-DATABASE · approved · source: architecture:technology_decisions:database

The database is PostgreSQL 16; MongoDB and Amazon Aurora PostgreSQL were the alternatives. JSONB keeps the raw FHIR data as-is for source traceability, and foreign keys guarantee every evidence item has a source. No separate search or document store is needed.

- Choice: PostgreSQL 16.
- Alternatives considered: MongoDB, Amazon Aurora PostgreSQL.

Rationale:
- JSONB keeps the raw FHIR bundles and resources as-is for source traceability.
- Relational tables hold the timeline, assessment and evidence.
- Foreign keys guarantee that every evidence item has a source.
- No separate search or document store is needed.

**Related:** ARCH-COMP-DB, ARCH-DATA-MODEL

### ARCH-TECH-CLOUD · approved · source: architecture:technology_decisions:cloud

The cloud is AWS; Azure and Google Cloud were the alternatives. App Runner, S3 + CloudFront and RDS are HIPAA-eligible services with KMS encryption and CloudTrail and CloudWatch logging. This keeps a later SOC 2/HITRUST effort open within the $500 budget.

- Choice: AWS.
- Alternatives considered: Azure, Google Cloud.

Services:
- App Runner for the API.
- S3 + CloudFront for the SPA.
- RDS for PostgreSQL 16.

Rationale:
- These are HIPAA-eligible services.
- They provide KMS encryption plus CloudTrail and CloudWatch logging.
- A later SOC 2/HITRUST effort stays open within the $500 budget.

**Related:** ARCH-DEPLOY
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start building-blocks -->
## Building Block View

| ID | Name | Technology | Responsibility | Depends on |
|---|---|---|---|---|
| web_spa | DiagnosAI Web App | React 19 | Hosts the persona picker, the patient health timeline (mobile-responsive, Record / Insurance claim / You told us tags, no risk content), the clinician patient list, the one-page case summary, and the jump from evidence to timeline. Shows the synthetic-data notice on every screen. Stores the opaque session token and sends it as Authorization: Bearer on every call to VITE_API_BASE_URL. | api |
| api | DiagnosAI API | FastAPI 0.115 | Provides the REST endpoints for personas, sessions, timelines, the clinician list and the case summary. Enforces persona-scoped access: a patient sees only their own data and is refused clinician routes. Builds separate patient-safe and clinician response models. Writes the audit log. | condition_pack, db |
| loader | Synthetic Data Loader | FastAPI 0.115 codebase (Python module run as a CLI) | A CLI and service module that validates and loads each hero persona's FHIR R4 bundle and claims file inside one transaction. Rejects an invalid bundle with no partial patient. Skips claim rows that have no date and reports their row numbers. Marks a persona unavailable with a reason when its files are missing or invalid. Builds the timeline items and triggers extraction and assessment. | extractor, condition_pack, db |
| extractor | Rules-based Report Extractor | FastAPI 0.115 codebase (pure Python) | Uses regex and phrase rules to pull structured findings from DiagnosticReport text and notes, such as sacroiliitis, iliac-side-only sclerosis, bone marrow edema and no erosions. Each finding is linked to its source resource. It needs no external AI service. | condition_pack |
| condition_pack | axSpA Condition Pack | FastAPI 0.115 codebase (pure Python package) | A pluggable package containing the code lists (YAML labelled 'pending clinical review'), the ASAS-referral and SPARTAN criteria, look-alike counter-evidence rules (osteitis condensans ilii, fibromyalgia), the conflicting-label explanations, workup templates and the tiering logic, including 'Insufficient history'. Given the same input it returns the same output. | — |
| db | Case Store | PostgreSQL 16 | Stores raw FHIR bundles and resources as JSONB, claim lines, timeline items, extracted findings, assessments, criteria, evidence, sessions and audit events. Encrypted at rest. | — |

```mermaid
graph TD
  c_web_spa["DiagnosAI Web App"]
  c_api["DiagnosAI API"]
  c_loader["Synthetic Data Loader"]
  c_extractor["Rules-based Report Extractor"]
  c_condition_pack["axSpA Condition Pack"]
  c_db["Case Store"]
  c_web_spa --> c_api
  c_api --> c_condition_pack
  c_api --> c_db
  c_loader --> c_extractor
  c_loader --> c_condition_pack
  c_loader --> c_db
  c_extractor --> c_condition_pack
```
<!-- sdlc:auto:end building-blocks -->

<!-- sdlc:auto:start runtime -->
## Runtime View

### Persona sign-in and access guard

The persona picker issues an opaque server-side token, and every request is scoped to that persona. A patient persona can read only its own patient and no clinician route. Switching persona revokes the token and clears client state. This covers US-001, US-026 and NFR-004.

- **Components:** web_spa, api, db
- **Modules:** app/routers/sessions.py, app/auth/guard.py, app/models/session.py, web/src/auth/SessionContext.tsx
- **Key functions:** create_session(persona_id) -> {token, role, patient_id}, resolve_session(bearer_token) -> Principal, require_clinician(principal), require_patient_access(principal, patient_id), revoke_session(token)

```mermaid
sequenceDiagram
  participant U as Browser
  participant S as web_spa
  participant A as api
  participant D as db
  U->>S: Choose persona Marcus
  S->>A: POST /sessions persona_id synth-hero-01
  A->>D: insert session with token hash
  A-->>S: token, role patient, patient_id
  S->>A: GET /patients/{id}/timeline with Bearer token
  A->>D: lookup session, check patient_id matches
  A->>D: insert audit_event
  A-->>S: patient-safe timeline, no risk fields
  S->>A: GET /clinician/patients with Bearer token
  A-->>S: 403 refused for patient role
  U->>S: Switch persona
  S->>A: DELETE /sessions/current
  A->>D: set revoked_at
  S-->>U: Clear state and show picker
```

### Load a hero persona

The loader validates the FHIR R4 bundle and claims file, then writes everything in one transaction. An invalid bundle rolls back with a named error and creates no partial patient. Unused resources are kept with evidence_eligible=false. Claim rows with no date are skipped and reported. The loader then builds timeline items, extracts findings and computes the assessment. If a persona fails, it is marked unavailable and the other personas continue. This covers US-002 to US-005.

- **Components:** loader, extractor, condition_pack, db
- **Modules:** app/loader/cli.py, app/loader/fhir_bundle.py, app/loader/claims.py, app/loader/timeline_builder.py, app/extractor/report_rules.py
- **Key functions:** load_all_personas(seed_dir) -> list[LoadResult], validate_bundle(raw: dict) -> ValidatedBundle, load_claims(path) -> (rows, skipped_row_numbers), build_timeline(patient_id), extract_findings(resource) -> list[Finding], mark_unavailable(persona_id, reason)

```mermaid
sequenceDiagram
  participant O as Operator CLI
  participant L as loader
  participant X as extractor
  participant P as condition_pack
  participant D as db
  O->>L: load_all_personas seed dir
  loop each of six personas
    L->>L: validate FHIR R4 bundle and claims
    alt invalid or missing
      L->>D: persona status unavailable with reason
    else valid
      L->>D: begin transaction
      L->>D: insert patient, bundle, resources, claim lines
      L->>D: insert timeline items with one source tag each
      L->>X: extract findings from reports and notes
      X->>D: insert findings linked to resource
      L->>P: assess patient
      P-->>L: assessment, criteria, evidence, workup
      L->>D: insert assessment rows and commit
    end
  end
  L-->>O: report with skipped claim rows
```

### Deterministic axSpA assessment

A pure function turns the patient's timeline items and findings into an assessment. It first computes the months of reachable history. If that is below the pack threshold, the result is 'Insufficient history' with a what-we-need list, and the tier is never Low. Otherwise it evaluates the ASAS-style criterion and the SPARTAN points (age 45 or younger, threshold 3), recording each criterion as met, not met or missing data with source refs. It then applies the look-alike counter-evidence rules, which cap the tier below High and name the alternative pattern. It ranks evidence for and against, flags conflicting labels and emits workup suggestions from templates. Inputs are sorted and the input hash is stored, so the same data always gives the same result. This covers US-010 to US-014 and US-024.

- **Components:** condition_pack, loader, db
- **Modules:** app/condition_packs/base.py, app/condition_packs/axspa/pack.py, app/condition_packs/axspa/codes.yaml, app/condition_packs/axspa/rules_asas.py, app/condition_packs/axspa/rules_spartan.py, app/condition_packs/axspa/lookalikes.py, app/condition_packs/axspa/workup.py
- **Key functions:** ConditionPack.assess(PatientFacts) -> Assessment, reachable_history_months(items) -> int, eval_asas(facts) -> CriterionResult, eval_spartan(facts) -> (points, list[CriterionResult]), apply_lookalikes(facts, evidence) -> (counter_evidence, alternative, tier_cap), rank_evidence(items, top_n=5), load_code_lists(path) -> CodeLists

```mermaid
sequenceDiagram
  participant L as loader
  participant P as condition_pack
  L->>P: assess facts sorted by date and id
  P->>P: compute reachable history months
  alt below threshold
    P-->>L: Insufficient history plus what-we-need list
  else enough history
    P->>P: evaluate ASAS criterion with source refs
    P->>P: evaluate SPARTAN points, threshold 3
    P->>P: apply look-alike rules - cap tier, name alternative
    P->>P: rank evidence for and against, top 5
    P->>P: conflicting labels and workup templates
    P-->>L: tier, one-line reason, criteria, evidence, workup
  end
```

### Clinician case summary and evidence jump

A clinician opens a case. The API returns the latest assessment as one payload: the tier block first, then the top 5 evidence items, evidence for and against (with a 'none found' flag), conflicting labels, criteria and the suggested workup. Each evidence item carries a timeline_item_id. Clicking it opens the timeline focused on that item, which shows the same date and source tag. The page has no order, schedule, bill or prescribe actions. This covers US-009 and US-015 to US-021.

- **Components:** web_spa, api, db
- **Modules:** app/routers/clinician.py, app/schemas/case_summary.py, web/src/clinician/CaseSummaryPage.tsx, web/src/timeline/TimelinePage.tsx
- **Key functions:** get_case_summary(patient_id) -> CaseSummary, list_patients_for_clinician() -> list[PatientRow], get_timeline(patient_id, order, focus_item_id)

```mermaid
sequenceDiagram
  participant C as Clinician browser
  participant S as web_spa
  participant A as api
  participant D as db
  C->>S: Open Hannah from patient list
  S->>A: GET /clinician/patients/{id}/case
  A->>D: latest assessment with evidence, criteria, labels, workup
  A->>D: insert audit_event case_view
  A-->>S: case summary, tier block first
  C->>S: Click evidence item MRI report
  S->>A: GET /patients/{id}/timeline?focus=item_id
  A-->>S: timeline with focused item, same date and tag
  S-->>C: Scroll to and highlight source entry
```
<!-- sdlc:auto:end runtime -->

<!-- sdlc:auto:start deployment-view -->
## Deployment View

| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| spa_hosting | Amazon S3 + Amazon CloudFront (SPA origin only) | Static React 19 build, VITE_API_BASE_URL set at build | Managed CDN | dev |
| api_service | AWS App Runner (separate API origin) | Container: Python 3.12, FastAPI 0.115 under uvicorn, seed persona files baked into the image | 1 instance min, 2 max | dev |
| loader_task | AWS App Runner one-off command or ECS run-task using the same image | python -m app.loader load-all, run after migrations at deploy time | Single run per deploy | dev |
| database | Amazon RDS for PostgreSQL 16 (db.t4g.micro, single-AZ, storage encrypted with KMS, TLS required) | PostgreSQL 16 | Single instance, no HA (NFR-009) | dev |
| secrets_and_logs | AWS Secrets Manager + Amazon CloudWatch Logs + AWS CloudTrail | Database credentials as <database-password>, injected at runtime, plus API and audit logs | Managed | dev |

| Source | Target | Protocol |
|---|---|---|
| spa_hosting | api_service | HTTPS (CORS, Bearer token) |
| api_service | database | PostgreSQL over TLS within the VPC |
| loader_task | database | PostgreSQL over TLS within the VPC |
| api_service | secrets_and_logs | HTTPS (AWS SDK) |

```mermaid
graph LR
  n_spa_hosting["spa_hosting<br/>Amazon S3 + Amazon CloudFront (SPA origin only)"]
  n_api_service["api_service<br/>AWS App Runner (separate API origin)"]
  n_loader_task["loader_task<br/>AWS App Runner one-off command or ECS run-task using the same image"]
  n_database["database<br/>Amazon RDS for PostgreSQL 16 (db.t4g.micro, single-AZ, storage encrypted with KMS, TLS required)"]
  n_secrets_and_logs["secrets_and_logs<br/>AWS Secrets Manager + Amazon CloudWatch Logs + AWS CloudTrail"]
  n_spa_hosting -->|"HTTPS (CORS, Bearer token)"| n_api_service
  n_api_service -->|"PostgreSQL over TLS within the VPC"| n_database
  n_loader_task -->|"PostgreSQL over TLS within the VPC"| n_database
  n_api_service -->|"HTTPS (AWS SDK)"| n_secrets_and_logs
```
<!-- sdlc:auto:end deployment-view -->

<!-- sdlc:auto:start decisions -->
## Architecture Decisions

| Layer | Choice | ADR |
|---|---|---|
| Frontend | React 19 | [ADR-0001](adr/frontend.md) |
| Backend | FastAPI 0.115 | [ADR-0002](adr/backend.md) |
| Database | PostgreSQL 16 | [ADR-0003](adr/database.md) |
| Cloud | AWS | [ADR-0004](adr/cloud.md) |
<!-- sdlc:auto:end decisions -->

<!-- sdlc:auto:start links -->
## Related Documents

- [Data Model](data-model.md)
- [API Specification](api/openapi.yaml)
- [Architecture Decision Records](adr/README.md)
<!-- sdlc:auto:end links -->
