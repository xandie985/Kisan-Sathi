"""Shared helpers for the evaluation scripts."""

import json
import math
from pathlib import Path
from typing import Any

FOLDER = Path(__file__).resolve().parent


def load(name: str) -> list[dict[str, Any]]:
    """Read evals/data/<name>.jsonl."""
    lines = (FOLDER / "data" / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def wilson(hits: int, total: int) -> dict[str, float]:
    """Proportion with a 95% Wilson interval, which stays sensible for small samples."""
    if total == 0:
        return {"hits": 0, "total": 0, "rate": 0.0, "low": 0.0, "high": 0.0}
    z = 1.96
    rate = hits / total
    centre = rate + z * z / (2 * total)
    spread = z * math.sqrt(rate * (1 - rate) / total + z * z / (4 * total * total))
    scale = 1 + z * z / total
    return {
        "hits": hits,
        "total": total,
        "rate": round(rate, 4),
        "low": round(max(0.0, centre - spread) / scale, 4),
        "high": round((centre + spread) / scale, 4),
    }


def percent(value: dict[str, float]) -> str:
    """Format a wilson() result, e.g. `93% (56/60, 95% CI 84-97)`."""
    return (
        f"{value['rate']:.0%} ({value['hits']}/{value['total']}, "
        f"95% CI {value['low'] * 100:.0f}-{value['high'] * 100:.0f})"
    )


def save(name: str, result: dict[str, Any]) -> None:
    """Write evals/results/<name>.json."""
    folder = FOLDER / "results"
    folder.mkdir(exist_ok=True)
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (folder / f"{name}.json").write_text(text, encoding="utf-8")
