# Validation Notes

This project has software validation for deterministic routing behavior. It does
not have clinical validation.

## What Is Checked

- JSON input is an object.
- Required core fields are present unless explicitly declared in `missing_fields`.
- Categorical values are inside the configured sandbox vocabulary.
- Numeric values are inside configured sandbox ranges.
- Integer-only fields reject fractional values.
- Part-solid cases require a solid-component measurement unless that missing
  evidence is declared explicitly.
- Solid-component size cannot exceed total nodule size.
- CLI invalid JSON and validation failures return nonzero exit codes.
- Route labels stay inside the four allowed labels.
- Safety fields stay present in successful outputs.
- Example cases match expected routes and audit flags.
- Default rules produce deterministic output.
- Strict eval probes pass.

## What Is Not Validated

- No validation against patient outcomes.
- No validation against a radiology registry.
- No external calibration.
- No malignancy probability estimation.
- No clinical guideline conformance claim.
- No free-text radiology extraction.
- No DICOM/image analysis.
- No treatment selection.
- No replacement for specialist, MDT, or local clinical review.

## Practical Interpretation

Passing tests mean the sandbox is explicit, deterministic, and auditable. Passing
tests do not mean the routing logic is clinically correct.
