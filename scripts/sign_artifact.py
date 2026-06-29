from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Dry-run artifact signing boundary.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("artifact", type=Path)
    args = parser.parse_args()

    if not args.artifact.exists():
        raise SystemExit(f"artifact not found: {args.artifact}")

    checksum = digest(args.artifact)
    if args.dry_run:
        print(f"sign dry-run: {args.artifact} sha256={checksum}")
        return 0

    raise SystemExit(
        "real signing is not configured; pass --dry-run or configure a signing identity"
    )


if __name__ == "__main__":
    raise SystemExit(main())
