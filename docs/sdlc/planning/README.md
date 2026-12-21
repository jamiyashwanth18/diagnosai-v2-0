# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

Demo access and hero personas: a persona picker replaces real sign-in, and the six user-supplied scripted personas are available.

- Goal: let demo users enter as a patient or clinician persona with no account, and walk through the six hero journeys.
- Assumptions stated in the input:
  - Auth is a persona picker plus a clinician login stub only. No identity provider, email/SMS or invites.
  - The user supplies the six personas (synth-hero-01 to 06). The build does not invent them.
  - Out of this scope: the labeled synthetic cohort, the ML model, cohort-level targets (lead time, sensitivity, PPV, false-High rate) and timing targets.
  - PRD baseline figures are starting points, not results to quote.
  - The PRD text was truncated after D-1, so later requirement IDs are inferred.
- Domain stated as healthcare. The Energy & Utilities skill was confirmed not applicable and is ignored.
- Conflict: this differs from the input's industry tag (Energy & Utilities).

**Related:** US-001, US-002, REQ-F01, NFR-004

### EPIC-002 · approved · source: planning:EPIC-002

Synthetic data loading: synthetic FHIR R4 bundles and claims are loaded into one store, with rules-based extraction of report and note findings.

- Goal: load each persona's synthetic FHIR bundle and claims so the timeline and rules have data.
- Assumptions stated in the input:
  - Stack is React/TypeScript, FastAPI and PostgreSQL with JSONB.
  - Extraction uses rules/regex. An optional LLM would need an API key (<your-api-key>), but no external service is required by default.
  - Live EHR, payer and portal connections are out of scope.
- Open question for the human:
  - The intake form is out of scope, so patient-reported answers are assumed to be pre-loaded in the synthetic data. A human should confirm.

**Related:** US-003, US-004, US-005, REQ-F06, NFR-003, NFR-005

### EPIC-003 · approved · source: planning:EPIC-003

Merged patient timeline: one timeline of records and claims per patient, shared by the patient and clinician views, with no risk shown on the patient side.

- Goal: one source-tagged timeline per patient, used by both views. The risk score appears only on the clinician side, in line with the FDA non-device CDS exemption.
- A native app is out of scope; the patient view is a mobile-responsive web page.
- Open assumption and conflict:
  - The PRD also defines a 'You told us' tag for patient-reported answers, but only the Record and Insurance claim tags are in scope.
  - Pre-loaded patient-reported items are labelled 'You told us' unless the human decides otherwise.
  - The requirements say every timeline item carries exactly one of 'Record' or 'Insurance claim'.
  - Both versions are kept. A human should confirm.

**Related:** US-006, US-007, US-008, US-009, REQ-F02, NFR-001, NFR-008

### EPIC-004 · approved · source: planning:EPIC-004

axSpA rules engine and risk tier: a transparent ASAS/SPARTAN baseline in a pluggable condition pack, with High, Moderate and Low tiers plus 'Insufficient history'.

- Goal: produce a deterministic, explainable 'consider axSpA and here is why' flag with tiers.
- Only the rules baseline is in scope. The gradient-boosted ML model is not.
- Clinical codes are starting points that need a clinical informaticist's review before tuning:
  - ICD-10: M54.5x, H20.0x, L40.x, K50.x/K51.x.
  - LOINC: 1988-5, 4537-7, 26036-4.
- US only. No non-US regulations (e.g. GDPR) were considered.
- Expected hero outcomes come from the PRD pass tests. They are demo acceptance targets, not clinical accuracy claims.

**Related:** US-010, US-011, US-012, US-013, US-014, REQ-F05, NFR-002, NFR-007

### EPIC-005 · approved · source: planning:EPIC-005

One-page clinician case summary for Dr. Patel and Dr. Chen. It suggests a workup only and never orders, schedules or bills.

- Goal: a single-page, source-linked case view plus a simple patient list for clinicians.
- Out of this scope:
  - Clinician decision capture (agree / disagree / need more info).
  - Referral packet export.
  - Sorted worklist behaviour beyond a simple list.
  - Patient visit-prep summary and share link/QR.
  - Patient intake.
  - Odyssey replay.
  - Post-workup patient update (journey 7).
- Open question:
  - Journey 7 is not demonstrated in this version, while the confirmed understanding says seven journeys must pass.
  - A human should confirm the deferral.

**Related:** US-015, US-016, US-017, US-018, US-019, US-020, US-021, REQ-F03, REQ-F04, NFR-002, NFR-005

### EPIC-006 · approved · source: planning:EPIC-006

Safety, privacy and regulatory guardrails that apply across the product: synthetic data only, US-only posture, provisional codes, decision support only and restricted demo access.

- Goal: keep the PoC HIPAA-ready and aligned with the FDA non-device CDS exemption, without blocking a later SOC 2/HITRUST effort. Certification is not pursued.
- The input notes this is not legal advice and should be confirmed with counsel.
- Out of scope:
  - Native mobile app.
  - Live EHR/payer/portal connections.
  - Real patient data.
  - Diagnosis and treatment recommendations.
  - Ordering, scheduling and billing.
  - Payments or pricing.
  - Email/SMS notifications.
  - Any differential beyond axSpA versus non-specific back pain.
  - Load testing.
- Scale is demo-level: a handful of viewers, with no high-availability requirement.

**Related:** US-022, US-023, US-024, US-025, US-026, REQ-F07, NFR-002, NFR-003, NFR-004, NFR-006, NFR-007, NFR-009, NFR-010
<!-- sdlc:auto:end narrative -->
