# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

Demo access through a persona picker in place of real sign-in, plus six scripted synthetic hero personas. Planned for Sprint 1.

- Goal: let demo users act as a hero patient or a clinician without accounts. Make six user-supplied hero personas available.
- Assumptions stated in the input:
  - Auth is a persona picker plus a clinician login stub only. There is no identity provider, email/SMS or invites.
  - The user supplies the hero personas (synth-hero-01 to 06: Marcus, Priya, Hannah, Maya, Luis, Dana). The build does not invent them.
  - The following are not in scope:
    - the larger labeled synthetic cohort
    - the ML model
    - cohort-level targets (lead time, sensitivity, PPV, false-High rate)
    - timing targets
  - The PRD baseline figures (rules 90% sensitivity at 27% PPV; model 69% at 75%) are starting points, not results to quote.
  - The PRD text was truncated after D-1, so later requirement IDs are inferred.
  - Domain is healthcare. The Energy & Utilities skill was confirmed as not applicable and is ignored.
- Stories: 2. Points: US-001 = 5 (frontend-agent), US-002 = 3 (backend-agent). Total 8.
- Epic-level points: none given. Role: unassigned.

**Related:** US-001, US-002, SPRINT-1

### EPIC-002 · approved · source: planning:EPIC-002

Loads synthetic FHIR R4 bundles and synthetic claims into one store. Also extracts imaging and note findings with rules. Planned for Sprint 1.

- Goal: put each persona's synthetic FHIR R4 records and claims into a single store, traceable to source.
- Assumed stack: React/TypeScript, Python FastAPI, PostgreSQL with JSONB for FHIR. The stack can be changed on the stack screen.
- Imaging and note extraction uses rules/regex.
  - An optional LLM would need an API key (<your-api-key>).
  - No external service is required by default.
- Out of scope: live EHR, payer and health-portal connections.
- Open assumption: the patient intake form is not in scope. Any patient-reported answers a hero persona needs are assumed to be pre-loaded in its synthetic data. The human should confirm this.
- Stories: 3. Points: US-003 = 5, US-004 = 3, US-005 = 5. All are backend-agent. Total 13.
- Epic-level points: none given. Role: unassigned.

**Related:** US-003, US-004, US-005, SPRINT-1

### EPIC-003 · approved · source: planning:EPIC-003

One merged, source-tagged timeline of records and claims per patient, shared by the patient and clinician views. The patient side never shows a risk score or a likely disease. Planned for Sprint 4.

- Goal: one date-ordered timeline per patient that both the patient and clinician views use.
- Regulatory note: the patient side shows no risk score and names no likely disease. This is in line with the FDA non-device CDS exemption. The risk score is shown on the clinician side only.
- Open assumption: the PRD also defines a 'You told us' tag for patient-reported answers.
  - Only the 'Record' and 'Insurance claim' tags are in scope.
  - Pre-loaded patient-reported items, if any, are labeled 'You told us' unless the human decides otherwise.
- Out of scope: native mobile app. The patient view is a mobile-responsive web page.
- Stories: 4. Points:
  - US-006 = 5 (frontend-agent)
  - US-007 = 2 (frontend-agent)
  - US-008 = 2 (frontend-agent)
  - US-009 = 3 (frontend-agent)
  - Total 12.
- Epic-level points: none given. Role: unassigned.

**Related:** US-006, US-007, US-008, US-009, SPRINT-4

### EPIC-004 · approved · source: planning:EPIC-004

A transparent ASAS/SPARTAN rules baseline for axSpA, inside a pluggable condition pack. It produces High/Moderate/Low tiers and a distinct 'Insufficient history' state. Planned for Sprint 2.

- Goal: flag 'consider axSpA and here is why' (never a diagnosis) from a transparent rules baseline.
- Scope: the rules baseline only. The gradient-boosted ML model is not in scope.
- Tiers: High, Moderate, Low, and a distinct 'Insufficient history'.
- Clinical codes are starting points that need a clinical informaticist's review before the rules are tuned. Examples:
  - ICD-10: M54.5x, H20.0x, L40.x, K50.x/K51.x
  - LOINC: 1988-5, 4537-7, 26036-4
- US only: no non-US regulations (for example GDPR) were considered.
- Expected hero outcomes come from the PRD pass tests. They are acceptance targets for the demo, not clinical accuracy claims.
- Stories: 5. Points:
  - US-010 = 8
  - US-011 = 5
  - US-012 = 3
  - US-013 = 5
  - US-014 = 3
  - All are backend-agent. Total 24.
- US-010 tasks (no points given):
  - T1: ASAS referral criteria evaluator (backend-agent)
  - T2: SPARTAN points scoring (backend-agent)
  - T3: persist assessments and criterion results (backend-agent)
  - T4: rules engine test suite against hero personas (qa-agent)
- Epic-level points: none given. Role: unassigned.

**Related:** US-010, US-011, US-012, US-013, US-014, SPRINT-2

### EPIC-005 · approved · source: planning:EPIC-005

A one-page clinician case summary for Dr. Patel (PCP) and Dr. Chen (rheumatologist). It shows tier, evidence for and against, criteria and a suggested workup, plus a simple patient list. It suggests a workup only and never orders, schedules or bills. Planned for Sprint 3.

- Goal: give clinicians the point of a case within a short visit, with every evidence item verifiable at its source.
- Out of scope:
  - clinician decision capture (agree / disagree / need more info)
  - referral packet export
  - sorted worklist behaviour beyond a simple patient list
  - the patient visit-prep summary and share link or QR
  - the patient intake
  - the Odyssey replay
  - the post-workup patient update (journey 7)
- Conflict recorded: journey 7 is not demonstrated in this version. The confirmed understanding says seven journeys must pass. The human should confirm the deferral.
- Stories: 7. Points:
  - US-015 = 5 (frontend-agent)
  - US-016 = 3 (backend-agent)
  - US-017 = 3 (frontend-agent)
  - US-018 = 3 (backend-agent)
  - US-019 = 3 (frontend-agent)
  - US-020 = 3 (backend-agent)
  - US-021 = 3 (frontend-agent)
  - Total 23.
- Epic-level points: none given. Role: unassigned.

**Related:** US-015, US-016, US-017, US-018, US-019, US-020, US-021, SPRINT-3

### EPIC-006 · approved · source: planning:EPIC-006

Cross-cutting safety, privacy and regulatory guardrails. The design is HIPAA-ready and aligned with the FDA non-device CDS exemption, using synthetic data only, with no transactional actions. The plan does not explicitly assign this epic to a sprint.

- Goal: keep the proof of concept synthetic-only and decision-support-only, with no credential handling and with provisional clinical codes clearly labeled.
- Posture:
  - HIPAA-ready, aligned with the FDA non-device CDS exemption.
  - Must not block a later SOC 2/HITRUST effort. Certification is not pursued.
  - The input states this is not legal advice and the human should confirm it with counsel.
- Out of scope:
  - native mobile app
  - live EHR/payer/portal connections
  - real patient data
  - diagnosis and treatment recommendations
  - ordering, scheduling and billing
  - payments or pricing
  - email/SMS notifications
  - any multi-condition differential beyond axSpA versus non-specific back pain
- Load testing is out of scope. Scale is demo-level (a handful of viewers, no high-availability requirement).
- Stories: 5. Points:
  - US-022 = 2 (security-agent)
  - US-023 = 1 (security-agent)
  - US-024 = 2 (backend-agent)
  - US-025 = 2 (qa-agent)
  - US-026 = 3 (security-agent)
  - Total 10.
- Sprint placement: no sprint goal names EPIC-006. Sprint 5 ('Non-functional requirements and validation') is the likely home, but the plan does not state this. Confirm.
- Epic-level points: none given. Role: unassigned.

**Related:** US-022, US-023, US-024, US-025, US-026

### SPRINT-1 · approved · source: plan:SPRINT-1

Sprint 1 builds the data foundation and demo access: synthetic data loading plus the persona picker and hero personas. Capacity is 30.

- Plan: version 1, approved.
- Goal (as stated): EPIC-002 Synthetic data loading + EPIC-001 Demo access and hero personas.
- Capacity: 30.
- Story points for the named epics (computed from plan items): EPIC-002 = 13, EPIC-001 = 8. Total 21, within capacity.
- The plan items do not carry an explicit sprint field. The story-to-sprint mapping is inferred from the epic named in the sprint goal.

**Related:** EPIC-001, EPIC-002, US-001, US-002, US-003, US-004, US-005

### SPRINT-2 · approved · source: plan:SPRINT-2

Sprint 2 delivers the axSpA rules engine and risk tiering. Capacity is 30.

- Plan: version 1, approved.
- Goal (as stated): EPIC-004 axSpA rules engine and risk tier.
- Capacity: 30.
- Story points for EPIC-004 (computed from plan items): 24, within capacity. The US-010 tasks T1-T4 carry no points.
- The story-to-sprint mapping is inferred from the epic named in the sprint goal.

**Related:** EPIC-004, US-010, US-011, US-012, US-013, US-014

### SPRINT-3 · approved · source: plan:SPRINT-3

Sprint 3 delivers the one-page clinician case summary and the clinician patient list. Capacity is 30.

- Plan: version 1, approved.
- Goal (as stated): EPIC-005 One-page clinician case summary.
- Capacity: 30.
- Story points for EPIC-005 (computed from plan items): 23, within capacity.
- The story-to-sprint mapping is inferred from the epic named in the sprint goal.
- Observation for the human: evidence-to-timeline linking (US-009) sits in EPIC-003, which is planned for Sprint 4. Confirm the sequencing is intended.

**Related:** EPIC-005, US-015, US-016, US-017, US-018, US-019, US-020, US-021

### SPRINT-4 · approved · source: plan:SPRINT-4

Sprint 4 delivers the merged, source-tagged patient timeline and the clinician link from evidence to timeline. Capacity is 30.

- Plan: version 1, approved.
- Goal (as stated): EPIC-003 Merged patient timeline.
- Capacity: 30.
- Story points for EPIC-003 (computed from plan items): 12, within capacity.
- The story-to-sprint mapping is inferred from the epic named in the sprint goal.

**Related:** EPIC-003, US-006, US-007, US-008, US-009

### SPRINT-5 · approved · source: plan:SPRINT-5

Sprint 5 covers non-functional requirements and validation. Capacity is 30. The plan does not name which epic or stories it contains.

- Plan: version 1, approved.
- Goal (as stated): Non-functional requirements and validation.
- Capacity: 30.
- No epic is named in the goal. EPIC-006 (Safety, privacy and regulatory guardrails, 10 story points) is the only epic not named in any sprint goal. Its placement here is not stated in the plan and should be confirmed.

**Related:** EPIC-006
<!-- sdlc:auto:end narrative -->
