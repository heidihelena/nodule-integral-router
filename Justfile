set dotenv-load := false

python := "python3"

default:
    just --list

setup:
    uv sync
    npm install
    cargo fetch

test:
    uv run pytest
    npm run test
    cargo test

lint:
    uv run ruff check .

format:
    uv run ruff format .

typecheck:
    uv run pyright
    npm run test
    cargo check

eval:
    PYTHONPATH=src uv run python evals/run_evals.py

eval-strict:
    PYTHONPATH=src uv run python evals/run_evals.py --strict

run:
    PYTHONPATH=src uv run python -m nodule_integral examples/part_solid_growth.json --markdown

build:
    npm run build
    cargo build

package:
    npm run build
    cargo build --release
    {{python}} scripts/package_release.py

sign:
    {{python}} scripts/sign_artifact.py --dry-run dist/nodule-integral-router-source.tar.gz

release-dry-run:
    just lint
    just typecheck
    just test
    just build
    just package
    just sign
