from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
GOLDEN_PATH = ROOT / "data" / "eval" / "golden_questions.jsonl"


def load_golden_set(dataset: str = "mini", limit: int | None = None) -> list[dict]:
    rows: list[dict] = []
    if GOLDEN_PATH.exists():
        with GOLDEN_PATH.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    rows.append(json.loads(line))
    if dataset == "mini":
        rows = rows[:10]
    if limit is not None:
        rows = rows[:limit]
    return rows
