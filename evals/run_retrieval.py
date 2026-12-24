"""Score guide search.

Usage: python -m evals.run_retrieval [dev|dev_short|test|short] [--model] [--errors] [--sweep]
       [--threshold X]
--model adds the language model's pick for unsure questions, which is what the app does.
"""

import sys
from typing import Any

from evals.common import load, percent, save, wilson
from kisan_sathi.config import DATA_DIR, Settings
from kisan_sathi.llm import ChatModel, LlamaCppModel
from kisan_sathi.retrieval import GuideIndex, Thresholds
from kisan_sathi.router import find_guides, is_clear


def evaluate(
    index: GuideIndex, rows: list[dict[str, Any]], model: ChatModel | None = None
) -> dict[str, Any]:
    """Measure ranking on answerable questions, and the full decision including abstention."""
    known = [r for r in rows if r["gold"]]
    unknown = [r for r in rows if not r["gold"]]
    result: dict[str, Any] = {}
    ranked = [[h.guide["id"] for h in index.rank(r["text"], r["crop"])] for r in known]
    for k in (1, 3, 5):
        hits = sum(
            bool(set(ids[:k]) & set(r["gold"])) for ids, r in zip(ranked, known, strict=True)
        )
        result[f"hit@{k}"] = wilson(hits, len(known))
    found = {
        r["id"]: [h.guide["id"] for h in find_guides(r["text"], r["crop"], index, model)]
        for r in rows
    }
    unsure = sum(not is_clear(index.search(r["text"], r["crop"])) for r in rows)
    result["search_unsure"] = wilson(unsure, len(rows))
    right = [r for r in known if set(found[r["id"]]) & set(r["gold"])]
    result["answered_with_right_guide"] = wilson(len(right), len(known))
    result["wrongly_abstained"] = wilson(sum(not found[r["id"]] for r in known), len(known))
    result["correctly_abstained"] = wilson(sum(not found[r["id"]] for r in unknown), len(unknown))
    for lang in ("en", "hi", "hinglish"):
        group = [r for r in known if r["lang"] == lang]
        hits = sum(bool(set(found[r["id"]]) & set(r["gold"])) for r in group)
        result[f"right_guide_{lang}"] = wilson(hits, len(group))
    return result


def main() -> None:
    split = next((s for s in ("test", "short", "dev_short") if s in sys.argv), "dev")
    rows = load(f"retrieval_{split}")
    index = GuideIndex.from_folder(DATA_DIR)
    if "--threshold" in sys.argv:
        value = float(sys.argv[sys.argv.index("--threshold") + 1])
        index.thresholds = Thresholds(min_coverage=value)
    if "--sweep" in sys.argv:
        for step in range(10, 65, 5):
            index.thresholds = Thresholds(min_coverage=step / 100)
            r = evaluate(index, rows)
            values = [r[k]["rate"] for k in ("answered_with_right_guide", "correctly_abstained")]
            print(f"{step / 100:.2f}: right guide {values[0]:.2f}, abstain {values[1]:.2f}")
        return
    model = None
    if "--model" in sys.argv:
        s = Settings.from_env()
        model = LlamaCppModel(s.model_path, s.n_ctx, s.n_threads, s.n_gpu_layers)
    result = evaluate(index, rows, model)
    for name, value in result.items():
        print(f"{name:28} {percent(value)}")
    if "--errors" in sys.argv:
        for r in rows:
            got = [
                (h.guide["id"], round(h.coverage, 2)) for h in index.rank(r["text"], r["crop"])[:3]
            ]
            chosen = {h.guide["id"] for h in find_guides(r["text"], r["crop"], index, model)}
            if bool(chosen) != bool(r["gold"]) or (r["gold"] and not chosen & set(r["gold"])):
                print(f"  {r['gold']} <- {r['text']}\n      {got} used={sorted(chosen)}")
    save(f"retrieval_{split}{'_model' if model else ''}", {"split": split, **result})


if __name__ == "__main__":
    main()
