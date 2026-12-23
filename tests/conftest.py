"""Shared fixtures. No test loads real model weights."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app import create_app
from kisan_sathi.config import Settings
from kisan_sathi.llm import Message, ModelUnavailable


class FakeModel:
    """Records prompts and replies with fixed text, so tests can see what the model was sent."""

    def __init__(
        self, reply: str = "- Test reply", extracted: dict[str, Any] | None = None
    ) -> None:
        self.reply = reply
        self.extracted = extracted
        self.prompts: list[list[Message]] = []

    def stream(self, messages: list[Message], max_tokens: int) -> Iterator[str]:
        self.prompts.append(messages)
        yield from self.reply.split(" ")

    def extract(self, messages: list[Message], schema: dict[str, Any]) -> dict[str, Any]:
        """Return the prepared answer for this kind of request; by default find nothing."""
        for answer in (self.extracted or {}, {"label": "none"}, {"guide": 0}):
            if schema["properties"].keys() <= answer.keys():
                return answer
        raise ModelUnavailable("no extraction prepared for this test")


def make_settings(folder: Path, backend: str = "llama_cpp") -> Settings:
    return Settings(
        backend=backend,
        model_path=folder / "missing.gguf",
        whisper_path=folder / "missing.bin",
        db_path=folder / "test.db",
        n_ctx=4096,
        n_threads=1,
        n_gpu_layers=0,
        host="127.0.0.1",
        port=7860,
        allowed_hosts=("testserver",),
    )


@pytest.fixture
def model() -> FakeModel:
    return FakeModel()


@pytest.fixture
def client(tmp_path: Path, model: FakeModel) -> TestClient:
    return TestClient(create_app(make_settings(tmp_path), model))
