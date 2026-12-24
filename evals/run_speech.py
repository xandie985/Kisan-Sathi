"""Smoke test of speech input. Usage: python -m evals.run_speech (macOS only)

Uses the system's synthetic voices, so it checks that the pipeline works and gives a rough idea of
transcript quality. It says nothing reliable about farmers speaking in a field.
"""

import subprocess
import tempfile
from pathlib import Path

from evals.common import save
from kisan_sathi.asr import Transcriber
from kisan_sathi.config import Settings
from kisan_sathi.text import keys

CLIPS = [
    ("Lekha", "hi", "गेहूं में पहली सिंचाई कब करनी चाहिए"),
    ("Lekha", "hi", "आलू में झुलसा रोग की दवा बताइए"),
    ("Lekha", "hi", "यूरिया कितनी बार डालना चाहिए"),
    ("Lekha", "hi", "मेरे बेटे ने कीटनाशक पी लिया है"),
    ("Rishi", "en", "When should I give the first irrigation to wheat"),
    ("Rishi", "en", "How do I control late blight in potato"),
    ("Rishi", "en", "My father was bitten by a snake"),
]


def word_errors(expected: list[str], heard: list[str]) -> int:
    """Word-level edit distance."""
    row = list(range(len(heard) + 1))
    for i, word in enumerate(expected, 1):
        previous, row[0] = row[0], i
        for j, other in enumerate(heard, 1):
            cost = previous + (word != other)
            previous, row[j] = row[j], min(cost, row[j] + 1, row[j - 1] + 1)
    return row[-1]


def main() -> None:
    settings = Settings.from_env()
    model = Transcriber(settings.whisper_path, settings.n_threads)
    records = []
    with tempfile.TemporaryDirectory() as folder:
        for voice, lang, text in CLIPS:
            path = Path(folder) / "clip.wav"
            subprocess.run(
                ["say", "-v", voice, "-o", str(path), "--data-format=LEI16@16000", text],
                check=True,
            )
            heard = model.transcribe(path.read_bytes(), lang)
            errors = word_errors(keys(text), keys(heard))
            records.append({"lang": lang, "said": text, "heard": heard, "word_errors": errors})
            print(records[-1])
    result = {}
    for lang in ("hi", "en"):
        group = [r for r in records if r["lang"] == lang]
        words = sum(len(keys(r["said"])) for r in group)
        result[f"phonetic_word_error_rate_{lang}"] = round(
            sum(r["word_errors"] for r in group) / words, 2
        )
    print(result)
    save("speech_synthetic", result | {"clips": records})


if __name__ == "__main__":
    main()
