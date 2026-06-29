# Model Contract

## Intended use

This project routes structured pulmonary nodule case data through explicit trigger rules, three-axis burden scoring, and audit flags for research and pathway-governance discussion.

## Non-goals

- No diagnosis.
- No malignancy probability.
- No treatment instruction.
- No autonomous clinical recommendation.
- No full guideline implementation.

## Input contract

The v1 input is structured JSON. Free-text radiology parsing is out of scope.

Core fields:

- `age`
- `nodule_size_mm`
- `nodule_type`
- `growth_status`
- `prior_imaging_available`
- `ct_quality`

Optional fields may add burden or exception context, but the engine must not invent them.

## Output contract

The v1 output contains:

- `active_triggers`
- `clinical_risk_burden`
- `evidence_confidence`
- `exception_burden`
- `route`
- `audit_flags`
- `rationale`
- `safety_boundary`
- `not_a_diagnosis`

Allowed routes are `routine_follow_up`, `manual_review`, `specialist_review`, and `blocked_review`.

