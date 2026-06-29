from __future__ import annotations

import json
import sys

from nodule_integral.report import evaluate_case


def main() -> int:
    payload = json.load(sys.stdin)
    result = evaluate_case(payload)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
