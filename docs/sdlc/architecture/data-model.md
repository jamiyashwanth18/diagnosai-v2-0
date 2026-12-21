# Data Model

<!-- sdlc:auto:start entities -->
### demo_persona

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | varchar(32) e.g. synth-hero-01, clin-patel | True | — | False |
| display_name | varchar(80) | False | — | False |
| role | enum(patient, clinician) | False | — | False |
| clinician_title | varchar(80) e.g. PCP, Rheumatologist | False | — | True |
| status | enum(available, unavailable) | False | — | False |
| unavailable_reason | text | False | — | True |

### session

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| token_hash | char(64) sha-256 of opaque token | True | — | False |
| persona_id | varchar(32) | False | demo_persona.id | False |
| created_at | timestamptz | False | — | False |
| expires_at | timestamptz | False | — | False |
| revoked_at | timestamptz | False | — | True |

### patient

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| persona_id | varchar(32) unique | False | demo_persona.id | False |
| birth_date | date | False | — | True |
| sex | varchar(16) | False | — | True |
| is_synthetic | boolean check (is_synthetic = true) | False | — | False |
| loaded_at | timestamptz | False | — | False |

### fhir_bundle

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patient.id | False |
| source_file | varchar(255) | False | — | False |
| raw | jsonb | False | — | False |

### fhir_resource

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| bundle_id | uuid | False | fhir_bundle.id | False |
| patient_id | uuid | False | patient.id | False |
| resource_type | varchar(64) | False | — | False |
| fhir_id | varchar(128) | False | — | False |
| effective_date | date | False | — | True |
| evidence_eligible | boolean (false for unused resource types) | False | — | False |
| raw | jsonb | False | — | False |

### claim_line

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patient.id | False |
| source_file | varchar(255) | False | — | False |
| row_number | int | False | — | False |
| service_date | date | False | — | False |
| provider | varchar(255) | False | — | True |
| diagnosis_code | varchar(16) | False | — | True |
| claim_type | enum(professional, pharmacy, institutional, other) | False | — | False |
| raw | jsonb | False | — | False |

### load_run

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| persona_id | varchar(32) | False | demo_persona.id | False |
| status | enum(loaded, rejected, missing) | False | — | False |
| messages | jsonb (errors, skipped claim row numbers) | False | — | False |
| ran_at | timestamptz | False | — | False |

### timeline_item

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patient.id | False |
| source_tag | enum(record, insurance_claim, you_told_us) exactly one | False | — | False |
| fhir_resource_id | uuid | False | fhir_resource.id | True |
| claim_line_id | uuid | False | claim_line.id | True |
| item_date | date | False | — | False |
| description | varchar(500) | False | — | False |
| provider | varchar(255) | False | — | True |

### extracted_finding

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| fhir_resource_id | uuid | False | fhir_resource.id | False |
| finding_code | varchar(64) e.g. sclerosis_iliac_only, no_erosions | False | — | False |
| negated | boolean | False | — | False |
| text_span | text | False | — | False |
| rule_id | varchar(64) | False | — | False |

### assessment

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patient.id | False |
| condition_pack | varchar(32) axspa | False | — | False |
| pack_version | varchar(32) | False | — | False |
| input_hash | char(64) | False | — | False |
| tier | enum(high, moderate, low, insufficient_history) | False | — | False |
| one_line_reason | varchar(300) | False | — | False |
| history_months | int | False | — | False |
| spartan_points | numeric(4,1) | False | — | True |
| alternative_pattern | varchar(200) | False | — | True |
| what_we_need | jsonb | False | — | True |
| summary_notes | jsonb (e.g. HLA-B27 negative does not rule out) | False | — | True |
| computed_at | timestamptz | False | — | False |

### criterion_result

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| assessment_id | uuid | False | assessment.id | False |
| framework | enum(asas, spartan) | False | — | False |
| criterion_code | varchar(64) | False | — | False |
| status | enum(met, not_met, missing_data) | False | — | False |
| points | numeric(3,1) | False | — | True |
| source_timeline_item_id | uuid | False | timeline_item.id | True |

### evidence_item

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| assessment_id | uuid | False | assessment.id | False |
| direction | enum(for, against) | False | — | False |
| rank | int | False | — | False |
| weight | numeric(5,2) | False | — | False |
| label | varchar(300) | False | — | False |
| timeline_item_id | uuid not null (NFR-005) | False | timeline_item.id | False |

### conflicting_label

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| assessment_id | uuid | False | assessment.id | False |
| label | varchar(120) | False | — | False |
| explanation | text | False | — | False |
| timeline_item_id | uuid | False | timeline_item.id | False |

### workup_suggestion

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| assessment_id | uuid | False | assessment.id | False |
| position | int | False | — | False |
| item | varchar(120) | False | — | False |
| reason | text | False | — | False |

### audit_event

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | bigserial | True | — | False |
| persona_id | varchar(32) | False | demo_persona.id | True |
| action | varchar(64) e.g. session_create, timeline_view, case_view, access_denied | False | — | False |
| patient_id | uuid | False | patient.id | True |
| occurred_at | timestamptz | False | — | False |
<!-- sdlc:auto:end entities -->

<!-- sdlc:auto:start relationships -->
| Source | Target | Type |
|---|---|---|
| demo_persona | session | one-to-many |
| demo_persona | patient | one-to-one |
| demo_persona | load_run | one-to-many |
| patient | fhir_bundle | one-to-many |
| fhir_bundle | fhir_resource | one-to-many |
| patient | claim_line | one-to-many |
| patient | timeline_item | one-to-many |
| fhir_resource | timeline_item | one-to-many |
| claim_line | timeline_item | one-to-one |
| fhir_resource | extracted_finding | one-to-many |
| patient | assessment | one-to-many |
| assessment | criterion_result | one-to-many |
| assessment | evidence_item | one-to-many |
| assessment | conflicting_label | one-to-many |
| assessment | workup_suggestion | one-to-many |
| timeline_item | evidence_item | one-to-many |
| demo_persona | audit_event | one-to-many |
<!-- sdlc:auto:end relationships -->

<!-- sdlc:auto:start er-diagram -->
```mermaid
erDiagram
  demo_persona {
    varchar_32__e_g__synth_hero_01__clin_patel id PK
    varchar_80_ display_name
    enum_patient__clinician_ role
    varchar_80__e_g__PCP__Rheumatologist clinician_title
    enum_available__unavailable_ status
    text unavailable_reason
  }
  session {
    char_64__sha_256_of_opaque_token token_hash PK
    varchar_32_ persona_id FK
    timestamptz created_at
    timestamptz expires_at
    timestamptz revoked_at
  }
  patient {
    uuid id PK
    varchar_32__unique persona_id FK
    date birth_date
    varchar_16_ sex
    boolean_check__is_synthetic___true_ is_synthetic
    timestamptz loaded_at
  }
  fhir_bundle {
    uuid id PK
    uuid patient_id FK
    varchar_255_ source_file
    jsonb raw
  }
  fhir_resource {
    uuid id PK
    uuid bundle_id FK
    uuid patient_id FK
    varchar_64_ resource_type
    varchar_128_ fhir_id
    date effective_date
    boolean__false_for_unused_resource_types_ evidence_eligible
    jsonb raw
  }
  claim_line {
    uuid id PK
    uuid patient_id FK
    varchar_255_ source_file
    int row_number
    date service_date
    varchar_255_ provider
    varchar_16_ diagnosis_code
    enum_professional__pharmacy__institutional__other_ claim_type
    jsonb raw
  }
  load_run {
    uuid id PK
    varchar_32_ persona_id FK
    enum_loaded__rejected__missing_ status
    jsonb__errors__skipped_claim_row_numbers_ messages
    timestamptz ran_at
  }
  timeline_item {
    uuid id PK
    uuid patient_id FK
    enum_record__insurance_claim__you_told_us__exactly_one source_tag
    uuid fhir_resource_id FK
    uuid claim_line_id FK
    date item_date
    varchar_500_ description
    varchar_255_ provider
  }
  extracted_finding {
    uuid id PK
    uuid fhir_resource_id FK
    varchar_64__e_g__sclerosis_iliac_only__no_erosions finding_code
    boolean negated
    text text_span
    varchar_64_ rule_id
  }
  assessment {
    uuid id PK
    uuid patient_id FK
    varchar_32__axspa condition_pack
    varchar_32_ pack_version
    char_64_ input_hash
    enum_high__moderate__low__insufficient_history_ tier
    varchar_300_ one_line_reason
    int history_months
    numeric_4_1_ spartan_points
    varchar_200_ alternative_pattern
    jsonb what_we_need
    jsonb__e_g__HLA_B27_negative_does_not_rule_out_ summary_notes
    timestamptz computed_at
  }
  criterion_result {
    uuid id PK
    uuid assessment_id FK
    enum_asas__spartan_ framework
    varchar_64_ criterion_code
    enum_met__not_met__missing_data_ status
    numeric_3_1_ points
    uuid source_timeline_item_id FK
  }
  evidence_item {
    uuid id PK
    uuid assessment_id FK
    enum_for__against_ direction
    int rank
    numeric_5_2_ weight
    varchar_300_ label
    uuid_not_null__NFR_005_ timeline_item_id FK
  }
  conflicting_label {
    uuid id PK
    uuid assessment_id FK
    varchar_120_ label
    text explanation
    uuid timeline_item_id FK
  }
  workup_suggestion {
    uuid id PK
    uuid assessment_id FK
    int position
    varchar_120_ item
    text reason
  }
  audit_event {
    bigserial id PK
    varchar_32_ persona_id FK
    varchar_64__e_g__session_create__timeline_view__case_view__access_denied action
    uuid patient_id FK
    timestamptz occurred_at
  }
  demo_persona ||--o{ session : "one-to-many"
  demo_persona ||--|| patient : "one-to-one"
  demo_persona ||--o{ load_run : "one-to-many"
  patient ||--o{ fhir_bundle : "one-to-many"
  fhir_bundle ||--o{ fhir_resource : "one-to-many"
  patient ||--o{ claim_line : "one-to-many"
  patient ||--o{ timeline_item : "one-to-many"
  fhir_resource ||--o{ timeline_item : "one-to-many"
  claim_line ||--|| timeline_item : "one-to-one"
  fhir_resource ||--o{ extracted_finding : "one-to-many"
  patient ||--o{ assessment : "one-to-many"
  assessment ||--o{ criterion_result : "one-to-many"
  assessment ||--o{ evidence_item : "one-to-many"
  assessment ||--o{ conflicting_label : "one-to-many"
  assessment ||--o{ workup_suggestion : "one-to-many"
  timeline_item ||--o{ evidence_item : "one-to-many"
  demo_persona ||--o{ audit_event : "one-to-many"
```
<!-- sdlc:auto:end er-diagram -->
