# Product Requirements

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Summary

### REQ-STACK · approved · source: requirements:technology-stack

The product owner approved the technology stack: FastAPI, PostgreSQL 16 and React 19. Designs must use exactly these, with no substitutes.

- Backend: FastAPI 0.115 (Python).
  - Rationale: the rules baseline (ASAS/SPARTAN), model, cohort generator and FHIR ingestion all run in the same language as the data-science tools.
  - Keeps the pipeline simple enough to hit the under-60-seconds-per-patient target.
  - Rules and model can sit together in the pluggable condition pack.
  - The API is self-documenting, which helps the later real-data bridge.
- Database: PostgreSQL 16 with JSONB.
  - FHIR R4 bundles are stored as-is, so every flag can point back to its original record.
  - The same database holds the relational parts: timelines, tiers, clinician decisions and feedback, and cohort labels for lead-time measurement.
  - A single database suits demo scale and is a standard, auditable choice for the later SOC 2/HITRUST path.
- Frontend: React 19 (React/TypeScript).
  - One codebase serves three audiences: the mobile-responsive patient app, the clinician worklist and one-page summary, and the Odyssey replay.
  - A responsive web app meets the decision not to build a native app.
- Conflicts recorded:
  - The stack rationale mentions a gradient-boosted tree model, a synthetic cohort generator, the 10-minute intake, visit prep, share link/QR, the Odyssey replay and clinician feedback.
  - The approved planning input puts the ML model, the labeled cohort, intake, visit prep, share link/QR, Odyssey replay and clinician decision capture out of this version's scope.
  - Both versions are kept here. A human should confirm.

**Related:** REQ-SERVICES, REQ-F04, REQ-F05, REQ-F06, NFR-005, NFR-006, NFR-007, NFR-008

### REQ-SERVICES · approved · source: requirements:technology-stack

AWS is the approved cloud platform. The input names no individual AWS services.

- Cloud: AWS (platform default).
- Rationale given:
  - HIPAA-eligible services and a signed business associate agreement (BAA) are available for when real data eventually arrives.
  - Mature audit logging and encryption tooling keeps SOC 2/HITRUST open.
  - US-only by design.
  - A small demo environment fits inside the $500 budget.
- No specific AWS services, regions or topology are given in the input. Architecture input is absent.

**Related:** REQ-STACK, NFR-006, NFR-009, NFR-010

### REQ-SCOPE · approved · source: requirements:scope

Version 1 of the requirements is approved with a lightweight delivery scope. It covers an axSpA proof of concept on synthetic data only, with a persona picker instead of real sign-in.

In scope:
- Demo persona picker and six scripted hero personas: Marcus, Priya, Hannah, Maya, Luis and Dana.
- Loading synthetic FHIR R4 bundles and claims.
- Merged patient timeline with 'Record' and 'Insurance claim' tags.
- ASAS/SPARTAN rules baseline for axSpA.
- Risk tiers High, Moderate and Low, plus a distinct 'Insufficient history' state that is never shown as Low.
- One-page clinician case summary, including:
  - Top 5 evidence items linked to source records.
  - Evidence for and against.
  - Look-alike counter-evidence (osteitis condensans ilii, fibromyalgia).
  - Conflicting labels (e.g. fibromyalgia, anxiety).
  - ASAS/SPARTAN criteria met or missing.
  - Suggested workup with reasoning.
- Synthetic data only, with no real patient data or PHI.
- US-only, with no non-US regulations.
- ICD-10 and LOINC codes treated as starting points pending clinical review.
- Suggests a workup only, with no ordering, scheduling or billing.

Out of scope:
- Native mobile patient app (delivered as a mobile-responsive web app instead).
- Live EHR, payer and health-portal connections.
- Real patient data.
- Diagnosis, treatment recommendations, ordering, scheduling and billing.
- Multi-condition differential beyond axSpA.

Industry conflict recorded:
- The input tags the project as Energy & Utilities and supplies that domain skill (NERC CIP, NIS2, IEC 62443/61850, consumption-data protection).
- The approved planning input states the domain is healthcare and that the Energy & Utilities skill was confirmed not applicable and is ignored.
- No requirement serves an Energy & Utilities regulation. A human should confirm the industry tag.

**Related:** REQ-F01, REQ-F02, REQ-F03, REQ-F04, REQ-F05, REQ-F06, REQ-F07, NFR-003, NFR-006

### REQ-F01 · approved · source: requirements:feature:Demo access & personas

Users enter through a demo persona picker with no password. Six ready-made synthetic patients are available, and each persona sees only what it is allowed to see.

- **Demo persona picker:**
  - The start screen lists the six hero patients and the clinician roles (Dr. Patel, Dr. Chen) with no password.
  - Choosing one opens the matching view.
- **Switch persona:**
  - The user can return to the picker at any time.
  - The previous persona's view is no longer shown.
- **Six hero personas:**
  - Marcus, Priya, Hannah, Maya, Luis and Dana are synthetic patients.
  - Each is shown by name and synth-hero id.
  - Each case is built only from that persona's own records and claims.
- **Unavailable persona handling:**
  - A missing or invalid persona file means that persona is shown as unavailable with a reason.
  - The other personas keep working.
- **Access limits by persona:**
  - A patient persona sees only its own data.
  - It is refused access to other patients and to clinician pages.
  - Only the picker and a clinician login stub exist, and no passwords are stored.

**Related:** NFR-004, NFR-003

### REQ-F02 · approved · source: requirements:feature:Patient health story

Patients see their records and insurance claims merged into one dated timeline. Each item has a single source tag, the timeline is phone-friendly, and no risk or likely disease is shown.

- **Merged health timeline:**
  - Records and claims appear in one list in date order, newest or oldest first as labelled.
  - Each item shows its date, a short description and the provider where known.
- **Source tags on items:**
  - Every item carries exactly one tag, either 'Record' or 'Insurance claim'.
  - This lets patients see where each fact came from and spot gaps.
- **Phone-friendly timeline:**
  - Readable on a phone-sized screen without sideways scrolling.
- **No risk shown to patients:**
  - No risk score, risk tier or likely-disease name appears on patient screens.
  - A patient flagged High on the clinician side sees the same kind of view as anyone else.
- **Conflict recorded:**
  - This group allows only the two tags 'Record' and 'Insurance claim'.
  - The 'Eye history as strong evidence' requirement (REQ-F05) says pre-loaded patient-reported items are shown with their own source label.
  - The planning input proposes a 'You told us' label for these items. A human should confirm.

**Related:** NFR-001, NFR-008, NFR-005

### REQ-F03 · approved · source: requirements:feature:Clinician patient list

Clinicians get a simple list of the six hero patients. Each patient shows a tier or 'Insufficient history', a one-line reason and the months of reachable history.

- **Clinician patient list:**
  - The list shows the six hero patients.
  - Each patient shows a tier or 'Insufficient history', a one-line reason and the months of history reachable.
  - Clicking a patient opens the one-page case summary.

**Related:** REQ-F04, REQ-F05

### REQ-F04 · approved · source: requirements:feature:Clinician case summary

Each case opens on a single page with the tier and reason first. Ranked, source-linked evidence, evidence for and against, conflicting labels, criteria status and a suggested workup follow.

- **One-page case summary:**
  - The first block holds the tier (or 'Insufficient history') and a one-line reason.
  - Then: top evidence, evidence for and against, conflicting labels, criteria and suggested workup.
- **Top five evidence items:**
  - The five strongest items are shown ranked, each with date, source tag and a link to the source record or claim.
  - If fewer than five exist, only those are shown.
- **Jump from evidence to timeline:**
  - Clicking an evidence item opens the timeline at the matching record or claim.
  - The timeline entry shows the same date and source tag.
- **Evidence for and against:**
  - Shown side by side.
  - If nothing is found against, the section says none was found.
- **Conflicting labels:**
  - Labels that may not fit (e.g. fibromyalgia, anxiety) are listed with date, source and an explanation.
  - The summary states that a negative HLA-B27 and a normal CRP do not rule out axSpA.
- **Criteria met or missing:**
  - Each ASAS and SPARTAN criterion is marked met, not met or missing data.
  - Met items link to their source.
  - Unreachable data is marked missing, not 'not met'.
- **Suggested workup:**
  - Items such as CRP, ESR, HLA-B27, SI-joint MRI and rheumatology referral, each with a plain reason.
  - Worded as a suggestion only, with no order, schedule or billing action and no treatment advice.

**Related:** REQ-F05, NFR-002, NFR-005

### REQ-F05 · approved · source: requirements:feature:Risk rules & tiers

A deterministic ASAS/SPARTAN rules engine assigns a High, Moderate or Low tier, or a distinct 'Insufficient history' state. It weighs look-alike counter-evidence and treats eye history as strong evidence.

- **ASAS and SPARTAN checks:**
  - Checks the ASAS referral criteria and the SPARTAN points total, with the 3-point referral threshold marked.
  - Records what data met each criterion.
  - Gives the same result every time for the same data.
- **High, Moderate or Low tier:**
  - The tier is shown only on clinician screens, next to its reasons.
  - The scripted personas must land in the tiers the demo expects.
- **Insufficient history state:**
  - Used for patients with too little reachable history and never shown as Low.
  - Has a different label and style from Low.
  - Includes a 'what we need' list covering the intake and older records.
- **Look-alike counter-evidence:**
  - For osteitis condensans ilii and fibromyalgia, the engine weighs evidence against axSpA.
  - It keeps the tier below High and names the alternative.
  - Each piece of counter-evidence links to its source.
- **Eye history as strong evidence:**
  - Uveitis history counts as top evidence even when back care is missing from claims.
  - Pre-loaded patient-reported items are used and shown with their own source label.

**Related:** REQ-F04, NFR-001, NFR-005, NFR-007

### REQ-F06 · approved · source: requirements:feature:Loading demo data

Demo operators load synthetic FHIR R4 bundles and claims per persona. Invalid input is rejected or reported cleanly, and report and note findings are extracted by rules without any external AI service.

- **Load FHIR bundles:**
  - Encounters, conditions, labs, medications and reports appear in the case.
  - Unused resources are kept but not shown as evidence.
  - An invalid bundle is rejected with a clear message, and no partial patient is created.
- **Load synthetic claims:**
  - Loaded alongside the bundle.
  - Each line keeps its date, provider, diagnosis code and type.
  - Rows with a missing date are skipped and reported by row number.
  - Claims stay separate from matching FHIR records.
- **Findings from reports and notes:**
  - Rules pick out key wording, e.g. sacroiliitis, iliac-side-only sclerosis, no erosions.
  - Findings are stored as structured items linked to the report.
  - Extraction works without any external AI service.

**Related:** REQ-F01, NFR-003, NFR-005

### REQ-F07 · approved · source: requirements:feature:Safety & guardrails

Cross-cutting guardrails cover a synthetic-data notice, provisional clinical codes, decision-support-only wording and a documented US-only regulatory posture.

- **Synthetic data notice:**
  - A visible notice on every screen says all data is synthetic.
  - Records are marked synthetic.
  - Nothing connects to a live EHR, payer or health portal.
- **Provisional clinical codes:**
  - ICD-10 and LOINC lists carry a 'pending clinical review' label.
  - They can be read and changed in one place without editing application logic.
- **Decision support wording only:**
  - No ordering, scheduling, billing or prescribing on any clinician screen.
  - Text says 'consider axSpA and here is why' and never states that the patient has axSpA.
- **US-only posture:**
  - The documentation names the US posture: HIPAA-ready and FDA non-device decision support.
  - It states that non-US regulations such as GDPR were not considered.
  - Recorded here to satisfy this requirement. This is not legal advice; a human should confirm with counsel.

**Related:** NFR-002, NFR-003, NFR-006, NFR-007

### NFR-001 · approved · source: requirements:NFR-001

Compliance: patient screens never show a risk score, a risk tier or a likely disease name. The tier appears only on clinician screens.

- Every patient-facing screen organises the patient's own data with no risk score, risk tier or likely-disease name (including axSpA).
- A patient who is High on the clinician side sees the same kind of view as any other patient.
- Rationale: keeps the product within the FDA non-device clinical decision support exemption.

**Related:** REQ-F02, REQ-F05

### NFR-002 · approved · source: requirements:NFR-002

Compliance: all output is decision-support wording only. There is no diagnosis, ordering, scheduling, billing, prescribing or treatment recommendation.

- Output is worded like 'consider axSpA and here is why' and never states that the patient has axSpA.
- Clinician screens offer no way to order a test, schedule a visit, bill or prescribe.
- A High-tier summary must not recommend a treatment.

**Related:** REQ-F04, REQ-F07

### NFR-003 · approved · source: requirements:NFR-003

Privacy: only synthetic data is held, and this is shown clearly on every screen. There are no live data connections.

- No real patient data or PHI.
- Every patient record is marked synthetic, with no real identifiers.
- A synthetic-data notice is visible on every screen.
- No connection to a live EHR, payer or health portal.

**Related:** REQ-F06, REQ-F07, REQ-F01

### NFR-004 · approved · source: requirements:NFR-004

Security: access is limited to the persona picker and a clinician login stub, with no stored passwords. Patient personas are isolated.

- Only the demo persona picker and a clinician login stub exist.
- No passwords are stored.
- A patient persona is refused when opening another patient's data or any clinician page.
- Switching persona removes the previous persona's view.

**Related:** REQ-F01

### NFR-005 · approved · source: requirements:NFR-005

Compliance: every evidence item behind a flag links to a real source record or claim. The target is 100% linked.

- No flag may have an evidence item without a source.
- Claims and FHIR records describing the same visit each stay traceable to their own source.
- Target: 100% of evidence items linked to a source record or claim.

**Related:** REQ-F04, REQ-F05, REQ-F06

### NFR-006 · approved · source: requirements:NFR-006

Compliance: the design targets US rules only. It is HIPAA-ready, aligned with the FDA non-device CDS exemption, and must not block a later SOC 2 or HITRUST effort.

- Designed against US rules only.
- HIPAA-ready.
- Aligned with the FDA non-device clinical decision support exemption.
- The documentation must state that non-US regulations such as GDPR were not considered. This documentation records that statement as given in the input.
- The design must not block a later SOC 2 or HITRUST effort.
- Traceability only, not legal advice. A human should confirm with counsel.

**Related:** REQ-F07, REQ-SERVICES, REQ-SCOPE

### NFR-007 · approved · source: requirements:NFR-007

Maintainability: clinical code lists live in one place and are labelled provisional. Condition logic sits in a pluggable condition pack.

- ICD-10 and LOINC code lists are held in one place, readable and changeable without editing application logic.
- Every code list carries a 'pending clinical review' label.
- Condition logic sits in a pluggable condition pack so another condition could be added later.

**Related:** REQ-F05, REQ-F07, REQ-STACK

### NFR-008 · approved · source: requirements:NFR-008

Compatibility: patient pages are a mobile-responsive web page that works on phone-sized screens.

- The patient view is a mobile-responsive web page, not a native app.
- The timeline is readable on a phone-sized screen without sideways scrolling.

**Related:** REQ-F02, REQ-STACK

### NFR-009 · approved · source: requirements:NFR-009

Availability (accepted risk): no high availability is required for the demo, and load testing is out of scope.

- Built for a handful of viewers.
- No high-availability requirement.
- Load testing is out of scope.
- Marked as an accepted risk in the input.

**Related:** REQ-SERVICES

### NFR-010 · approved · source: requirements:NFR-010

Compliance (accepted risk): no SOC 2 or HITRUST certification is pursued in this proof of concept.

- Production security certification (SOC 2, HITRUST) is not pursued.
- Rationale: the product uses synthetic data only.
- Marked as an accepted risk in the input.

**Related:** NFR-006, REQ-SERVICES
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start summary -->
**Requirements version:** v1  
**Delivery scope:** lightweight  
**Approved:** 2026-12-21

**Capabilities in scope:** Demo persona picker, Six scripted hero personas (Marcus, Priya, Hannah, Maya, Luis, Dana), Synthetic FHIR R4 bundle and claims loading, Merged patient timeline with Record and Insurance claim tags, ASAS/SPARTAN rules baseline for axSpA, Risk tier: High, Moderate, Low, Distinct "Insufficient history" state, never shown as Low, One-page clinician case summary, Top 5 evidence items linked to source records, Evidence for and against, Look-alike counter-evidence (osteitis condensans ilii, fibromyalgia), Conflicting labels shown (e.g. fibromyalgia, anxiety), ASAS/SPARTAN criteria met or missing, Suggested workup with reasoning, Synthetic data only, no real patient data or PHI, Persona picker instead of real sign-in, US-only, no non-US regulations, ICD-10 and LOINC codes as starting points pending clinical review, Suggests a workup only; no ordering, scheduling or billing

**Approved technology stack:**

| Layer | Choice | Rationale |
|---|---|---|
| backend | FastAPI | You confirmed Python with FastAPI. The rules baseline (ASAS/SPARTAN), the gradient-boosted tree model, the synthetic cohort generator and the FHIR ingestion all run in the same language as the data-science tools. That keeps the pipeline simple enough to hit your under-60-seconds-per-patient target, and the rules and model can sit together inside the pluggable condition pack. The API is also self-documenting, which helps with the later real-data bridge. |
| cloud | AWS | AWS is the platform default and fits your constraints. It offers HIPAA-eligible services and a signed business associate agreement (BAA) for when real data eventually arrives, and it has mature audit logging and encryption tooling that keeps SOC 2/HITRUST open. It is US-only by design. A small demo environment fits well inside the $500 budget. |
| database | PostgreSQL | You confirmed PostgreSQL with JSONB. FHIR R4 bundles are nested documents that can be stored as-is, so every flag can point back to the exact original record. The same database holds the relational parts: timelines, tiers, clinician decisions and feedback, and cohort labels used to measure lead time. A single database is the simplest setup at your demo scale, and it is a standard, auditable choice for the later SOC 2/HITRUST path. |
| frontend | React | You confirmed React/TypeScript, and it fits. One codebase can serve all three audiences: the mobile-responsive patient app (timeline, 10-minute intake, visit prep, share link/QR), the clinician worklist and one-page case summary, and the Odyssey replay for demo viewers. A responsive web app also meets your decision not to build a native app. |
<!-- sdlc:auto:end summary -->

<!-- sdlc:auto:start epics -->
## EPIC-001: Demo access and hero personas

Lightweight MVP: there is no real sign-in. A demo persona picker stands in for authentication. Assumptions: (1) Auth is a persona picker plus clinician login stub only; no identity provider, no email/SMS, no invites. (2) The user supplies the six scripted hero personas (synth-hero-01 to 06: Marcus, Priya, Hannah, Maya, Luis, Dana); the build does not invent them. (3) The larger labeled synthetic cohort, the ML model, cohort-level targets (lead time, sensitivity, PPV, false-High rate) and timing targets are not part of this scope; the PRD baseline figures (rules 90% sensitivity at 27% PPV; model 69% at 75%) are starting points, not results to quote. (4) The PRD text was truncated after D-1, so later requirement IDs are inferred. (5) Domain: healthcare. The Energy & Utilities skill was confirmed as not applicable and is ignored.

### US-001: Pick a demo persona instead of signing in

**Priority:** high

> As a demo user, I want to choose who I am from a persona picker (a patient persona or a clinician), so that I can use the demo without creating an account or password.

| ID | Given | When | Then |
|---|---|---|---|
| AC-001 | I open the app for the first time | the start screen loads | I see a persona picker listing the six hero personas as patients and the clinician roles (Dr. Patel, PCP; Dr. Chen, rheumatologist), with no password prompt |
| AC-002 | I am on the persona picker | I choose a patient persona | I land on that patient's merged timeline and see only that patient's data |
| AC-003 | I am on the persona picker | I choose a clinician role | I land on a list of the six hero patients with their status |
| AC-004 | I am using the app as a persona | I choose to switch persona | I return to the picker and the previous persona's view is no longer shown |

### US-002: Six scripted hero personas are available

**Priority:** critical

> As a demo user, I want Marcus, Priya, Hannah, Maya, Luis and Dana available as ready-made synthetic patients, so that I can walk through each journey and see the product handle strong, weak, look-alike and low-data cases.

| ID | Given | When | Then |
|---|---|---|---|
| AC-005 | the user-supplied persona data has been loaded | I open the persona picker | exactly six hero personas are listed, each identified by name and by its synth-hero id |
| AC-006 | a hero persona is loaded | I open its case | the case is built entirely from that persona's synthetic FHIR bundle and claims |
| AC-007 | a persona file is missing or invalid | loading runs | the affected persona is shown as unavailable with a reason, and the other personas still work |

## EPIC-002: Synthetic data loading

Loads synthetic FHIR R4 bundles and claims into one store. Assumptions: stack is React/TypeScript, Python FastAPI, PostgreSQL with JSONB for FHIR (changeable on the stack screen). Imaging-report and note extraction uses rules/regex; an optional LLM would need an API key (for example <your-api-key>) and no external service is required by default. Live EHR, payer and health-portal connections are out of scope. Because the patient intake form is not in this scope, any patient-reported answers a hero persona needs are assumed to be pre-loaded in its synthetic data; the human should confirm.

### US-003: Load synthetic FHIR R4 bundles

**Priority:** critical

> As a demo operator, I want to load a persona's synthetic FHIR R4 bundle (Patient, Encounter, Condition, Observation, MedicationRequest, Procedure, DiagnosticReport and related resources), so that the patient's records are available to the timeline and the rules.

| ID | Given | When | Then |
|---|---|---|---|
| AC-008 | a valid synthetic FHIR R4 bundle for a hero persona | I load it | the patient's encounters, conditions, labs, medications and reports are stored and appear in that patient's case |
| AC-009 | a bundle contains a resource the product does not use | I load it | the resource is kept without breaking the load and is not shown as evidence |
| AC-010 | a bundle is not valid FHIR R4 | I load it | the load is rejected with a message naming the problem and no partial patient is created |

### US-004: Load synthetic claims

**Priority:** critical

> As a demo operator, I want to load a persona's synthetic insurance claims alongside the FHIR bundle, so that care that appears only in claims (for example pharmacy fills and visits) joins the same case.

| ID | Given | When | Then |
|---|---|---|---|
| AC-011 | a synthetic claims file for a hero persona | I load it | each claim line is stored with its date, provider, diagnosis code and type |
| AC-012 | claims and FHIR records describe the same visit | both are loaded | both remain traceable to their own source and are not silently merged into one |
| AC-013 | a claims file has a row with a missing date | I load it | that row is reported as skipped with its row number and the remaining rows load |

### US-005: Extract imaging and note findings with rules

**Priority:** medium

> As a clinician, I want key wording in imaging reports and notes (for example sacroiliitis, iliac-side-only sclerosis, no erosions) picked up by rules, so that details that decide the look-alike cases are available as evidence.

| ID | Given | When | Then |
|---|---|---|---|
| AC-014 | Hannah's MRI report says sclerosis and edema on the iliac side only with no erosions | the report is processed | those findings are stored as structured items linked to that report |
| AC-015 | no external AI service is configured | a report is processed | extraction still works using rules only |

## EPIC-003: Merged patient timeline

One timeline of records and claims per patient, shared by the patient and clinician views. Patient side shows no risk score and names no likely disease, in line with the FDA non-device CDS exemption (the risk score is shown only on the clinician side). Open assumption: the PRD also defines a 'You told us' tag for patient-reported answers; only the Record and Insurance claim tags are in this scope. Pre-loaded patient-reported items, if any, are labeled 'You told us' unless the human decides otherwise. A native mobile app is out of scope; the patient view is a mobile-responsive web page.

### US-006: See my records and claims in one timeline

**Priority:** critical

> As a patient, I want to see my records and insurance claims merged in date order on one timeline, so that I can see my whole health story without retelling it.

| ID | Given | When | Then |
|---|---|---|---|
| AC-016 | I picked a patient persona | I open my health story | I see records and claims in one list ordered by date, newest or oldest first as labeled |
| AC-017 | the timeline has items | I look at any item | it shows its date, a short description and the provider where known |
| AC-018 | I view the timeline on a phone-sized screen | the page loads | the timeline is readable without sideways scrolling |

### US-007: Source tags on every timeline item

**Priority:** high

> As a patient, I want each item tagged 'Record' or 'Insurance claim', so that I can tell where each fact came from and spot gaps.

| ID | Given | When | Then |
|---|---|---|---|
| AC-019 | a timeline item came from a FHIR bundle | it is shown | it carries the tag 'Record' |
| AC-020 | a timeline item came from a claim | it is shown | it carries the tag 'Insurance claim' |
| AC-021 | any timeline item | it is shown | it has exactly one source tag and no untagged item appears |

### US-008: Patient side never shows risk or a likely disease

**Priority:** critical

> As a patient, I want my view to organize my data without telling me I probably have a disease, so that the product stays within the non-device clinical decision support exemption.

| ID | Given | When | Then |
|---|---|---|---|
| AC-022 | I am viewing any patient screen | the page renders | no risk score, risk tier or name of a likely disease (including axSpA) is shown |
| AC-023 | a patient's case is High on the clinician side | the patient opens their timeline | the patient view looks the same as for any other patient apart from their own data |

### US-009: Clinician opens a timeline item from evidence

**Priority:** high

> As a clinician, I want to click an evidence item and land on the matching timeline entry, so that I can verify it in one click.

| ID | Given | When | Then |
|---|---|---|---|
| AC-024 | I am reading a case summary | I click an evidence item | the timeline opens at the source record or claim for that item |
| AC-025 | an evidence item | I look at the target entry | it shows the same date and source tag as the evidence item |

## EPIC-004: axSpA rules engine and risk tier

A transparent ASAS/SPARTAN rules baseline for axSpA inside a pluggable condition pack. Only the rules baseline is in this scope; the gradient-boosted ML model is not. Tiers: High, Moderate, Low, and a distinct 'Insufficient history'. Clinical codes (ICD-10, LOINC, such as M54.5x, H20.0x, L40.x, K50.x/K51.x, LOINC 1988-5, 4537-7, 26036-4) are starting points that need a clinical informaticist's review before the rules are tuned. US only: no non-US regulations (GDPR etc.) were considered. The output is 'consider axSpA and here is why', never a diagnosis. Expected hero outcomes come from the PRD pass tests and are acceptance targets for the demo, not clinical accuracy claims.

### US-010: Apply ASAS/SPARTAN rules to a patient

**Priority:** critical

> As a clinician, I want the engine to check each patient against ASAS referral and SPARTAN criteria, so that the flag rests on a transparent, clinician-trusted baseline.

| ID | Given | When | Then |
|---|---|---|---|
| AC-026 | a patient with chronic back pain of 3+ months starting before age 45 and at least one flag such as inflammatory back pain, HLA-B27 or sacroiliitis on imaging | the engine runs | the ASAS-style criterion is recorded as met and cites the data that met it |
| AC-027 | a patient aged 45 or younger | the engine runs | a SPARTAN-style points total is calculated and shown, with the referral threshold of 3 points marked |
| AC-028 | the same patient data is run twice | the engine runs each time | the criteria results and tier are identical |

### US-011: Assign a risk tier of High, Moderate or Low

**Priority:** critical

> As a clinician, I want each patient given a tier of High, Moderate or Low, so that I can tell at a glance who needs attention.

| ID | Given | When | Then |
|---|---|---|---|
| AC-029 | Marcus (strong signals: young onset, inflammatory back pain, HLA-B27 positive, uveitis, four providers) | the engine runs | his tier is High |
| AC-030 | Priya (HLA-B27 negative, normal CRP, labeled fibromyalgia and anxiety, with stiffness, NSAID response and family psoriasis in her pre-loaded answers) | the engine runs | her tier is Moderate or High |
| AC-031 | any tier shown | I look at it | it is displayed only on clinician screens and is shown next to the reasons behind it |

### US-012: Show 'Insufficient history' as its own state

**Priority:** critical

> As a clinician, I want patients with too little reachable history shown as 'Insufficient history' and never as Low, so that missing data is not read as reassurance.

| ID | Given | When | Then |
|---|---|---|---|
| AC-032 | Luis has about 10 months of reachable records | the engine runs | his status is 'Insufficient history' and the word Low does not appear as his tier anywhere |
| AC-033 | a patient is 'Insufficient history' | I open the case | I see a 'what we need' list that includes the patient intake and older records |
| AC-034 | the status list shows tiers | I look at the 'Insufficient history' state | it uses a visibly different label and style from Low |

### US-013: Counter-evidence for look-alikes

**Priority:** critical

> As a clinician, I want the engine to weigh evidence against axSpA for osteitis condensans ilii and fibromyalgia look-alikes, so that the tool can say 'looks like it, probably isn't'.

| ID | Given | When | Then |
|---|---|---|---|
| AC-035 | Hannah (postpartum onset, iliac-side sclerosis only, no erosions, normal CRP, HLA-B27 positive, family psoriasis) | the engine runs | ASAS-style rules show as firing, the final tier is Moderate or Low (not High), and the alternative 'pattern consistent with osteitis condensans ilii' is named |
| AC-036 | Dana (widespread pain, poor sleep, many visits, normal labs, poor NSAID response) | the engine runs | her tier is Moderate at most and the counter-evidence from labs and NSAID response is listed |
| AC-037 | a look-alike pattern is detected | I open the case | each piece of counter-evidence is shown with its source link |

### US-014: Side-door case from eye history

**Priority:** high

> As a clinician, I want Maya's eye clinic history to count as strong evidence even though her back care is not in claims, so that patients whose back care was cash-pay are not missed.

| ID | Given | When | Then |
|---|---|---|---|
| AC-038 | Maya has two uveitis episodes and her cash-pay chiropractic care is not in claims | the engine runs | uveitis is cited among the top evidence items |
| AC-039 | Maya's data includes pre-loaded patient-reported back stiffness | the engine runs | that item is used and is shown with its own source label |

## EPIC-005: One-page clinician case summary

A single-page case view for Dr. Patel and Dr. Chen. It suggests a workup only; it never orders, schedules or bills anything. Not in this scope: clinician decision capture (agree / disagree / need more info), referral packet export, the sorted worklist behaviour beyond a simple patient list, the patient visit-prep summary and share link or QR, the patient intake, the Odyssey replay, and the post-workup patient update (journey 7). Journey 7 is therefore not demonstrated in this version; the human should confirm the deferral given the confirmed understanding says seven journeys must pass.

### US-015: Read the case on one page

**Priority:** critical

> As a clinician, I want a one-page summary with the risk tier at the top and detail one click away, so that I get the point within a short visit.

| ID | Given | When | Then |
|---|---|---|---|
| AC-040 | I picked a clinician role and chose a hero patient | the case opens | I see one page with the tier (or 'Insufficient history'), a one-line reason, the top 5 evidence items, evidence for and against, conflicting labels, criteria met or missing, and a suggested workup |
| AC-041 | the case page is open | I look at it | the tier and one-line reason are in the first block on the page |

### US-016: Top 5 evidence items linked to source

**Priority:** critical

> As a clinician, I want the five strongest evidence items, each linked to its source record or claim, so that I can trust and verify the flag.

| ID | Given | When | Then |
|---|---|---|---|
| AC-042 | a patient has five or more evidence items | I open the case | exactly five are shown at the top, ranked, each with date and source tag |
| AC-043 | a patient has fewer than five evidence items | I open the case | only the items that exist are shown and no placeholder is invented |
| AC-044 | any evidence item shown for any flag | I check its link | it opens a real source record or claim, and no flag has an evidence item without a source |

### US-017: Evidence for and against

**Priority:** critical

> As a clinician, I want to see evidence for and evidence against axSpA side by side, so that I am not shown only the case for the flag.

| ID | Given | When | Then |
|---|---|---|---|
| AC-045 | Hannah's case | I open it | evidence for includes HLA-B27 positive, buttock pain and MRI edema, and evidence against includes onset after delivery, iliac-side-only sclerosis, no erosions and normal CRP |
| AC-046 | a case has no evidence against | I open it | the 'against' section says none was found instead of being blank |

### US-018: Conflicting labels shown

**Priority:** high

> As a clinician, I want labels in the record that may not fit, such as fibromyalgia or anxiety, listed with an explanation, so that I can judge whether they explain the symptoms.

| ID | Given | When | Then |
|---|---|---|---|
| AC-047 | Priya's record has fibromyalgia and anxiety labels | I open her case | both labels are listed as conflicting labels with the date and source of each |
| AC-048 | Priya's case | I read the conflicting labels section | it states why fibromyalgia may not fully explain her heel pain and NSAID response |
| AC-049 | a negative HLA-B27 and a normal CRP in Priya's record | I read her summary | it states these do not rule out axSpA |

### US-019: ASAS/SPARTAN criteria met or missing

**Priority:** high

> As a clinician, I want each ASAS/SPARTAN criterion marked met, not met or missing data, so that I know what is established and what to find out.

| ID | Given | When | Then |
|---|---|---|---|
| AC-050 | a case is open | I view the criteria section | each criterion is marked met, not met, or missing data, and met items link to their source |
| AC-051 | a criterion cannot be assessed because data is not reachable | I view it | it is marked missing data and not 'not met' |

### US-020: Suggested workup with reasoning

**Priority:** high

> As a clinician, I want a suggested workup (such as CRP, ESR, HLA-B27, SI-joint MRI, rheumatology referral) with the reasoning for each item, so that I can decide next steps myself.

| ID | Given | When | Then |
|---|---|---|---|
| AC-052 | Marcus's case | I view the suggested workup | each suggested item has a plain reason tied to his evidence |
| AC-053 | any case | I view the suggested workup | it is worded as a suggestion and has no order, schedule or billing action |
| AC-054 | Hannah's case | I view the suggested workup | it recommends rheumatology review of imaging and no treatment change, and does not suggest biologics |

### US-021: Simple patient list for clinicians

**Priority:** medium

> As a clinician, I want a list of the six hero patients with tier, a one-line reason and how much history is reachable, so that I can choose a case to open.

| ID | Given | When | Then |
|---|---|---|---|
| AC-055 | I am a clinician persona | I open the list | each of the six patients shows tier or 'Insufficient history', a one-line reason and the months of history reachable |
| AC-056 | I click a patient in the list | the page changes | that patient's one-page summary opens |

## EPIC-006: Safety, privacy and regulatory guardrails

Guardrails that apply across the product. Design is HIPAA-ready and aligned with the FDA non-device CDS exemption; it must not block a later SOC 2/HITRUST effort, but certification is not pursued. This text is not legal advice and the human should confirm it with counsel. Out of scope for this version: native mobile app, live EHR/payer/portal connections, real patient data, diagnosis, treatment recommendations, ordering, scheduling, billing, payments or pricing, notifications by email or SMS, and any multi-condition differential beyond axSpA versus non-specific back pain. Load testing is out of scope; scale is demo-level (a handful of viewers, no high-availability requirement).

### US-022: Synthetic data only

**Priority:** critical

> As a product owner, I want the product to hold only synthetic data and no real patient data or PHI, so that the proof of concept carries no privacy risk.

| ID | Given | When | Then |
|---|---|---|---|
| AC-057 | the app is running | I open any screen | a visible notice says all data is synthetic |
| AC-058 | any patient record in the store | I inspect it | it is marked as synthetic and no real identifiers are present |
| AC-059 | the product's configuration | I review it | there is no connection to a live EHR, payer or health portal |

### US-023: US-only posture

**Priority:** medium

> As a product owner, I want the product designed against US rules only, so that scope stays small and clear.

| ID | Given | When | Then |
|---|---|---|---|
| AC-060 | the product documentation | I read the regulatory section | it names the US posture (HIPAA-ready, FDA non-device CDS) and states that non-US regulations such as GDPR were not considered |

### US-024: Clinical codes marked as provisional

**Priority:** high

> As a clinical informaticist, I want the ICD-10 and LOINC codes used by the rules marked as starting points pending my review, so that nobody mistakes them for validated clinical content.

| ID | Given | When | Then |
|---|---|---|---|
| AC-061 | the rules and signal map | I open them | every code list carries a 'pending clinical review' label |
| AC-062 | a code list is changed | the change is saved | it can be read in one place without editing application logic |

### US-025: No ordering, scheduling, billing or diagnosis

**Priority:** critical

> As a compliance reviewer, I want the product to suggest a workup only, so that it stays decision support and not a diagnostic or transactional tool.

| ID | Given | When | Then |
|---|---|---|---|
| AC-063 | any clinician screen | I look for actions | there is no button or link to order a test, schedule a visit, bill, or prescribe |
| AC-064 | any output text | I read it | it uses wording such as 'consider axSpA and here is why' and never states that the patient has axSpA |
| AC-065 | a case with a High tier | I read the summary | it does not recommend a treatment |

### US-026: Demo access stays within the persona picker

**Priority:** medium

> As a compliance reviewer, I want access limited to the persona picker with no stored passwords, so that no credential handling exists in a proof of concept.

| ID | Given | When | Then |
|---|---|---|---|
| AC-066 | the app is running | I inspect the login flow | it has only the persona picker and a clinician login stub, and stores no passwords |
| AC-067 | I am acting as a patient persona | I try to open another patient's data or a clinician page | access is refused |
<!-- sdlc:auto:end epics -->
