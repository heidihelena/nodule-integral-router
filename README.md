Nodule Integral Router is a research prototype for routing pulmonary nodule cases through explicit triggers, multi-axis decision burden scoring, and auditable review logic. It is not a diagnostic model, guideline engine, or malignancy predictor.

## Product shape

This repo starts with the deterministic core:

```text
case JSON -> trigger activation -> burden scores -> route decision -> audit report
```

The desktop stack is scaffolded around that core:

- Rust and Tauri 2 for the trusted local desktop boundary.
- Python for the research, scoring, validation, and simulation engine.
- TypeScript, React, and Vite for UI orchestration.
- SQLite for local app state.
- DuckDB and Parquet for later analytical tables and reproducible exchange.

## Safety boundary

The output is routing and audit support only. The engine must not output a diagnosis, malignancy probability, treatment instruction, or autonomous clinical recommendation.

Allowed route labels:

- `routine_follow_up`
- `manual_review`
- `specialist_review`
- `blocked_review`

## Quick start

Run the core directly:

```bash
PYTHONPATH=src python3 -m nodule_integral examples/part_solid_growth.json --markdown
```

Run tests:

```bash
PYTHONPATH=src pytest
```

With `uv`, the intended development loop is:

```bash
uv sync
uv run pytest
uv run ruff check .
uv run pyright
```

## Desktop scaffold

The Tauri/React scaffold requires Node `>=22.12.0`. This machine now uses Homebrew Node `26.4.0`. It still has no `cargo` binary on PATH, so the frontend can be built but the Tauri shell cannot be compiled here yet. Once Rust is installed:

```bash
npm install
npm run build
npm run tauri:dev
```

The Tauri command invokes `scripts/route_case_stdin.py`, which calls the Python core. This keeps the model logic in one place.

## Example input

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

## Example output

```json
{
  "active_triggers": ["part_solid_trigger", "growth_trigger", "smoking_trigger"],
  "clinical_risk_burden": 7,
  "evidence_confidence": 1.0,
  "exception_burden": 0,
  "route": "specialist_review",
  "audit_flags": [],
  "safety_boundary": "research_sandbox_not_diagnostic",
  "not_a_diagnosis": true
}
```
