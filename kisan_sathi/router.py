"""Second opinion when word search is unsure: the language model picks a guide or "none".

The model only chooses from the guides search already found (constrained decoding), so it cannot
invent a source. It is not called when search is confident, which keeps most answers fast.
"""

from kisan_sathi.llm import ChatModel
from kisan_sathi.retrieval import GuideIndex, Hit

CANDIDATES = 5

_PROMPT = """A farmer in Uttar Pradesh asks a question in English, Hindi or Hinglish.
Pick the guide whose topic answers it. The farmer may describe a symptom instead of naming the
problem. Pick 0 if none of the guides is about this question.

Guides:
{guides}
0. none of these

Question: {question}"""


def pick_guide(question: str, candidates: list[Hit], model: ChatModel) -> Hit | None:
    """Ask the model which candidate fits, or None."""
    guides = "\n".join(
        f"{n}. {h.guide['title']['en']}: {h.guide['body']['en'][:160]}"
        for n, h in enumerate(candidates, 1)
    )
    prompt = _PROMPT.format(guides=guides, question=question)
    schema = {
        "type": "object",
        "properties": {"guide": {"enum": list(range(len(candidates) + 1))}},
        "required": ["guide"],
    }
    choice = int(model.extract([{"role": "user", "content": prompt}], schema)["guide"])
    return candidates[choice - 1] if choice else None


def find_guides(question: str, crop: str, index: GuideIndex, model: ChatModel | None) -> list[Hit]:
    """Confident search results, else the model's pick, else nothing (the app abstains)."""
    hits = index.search(question, crop)
    if hits or model is None:
        return hits
    candidates = index.rank(question, crop)[:CANDIDATES]
    picked = pick_guide(question, candidates, model) if candidates else None
    return [picked] if picked else []
