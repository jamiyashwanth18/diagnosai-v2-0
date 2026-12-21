# Traceability Matrix

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start legend -->
Built from recorded links, not written by a model: requirement key → plan item (`source_stable_key`) → development ticket (`stable_key`) → the ticket's test steps → the last live deployment that started after the work finished. **AC tests** counts the story's acceptance criteria that have a test case, and those whose test cases all passed in the latest finished E2E run. **Tests** counts the tests written for the story, and **Result** how many last passed, how many failed and when, as of this page's generation; the Documentation tab shows them live.
<!-- sdlc:auto:end legend -->

<!-- sdlc:auto:start matrix -->
| Requirement | Epic | Title | Plan items | Sprint | Design | Code | Commits | Ticket | Test step | Tests | Result | AC tests | Deployed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US-001 | EPIC-001 | Pick a demo persona instead of signing in | US-001 | 1 | DELETE /sessions/current, GET /personas, GET /sessions/current, POST /sessions, api, demo_persona, session, web_spa | — | — | not started | not run | 0 | No tests | 0/4 tested · 0/4 passing | — |
| US-002 | EPIC-001 | Six scripted hero personas are available | US-002 | 1 | GET /personas, api, demo_persona, load_run, loader, patient | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-003 | EPIC-002 | Load synthetic FHIR R4 bundles | US-003 | 1 | db, fhir_bundle, fhir_resource, load_run, loader, patient, timeline_item | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-004 | EPIC-002 | Load synthetic claims | US-004 | 1 | claim_line, db, load_run, loader, timeline_item | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-005 | EPIC-002 | Extract imaging and note findings with rules | US-005 | 1 | db, extracted_finding, extractor, fhir_resource | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-006 | EPIC-003 | See my records and claims in one timeline | US-006 | 4 | GET /patients/{patient_id}/timeline, api, claim_line, fhir_resource, timeline_item, web_spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-007 | EPIC-003 | Source tags on every timeline item | US-007 | 4 | GET /patients/{patient_id}/timeline, api, timeline_item, web_spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-008 | EPIC-003 | Patient side never shows risk or a likely disease | US-008 | 4 | GET /patients/{patient_id}/timeline, api, timeline_item, web_spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-009 | EPIC-003 | Clinician opens a timeline item from evidence | US-009 | 4 | GET /patients/{patient_id}/timeline, evidence_item, timeline_item, web_spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-010 | EPIC-004 | Apply ASAS/SPARTAN rules to a patient | US-010, US-010-T1, US-010-T2, US-010-T3, US-010-T4 | 2 | assessment, claim_line, condition_pack, criterion_result, db, extracted_finding, fhir_resource | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-011 | EPIC-004 | Assign a risk tier of High, Moderate or Low | US-011 | 2 | assessment, condition_pack, criterion_result | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-012 | EPIC-004 | Show 'Insufficient history' as its own state | US-012 | 2 | assessment, condition_pack, web_spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-013 | EPIC-004 | Counter-evidence for look-alikes | US-013 | 2 | assessment, condition_pack, evidence_item, extracted_finding | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-014 | EPIC-004 | Side-door case from eye history | US-014 | 2 | condition_pack, evidence_item, fhir_resource | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-015 | EPIC-005 | Read the case on one page | US-015 | 3 | GET /clinician/patients/{patient_id}/case, api, assessment, conflicting_label, criterion_result, evidence_item, web_spa, workup_suggestion | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-016 | EPIC-005 | Top 5 evidence items linked to source | US-016 | 3 | GET /clinician/patients/{patient_id}/case, api, condition_pack, evidence_item, web_spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-017 | EPIC-005 | Evidence for and against | US-017 | 3 | GET /clinician/patients/{patient_id}/case, api, evidence_item, web_spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-018 | EPIC-005 | Conflicting labels shown | US-018 | 3 | GET /clinician/patients/{patient_id}/case, condition_pack, conflicting_label, web_spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-019 | EPIC-005 | ASAS/SPARTAN criteria met or missing | US-019 | 3 | GET /clinician/patients/{patient_id}/case, api, criterion_result, web_spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-020 | EPIC-005 | Suggested workup with reasoning | US-020 | 3 | GET /clinician/patients/{patient_id}/case, condition_pack, web_spa, workup_suggestion | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-021 | EPIC-005 | Simple patient list for clinicians | US-021 | 3 | GET /clinician/patients, api, assessment, patient, web_spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-022 | EPIC-006 | Synthetic data only | US-022 | 5 | db, loader, patient, web_spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-023 | EPIC-006 | US-only posture | US-023 | 5 | — | — | — | not started | not run | 0 | No tests | 0/1 tested · 0/1 passing | — |
| US-024 | EPIC-006 | Clinical codes marked as provisional | US-024 | 5 | GET /clinician/condition-packs/axspa/code-lists, api, condition_pack | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-025 | EPIC-006 | No ordering, scheduling, billing or diagnosis | US-025 | 5 | condition_pack, web_spa, workup_suggestion | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-026 | EPIC-006 | Demo access stays within the persona picker | US-026 | 5 | GET /clinician/patients, GET /clinician/patients/{patient_id}/case, GET /patients/{patient_id}/timeline, api, audit_event, session | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
<!-- sdlc:auto:end matrix -->
