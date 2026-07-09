# Rulebook

This rulebook describes the prototype routing logic in this repository. It is
not a clinical guideline reproduction, diagnostic model, malignancy predictor, or
treatment pathway.

## Rule Files

- `rules/schema.yaml` defines the structured JSON input contract.
- `rules/triggers.yaml` defines trigger activation.
- `rules/scoring.yaml` defines three burden axes.
- `rules/routing.yaml` defines route selection.

The Python core loads these YAML files at runtime and includes a SHA-256
`ruleset_fingerprint` in every successful output.

## Triggers

Triggers identify which routing regime is active. A trigger does not equal
malignancy and does not produce a diagnosis.

Current trigger families:

- size
- subsolid or part-solid morphology
- new or growing status
- upper-lobe location
- smoking exposure threshold
- multiple nodules
- prior cancer
- immunosuppression
- missing prior imaging
- poor CT quality
- discordant report data

Each active trigger is returned both as a name in `active_triggers` and as a
reason-bearing object in `trigger_details`.

## Burden Axes

The router uses three axes instead of one risk score:

- `clinical_risk_burden`: deterministic burden points from configured rules.
- `evidence_confidence`: deterministic evidence completeness weight from configured rules.
- `exception_burden`: deterministic exception points from configured rules.

These values are review-routing features only. They are not probabilities and
are not externally validated clinical scores.

## Route Logic

Allowed route labels:

- `blocked_review`
- `specialist_review`
- `manual_review`
- `routine_follow_up`

Routing is evaluated in YAML order. The first matching route wins. Output
`route_details` includes:

- `matched_rule`
- `rationale`
- `route_conditions`
- `deciding_conditions`
- `deciding_thresholds`
- `route_thresholds`

`deciding_conditions` are the conditions that matched the selected route.
`route_thresholds` lists the metric thresholds configured for the selected
route, even when a trigger condition was the deciding match.

## Audit Flags

Audit flags make uncertainty and exceptions explicit. Current flags include:

- `missing_core_fields:<fields>`
- `missing_field:<field>`
- `missing_evidence:prior_imaging`
- `missing_evidence:ct_quality`
- `evidence_confidence_below_block_threshold`
- `unknown_growth_status`
- `missing_solid_component_mm`
- `multiple_nodules`
- `prior_cancer`
- `immunosuppression`
- `missing_prior_imaging`
- `poor_image_quality`
- `discordant_report`

Flags are meant to support review and testing. They are not treatment
instructions.
