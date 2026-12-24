"""In-process inference with llama.cpp.

The chat template embedded in the GGUF file is used for every prompt, so the role markers always
match the model. Failures raise `ModelUnavailable`; there is no silent substitute.
"""

import json
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Protocol

Message = dict[str, str]


class ModelUnavailable(RuntimeError):
    """The language model is missing or could not be loaded."""


class ChatModel(Protocol):
    """What the rest of the app needs from a language model."""

    def stream(self, messages: list[Message], max_tokens: int) -> Iterator[str]: ...

    def extract(self, messages: list[Message], schema: dict[str, Any]) -> dict[str, Any]: ...


class LlamaCppModel:
    """Lazily loaded GGUF model. A lock serialises calls: one llama.cpp context, one user."""

    def __init__(self, path: Path, n_ctx: int, n_threads: int, n_gpu_layers: int = 0) -> None:
        self.path = path
        self._options = {
            "n_ctx": n_ctx,
            "n_threads": n_threads,
            # llama-cpp-python otherwise reads prompts with every core, which stalls when some of
            # them are busy or belong to someone else.
            "n_threads_batch": n_threads,
            "n_gpu_layers": n_gpu_layers,
        }
        self._n_ctx = n_ctx
        self._llama: Any = None
        self._starts: dict[str, Any] = {}
        self._lock = threading.Lock()

    @property
    def available(self) -> bool:
        """True when the weights are on disk."""
        return self.path.is_file()

    def _load(self) -> Any:
        if self._llama is None:
            if not self.available:
                raise ModelUnavailable(
                    f"{self.path.name} not found. Run: python -m kisan_sathi.download"
                )
            try:
                from llama_cpp import Llama

                self._llama = Llama(str(self.path), verbose=False, **self._options)
            except (ImportError, OSError, RuntimeError, ValueError) as exc:
                raise ModelUnavailable(f"Could not load {self.path.name}: {exc}") from exc
        return self._llama

    def _fit(self, llama: Any, messages: list[Message], reserve: int) -> list[Message]:
        """Drop the oldest history turns until the prompt fits. System and last turn stay."""

        def size(items: list[Message]) -> int:
            text = "\n".join(m["content"] for m in items)
            return len(llama.tokenize(text.encode(), add_bos=False)) + 8 * len(items)

        messages = list(messages)
        while len(messages) > 2 and size(messages) > self._n_ctx - reserve:
            del messages[1 : min(3, len(messages) - 1)]  # a question and its answer
        return messages

    def _reuse_start(self, llama: Any, messages: list[Message]) -> str:
        """Restore the model's memory of an earlier prompt that began the same way.

        The safety, search and answer prompts each begin with the same long instructions every
        time. llama.cpp keeps the part that still matches and reads only the rest.
        """
        name = messages[0]["content"][:80]
        if name in self._starts:
            llama.load_state(self._starts[name])
        return name

    def _keep_start(self, llama: Any, name: str) -> None:
        if name not in self._starts:
            state = llama.save_state()
            # The saved scores are hundreds of MB and unused: at least one token is always read
            # after restoring, which makes new ones. One row of zeros fits any number of tokens.
            state.scores = state.scores[:1] * 0
            self._starts[name] = state

    def stream(self, messages: list[Message], max_tokens: int = 400) -> Iterator[str]:
        """Yield the answer in pieces."""
        with self._lock:
            llama = self._load()
            start = self._reuse_start(llama, messages)
            chunks = llama.create_chat_completion(
                messages=self._fit(llama, messages, max_tokens + 64),
                max_tokens=max_tokens,
                temperature=0.0,
                stream=True,
            )
            for chunk in chunks:
                text = chunk["choices"][0]["delta"].get("content")
                if text:
                    yield text
            self._keep_start(llama, start)

    def extract(self, messages: list[Message], schema: dict[str, Any]) -> dict[str, Any]:
        """Return JSON that is constrained to `schema` while decoding."""
        with self._lock:
            llama = self._load()
            start = self._reuse_start(llama, messages)
            result = llama.create_chat_completion(
                messages=messages,
                max_tokens=160,
                temperature=0.0,
                response_format={"type": "json_object", "schema": schema},
            )
            self._keep_start(llama, start)
        return json.loads(result["choices"][0]["message"]["content"])
