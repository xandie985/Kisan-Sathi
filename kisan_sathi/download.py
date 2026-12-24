"""Download the model weights once, from pinned revisions, and verify their checksums.

Usage: python -m kisan_sathi.download
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

from kisan_sathi.config import Settings

HF = "https://huggingface.co"
FILES = {
    "google_gemma-4-E2B-it-Q4_K_M.gguf": (
        f"{HF}/bartowski/google_gemma-4-E2B-it-GGUF/resolve/"
        "81012ba3538e061d5ee003f11f25335b17f82e2d/google_gemma-4-E2B-it-Q4_K_M.gguf",
        "923c4c86177d2ee173a7f5b4fa3d0ac65f5962ab15e6d6a5bc250aec4fd7bf7e",
    ),
    "ggml-tiny.bin": (
        f"{HF}/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin",
        "be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21",
    ),
}


def sha256(path: Path) -> str:
    """Hash a file without reading it into memory at once."""
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def fetch(url: str, target: Path, expected: str) -> None:
    """Download to a temporary name, verify, then move into place."""
    partial = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(url) as response, partial.open("wb") as out:
        total = int(response.headers.get("Content-Length", 0))
        done = 0
        while block := response.read(1 << 20):
            out.write(block)
            done += len(block)
            print(f"\r{target.name}: {done >> 20} / {total >> 20} MB", end="", flush=True)
    print()
    if sha256(partial) != expected:
        partial.unlink()
        raise SystemExit(f"Checksum mismatch for {target.name}; the file was removed.")
    partial.replace(target)


def main() -> None:
    """Fetch every missing file."""
    folder = Settings.from_env().model_path.parent
    folder.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in FILES.items():
        target = folder / name
        if target.exists():
            print(f"{name}: already present")
        else:
            fetch(url, target, expected)
    print("Done. The app now runs without a network connection.")


if __name__ == "__main__":
    sys.exit(main())
