"""What the farmer's own records say: the next watering, the harvest, and what to save.

Dates come from the farmer's sowing date and the crop calendar. Code works them out; the language
model never sees the farm records and never does this arithmetic. Nothing here writes anything: a
proposal becomes a record only when the farmer says yes.
"""

import re
from datetime import date, timedelta
from typing import Any

from kisan_sathi.land import take_land
from kisan_sathi.ledger import read_date
from kisan_sathi.text import key, normalize, tokens

# Potato is watered by interval, not by growth stage: 7-10 days on sandy loam, 10-12 on heavy soil.
POTATO_GAP = (7, 12)
MATCH_EARLY, MATCH_LATE = 7, 14  # days around a window in which a watering counts for that stage


def _keyed(words: str) -> frozenset[str]:
    return frozenset(key(w) for w in words.split())


_CROP_WORDS = {
    "wheat": _keyed("wheat gehu gehun gehoon गेहूं गेहूँ"),
    "potato": _keyed("potato potatoes aloo alu आलू"),
}
_WATER = _keyed(
    "water watering watered irrigate irrigated irrigation pani paani sinchai sichai पानी सिंचाई"
)
_HARVEST = _keyed("harvest harvesting katai katna kaatna kaate khudai khodna कटाई काटें काटना खुदाई")
_STOP = _keyed("stop band rok rokna rokein बंद रोक रोकें")
_WHEN = _keyed("when next due date kab agla agli agle aglee कब अगला अगली अगले")
_SOWED = _keyed(
    "sowed sown planted boya boyi boye boi buwai buvai bovai lagaya lagaye lagayi lagai "
    "बोया बोई बोए बोयी बुवाई लगाया लगाए लगाई"
)
_GAVE_WATER = _keyed(
    "watered irrigated gave given did done diya diye di dia kiya kiye ki lagaya chalaya "
    "दिया दिए दी किया की लगाया चलाया"
)
_TODAY = _keyed("today aaj आज")
# "di" and "kal" must not count here: they are ordinary words in a statement.
_QUESTION = frozenset(
    normalize(w)
    for w in "when how what which why should shall will would kab kaise "
    "kitna kitni kitne kya kyon kyu kaun konsa kaunsa chahiye chaiye batao bataiye bataye "
    "कब कैसे कितना कितनी कितने क्या क्यों कौन कौनसा चाहिए बताओ बताइए बताएं".split()
)
# These open a question, but also sit inside statements: "the leaves are yellow".
_ASKS_FIRST = frozenset("can could may do does did is are has have".split())
_NOT_DONE = _keyed("not never nahi nahin will shall want karunga karenge boenge bounga नहीं करूंगा")
_PROBLEM = _keyed(
    "yellow pila peela spot spots daag dhabba disease rog bimari insect keet kida keeda wilting "
    "dying sukh sukha jal rot sad sadan पीला पीली धब्बे दाग रोग बीमारी कीट कीड़ा सूख सड़"
)
_AGO = re.compile(r"(\d{1,3}) (?:days?|din|दिन) (?:ago|back|before|pehle|pahle|पहले)")
_HOW_MUCH = _keyed("much many kitna kitni kitne matra quantity dose amount कितना कितनी कितने मात्रा")


def asks_amount(question: str) -> bool:
    return any(key(w) in _HOW_MUCH for w in tokens(question))


def topic(question: str) -> str | None:
    """Which personal answer this question calls for: water, stop, harvest, next or none."""
    words = [key(w) for w in tokens(question)]
    said = set(words)
    if said & _WATER and said & _STOP and said & (_WHEN | _keyed("watering irrigation")):
        return "stop"
    if said & _WATER and said & _WHEN:
        return "water"
    if said & _HARVEST and said & _WHEN:
        return "harvest"
    text = " ".join(words)
    phrases = (
        "what should i do",
        "what do i do now",
        "what to do now",
        "what next",
        "what is next",
        "ab kya karu",
        "ab kya karna",
        "ab kya kare",
        "aaj kya karu",
        "aaj kya karna",
        "अब क्या करूं",
        "अब क्या करें",
        "अब क्या करना",
        "आज क्या करना",
    )
    if any(f" {' '.join(key(w) for w in p.split())} " in f" {text} " for p in phrases):
        # "What should I do about yellow leaves?" is about the leaves, not the calendar.
        return None if said & (_PROBLEM | _keyed("if about for agar अगर")) else "next"
    return None


def said_crop(question: str) -> str | None:
    said = {key(w) for w in tokens(question)}
    found = [crop for crop, words in _CROP_WORDS.items() if said & words]
    return found[0] if len(found) == 1 else None


def _said_date(text: str, today: date) -> date | None:
    """A date the farmer actually said. None when the text names no day."""
    ago = _AGO.search(normalize(text))
    if ago:
        return today - timedelta(days=int(ago.group(1)))
    day, used = read_date(text, today)
    if used:
        return day
    return today if any(key(w) in _TODAY for w in tokens(text)) else None


def proposal(question: str, crop: str, today: date) -> dict[str, Any] | None:
    """A sowing or watering the farmer reports, to be saved only if the farmer agrees.

    `only` is true when the message is nothing but that report, so no guide answer is needed.
    """
    rest, land = take_land(question, None)
    words = tokens(rest)
    said = {key(w) for w in words}
    asks = "?" in question or set(words) & _QUESTION or (words and words[0] in _ASKS_FIRST)
    if asks or said & _NOT_DONE:
        return None
    day = _said_date(rest, today)
    if day is not None and day > today:
        return None
    named = said_crop(question)
    only = len(words) <= 15 and not said & _PROBLEM
    if said & _SOWED and named and day:
        area = None if land is None or land.value is None else land.value
        return {
            "kind": "sowing",
            "crop": named,
            "date": day.isoformat(),
            "area": area,
            "area_unit": land.unit if area else None,
            "only": only,
        }
    if said & _WATER and said & _GAVE_WATER and not said & _SOWED:
        return {
            "kind": "watering",
            "crop": named or crop,
            "date": (day or today).isoformat(),
            "only": only,
        }
    return None


def field_for(calendars: list[dict[str, Any]], crop: str) -> dict[str, Any] | None:
    """The farmer's newest field of this crop. `calendars` is newest first."""
    return next((c for c in calendars if c["crop"] == crop), None)


def watered_stage(tasks: list[dict[str, Any]], day: date) -> int | None:
    """The waiting irrigation stage that a watering on this day belongs to, if any."""
    near = []
    for task in tasks:
        if task["status"] != "pending" or not _is_irrigation(task):
            continue
        start = date.fromisoformat(task["window_start"]) - timedelta(days=MATCH_EARLY)
        end = date.fromisoformat(task["window_end"]) + timedelta(days=MATCH_LATE)
        if start <= day <= end:
            near.append((abs((date.fromisoformat(task["target_date"]) - day).days), task["id"]))
    return min(near)[1] if near else None


def _is_irrigation(task: dict[str, Any]) -> bool:
    return task["stage"].endswith("irrigation") and not task["stage"].startswith("stop")


_TEXT = {
    "en": {
        "title": "Your {crop} · day {day}",
        "sample": "Sample farm · {crop} · day {day}",
        "last": "Last watered: {date}",
        "due": "{action}: due now, {start} to {end}",
        "later": "{action}: {start} to {end}, in {days} day(s)",
        "missed": "{action} was due by {end}. If you gave it, tick it in My farm.",
        "gap": "Next watering: {start} to {end} (7-10 days on light soil, 10-12 on heavy soil)",
        "stopped": "Irrigation should stop now, before harvest.",
        "no_water": "No more irrigations are waiting in your calendar.",
        "log": "Record each watering in My farm, and the next date is counted from it.",
        "none": "Nothing more is waiting in your calendar.",
        "note": "An estimate from your sowing date. Check the soil first, and wait after rain.",
    },
    "hi": {
        "title": "आपका {crop} · {day} दिन",
        "sample": "नमूना खेत · {crop} · {day} दिन",
        "last": "पिछली सिंचाई: {date}",
        "due": "{action}: अभी करें, {start} से {end}",
        "later": "{action}: {start} से {end}, {days} दिन बाद",
        "missed": "{action} {end} तक होनी थी। कर दी हो तो 'मेरा खेत' में निशान लगाएँ।",
        "gap": "अगली सिंचाई: {start} से {end} (हल्की मिट्टी में 7-10, भारी में 10-12 दिन पर)",
        "stopped": "कटाई से पहले अब सिंचाई बंद कर दें।",
        "no_water": "कैलेंडर में कोई सिंचाई बाकी नहीं है।",
        "log": "हर सिंचाई 'मेरा खेत' में लिखें, अगली तारीख उसी से गिनी जाएगी।",
        "none": "कैलेंडर में कोई काम बाकी नहीं है।",
        "note": "यह बुवाई की तारीख से लगाया अनुमान है। पहले मिट्टी देखें, बारिश के बाद रुकें।",
    },
    "hinglish": {
        "title": "Aapka {crop} · {day} din",
        "sample": "Sample khet · {crop} · {day} din",
        "last": "Pichhli sinchai: {date}",
        "due": "{action}: abhi karein, {start} se {end}",
        "later": "{action}: {start} se {end}, {days} din baad",
        "missed": "{action} {end} tak honi thi. Kar di ho to 'Mera khet' mein nishaan lagayein.",
        "gap": "Agli sinchai: {start} se {end} (halki mitti mein 7-10, bhari mein 10-12 din par)",
        "stopped": "Katai se pehle ab sinchai band kar dein.",
        "no_water": "Calendar mein koi sinchai baaki nahi hai.",
        "log": "Har sinchai 'Mera khet' mein likhein, agli tareekh usi se gini jayegi.",
        "none": "Calendar mein koi kaam baaki nahi hai.",
        "note": "Buwai ki tareekh se andaaza hai. Pehle mitti dekhein, baarish ke baad rukein.",
    },
}
_MONTHS = {
    "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
    "hi": "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्तूबर नवंबर दिसंबर".split(),
}
_MONTHS["hinglish"] = _MONTHS["en"]


def show_date(day: str | date, lang: str) -> str:
    day = date.fromisoformat(day) if isinstance(day, str) else day
    return f"{day.day} {_MONTHS[lang][day.month - 1]}"


def reply(
    about: str, field: dict[str, Any], name: dict[str, str], lang: str, today: date
) -> dict[str, Any]:
    """The personal answer: a title, a few dated lines and a note that they are estimates."""
    text = _TEXT[lang]
    crop = name.get(lang, field["crop"])
    if field.get("variety"):
        crop = f"{crop} {field['variety']}"
    age = (today - date.fromisoformat(field["sow_date"])).days
    title = text["sample" if field.get("sample") else "title"].format(crop=crop, day=age)
    tasks = sorted(field["tasks"], key=lambda t: t["target_date"])
    waiting = [t for t in tasks if t["status"] == "pending"]

    def line(task: dict[str, Any]) -> str:
        start = date.fromisoformat(task["window_start"])
        if today > date.fromisoformat(task["window_end"]):
            kind = "missed"
        else:
            kind = "later" if today < start else "due"
        return text[kind].format(
            action=task["action"][lang],
            start=show_date(start, lang),
            end=show_date(task["window_end"], lang),
            days=(start - today).days,
        )

    def ahead(found: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [t for t in found if t["window_end"] >= today.isoformat()]

    def missed(found: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [t for t in found if t["window_end"] < today.isoformat()]

    lines: list[str] = []
    if about == "harvest":
        found = [t for t in waiting if t["stage"] in ("haulm_cutting", "harvest")]
        lines = [line(t) for t in found] or [text["none"]]
    elif about == "stop":
        found = [t for t in tasks if t["stage"] == "stop_irrigation"]
        lines = [line(t) for t in ahead(found)] or [text["stopped" if found else "none"]]
    elif about == "next":
        lines = [line(t) for t in missed(waiting)[-1:] + ahead(waiting)[:2]] or [text["none"]]
    else:
        lines = _water_lines(field, tasks, waiting, lang, today, line, ahead, missed)
    return {"title": title, "lines": lines, "note": text["note"]}


def _water_lines(field, tasks, waiting, lang, today, line, ahead, missed) -> list[str]:
    text = _TEXT[lang]
    given = sorted(w["date"] for w in field.get("waterings", []))
    lines = [text["last"].format(date=show_date(given[-1], lang))] if given else []
    stop = next((t for t in tasks if t["stage"] == "stop_irrigation"), None)
    if stop and today.isoformat() >= stop["window_start"]:
        return [*lines, text["stopped"]]
    irrigations = [t for t in waiting if _is_irrigation(t)]
    if field["crop"] == "potato" and given:
        last = date.fromisoformat(given[-1])
        start, end = (last + timedelta(days=gap) for gap in POTATO_GAP)
        start = max(start, today)
        gap = text["gap"].format(start=show_date(start, lang), end=show_date(max(end, start), lang))
        return [*lines, gap]
    lines += [line(t) for t in missed(irrigations)[-1:] + ahead(irrigations)[:1]]
    if field["crop"] == "potato" and not given and today >= date.fromisoformat(field["sow_date"]):
        lines.append(text["log"])  # later waterings are counted from the last one
    elif not irrigations:
        lines.append(text["no_water"])
    return lines
