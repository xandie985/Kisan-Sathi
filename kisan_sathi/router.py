"""Choose the guide for a question: word search first, then the language model.

Search is trusted when the question matches a guide's title or aliases, or several words of its
text. One or two words of the text alone are weak: "how often to water" once found the aphid guide,
because aphids "often start on the field border". In that case the model picks from the list of
guides, or picks none. Decoding is constrained to the list, so it cannot invent a source.
"""

from typing import Any

from kisan_sathi.llm import ChatModel
from kisan_sathi.retrieval import CROP_KEYS, STOPWORDS, GuideIndex, Hit
from kisan_sathi.text import keys

# Tuned on the dev splits only (see evals/run_retrieval.py).
MIN_NAMED = 0.35
MIN_MATCHED = 3

# "My plants are dying" names no sign to go by. The model tends to answer it with late blight and a
# fungicide, so it is refused by rule: the app then shows whom to call.
_SICK = frozenset(
    keys(
        "sick ill bad dying dead die damaged unhealthy wrong problem bimar beemar kharab mar "
        "बीमार खराब मर"
    )
)
_VAGUE = _SICK | frozenset(
    keys(
        "plant plants crop crops field look looks looking spray medicine something all "
        "fasal paudha paudhe podhe khet dawa dawai dalu dalun chhidku फसल पौधा पौधे खेत दवा दवाई"
    )
)

# The list comes before the question, so the model keeps it in memory between questions.
_PROMPT = """A farmer in Uttar Pradesh who grows {crop} asks a question in English, Hindi or \
Hinglish. Pick the guide whose topic answers it. The farmer may use everyday words, or describe a \
symptom instead of naming the problem. Pick 0 if the question is about something else, such as \
prices, weather forecasts, machines, cooking or small talk.

Guides:
{guides}
0. none of these

Question: {question}"""


def pick_guide(question: str, guides: list[dict[str, Any]], model: ChatModel) -> Hit | None:
    """Ask the model which guide fits, or None."""
    listed = "\n".join(
        f"{n}. {g['title']['en']}: {g['body']['en'][:90]}" for n, g in enumerate(guides, 1)
    )
    crop = next((g["crop"] for g in guides if g["crop"] != "general"), "crops")
    prompt = _PROMPT.format(crop=crop, guides=listed, question=question)
    schema = {
        "type": "object",
        "properties": {"guide": {"enum": list(range(len(guides) + 1))}},
        "required": ["guide"],
    }
    choice = int(model.extract([{"role": "user", "content": prompt}], schema)["guide"])
    return (
        Hit(guides[choice - 1], coverage=0.0, score=0.0, named=0.0, matched=0) if choice else None
    )


def is_clear(hits: list[Hit]) -> bool:
    """True when word search has enough evidence to be used without asking the model."""
    return bool(hits) and (hits[0].named >= MIN_NAMED or hits[0].matched >= MIN_MATCHED)


def find_guides(question: str, crop: str, index: GuideIndex, model: ChatModel | None) -> list[Hit]:
    """Clear search results, else the model's pick, else nothing (the app abstains)."""
    words = set(keys(question)) - STOPWORDS - CROP_KEYS["wheat"] - CROP_KEYS["potato"]
    if words & _SICK and words <= _VAGUE:
        return []
    hits = index.search(question, crop)
    if model is None or is_clear(hits):
        return hits
    guides = index.pool(question, crop)
    picked = pick_guide(question, guides, model) if guides else None
    return [picked] if picked else []
