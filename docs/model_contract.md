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
- `trigger_details`
- `clinical_risk_burden`
- `evidence_confidence`
- `exception_burden`
- `route`
- `route_details`
- `audit_flags`
- `rationale`
- `ruleset_fingerprint`
- `missing_core_fields`
- `safety_boundary`
- `not_a_diagnosis`

Allowed routes are `routine_follow_up`, `manual_review`, `specialist_review`, and `blocked_review`.

`trigger_details` carries the short reason for each active trigger. `route_details`
carries the matched rule, deciding conditions, and burden threshold conditions
from the YAML rules. `ruleset_fingerprint` identifies the local rule files used
for the run; it is not a clinical guideline version.
