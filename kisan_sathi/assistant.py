"""Answer one question. The order is fixed: safety check, search, then generate."""

import json
import logging
import time
from collections.abc import Generator
from pathlib import Path
from typing import Any

from kisan_sathi.land import amounts, take_land
from kisan_sathi.llm import ChatModel, Message, ModelUnavailable
from kisan_sathi.messages import ABSTAIN, DEMO_NOTE, SAFETY
from kisan_sathi.retrieval import GuideIndex, Hit
from kisan_sathi.router import find_guides
from kisan_sathi.safety import check

log = logging.getLogger(__name__)
Event = dict[str, Any]

_CONTACT_KINDS = {
    "self_harm": ("mental_health", "emergency"),
    "distress": ("mental_health", "agriculture"),
    "poisoning": ("emergency", "poison"),
    "medical": ("emergency",),
    "abstain": ("agriculture",),
}
_LANGUAGE_RULE = {
    "en": "Write in simple English.",
    "hi": "Write in simple Hindi, in Devanagari script.",
    "hinglish": "Write the Hindi sentences in Latin letters (Hinglish), like 'Pehli sinchai "
    "buwai ke 20-25 din baad karein.' Do not use Devanagari and do not translate into English.",
}


def build_messages(
    question: str, lang: str, hits: list[Hit], history: list[Message]
) -> list[Message]:
    """Build the prompt. The guides are the only permitted source of facts."""
    body_lang = "en" if lang == "en" else "hi"
    guides = "\n\n".join(
        f"[{n}] {h.guide['title'][body_lang]}\n{h.guide['body'][body_lang]}"
        for n, h in enumerate(hits, 1)
    )
    system = (
        "You help wheat and potato farmers in Uttar Pradesh, India.\n"
        "Pick the sentences from the guides below that answer the question and repeat them as "
        "bullet points. Rules:\n"
        "- Keep each sentence whole: a dose stays with its product, area, timing and every "
        "condition such as 'if', 'only when', 'before' or 'after'.\n"
        "- Never name a product without its dose. Never change, convert or add numbers.\n"
        "- Say what to do and when, not only the symptoms. Leave out other topics.\n"
        "- Use at most 5 bullets and no introduction.\n"
        "- If the guides do not contain the answer, say that first, in one sentence.\n"
        f"{_LANGUAGE_RULE[lang]}\n\n"
        f"GUIDES\n{guides}"
    )
    return [{"role": "system", "content": system}, *history, {"role": "user", "content": question}]


class Assistant:
    """Connects the safety check, search and the language model."""

    def __init__(
        self,
        index: GuideIndex,
        contacts: list[dict[str, Any]],
        model: ChatModel | None,
    ) -> None:
        self.index = index
        self.contacts = contacts
        self.model = model

    def contacts_for(self, reason: str) -> list[dict[str, Any]]:
        """Contacts to show for a safety category or for abstention, most relevant first."""
        kinds = _CONTACT_KINDS[reason]
        return [c for kind in kinds for c in self.contacts if c["kind"] == kind]

    def ask(
        self,
        question: str,
        lang: str,
        crop: str,
        history: list[Message],
    ) -> Generator[Event]:
        """Yield the events described in README.md, always ending with `done`."""
        started = time.perf_counter()
        try:
            yield from self._answer(question, lang, crop, history)
        except ModelUnavailable as exc:
            yield {"type": "error", "code": "model_unavailable", "message": str(exc)}
            # The full safety check needs the model, so always leave the farmer someone to call.
            yield {"type": "contacts", "contacts": self.contacts_for("medical")}
        except Exception:
            log.exception("Unexpected failure while answering")
            yield {"type": "error", "code": "internal", "message": "Something went wrong."}
        yield {"type": "done", "ms": round((time.perf_counter() - started) * 1000)}

    def _answer(
        self, question: str, lang: str, crop: str, history: list[Message]
    ) -> Generator[Event]:
        yield {"type": "status", "step": "safety"}
        category = check(question, self.model)
        if category:
            yield {
                "type": "safety",
                "category": category,
                "text": SAFETY[category][lang],
                "contacts": self.contacts_for(category),
            }
            return

        yield {"type": "status", "step": "search"}
        history = [{**turn, "content": take_land(turn["content"], lang)[0]} for turn in history]
        hits = find_guides(take_land(question, None)[0], crop, self.index, self.model)
        question, land = take_land(question, lang)
        if not hits:
            contacts = self.contacts_for("abstain")
            yield {"type": "abstain", "text": ABSTAIN[lang], "contacts": contacts}
            return

        yield {
            "type": "sources",
            "items": [
                {
                    "id": h.guide["id"],
                    "title": h.guide["title"][lang],
                    "body": h.guide["body"]["hi" if lang == "hi" else "en"],
                    # Shown word for word: the model sometimes drops the condition for spraying.
                    "check_first": h.guide.get("check_first", {}).get(lang),
                    "publisher": h.guide["source"]["publisher"],
                    "url": h.guide["source"]["url"],
                }
                for h in hits
            ],
        }
        worked_out = amounts(hits[0].guide, land, lang)
        if worked_out:
            yield {"type": "amounts", **worked_out}
        if self.model is None:
            body = hits[0].guide["body"]["hi" if lang == "hi" else "en"]
            yield {"type": "token", "text": f"{DEMO_NOTE[lang]}\n\n{body}"}
            return
        yield {"type": "status", "step": "write"}
        for piece in self.model.stream(build_messages(question, lang, hits, history), 400):
            yield {"type": "token", "text": piece}


def load_contacts(path: Path) -> list[dict[str, Any]]:
    """Read contacts.json."""
    return json.loads(path.read_text(encoding="utf-8"))
