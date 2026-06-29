from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from nodule_integral.report import evaluate_case, format_markdown_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Route a structured pulmonary nodule case.")
    parser.add_argument("case_json", type=Path)
    parser.add_argument("--markdown", action="store_true", help="Print a short audit report.")
    parser.add_argument("--rules-dir", type=Path, default=None)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    with args.case_json.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    result = evaluate_case(payload, args.rules_dir)
    if args.markdown:
        print(format_markdown_report(result))
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
    return 0
