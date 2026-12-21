# Sprint Plan

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start sprints -->
## Sprint 1: Sprint 1

EPIC-002 Synthetic data loading + EPIC-001 Demo access and hero personas

Capacity: 30 points · Committed: 21

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-003 | Story | Load synthetic FHIR R4 bundles | 5 | backend-agent | — |
| US-004 | Story | Load synthetic claims | 3 | backend-agent | US-003 |
| US-002 | Story | Six scripted hero personas are available | 3 | backend-agent | US-003, US-004 |
| US-001 | Story | Pick a demo persona instead of signing in | 5 | frontend-agent | US-002 |
| US-005 | Story | Extract imaging and note findings with rules | 5 | backend-agent | US-003 |

## Sprint 2: Sprint 2

EPIC-004 axSpA rules engine and risk tier

Capacity: 30 points · Committed: 24

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-010 | Story | Apply ASAS/SPARTAN rules to a patient | 8 | backend-agent | US-003, US-004, US-005 |
| ↳ US-010-T1 | Task | Implement ASAS referral criteria evaluator | — | backend-agent | — |
| ↳ US-010-T2 | Task | Implement SPARTAN points scoring | — | backend-agent | — |
| ↳ US-010-T3 | Task | Persist assessments and criterion results | — | backend-agent | — |
| ↳ US-010-T4 | Task | Add rules engine test suite against hero personas | — | qa-agent | — |
| US-011 | Story | Assign a risk tier of High, Moderate or Low | 5 | backend-agent | US-010 |
| US-012 | Story | Show 'Insufficient history' as its own state | 3 | backend-agent | US-011 |
| US-013 | Story | Counter-evidence for look-alikes | 5 | backend-agent | US-011, US-005 |
| US-014 | Story | Side-door case from eye history | 3 | backend-agent | US-011 |

## Sprint 3: Sprint 3

EPIC-005 One-page clinician case summary

Capacity: 30 points · Committed: 23

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-015 | Story | Read the case on one page | 5 | frontend-agent | US-011, US-012 |
| US-016 | Story | Top 5 evidence items linked to source | 3 | backend-agent | US-015, US-010 |
| US-017 | Story | Evidence for and against | 3 | frontend-agent | US-015, US-013 |
| US-018 | Story | Conflicting labels shown | 3 | backend-agent | US-015 |
| US-019 | Story | ASAS/SPARTAN criteria met or missing | 3 | frontend-agent | US-015, US-010 |
| US-020 | Story | Suggested workup with reasoning | 3 | backend-agent | US-015 |
| US-021 | Story | Simple patient list for clinicians | 3 | frontend-agent | US-001, US-012 |

## Sprint 4: Sprint 4

EPIC-003 Merged patient timeline

Capacity: 30 points · Committed: 12

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-006 | Story | See my records and claims in one timeline | 5 | frontend-agent | US-001, US-003, US-004 |
| US-008 | Story | Patient side never shows risk or a likely disease | 2 | frontend-agent | US-006 |
| US-007 | Story | Source tags on every timeline item | 2 | frontend-agent | US-006 |
| US-009 | Story | Clinician opens a timeline item from evidence | 3 | frontend-agent | US-006, US-016 |

## Sprint 5: Sprint 5

Non-functional requirements and validation

Capacity: 30 points · Committed: 10

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-022 | Story | Synthetic data only | 2 | security-agent | US-003 |
| US-025 | Story | No ordering, scheduling, billing or diagnosis | 2 | qa-agent | US-015, US-020 |
| US-024 | Story | Clinical codes marked as provisional | 2 | backend-agent | US-010 |
| US-023 | Story | US-only posture | 1 | security-agent | — |
| US-026 | Story | Demo access stays within the persona picker | 3 | security-agent | US-001 |

## Unscheduled

_Nothing unscheduled._
<!-- sdlc:auto:end sprints -->
