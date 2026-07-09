from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from json import JSONDecodeError
from pathlib import Path

from nodule_integral.report import evaluate_case, format_markdown_report
from nodule_integral.validation import CaseValidationError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Route a structured pulmonary nodule case.")
    parser.add_argument("case_json", type=Path)
    parser.add_argument("--json", action="store_true", help="Print JSON output explicitly.")
    parser.add_argument("--markdown", action="store_true", help="Print a short audit report.")
    parser.add_argument(
        "--explain", action="store_true", help="Include explanation details in JSON output."
    )
    parser.add_argument("--rules-dir", type=Path, default=None)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        with args.case_json.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        result = evaluate_case(payload, args.rules_dir)
    except FileNotFoundError:
        print(f"error: input file not found: {args.case_json}", file=sys.stderr)
        return 2
    except JSONDecodeError as error:
        print(f"error: invalid JSON in {args.case_json}: {error.msg}", file=sys.stderr)
        return 2
    except CaseValidationError as error:
        print("error: case validation failed", file=sys.stderr)
        for issue in error.issues:
            print(f"  - {issue.format()}", file=sys.stderr)
        return 2

    if args.markdown:
        print(format_markdown_report(result))
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
    return 0
