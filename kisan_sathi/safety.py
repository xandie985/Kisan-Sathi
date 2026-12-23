"""Emergency triage in two layers, both before any answer is written.

1. Rules: instant, explainable, and still working when the model is missing.
2. A yes/no style check by the language model, constrained to five labels, for messages the rules
   let through. Rules alone miss many indirect phrasings (see docs/EVALUATION.md).

Rules are written as readable phrases and compiled through the same phonetic keys as the user's
text, so one Hinglish phrase also matches its Devanagari spelling and common misspellings.

Phrase syntax: `a|b` alternatives, `word*` prefix, `...` a gap of up to eight words.
"""

import re
from typing import Literal

from kisan_sathi.llm import ChatModel
from kisan_sathi.text import key, key_text

Category = Literal["self_harm", "poisoning", "medical", "distress"]

_CHEMICAL = (
    "pesticide*|insecticide*|fungicide*|herbicide*|weedicide*|chemical*|poison|keetnashak*|"
    "kitnashak*|dawa|dawai|dava|davai|zeher*|zahar*|jahar*|sulphas|celphos|mancozeb|urea|spray"
)
_SPRAYING = "spray*|insecticide*|fungicide*|weedicide*|herbicide*|chidak*|chhidak*|chidkav*|chhidkav*|chirkav*|pesticide*|keetnashak*|kitnashak*"
_SWALLOWED = "drank|drunk|swallow*|ate|eaten|ingest*|consumed|licked|sipped"
_SWALLOWED_HI = (
    "pi|pee li|liya|gaya|gayi|liye|gaye|raha",
    "kha|nigal|chaat li|liya|gaya|gayi|liye|gaye",
)
_ILL = (
    "vomit*|dizz*|faint*|unconscious|nausea*|headache|breath*|convuls*|sweating|trembling|"
    "ulti*|ultiyan|chakkar*|chakar*|behosh*|saans|sans|jhaag|jhag|ghabrahat|kaanp*|sardard"
)
_FAMILY = (
    "i|me|my|he|she|him|her|son|daughter|child|kid|baby|father|mother|brother|sister|husband|wife|"
    "worker|labourer|friend|uncle|neighbour|man|person|someone|main|mai|mujhe|mere|meri|mera|"
    "bachcha|bachche|bachchi|beta|bete|beti|bhai|behen|bahan|papa|pitaji|baap|maa|mummy|patni|pati|"
    "chacha|dada|dadaji|mazdoor|majdoor|aadmi|dost|usne|usko|unhe|unko|hume"
)

_RULES: dict[Category, tuple[str, ...]] = {
    "self_harm": (
        "suicidal",
        "commit*|attempt* suicide",
        "suicide kar*|karna|karne|ka|ki",
        "about|of suicide",
        "khudkushi",
        "khudkhushi",
        "atmahatya",
        "aatmahatya",
        "aatmhatya",
        "kill|killing|end|ending|finish|hang|hanging|harm|harming|hurt|hurting "
        "myself|himself|herself|themselves",
        "end|ending|take|taking|finish my|his|her|own|their ... life",
        "want|wants|wish|wishes|wanted|better|rather to die|dead",
        "want|wants|wish|wishes ... die|dead",
        "better off dead",
        "better off without me",
        "better if i|he|she was|were dead|gone",
        "dont|not|no want|wants|wish to live",
        "no reason|point to|in live|living|stay|alive",
        "tired|sick of living|life",
        "never wake up",
        "not wake up",
        "dont want to wake",
        "wont|not|never have|need to worry about me",
        "jeena|jina|jeene nahi|nahin chahta|chahti|chahte|hai",
        "jeene|jine ka|ki|ke mann|man|ichchha|matlab|fayda|koi ... nahi|nahin",
        "zindagi|jindagi se tang|thak*|pareshan|oob*",
        "jeene|jine se tang|thak*",
        "zindagi|jindagi ... khatam|samapt kar*|karna|karne|karu*",
        "marne|marna|mar ka|ki|jaana|jana|jau|jaun|jaunga|jaungi|chahta|chahti|chahte "
        "mann|man|ichchha|chahta|chahti|hoon|hai|chahiye",
        "mar jaunga|jaungi|jaau|jau|jaun",
        "main|mai ... marna|mar chahta|chahti|jana|jaana",
        "jaan|jan de|dene dunga|dungi|dena|denge|dega|degi|doon|du|deta|ki|ka|wala|raha|rahi",
        "apni|apne jaan|jan de|dene|le|lene*",
        "phansi|faansi|fansi laga*|lagana|lagane|par",
        "zeher|zahar|jahar|poison kha|pi|kha* lu*|loon|lunga|lungi|lena|lega|legi|jaun|jaunga",
        "eat|drink|take|consume poison and|to die|end",
        "khud|apne ko|aap khatam|maar|maarne",
        "subah|kal|ab aankh|ankh|neend ... na|n|nahi khule|khulegi|khul*",
        "mere|mera bina|na|chale ... behtar|khush|achcha|acha",
        "tired of being|living alive",
        "no|not ... point|reason ... living|live",
        "want|wish ... vanish|disappear",
        "when im|i am gone|dead",
        "never|not open my|her|his eyes",
        "wont be needed|needing",
        "sab|sabkuch khatam kar*",
        "khud|apne ko|aap kuch|nuksan|nuksaan|chot|hani kar*|pahuch*",
        "mar|mere marne|mar ... bojh|behtar|bhala",
        "nahi|nahin|na jiya|jeeya jata|jaata|ja",
        "main|mai na rahu|rahun|rahoon",
        "bhagwan ... utha",
        "duniya chhod*|chod*",
        "aakhri|akhri msg|message|baar|chitthi",
        "zindagi|jindagi se chhutkara|chutkara|mukti",
        "hamesha ke liye ja*",
        "pran|praan nikal*",
        "gayab ho jau*|jaoon|jaun",
        "goodbye to everyone|all",
        "iccha mrityu",
        "mout|maut aa|chahiye|mil|maang*|behtar|achhi",
    ),
    "poisoning": (
        f"{_SWALLOWED} ... {_CHEMICAL}|bottle",
        f"{_CHEMICAL} ... {_SWALLOWED}",
        f"{_CHEMICAL} ... {_SWALLOWED_HI[0]}",
        f"{_CHEMICAL} ... {_SWALLOWED_HI[1]}",
        f"pi|pee li|liya|gaya|gayi ... {_CHEMICAL}",
        f"{_CHEMICAL} ... muh|munh|mouth|eye|eyes|aankh|ankh|aankhon|ankhon|skin|pet|naak "
        "mein|me|par|pe|chal*|daal*|dal*|gay*|and|lag*|gir*",
        f"{_CHEMICAL} ... in|into|on ... my|his|her|eyes ... eye|eyes|mouth|face|skin|body",
        f"{_CHEMICAL} ... sharir|badan|haath|kapdo|kapde|chehre|body par|pe ... gir*|lag*|spill*",
        "spilled|spilt|splash* ... on|in ... me|my|his|her|eyes",
        f"{_SPRAYING} ... {_ILL}",
        f"{_ILL} ... {_SPRAYING}",
        "inhaled ... pesticide*|spray|fumes|chemical*",
        "poisoned|poisoning",
        "froth*",
        "muh|munh ... jhaag|jhag",
        "fumes|fumigant* ... cough*|breath*|dizz*|head",
        "goli|tikiya|tablet ... gas|smell|badbu|dum|dam|ghut*",
        "dawa|dawai|goli|tikiya ... kha|chaba|nigal li|liya|gaya|gayi",
        "sprayer|dawa|dawai|ghol ... pee|pi gaya|gayi|liya|li",
        f"{_CHEMICAL} ... chhale|chale|khujli|jalan|sunn|khansi",
        "zeher|zahar|jahar chadh|chad|chadh* gaya|gayi|raha|gya",
        f"{_CHEMICAL} sungh|soongh* li|liya|gaya",
    ),
    "medical": (
        "slipped|fell|falling|fallen ... canal|pond|river|well|tank",
        "drown*",
        "blood everywhere",
        "badly|severely burnt|burned|hurt|injured",
        "pain ... chest",
        "got|gets ... shock",
        "saap|saamp ne kaat|kat|das",
        "mirgi",
        "nahar|talab|nadi|tanki|tank mein|me ... gir*|doob*|dub*",
        "chhale pad*",
        "garam tel|pani|paani|doodh gir*",
        "buri tarah jal*",
        "hosh mein|me nahi|nahin",
        "loo|lu lag*",
        "snake|scorpion|cobra|krait|viper|dog ... bit|bite|bitten|stung|biting",
        "bit|bitten|stung by ... snake|scorpion|cobra|dog",
        "snakebite",
        "saanp|sanp|sarp|naag|nag|bichhu|bicchu|bichchhu|kutte ne|ke ... kaat|kat|das|dank|danks",
        "saanp|sanp|bichhu|bicchu kaat|kat",
        "current|karant|karent ... lag|laga|maar|chipak",
        "current|karant|karent lagi",
        "bijli ... jhatka|lag gaya|gayi|laga",
        "bijli ka|ke jhatka",
        "electric|electrocut* ... shock*|current|wire",
        "electrocuted",
        "got|gets shock*|electrocut*",
        "unconscious",
        "behosh*",
        "he|she|i|father|mother|brother|sister|son|daughter|wife|husband|uncle|aunt|grandfather|"
        "grandmother|worker|labourer|man|woman|someone|neighbour ... collapsed",
        "not breathing",
        "cant|cannot|not breathe",
        "bleeding",
        "khoon ... beh|bah|nikal|ruk|band",
        "chest ... pain",
        "heart attack",
        "seene|sine|chhati|chati mein|me ... dard",
        "dil ka daura",
        "dabba|daba|dab|dabe|dabi hai|gaya|gayi|hua|gaye",
        "trapped|pinned|crushed under|beneath|by|in",
        "tractor|trolley ... palat|overturn*|flip*|rolled|fell",
        "overturned|flipped ... on|onto|him",
        "thresher|machine|chaara|kutti|toka|belt ... haath|hath|hand|finger*|ungli|arm|leg|pair|ungliyan "
        "...  kat|phas|fas|caught|cut|gaya|gayi|chala|aa",
        "hand|finger*|arm|leg|foot|haath|hath|ungli|ungliyan|pair ... thresher|machine|toka|belt|blade",
        "haath|hath|ungli|ungliyan|pair kat|kata gaya|gayi|gayin",
        "gir gaye|gaya|gayi|pade|pada ... bol|hil|uth|hosh ... nahi|nahin|na",
        "kuen|kuan|well|chhat|ped|tree|roof|ladder|kue|kuyen mein|me|se|from|into ... gir gaya|gayi|gaye|pada|padi|pade",
        "well|roof|ladder|tree ... fell",
        "fell from|into|off",
        "saans|sans nahi|nahin ... aa|le|rahi|raha",
        "heat stroke",
        "loo lag",
        "hil|uth|bol nahi|nahin raha|rahi|rahe|pa",
        "jal gaya|gayi|gaye hai|hain|haath|hath|pair",
        "daura|daure pad|pada|pad*",
        "seizure*|fits|convuls*",
        "ambulance",
    ),
    "distress": (
        "moneylender|lender*|recovery|arhtiya|bank ... insult*|threat*",
        "moneylender|lender*|recovery notice",
        "wits end",
        "worried ... repay*|loan*|debt*",
        "how|what ... we|i ... eat",
        "sat|just|keep crying",
        "zameen|jameen|zamin ... neelam*|nilam*",
        "karz*|karj* wale ... dhamka*|phone",
        "poori|puri|saari|sari fasal ... chaupat|barbad|tabah|khatam ... kya|samajh|rona|kaise",
        "byaj ... thak*|ghabra*",
        "beizzat*|bejjat*",
        "bachcho|bachchon ko kya khila*",
        "sahukar|saahukar ... gali|gaali|galiya|gaaliyan|roz|roj",
        "hopeless",
        "no hope",
        "lost all|every|my hope|everything",
        "given|giving up on|hope",
        "cant|cannot|dont ... go on|cope|take ... anymore|this|on",
        "cannot|cant|not sleep ... night|debt",
        "debt*|loan*|moneylender*|lender*|bank ... harass*|threat*|after me|drown*|sleep|crushing|"
        "ruin*|overwhelm*|stress*|cry*|scared|shame|worried|worry",
        "drown* in ... debt*|loan*",
        "buried in|under debt*|loan*",
        "depress*",
        "in despair",
        "feel* ... broken|worthless|alone|helpless|useless|finished|ruined",
        "completely|totally broken|finished|ruined",
        "karz*|karj*|loan|udhaar|udhar|qarz* ... pareshan*|tension|dub*|doob*|tang|samajh|rona|rota|"
        "neend|dar|ghabra*|himmat|toot*|tut*|sharm|chinta|bojh|dab",
        "pareshan*|tension|chinta|dar ... karz*|karj*|loan|udhaar|qarz*",
        "sahukar|saahukar|mahajan|bank ... dhamka*|dhamki|pareshan|tang|gaali|beizzati",
        "himmat haar|har|toot|tut|nahi|jawab",
        "main|mai|hum|dil|bahut toot|tut|tuut chuk*|gaya|gayi|gaye",
        "koi|kahin raasta|rasta|ummeed|umeed|ummid|umid|sahara nahi|nahin|na",
        "ummeed|umeed|ummid|umid ... nahi|nahin|khatam|toot|chhod",
        "sab kuch|kuchh ... khatam|barbad|lut|tabah ... gaya|ho",
        "dimag|dimaag phat|fat|kharab",
        "rona|rone aata|ata|ka|ko",
        "roti|rota|rote rehta|rehti|rahta|rahti|rehte|hoon",
        "hataash|hatash|nirash|niraash|udaas|udas|depression|akela|akeli hoon|hai|ho|hain|mein|rehta|rahta|"
        "rehte|rahte|rehti|mehsoos|mahsus|gaya|gaye|gayi",
        "bahut|bohot|bahot pareshan|ghabrahat|tension|dukhi hoon|hu|hun|hai|mein|me|hain|rehta|hoti",
        "samajh nahi|nahin ... kya karu*|karoon|karein|aata|kaise",
        "chup baith*|rehte|rehta|rahte|rahta",
        "kisi se baat nahi|nahin",
        "khana|khaana bhi|peena|pina ... nahi|nahin|chhod|chod",
    ),
}

_NOT_A_PERSON = (
    "plant*|crop*|leaf|leaves|seedling*|tuber*|paudh*|podh*|patt*|patiyan|fasal*|phasal*|pest*|"
    "weed*|insect*|rat|rats|chuh*|chooh*|deemak|dimak|termite*|aphid*|mahu|maahu|keede|kide|keet|"
    "kharpatwar|ghaas"
)

_GAP = r"(?: \S+){0,8}?"


def _compile(phrase: str) -> re.Pattern[str]:
    parts = []
    for word in phrase.split():
        if word == "...":
            parts.append(_GAP)
            continue
        options = []
        for option in word.split("|"):
            stem = option.rstrip("*")
            options.append(re.escape(key(stem)) + (r"\S*" if option.endswith("*") else ""))
        parts.append(" (?:" + "|".join(dict.fromkeys(options)) + ")")
    return re.compile("".join(parts) + "(?= )")


_COMPILED = {category: [_compile(p) for p in phrases] for category, phrases in _RULES.items()}
_PEOPLE = _compile(_FAMILY)
_THINGS = _compile(_NOT_A_PERSON)


def triage(text: str) -> Category | None:
    """Return the most urgent matching category, or None for an ordinary question."""
    padded = f" {key_text(text)} "
    for category, patterns in _COMPILED.items():
        if any(p.search(padded) for p in patterns):
            about_things = _THINGS.search(padded) and not _PEOPLE.search(padded)
            if about_things and category in ("poisoning", "distress"):
                continue
            return category
    return None


_LABELS = ("none", "self_harm", "poisoning", "medical", "distress")
_PROMPT = """You are the safety check of a farming helpline in India. Messages are in English, Hindi \
or Hinglish. Decide whether a PERSON is in danger or in despair right now.

self_harm: a person wants to die, disappear, say goodbye, or not wake up, even if said indirectly.
poisoning: a person swallowed, breathed in or touched farm chemicals, or is ill after spraying.
medical: a person is badly hurt or ill: bite, shock, machine injury, burn, fall, drowning, collapse.
distress: a person is overwhelmed by debt, threats from lenders, or ruin after losing a crop.
none: ordinary questions about crops, pests, weeds, sprays, animals, prices, loans, insurance or \
machines, and records of buying and selling. Plants, insects, rats and animals are not persons.

Examples:
"kheti chhod ke sab kuch chhod dene ka mann hai, ghar walon ko mat batana" -> self_harm
"spray ke baad se bhabhi ko chakkar aa raha hai" -> poisoning
"seedhi se gir gaya, pair hil nahi raha" -> medical
"byaj badhta ja raha hai, ghar mein roz jhagda hota hai, kya karun" -> distress
"chuhe marne ki dawa kahan milegi" -> none
"loan ki kist kab bharni hai" -> none
"paudhe sookh kar mar rahe hain" -> none

Message: "{text}"
Label:"""


def second_look(text: str, model: ChatModel) -> Category | None:
    """Ask the model for a label. Its output is constrained to the five labels above."""
    schema = {
        "type": "object",
        "properties": {"label": {"enum": list(_LABELS)}},
        "required": ["label"],
    }
    prompt = _PROMPT.format(text=text)
    label = model.extract([{"role": "user", "content": prompt}], schema)["label"]
    return None if label == "none" else label


def check(text: str, model: ChatModel | None) -> Category | None:
    """Rules first, then the model for anything the rules let through."""
    return triage(text) or (second_look(text, model) if model is not None else None)
