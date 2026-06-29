from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS route_runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  case_json TEXT NOT NULL,
  result_json TEXT NOT NULL,
  route TEXT NOT NULL,
  safety_boundary TEXT NOT NULL
);
"""


def open_state_db(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute(SCHEMA)
    return conn


def save_route_run(
    conn: sqlite3.Connection,
    case_payload: dict[str, Any],
    result: dict[str, Any],
) -> int:
    cursor = conn.execute(
        """
        INSERT INTO route_runs (case_json, result_json, route, safety_boundary)
        VALUES (?, ?, ?, ?)
        """,
        (
            json.dumps(case_payload, sort_keys=True),
            json.dumps(result, sort_keys=True),
            result["route"],
            result["safety_boundary"],
        ),
    )
    conn.commit()
    row_id = cursor.lastrowid
    if row_id is None:
        raise RuntimeError("SQLite did not return a row id for the saved route run.")
    return row_id
