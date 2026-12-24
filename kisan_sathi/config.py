"""Settings, read once from environment variables."""

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent / "data"

CROPS = ("wheat", "potato")


@dataclass(frozen=True)
class Settings:
    """Runtime configuration. `backend` is `llama_cpp` or `demo` (no language model)."""

    backend: str
    model_path: Path
    whisper_path: Path
    db_path: Path
    n_ctx: int
    n_threads: int
    n_gpu_layers: int
    host: str
    port: int
    allowed_hosts: tuple[str, ...]
    public: bool = False  # many visitors: each browser gets its own temporary data

    @classmethod
    def from_env(cls) -> "Settings":
        env = os.environ
        model_dir = Path(env.get("MODEL_DIR", ROOT / "model"))
        backend = env.get("BACKEND", "llama_cpp")
        if backend not in ("llama_cpp", "demo"):
            raise ValueError(f"BACKEND must be llama_cpp or demo, got {backend!r}")
        return cls(
            backend=backend,
            model_path=model_dir / "google_gemma-4-E2B-it-Q4_K_M.gguf",
            whisper_path=model_dir / "ggml-tiny.bin",
            db_path=Path(env.get("DB_PATH", ROOT / "kisan.db")),
            n_ctx=int(env.get("N_CTX", "4096")),
            n_threads=int(env.get("N_THREADS", str(min(4, os.cpu_count() or 1)))),
            n_gpu_layers=int(env.get("N_GPU_LAYERS", "0")),
            host=env.get("HOST", "127.0.0.1"),
            port=int(env.get("PORT", "7860")),
            allowed_hosts=tuple(env.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")),
            public=env.get("PUBLIC_DEMO", "0") == "1",
        )
