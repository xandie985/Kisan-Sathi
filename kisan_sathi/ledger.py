"""Turn a spoken or typed transaction into a ledger entry.

Rules read the sentence first. The language model is only asked for an item or amount the rules could
not find; its output is constrained to a JSON schema, every number must appear in the text, and code
does the arithmetic.
"""

import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from kisan_sathi.llm import ChatModel, ModelUnavailable
from kisan_sathi.text import key, normalize, tokens


@dataclass
class ParsedEntry:
    """A proposal the farmer confirms or corrects before anything is saved."""

    date: str
    item: str = ""
    quantity: float | None = None
    unit: str | None = None
    amount: float | None = None
    type: str | None = None
    method: str = "rules"
    warnings: list[str] = field(default_factory=list)


def _keyed(words: str) -> frozenset[str]:
    return frozenset(key(w) for w in words.split())


# --- Vocabulary (stored as phonetic keys, so Devanagari spellings match too) ---

_UNITS_TEXT = {
    "quintal": "quintal quintals qtl kuntal kwintal kuintal क्विंटल कुंतल कुन्तल क्विन्टल",
    "kg": "kg kgs kilo kilos kilogram kilograms किलो किग्रा",
    "bag": "bag bags bori bora bore boriyan boriya katta katte bagg बोरी बोरा बोरे बोरियां कट्टा कट्टे",
    "litre": "litre litres liter liters ltr lt l leetar litar लीटर",
    "tonne": "ton tons tonne tonnes टन",
    "trolley": "trolley trolleys trali trolly ट्रॉली ट्राली",
    "acre": "acre acres ekad ekar एकड़",
    "bigha": "bigha beegha bighe बीघा बीघे",
    "hour": "hour hours hr hrs ghanta ghante घंटा घंटे घण्टा घण्टे",
    "day": "day days din दिन",
    "packet": "packet packets pkt paket पैकेट",
    "piece": "piece pieces pc pcs nag peice नग",
    "bottle": "bottle bottles botal shishi बोतल शीशी",
    "sack": "sack sacks",
    "gram": "gram grams gm ग्राम",
    "ml": "ml मिली",
    "crate": "crate crates peti petiyan पेटी",
}
_UNITS = {k: unit for unit, words in _UNITS_TEXT.items() for k in _keyed(words)}

# "di" (gave) and "din" (day), or "to" and "ton", share a key, so the raw word decides.
_NOT_A_UNIT = frozenset(("di", "दी", "to", "mill"))
_KILOS = {"kg": 1.0, "quintal": 100.0, "tonne": 1000.0}

_SOLD = _keyed(
    "sold sell sale selling becha bechi beche bech bechkar bechke bika biki bike received got earned "
    "income mila mile mili kamaya kamai aamdani jama बेचा बेची बेचे बेचकर बिका बिकी बिके मिला मिले मिली"
)
_BOUGHT = _keyed(
    "bought buy purchase purchased paid pay spent spend cost gave given kharida kharidi kharide kharid "
    "liya li liye diya diye di chukaya chukaye bhara bhar lagwaya karwaya karvaya karwai karvai bharwaya "
    "lagaya kharcha kharch mangwaya mangaya rent hired kiraya majduri mazdoori fees "
    "खरीदा खरीदी खरीदे ख़रीदा ख़रीदी लिया ली लिए दिया दिए दी चुकाया चुकाए करवाई करवाया लगवाया भरवाया मंगवाया"
)
_RUPEES = _keyed(
    "rs re inr rupee rupees rupaye rupaya rupay rupe rupiya rupaiya rupye rupya रुपये रुपए रुपया रू रु"
)
_PER = _keyed("per each prati har ek every bhav rate dar hisab hisaab प्रति हर भाव दर हिसाब")
_TOTAL = _keyed("total kul altogether sum कुल टोटल")
_FILLER = _keyed(
    "i we my me the a an of for at to from on in and it is was were with today yesterday some this that by "
    "trader dealer market mandi shop maine mene humne hamne ne ko ka ki ke se mein me main aaj kal parso "
    "aur hai hain tha the thi gaya gayi gaye hua hui sirf kuch wala wali wale liye par pe do bhaiya bhai "
    "note write add entry likho likh lo khata paisa paise baad advance cash nakad lage laga lagi each worth "
    "gone went aadhti adhtiya arhtiya vyapari dukan bank "
    "मैंने हमने ने को का की के से में मे आज कल परसों और है हैं था थे थी गया गई गए हुआ पर लिख दो वाली वाला लगे"
) - {"do"}

_MONTHS_TEXT = (
    "jan january janvari जनवरी|feb february farvari फरवरी|mar march मार्च|apr april aprail अप्रैल|may mai मई|"
    "jun june जून|jul july julai जुलाई|aug august agast अगस्त|sep sept september sitambar सितंबर सितम्बर|"
    "oct october aktubar अक्टूबर|nov november navambar नवंबर नवम्बर|dec december disambar दिसंबर दिसम्बर"
)
_MONTHS = {k: i for i, words in enumerate(_MONTHS_TEXT.split("|"), 1) for k in _keyed(words)}

_ONES_TEXT = {
    1: "one ek एक",
    2: "two do दो",
    3: "three teen तीन",
    4: "four char chaar चार",
    5: "five paanch panch पांच पाँच",
    6: "six chhe che chhah छह छः छ",
    7: "seven saat सात",
    8: "eight aath आठ",
    9: "nine nau नौ",
    10: "ten das दस",
    11: "eleven gyarah ग्यारह",
    12: "twelve barah baarah बारह",
    13: "thirteen terah तेरह",
    14: "fourteen chaudah चौदह",
    15: "fifteen pandrah पंद्रह पन्द्रह",
    16: "sixteen solah सोलह",
    17: "seventeen satrah सत्रह",
    18: "eighteen atharah अठारह",
    19: "nineteen unnis उन्नीस",
    20: "twenty bees बीस",
    21: "ikkis इक्कीस",
    22: "bais बाईस",
    24: "chaubis चौबीस",
    25: "pachees pachis पच्चीस",
    30: "thirty tees तीस",
    35: "paintis पैंतीस",
    40: "forty chalis chaalis चालीस",
    45: "paintalis पैंतालीस",
    50: "fifty pachas pachaas पचास",
    55: "pachpan पचपन",
    60: "sixty saath साठ",
    70: "seventy sattar सत्तर",
    75: "pachhattar पचहत्तर",
    80: "eighty assi अस्सी",
    90: "ninety nabbe नब्बे",
    0.5: "half aadha adha aadhi आधा आधी",
    1.5: "dedh डेढ़",
    2.5: "dhai dhaai adhai ढाई",
}
_ONES = {normalize(w): float(n) for n, words in _ONES_TEXT.items() for w in words.split()}
_SCALES = {
    **{w: 100.0 for w in "hundred sau सौ".split()},
    **{w: 1000.0 for w in "thousand hazaar hazar hajar hajaar hajjar k हजार हज़ार".split()},
    **{w: 100000.0 for w in "lakh lac laakh लाख".split()},
}
_SCALES = {normalize(w): n for w, n in _SCALES.items()}
_FRACTIONS = {
    normalize(w): n
    for n, words in {0.5: "saadhe sadhe साढ़े", 0.25: "sava sawa सवा", -0.25: "paune पौने"}.items()
    for w in words.split()
}


@dataclass
class _Number:
    value: float
    start: int
    end: int  # exclusive


def find_numbers(words: list[str]) -> list[_Number]:
    """Find digits and number words, combining e.g. "paanch sau" or "2 hazaar 5 sau"."""
    found: list[_Number] = []
    i = 0
    while i < len(words):
        start, total, current, seen, bump = i, 0.0, 0.0, False, 0.0
        while i < len(words):
            word = words[i]
            if word in _FRACTIONS and not seen:
                bump = _FRACTIONS[word]
            elif word[0].isdigit():
                if seen and current:
                    break
                current, seen = float(word) + bump, True
                bump = 0.0
            elif word in _ONES:
                value = _ONES[word] + bump
                tens_then_one = current >= 20 and current % 10 == 0 and value < 10
                if seen and current and not tens_then_one:
                    break
                current, seen, bump = current + value, True, 0.0
            elif word in _SCALES and (seen or bump):
                scale = _SCALES[word]
                base = current or 1.0
                if not seen:
                    base, bump = 1.0 + bump, 0.0
                if scale == 100.0:
                    current = base * 100
                else:
                    total, current = total + base * scale, 0.0
                seen = True
            elif word == "and" and seen and i + 1 < len(words) and words[i + 1] in _ONES:
                current, total = 0.0, total + current
            else:
                break
            i += 1
        if seen:
            found.append(_Number(total + current, start, i))
        else:
            i = start + 1
    return found


def read_date(text: str, today: date) -> tuple[date, set[int]]:
    """Read the date and return it with the token positions it used. Defaults to today."""
    words = tokens(text)
    numeric = re.search(r"\b(\d{1,2})[-/.](\d{1,2})[-/.](\d{4}|\d{2})\b", normalize(text))
    iso = re.search(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", normalize(text))
    match = iso or numeric
    if match:
        a, b, c = (int(g) for g in match.groups())
        year, month, day = (a, b, c) if iso else (c + 2000 if c < 100 else c, b, a)
        used = _positions_of(words, tokens(match.group(0)))
        try:
            return date(year, month, day), used
        except ValueError:
            return today, used
    keyed = [key(w) for w in words]
    for i, k in enumerate(keyed):
        # "mein" (in) has the same key as "may".
        if k not in _MONTHS or (k == key("may") and words[i] not in ("may", "मई")):
            continue
        day_at = _day_near(words, i)
        if day_at is None:
            continue
        used = {i, day_at}
        year = today.year
        if i + 1 < len(words) and re.fullmatch(r"20\d\d", words[i + 1]):
            year = int(words[i + 1])
            used.add(i + 1)
        try:
            found = date(year, _MONTHS[k], int(float(words[day_at])))
        except ValueError:
            continue
        if found > today and len(used) == 2:
            found = found.replace(year=year - 1)
        return found, used
    for i, k in enumerate(keyed):
        if k in _keyed("yesterday kal कल"):
            if words[max(0, i - 2) : i] == ["day", "before"]:
                return today - timedelta(days=2), {i - 2, i - 1, i}
            return today - timedelta(days=1), {i}
        if k in _keyed("parso parson परसों"):
            return today - timedelta(days=2), {i}
    return today, set()


def _positions_of(words: list[str], part: list[str]) -> set[int]:
    for i in range(len(words) - len(part) + 1):
        if words[i : i + len(part)] == part:
            return set(range(i, i + len(part)))
    return set()


def _day_near(words: list[str], i: int) -> int | None:
    for j in (i - 1, i + 1, i - 2):
        if 0 <= j < len(words) and re.fullmatch(r"\d{1,2}", words[j]) and 1 <= int(words[j]) <= 31:
            return j
        if j == i - 2 and i >= 1 and words[i - 1] not in ("th", "st", "nd", "rd"):
            return None
    return None


def parse_with_rules(text: str, today: date) -> ParsedEntry:
    """Read a transaction without a language model."""
    day, date_positions = read_date(text, today)
    words = tokens(text)
    keyed = [key(w) for w in words]
    units = [None if w in _NOT_A_UNIT else _UNITS.get(k) for w, k in zip(words, keyed, strict=True)]
    entry = ParsedEntry(date=day.isoformat())
    numbers = [n for n in find_numbers(words) if not set(range(n.start, n.end)) & date_positions]

    def unit_after(number: _Number) -> str | None:
        for offset in (0, 1):
            at = number.end + offset
            if at < len(keyed) and units[at]:
                return units[at]
            if at < len(keyed) and offset == 0 and keyed[at] != key("khali"):
                return None
        return None

    def near_rupee(number: _Number) -> bool:
        before = keyed[number.start - 1] if number.start else ""
        after = keyed[number.end] if number.end < len(keyed) else ""
        return before in _RUPEES or after in _RUPEES

    quantity = next((n for n in numbers if unit_after(n) and not near_rupee(n)), None)
    if quantity:
        entry.quantity, entry.unit = quantity.value, unit_after(quantity)
    elif len(numbers) > 1 and numbers[0].value < 20 and not near_rupee(numbers[0]):
        quantity = numbers[0]  # "2 spray pumps for 2200": a count without a unit
        entry.quantity = quantity.value
    rest = [n for n in numbers if n is not quantity]
    money = [n for n in rest if near_rupee(n)] or [n for n in rest if n.value >= 20]
    if money:
        entry.amount = _total(money, quantity, keyed, units, normalize(text))
        if entry.amount is None:
            entry.warnings.append("amount_unclear")
    entry.type = _direction(keyed)
    entry.item = _item(words, keyed, numbers, date_positions)
    return _with_warnings(entry)


def _total(
    money: list[_Number],
    quantity: _Number | None,
    keyed: list[str],
    units: list[str | None],
    text: str,
) -> float | None:
    """Total rupees, or None when the text does not say whether a price is a rate or a total."""
    for number in money:
        if set(keyed[max(0, number.start - 3) : number.start]) & _TOTAL:
            return number.value
    price = money[-1]
    if quantity is None:
        return price.value if len(money) == 1 else None
    unit = units[quantity.end] if quantity.end < len(keyed) else None
    lo, hi = max(0, price.start - 4), min(len(keyed), price.end + 5)
    around = [i for i in range(lo, hi) if not quantity.start <= i <= quantity.end]
    after = [i for i in around if i >= price.end]
    per_word = any(keyed[i] in _PER - _keyed("ek") for i in around)
    unit_repeats = any(units[i] == unit and unit for i in after[:3])
    one_unit = any(
        keyed[i] in _keyed("ek a one") and i + 1 < len(keyed) and units[i + 1] for i in around
    )
    if per_word or unit_repeats or one_unit or "@" in text or re.search(r"\d\s*/\s*[a-zक-ह]", text):
        near = after[:3] + [i for i in around if price.start - 2 <= i < price.start]
        priced_in = next((units[i] for i in near if units[i]), unit)
        if priced_in in (unit, "piece"):
            return round(price.value * quantity.value, 2)
        if unit in _KILOS and priced_in in _KILOS:  # "100 kg at 1200 per quintal"
            return round(price.value * quantity.value * _KILOS[unit] / _KILOS[priced_in], 2)
        return None
    if len(money) > 1:
        return None
    said_at = price.start and (
        keyed[price.start - 1] == key("at")
        or (keyed[price.start - 1] in _RUPEES and keyed[max(0, price.start - 2)] == key("at"))
    )
    return None if said_at and quantity.value != 1 else price.value


def _direction(keyed: list[str]) -> str | None:
    if any(k in _SOLD for k in keyed):
        return "sale"
    if any(k in _BOUGHT for k in keyed):
        return "purchase"
    return None


def _item(
    words: list[str], keyed: list[str], numbers: list[_Number], date_positions: set[int]
) -> str:
    numeric = {i for n in numbers for i in range(n.start, n.end)}
    skip = (
        _RUPEES
        | _PER
        | _TOTAL
        | _FILLER
        | _SOLD
        | (_BOUGHT - _keyed("kiraya majduri mazdoori rent"))
    )
    kept = [
        word
        for i, (word, k) in enumerate(zip(words, keyed, strict=False))
        if i not in numeric | date_positions
        and k not in skip
        and k not in _UNITS
        and k not in _MONTHS
        and len(k) > 1
    ]
    return " ".join(kept[:3])


# --- Language model extraction ---

_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "item": {"type": "string"},
        "quantity": {"type": ["number", "null"]},
        "unit": {"type": ["string", "null"]},
        "price_per_unit": {"type": ["number", "null"]},
        "total_price": {"type": ["number", "null"]},
        "type": {"enum": ["sale", "purchase"]},
    },
    "required": ["item", "quantity", "unit", "price_per_unit", "total_price", "type"],
}

_PROMPT = """Label the parts of a farmer's transaction as JSON. Copy numbers from the text; never \
calculate. Use null for anything not stated.
item: what was sold or bought, without quantity. type: "sale" if the farmer received money, \
"purchase" if the farmer paid.
price_per_unit: rupees for one unit (per quintal, each, ke bhav, prati). total_price: rupees for \
everything.
Number words: ek 1, do 2, dhai 2.5, paanch sau 500, do hazaar 2000.

Text: sold 6 quintal mustard at 5400 per quintal
{"item":"mustard","quantity":6,"unit":"quintal","price_per_unit":5400,"total_price":null,\
"type":"sale"}
Text: कल पाँच सौ रुपये की खाद ली
{"item":"खाद","quantity":null,"unit":null,"price_per_unit":null,"total_price":500,\
"type":"purchase"}
Text: teen bori chawal becha, kul 4,200 mile
{"item":"chawal","quantity":3,"unit":"bori","price_per_unit":null,"total_price":4200,\
"type":"sale"}

Text: """


def parse_with_model(text: str, today: date, model: ChatModel) -> ParsedEntry | None:
    """Label with the model, then verify. Returns None when a number is not in the text."""
    raw = model.extract([{"role": "user", "content": _PROMPT + text.strip()}], _SCHEMA)
    stated = {n.value for n in find_numbers(tokens(text))}
    values = [raw[name] for name in ("quantity", "price_per_unit", "total_price")]
    if any(v is not None and float(v) not in stated for v in values):
        return None
    quantity, per_unit, total = (None if v is None else float(v) for v in values)
    if total is None and per_unit is not None:
        total = round(per_unit * quantity, 2) if quantity else per_unit
    unit = raw["unit"]
    if unit:
        unit = _UNITS.get(key((tokens(unit) or [""])[0] or "-"), unit)
    day, _ = read_date(text, today)
    return _with_warnings(
        ParsedEntry(day.isoformat(), raw["item"].strip(), quantity, unit, total, raw["type"], "llm")
    )


def parse(text: str, today: date, model: ChatModel | None) -> ParsedEntry:
    """Read with rules, then let the model fill a missing item or amount.

    Rules go first because the model guesses where they leave a blank (see docs/EVALUATION.md). The
    model never decides sale or purchase: when the text does not say, the farmer is asked.
    """
    entry = parse_with_rules(text, today)
    if model is None or (
        entry.item and (entry.amount is not None or entry.warnings[:1] == ["amount_unclear"])
    ):
        return entry
    try:
        labelled = parse_with_model(text, today, model)
    except (ModelUnavailable, ValueError, KeyError):
        return entry
    if labelled is None:
        return entry
    entry.item = entry.item or labelled.item
    if entry.amount is None and "amount_unclear" not in entry.warnings:
        entry.amount = labelled.amount
    entry.method = "llm"
    entry.warnings = [w for w in entry.warnings if w == "amount_unclear"]
    return _with_warnings(entry)


def _with_warnings(entry: ParsedEntry) -> ParsedEntry:
    if not entry.item:
        entry.warnings.append("item_missing")
    if entry.amount is None and "amount_unclear" not in entry.warnings:
        entry.warnings.append("amount_missing")
    if entry.type is None:
        entry.warnings.append("type_missing")
    return entry
