"""Score ledger parsing.

rules: no model. llm: model labels every field, rules when its numbers fail the check.
hybrid: what the app does, rules first and the model only for gaps.

Usage: python -m evals.run_ledger [dev|test] [rules|llm|hybrid] [--errors]"""

import sys
import time
from datetime import date, timedelta
from typing import Any

from evals.common import load, percent, save, wilson
from kisan_sathi import ledger
from kisan_sathi.config import Settings
from kisan_sathi.llm import LlamaCppModel
from kisan_sathi.text import key, keys

TODAY = date(2026, 12, 23)


def expected_date(value: str) -> str:
    """Resolve the relative dates used in the labels."""
    days = {"today": 0, "yesterday": 1}
    return (TODAY - timedelta(days=days[value])).isoformat() if value in days else value


def overlaps(predicted: str | None, accepted: list[str] | None) -> bool:
    """True when the prediction shares a word (or its plural) with an accepted synonym."""
    if not accepted:
        return not predicted
    have = keys(predicted or "")
    want = [k for option in accepted for k in keys(option)]
    return any(h == w or (len(w) > 3 and h.startswith(w)) for h in have for w in want)


def score(entry: ledger.ParsedEntry, gold: dict[str, Any]) -> dict[str, bool]:
    """Compare one prediction with its label, field by field."""
    unit = entry.unit
    unit_ok = overlaps(unit, gold["unit_any"]) or (
        bool(unit) and unit in {ledger._UNITS.get(key(u)) for u in gold["unit_any"] or []}
    )
    result = {
        "amount": entry.amount == gold["amount"],
        "quantity": entry.quantity == gold["quantity"],
        "unit": unit_ok,
        "type": entry.type == gold["type"],
        "date": entry.date == expected_date(gold["date"]),
        "item": overlaps(entry.item, gold["item_any"]),
    }
    result["all_fields"] = all(result.values())
    result["money_correct"] = result["amount"] and result["type"]
    # A missing value is shown to the farmer as a question; a wrong one could slip through.
    wrong_amount = entry.amount is not None and not result["amount"]
    wrong_type = entry.type is not None and not result["type"]
    result["money_silently_wrong"] = wrong_amount or wrong_type
    return result


def main() -> None:
    split = "test" if "test" in sys.argv else "dev"
    method = next((m for m in ("llm", "hybrid") if m in sys.argv), "rules")
    model = None
    if method != "rules":
        s = Settings.from_env()
        model = LlamaCppModel(s.model_path, s.n_ctx, s.n_threads, s.n_gpu_layers)
    rows = load(f"ledger_{split}")
    scores, fallbacks, started = [], 0, time.perf_counter()
    for row in rows:
        entry = None
        if method == "llm" and model is not None:
            entry = ledger.parse_with_model(row["text"], TODAY, model)
        entry = entry or ledger.parse(row["text"], TODAY, model if method == "hybrid" else None)
        fallbacks += model is not None and entry.method == "rules"
        marks = score(entry, row["gold"])
        scores.append(marks)
        if "--errors" in sys.argv and not marks["all_fields"]:
            wrong = [f for f, ok in marks.items() if not ok]
            gold = {k: v for k, v in row["gold"].items() if not k.endswith("any")}
            print(f"  {row['text']}\n     {wrong} {entry} gold={gold}", flush=True)
    result: dict[str, Any] = {"split": split, "method": method}
    result |= {name: wilson(sum(s[name] for s in scores), len(scores)) for name in scores[0]}
    result["fell_back_to_rules"] = fallbacks
    result["seconds_per_item"] = round((time.perf_counter() - started) / len(rows), 3)
    for name, value in result.items():
        print(f"{name:20} {percent(value) if isinstance(value, dict) else value}")
    save(f"ledger_{split}_{method}", result)


if __name__ == "__main__":
    main()
