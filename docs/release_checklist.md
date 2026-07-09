# Release Checklist

Do not publish a release unless all items are complete.

- `uv sync`
- `uv run pytest`
- `uv run ruff check .`
- `uv run pyright`
- `npm install`
- `npm run test`
- `npm run build`
- `cargo test`
- `just eval-strict`
- README safety language reviewed.
- `docs/rulebook.md` reviewed.
- `docs/validation.md` reviewed.
- No output includes diagnosis, malignancy probability, treatment instruction, or guideline compliance claim.
- No new route labels were introduced.
- Release notes describe this as a research sandbox.

Do not publish to PyPI until tests, typing, docs, and safety language pass.
