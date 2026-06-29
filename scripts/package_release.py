from __future__ import annotations

import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUT = DIST / "nodule-integral-router-source.tar.gz"

EXCLUDED_PARTS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "dist",
    "node_modules",
    "target",
}


def include(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    if any(part in EXCLUDED_PARTS for part in rel.parts):
        return False
    return path.suffix not in {".pyc", ".pyo"}


def main() -> int:
    DIST.mkdir(exist_ok=True)
    if OUT.exists():
        OUT.unlink()
    with tarfile.open(OUT, "w:gz") as archive:
        for path in sorted(ROOT.rglob("*")):
            if path == OUT or not include(path):
                continue
            arcname = Path("nodule-integral-router") / path.relative_to(ROOT)
            archive.add(path, arcname=arcname)
    print(OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
