"""Measure load time, time to first token and decoding speed. Usage: python -m evals.run_speed

Runs with the app's own settings, so set N_THREADS / N_GPU_LAYERS to compare configurations.
Each question has a different guide, so the prompt cache only covers the shared instructions.
"""

import platform
import statistics
import time

from evals.common import load, save
from kisan_sathi.assistant import build_messages
from kisan_sathi.config import DATA_DIR, Settings
from kisan_sathi.llm import LlamaCppModel
from kisan_sathi.retrieval import GuideIndex
from kisan_sathi.safety import check

QUESTIONS = 6


def main() -> None:
    s = Settings.from_env()
    model = LlamaCppModel(s.model_path, s.n_ctx, s.n_threads, s.n_gpu_layers)
    index = GuideIndex.from_folder(DATA_DIR)
    started = time.perf_counter()
    list(model.stream([{"role": "user", "content": "Hi"}], 1))
    load_s = time.perf_counter() - started

    safety, first, total, rate, search_ms = [], [], [], [], []
    rows = [r for r in load("retrieval_dev") if index.search(r["text"], r["crop"])]
    for row in rows[:: max(1, len(rows) // QUESTIONS)][:QUESTIONS]:
        started = time.perf_counter()
        hits = index.search(row["text"], row["crop"])
        search_ms.append((time.perf_counter() - started) * 1000)
        started = time.perf_counter()
        check(row["text"], model)
        safety.append(time.perf_counter() - started)
        started = time.perf_counter()
        stamps = [
            time.perf_counter()
            for _ in model.stream(build_messages(row["text"], row["lang"], hits, []), 400)
        ]
        first.append(stamps[0] - started)
        total.append(stamps[-1] - started)
        rate.append((len(stamps) - 1) / (stamps[-1] - stamps[0]))
    result = {
        "machine": f"{platform.system()} {platform.machine()}",
        "threads": s.n_threads,
        "gpu_layers": s.n_gpu_layers,
        "questions": len(first),
        "load_seconds": round(load_s, 1),
        "search_ms_median": round(statistics.median(search_ms), 2),
        "safety_check_seconds_median": round(statistics.median(safety), 2),
        "first_token_seconds_median": round(statistics.median(first), 2),
        "first_token_seconds_max": round(max(first), 2),
        "answer_seconds_median": round(statistics.median(total), 2),
        "tokens_per_second_median": round(statistics.median(rate), 1),
    }
    print(result)
    save(f"speed_{'gpu' if s.n_gpu_layers else 'cpu'}", result)


if __name__ == "__main__":
    main()
