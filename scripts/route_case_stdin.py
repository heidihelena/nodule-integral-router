from __future__ import annotations

import json
import sys
from json import JSONDecodeError

from nodule_integral.report import evaluate_case
from nodule_integral.validation import CaseValidationError


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        result = evaluate_case(payload)
    except JSONDecodeError as error:
        print(f"error: invalid JSON: {error.msg}", file=sys.stderr)
        return 2
    except CaseValidationError as error:
        print("error: case validation failed", file=sys.stderr)
        for issue in error.issues:
            print(f"  - {issue.format()}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
