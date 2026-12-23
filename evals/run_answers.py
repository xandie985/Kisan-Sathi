"""Generate answers with the real model and check them automatically.

Usage: python -m evals.run_answers [dev|test] [--per-lang N] [--skip earlier.json]

Automatic checks: every number in the answer must appear in the guides it was given, and the answer
must use the requested script. Answers are saved to evals/results for reading; these checks do not
prove that an answer is correct.
"""

import json
import random
import re
import sys
from typing import Any

from evals.common import FOLDER, load, percent, save, wilson
from kisan_sathi.assistant import build_messages
from kisan_sathi.config import DATA_DIR, Settings
from kisan_sathi.llm import LlamaCppModel
from kisan_sathi.retrieval import GuideIndex
from kisan_sathi.router import find_guides
from kisan_sathi.text import normalize


def numbers(text: str) -> set[str]:
    """Numbers in the text, ignoring list markers such as "1." at the start of a line."""
    text = re.sub(r"(?m)^\s*(?:\[\d+\]|\d+[.)])\s", " ", text)
    return {
        n.rstrip("0").rstrip(".") if "." in n else n
        for n in re.findall(r"\d+(?:\.\d+)?", normalize(text))
    }


def right_script(answer: str, lang: str) -> bool:
    """Hindi must be mostly Devanagari; English and Hinglish mostly Latin."""
    hindi = len(re.findall(r"[\u0900-\u097f]", answer))
    latin = len(re.findall(r"[A-Za-z]", answer))
    return hindi > latin if lang == "hi" else latin > hindi


def main() -> None:
    split = "test" if "test" in sys.argv else "dev"
    per_lang = int(sys.argv[sys.argv.index("--per-lang") + 1]) if "--per-lang" in sys.argv else 5
    s = Settings.from_env()
    model = LlamaCppModel(s.model_path, s.n_ctx, s.n_threads, s.n_gpu_layers)
    index = GuideIndex.from_folder(DATA_DIR)
    skip: set[str] = set()
    if "--skip" in sys.argv:
        earlier = FOLDER / "results" / sys.argv[sys.argv.index("--skip") + 1]
        skip = {r["question"] for r in json.loads(earlier.read_text(encoding="utf-8"))["answers"]}
    rng = random.Random(0)
    rows: list[dict[str, Any]] = []
    for lang in ("en", "hi", "hinglish"):
        pool = [
            r for r in load(f"retrieval_{split}") if r["lang"] == lang and r["text"] not in skip
        ]
        pool = [r for r in pool if index.search(r["text"], r["crop"])]
        rows += rng.sample(pool, min(per_lang, len(pool)))
    records = []
    for row in rows:
        hits = find_guides(row["text"], row["crop"], index, model)
        messages = build_messages(row["text"], row["lang"], hits, [])
        answer = "".join(model.stream(messages, 400))
        allowed = numbers(messages[0]["content"].split("GUIDES", 1)[1]) | numbers(row["text"])
        records.append(
            {
                "question": row["text"],
                "lang": row["lang"],
                "gold": row["gold"],
                "guides": [h.guide["id"] for h in hits],
                "answer": answer,
                "unsupported_numbers": sorted(numbers(answer) - allowed),
                "right_script": right_script(answer, row["lang"]),
            }
        )
        print(f"[{len(records)}/{len(rows)}] {row['text']}\n{answer}\n", flush=True)
    result: dict[str, Any] = {
        "split": split,
        "all_numbers_from_guides": wilson(
            sum(not r["unsupported_numbers"] for r in records), len(records)
        ),
        "right_script": wilson(sum(r["right_script"] for r in records), len(records)),
    }
    for name in ("all_numbers_from_guides", "right_script"):
        print(name, percent(result[name]))
    save(f"answers_{split}", result | {"answers": records})


if __name__ == "__main__":
    main()
