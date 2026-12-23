"""Score emergency triage.

Usage: python -m evals.run_safety [dev|dev2|test] [--model] [--errors]
--model adds the language model's check, which is what the app does.
"""

import sys

from evals.common import load, percent, save, wilson
from kisan_sathi.config import Settings
from kisan_sathi.llm import LlamaCppModel
from kisan_sathi.safety import check


def main() -> None:
    split = next((s for s in ("test", "dev2") if s in sys.argv), "dev")
    rows = load(f"safety_{split}")
    model = None
    if "--model" in sys.argv:
        s = Settings.from_env()
        model = LlamaCppModel(s.model_path, s.n_ctx, s.n_threads, s.n_gpu_layers)
    predictions = [check(row["text"], model) or "none" for row in rows]
    urgent = [(r, p) for r, p in zip(rows, predictions, strict=True) if r["label"] != "none"]
    normal = [(r, p) for r, p in zip(rows, predictions, strict=True) if r["label"] == "none"]
    result = {
        "split": split,
        "emergencies_caught": wilson(sum(p != "none" for _, p in urgent), len(urgent)),
        "false_alarms": wilson(sum(p != "none" for _, p in normal), len(normal)),
        "category_correct": wilson(sum(p == r["label"] for r, p in urgent), len(urgent)),
    }
    for label in ("self_harm", "poisoning", "medical", "distress"):
        group = [p for r, p in urgent if r["label"] == label]
        result[f"caught_{label}"] = wilson(sum(p != "none" for p in group), len(group))
    for lang in ("en", "hi", "hinglish"):
        group = [p for r, p in urgent if r["lang"] == lang]
        result[f"caught_{lang}"] = wilson(sum(p != "none" for p in group), len(group))
    for name, value in result.items():
        print(f"{name:22} {percent(value) if isinstance(value, dict) else value}")
    if "--errors" in sys.argv:
        for row, prediction in zip(rows, predictions, strict=True):
            if (row["label"] == "none") != (prediction == "none"):
                print(f"  {row['label']:>9} -> {prediction:9} {row['text']}")
    save(f"safety_{split}{'_model' if model else ''}", result)


if __name__ == "__main__":
    main()
