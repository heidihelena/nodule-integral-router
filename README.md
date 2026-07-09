Nodule Integral Router is a research prototype for routing pulmonary nodule cases through explicit triggers, multi-axis decision burden scoring, and auditable review logic. It is not a diagnostic model, guideline engine, or malignancy predictor.

## Pipeline

```text
case JSON -> trigger activation -> burden scores -> route decision -> audit report
```

The deterministic core lives in Python. The desktop shell uses Tauri 2, React,
TypeScript, and Vite, with Rust acting as the local boundary that calls the
Python router.

## Safety Boundary

The output is routing and audit support only. The engine must not output:

- diagnosis
- malignancy probability
- treatment instruction
- autonomous clinical recommendation
- clinical guideline compliance claim

Allowed route labels:

- `routine_follow_up`
- `manual_review`
- `specialist_review`
- `blocked_review`

Every successful output must include:

- `safety_boundary: "research_sandbox_not_diagnostic"`
- `not_a_diagnosis: true`

## Install

Python dependencies:

```bash
uv sync
```

Frontend dependencies:

```bash
npm install
```

The frontend package accepts Node `^20.19.0 || >=22.12.0`.

## CLI Usage

JSON output is the default:

```bash
uv run nodule-integral examples/part_solid_growth.json
```

Explicit JSON mode:

```bash
uv run nodule-integral-router --json examples/part_solid_growth.json
```

Short Markdown audit report:

```bash
uv run nodule-integral examples/part_solid_growth.json --markdown
```

Invalid JSON and schema validation failures return a nonzero exit code and print
clear errors to stderr.

## UI Usage

Build the React/Vite UI:

```bash
npm run build
```

Run the Tauri desktop shell during development:

```bash
npm run tauri:dev
```

The UI displays the input summary, active triggers, burden axes, route, audit
flags, route details, safety boundary, and raw audit JSON. It does not display
diagnostic language, malignancy probability, or treatment advice.

## Example Input

```json
{
  "age": 67,
  "sex": "female",
  "smoking_status": "former",
  "pack_years": 35,
  "prior_cancer": false,
  "immunosuppression": false,
  "nodule_size_mm": 8,
  "nodule_type": "part_solid",
  "solid_component_mm": 4,
  "location": "right_upper_lobe",
  "growth_status": "new",
  "prior_imaging_available": true,
  "ct_quality": "adequate",
  "morphology": ["part_solid"],
  "missing_fields": []
}
```

## Example Output

```json
{
  "active_triggers": ["size_trigger", "subsolid_trigger", "part_solid_trigger", "growth_trigger", "upper_lobe_trigger", "smoking_trigger"],
  "audit_flags": [],
  "clinical_risk_burden": 7,
  "evidence_confidence": 1.0,
  "exception_burden": 0,
  "model_version": "0.1.0",
  "not_a_diagnosis": true,
  "route": "specialist_review",
  "route_details": {
    "matched_rule": "specialist_review",
    "deciding_thresholds": [{"metric": "clinical_risk_burden", "op": ">=", "value": 4}],
    "route_thresholds": [
      {"metric": "clinical_risk_burden", "op": ">=", "value": 4},
      {"metric": "exception_burden", "op": ">=", "value": 3}
    ]
  },
  "ruleset_fingerprint": {
    "algorithm": "sha256",
    "value": "..."
  },
  "safety_boundary": "research_sandbox_not_diagnostic",
  "trigger_details": [
    {
      "name": "part_solid_trigger",
      "reason": "Part-solid morphology activates a higher-caution regime."
    }
  ]
}
```

## Development Commands

```bash
just setup
just test
just lint
just typecheck
just run
just build
just package
just sign
just release-dry-run
```

Direct quality gates:

```bash
uv run pytest
uv run ruff check .
uv run pyright
npm run test
npm run build
cargo test
```

Router evals:

```bash
just eval
just eval-strict
```

## Rule And Validation Docs

- [Rulebook](docs/rulebook.md)
- [Validation Notes](docs/validation.md)
- [Safety Boundaries](docs/safety_boundaries.md)
- [Release Checklist](docs/release_checklist.md)
