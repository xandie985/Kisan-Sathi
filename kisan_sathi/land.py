"""Work out amounts for the farmer's own land.

The language model must never do this sum: it once read "2 acres" as 2 hectares and advised 200 kg
of seed instead of 80. So code takes the area out of the question, the model sees "one hectare",
and the amounts come from the rates stored with each guide.
"""

from dataclasses import dataclass
from typing import Any

from kisan_sathi.ledger import find_numbers
from kisan_sathi.text import key, normalize, token_spans

HECTARES = {"acre": 0.404686, "hectare": 1.0}
_UNIT_WORDS = {
    "acre": "acre acres ekad ekar akad एकड़",
    "hectare": "hectare hectares hektar hektare ha हेक्टेयर हेक्टर",
    "bigha": "bigha bighas beegha bighe बीघा बीघे",
}
_UNITS = {key(w): unit for unit, words in _UNIT_WORDS.items() for w in words.split()}
_NOT_A_UNIT = {"he", "hai", "है"}  # a short "ha" sounds like "hai" (is)
_ONE = {normalize(w) for w in "per an a each prati har fi प्रति हर फी".split()}
_JOINS = {normalize(w) for w in "and a to or se ya aur और से या".split()}
_ONE_HECTARE = {"en": "one hectare", "hi": "एक हेक्टेयर", "hinglish": "ek hectare"}

_TITLE = {
    "en": "For {area}",
    "hi": "{area} के लिए",
    "hinglish": "{area} ke liye",
}
_UNIT_NAMES = {
    "acre": {"en": "acre", "hi": "एकड़", "hinglish": "acre"},
    "hectare": {"en": "hectare", "hi": "हेक्टेयर", "hinglish": "hectare"},
    "bigha": {"en": "bigha", "hi": "बीघा", "hinglish": "bigha"},
}
_SAVED_TITLE = {
    "en": "For your field of {area}",
    "hi": "आपके {area} खेत के लिए",
    "hinglish": "Aapke {area} khet ke liye",
}
_AMOUNT_UNITS = {
    "kg": {"en": "kg", "hi": "किलो", "hinglish": "kg"},
    "quintal": {"en": "quintal", "hi": "कुंतल", "hinglish": "quintal"},
}
_ABOUT = {"en": "about", "hi": "लगभग", "hinglish": "lagbhag"}
_BIGHA_NOTE = {
    "en": "A bigha is not the same size in every district, so this is for 1 acre. "
    "Add your bigha size in My farm, or ask in acres.",
    "hi": "बीघा हर ज़िले में एक जैसा नहीं होता, इसलिए यह 1 एकड़ के लिए है। 'मेरा खेत' में अपने बीघे का नाप "
    "भरें, या एकड़ में पूछें।",
    "hinglish": "Bigha har zile mein ek jaisa nahi hota, isliye yeh 1 acre ke liye hai. "
    "'Mera khet' mein apne bighe ka naap bharein, ya acre mein poochhein.",
}


@dataclass(frozen=True)
class Land:
    """An area named in a question. The value is None when it cannot be read safely."""

    value: float | None
    unit: str


def take_land(question: str, lang: str | None) -> tuple[str, Land | None]:
    """Return the question with its area replaced by one hectare, and the area.

    Without a language the area is removed, for word search.
    """
    spans = token_spans(question)
    words = [word for word, _, _ in spans]
    units = [None if w in _NOT_A_UNIT else _UNITS.get(key(w)) for w in words]
    numbers = {n.end: n for n in find_numbers(words)}
    found: list[tuple[int, int, Land]] = []
    for at, unit in enumerate(units):
        if unit is None:
            continue
        number = numbers.get(at)
        if number:
            start, value = _whole(question, spans, words, numbers, number.start, number.value)
        elif at and words[at - 1] in _ONE:
            start, value = at - 1, 1.0
        else:
            continue
        found.append((spans[start][1], spans[at][2], Land(value, unit)))
    if not found:
        return question, None
    instead = _ONE_HECTARE[lang] if lang else " "
    for start, end, _ in reversed(found):
        question = question[:start] + instead + question[end:]
    land = found[0][2]
    if len(found) > 1 or land.value is None or not 0 < land.value <= 1000:
        return question, Land(None, land.unit)
    return question, land


def _whole(
    question: str,
    spans: list[tuple[str, int, int]],
    words: list[str],
    numbers: dict[int, Any],
    start: int,
    value: float | None,
) -> tuple[int, float | None]:
    """Widen "2 and a half", "1/2" or "2-3" to the whole phrase, whose value is then unknown."""
    at = start
    while at and words[at - 1] in _JOINS and start - at < 2:
        at -= 1
    before = numbers.get(at)
    gap = question[spans[at - 1][2] : spans[at][1]].strip() if at else ""
    if before and (at < start or gap in ("/", "-", "–", "⁄", ".")):
        return before.start, None
    return start, value


def _number(value: float) -> str:
    return f"{value:.0f}" if value >= 10 else f"{value:.1f}".removesuffix(".0")


def amounts(
    guide: dict[str, Any],
    land: Land | None,
    lang: str,
    bigha_per_acre: float | None = None,
    saved: bool = False,
) -> dict[str, Any] | None:
    """Amounts of seed or fertilizer for this land, or None if there is nothing to work out."""
    rates = guide.get("rates")
    if not rates or land is None or land.value is None:
        return None
    # A bigha differs by district: without the farmer's own size, work it out for one acre.
    unknown = land.unit == "bigha" and not bigha_per_acre
    value, unit = (1.0, "acre") if unknown else (land.value, land.unit)
    acres = value / bigha_per_acre if unit == "bigha" else None
    hectares = acres * HECTARES["acre"] if acres else value * HECTARES[unit]
    name = _UNIT_NAMES[unit][lang]
    if lang == "en" and value > 1 and unit != "bigha":
        name += "s"
    lines = []
    for rate in rates:
        low, high = _number(rate["low"] * hectares), _number(rate["high"] * hectares)
        amount = low if low == high else f"{low}-{high}"
        lines.append(
            f"{rate['label'][lang]}: {_ABOUT[lang]} {amount} {_AMOUNT_UNITS[rate['unit']][lang]}"
        )
    return {
        "title": (_SAVED_TITLE if saved else _TITLE)[lang].format(area=f"{value:g} {name}"),
        "lines": lines,
        "note": _BIGHA_NOTE[lang] if unknown else None,
    }
