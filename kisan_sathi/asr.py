"""Offline speech-to-text with whisper.cpp."""

import io
import tempfile
import threading
import wave
from pathlib import Path
from typing import Any


class ASRUnavailable(RuntimeError):
    """The speech model is missing or failed."""


class BadAudio(ValueError):
    """The upload is not 16 kHz mono 16-bit WAV, or is too long."""


MAX_SECONDS = 60


def check_wav(data: bytes) -> None:
    """Validate an uploaded recording before it reaches native code."""
    try:
        with wave.open(io.BytesIO(data)) as wav:
            form = (wav.getframerate(), wav.getnchannels(), wav.getsampwidth())
            seconds = wav.getnframes() / wav.getframerate()
    except (wave.Error, EOFError, ZeroDivisionError) as exc:
        raise BadAudio("The recording is not a valid WAV file.") from exc
    if form != (16000, 1, 2):
        raise BadAudio("The recording must be 16 kHz, mono, 16-bit.")
    if seconds > MAX_SECONDS:
        raise BadAudio(f"The recording is longer than {MAX_SECONDS} seconds.")


class Transcriber:
    """Lazily loaded whisper.cpp model."""

    def __init__(self, path: Path, n_threads: int) -> None:
        self.path = path
        self._n_threads = n_threads
        self._model: Any = None
        self._lock = threading.Lock()

    @property
    def available(self) -> bool:
        """True when the weights are on disk."""
        return self.path.is_file()

    def transcribe(self, data: bytes, lang: str) -> str:
        """Return the transcript, or an empty string when nothing was recognised."""
        check_wav(data)
        if not self.available:
            raise ASRUnavailable(f"{self.path.name} not found. Run: python -m kisan_sathi.download")
        with self._lock, tempfile.NamedTemporaryFile(suffix=".wav") as wav:
            wav.write(data)
            wav.flush()
            try:
                if self._model is None:
                    from pywhispercpp.model import Model

                    self._model = Model(
                        str(self.path), n_threads=self._n_threads, print_progress=False
                    )
                segments = self._model.transcribe(wav.name, language="en" if lang == "en" else "hi")
            except (ImportError, OSError, RuntimeError) as exc:
                raise ASRUnavailable(f"Speech recognition failed: {exc}") from exc
        return " ".join(s.text.strip() for s in segments).strip()
