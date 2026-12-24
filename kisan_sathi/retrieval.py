"""Offline search over the sourced guides, with an explicit "nothing relevant" outcome.

BM25 runs over phonetic word keys, so Devanagari and Hinglish spellings meet in one index, and an
unknown word may match close spellings of indexed words. A guide is only used when it covers enough
of the question's informative words. docs/EVALUATION.md lists the alternatives that were tried.
"""

import json
import math
from collections import Counter
from collections.abc import Container
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

from kisan_sathi.text import keys

MAX_GUIDES = 2


@dataclass(frozen=True)
class Thresholds:
    """Tuned on the dev split only (see evals/run_retrieval.py)."""

    min_coverage: float = 0.35
    second_guide_ratio: float = 0.9


_STOP_TEXT = """
first second pehli pahli pehla pahla pehle pahle पहली पहला दूसरी दूसरा doosri dusri doosra
a an the is are was were be been do does did can could should would will shall may i my me we our us you your it its
this that these those there of in on at to for from with by and or if when what which who how why where much many any
some have has had get got give tell please about often need want best good right time make use using after before now still
not no into than then them they their as so up down out also just more most very same one two
hai hain tha thi the ho hoga hota hoti hote hun hoon hu hua hui hue ka ki ke ko se me mein main par pe aur ya to bhi hi na
nahi nahin kya kab kaise kaisa kaisi kitna kitni kitne kaun kaunsa kaunsi kon konsa kahan kyon kyu kyun kis kaam karna
karen karein kare karun karu karte karta karti kar karni karne chahiye chahie hum mera meri mere apna apne apni liye lie
raha rahi rahe gaya gayi gaye jaye jaaye jata jaata jati bataye batao bataiye batayen sahi achha accha acha ek do bhai ji
wala wali wale isme usme iska uska unka yah yeh ye woh wo koi kuch sab bahut thoda zyada jyada abhi phir ab tak dena dein
de den lena lagana lagaye lagayen dale dalen daalen daale daal padta padti sakte sakta sakti milta milti
है हैं था थी थे हो होगा होता होती का की के को से में मे पर और या तो भी ही न ना नहीं नही क्या कब कैसे कितना कितनी कितने कौन कौनसा कौनसी
कहाँ कहां क्यों किस करना करें करे करूँ करूं करते करता करती कर करनी करने चाहिए हम मेरा मेरी मेरे अपना अपने अपनी लिए रहा रही रहे गया गई
गए जाए जाता जाती बताएं बताइए बताओ सही अच्छा एक दो भाई जी वाला वाली वाले इसमें उसमें इसका उसका यह ये वह वो कोई कुछ सब बहुत थोड़ा ज्यादा
अभी फिर अब तक देना दें दे लेना लगाना लगाएं डालें डालना पड़ता सकते सकता सकती मिलता मिलती सा सी
"""
STOPWORDS = frozenset(k for word in _STOP_TEXT.split() for k in keys(word))

_CROP_WORDS = {
    "wheat": "wheat gehu gehun गेहूं गेहूँ kanak",
    "potato": "potato potatoes aloo alu aalu आलू",
}
CROP_KEYS = {crop: frozenset(keys(words)) for crop, words in _CROP_WORDS.items()}

# Crops and animals the guides do not cover. Naming one, without wheat or potato, means abstain.
_OTHER_TEXT = """
rice paddy dhaan dhan chawal धान चावल sugarcane ganna ganne गन्ना गन्ने maize corn makka मक्का mustard sarson सरसों tomato tomatoes
tamatar टमाटर onion onions pyaz pyaaz प्याज cotton kapas कपास chickpea gram chana chane चना चने pea peas matar मटर lentil masoor मसूर
arhar अरहर moong मूंग urad उड़द bajra बाजरा jowar ज्वार barley jau जौ soybean groundnut moongfali मूंगफली chilli mirch मिर्च
brinjal baingan बैंगन garlic lehsun lahsun लहसुन mango aam आम banana kela केला guava papaya
cow cows gaay gai गाय buffalo bhains भैंस goat goats bakri बकरी hen hens chicken murgi मुर्गी fish machhli मछली calf bachhda
ox bull bail बैल cattle pashu पशु doodh दूध
"""
OTHER_KEYS = frozenset(k for word in _OTHER_TEXT.split() for k in keys(word))
# Short keys collide with everyday words ("hen" and "hai" both become "he"), so they are dropped.
OTHER_KEYS = (
    frozenset(k for k in OTHER_KEYS if len(k) > 2) - STOPWORDS - frozenset(keys("gram aam"))
)


@dataclass(frozen=True)
class Hit:
    """A guide with the evidence that selected it."""

    guide: dict[str, Any]
    coverage: float
    score: float
    named: float  # coverage by the title and aliases alone, a sign that the topic is right
    matched: int  # how many of the question's informative words the guide contains


def _trigrams(words: list[str]) -> Counter[str]:
    grams: Counter[str] = Counter()
    for word in words:
        padded = f"_{word}_"
        grams.update(padded[i : i + 3] for i in range(max(1, len(padded) - 2)))
    return grams


def _similar(a: str, b: str) -> float:
    """Dice overlap of character trigrams between two words."""
    x, y = _trigrams([a]), _trigrams([b])
    return 2 * sum((x & y).values()) / (sum(x.values()) + sum(y.values()))


class GuideIndex:
    """In-memory index. The corpus is small, so building it takes milliseconds."""

    def __init__(
        self,
        guides: list[dict[str, Any]],
        questions: dict[str, dict[str, list[str]]] | None = None,
        thresholds: Thresholds | None = None,
    ) -> None:
        self._questions = questions or {}
        self.guides = guides
        self.thresholds = thresholds or Thresholds()
        self._docs = [self._terms(g) for g in guides]
        self._names = [frozenset(self._short_terms(g)) for g in guides]
        self._mean_length = sum(sum(d.values()) for d in self._docs) / max(1, len(guides))
        self._df = Counter(term for doc in self._docs for term in doc)

    @classmethod
    def from_folder(cls, folder: Path) -> "GuideIndex":
        """Load guides.json, plus questions.json: example phrasings that are only indexed."""
        guides = json.loads((folder / "guides.json").read_text(encoding="utf-8"))
        questions = json.loads((folder / "questions.json").read_text(encoding="utf-8"))
        return cls(guides, questions)

    @staticmethod
    def _short_terms(guide: dict[str, Any]) -> list[str]:
        text = " ".join([*guide["title"].values(), *guide["aliases"]])
        return [k for k in keys(text) if k not in STOPWORDS]

    def _terms(self, guide: dict[str, Any]) -> Counter[str]:
        """Aliases and titles count three times as much as body text and example questions."""
        terms = Counter({k: 3 * n for k, n in Counter(self._short_terms(guide)).items()})
        examples = self._questions.get(guide["id"], {})
        body = " ".join([*guide["body"].values(), *(q for qs in examples.values() for q in qs)])
        terms.update(k for k in keys(body) if k not in STOPWORDS and not k[0].isdigit())
        return terms

    @cached_property
    def _vocabulary(self) -> list[str]:
        return [term for term in self._df if len(term) > 3]

    def _idf(self, term: str) -> float:
        n = self._df.get(term, 0)
        return math.log(1 + (len(self.guides) - n + 0.5) / (n + 0.5))

    def _expand(self, term: str) -> dict[str, float]:
        """Map a query word to index words: itself, or close spellings of it."""
        if term in self._df:
            return {term: 1.0}
        if len(term) < 4:
            return {}
        close = {word: _similar(term, word) for word in self._vocabulary}
        return {word: s for word, s in close.items() if s >= 0.6}

    def _bm25(self, i: int, expanded: dict[str, dict[str, float]]) -> float:
        doc, k1, b = self._docs[i], 1.2, 0.5
        norm = k1 * (1 - b + b * sum(doc.values()) / self._mean_length)
        total = 0.0
        for options in expanded.values():
            total += max(
                (
                    w * self._idf(t) * doc[t] * (k1 + 1) / (doc[t] + norm)
                    for t, w in options.items()
                ),
                default=0.0,
            )
        return total

    def _coverage(self, words: Container[str], expanded: dict[str, dict[str, float]]) -> float:
        """Share of the question's informative weight that these guide words account for."""
        total = sum(max([self._idf(t) for t in o] or [self._idf("")]) for o in expanded.values())
        covered = sum(
            max([w * self._idf(t) for t, w in options.items() if t in words] or [0.0])
            for options in expanded.values()
        )
        return covered / total if total else 0.0

    def _pool(self, words: list[str], crop: str) -> list[int]:
        """Guides for the crop named in the question, else the chosen one. Other crops: none."""
        named = {c for c, names in CROP_KEYS.items() if names & set(words)}
        if not named and OTHER_KEYS & set(words):
            return []
        if named and crop not in named:
            crop = next(iter(named))
        return [i for i, g in enumerate(self.guides) if g["crop"] in (crop, "general")]

    def pool(self, question: str, crop: str) -> list[dict[str, Any]]:
        """Every guide that could answer a question about this crop, in a fixed order."""
        return [self.guides[i] for i in self._pool(keys(question), crop)]

    def rank(self, question: str, crop: str) -> list[Hit]:
        """Rank candidate guides, best first, without applying the abstention threshold."""
        words = keys(question)
        pool = self._pool(words, crop)
        drop = STOPWORDS | CROP_KEYS["wheat"] | CROP_KEYS["potato"]
        terms = [w for w in dict.fromkeys(words) if w not in drop and not w[0].isdigit()]
        if not terms:
            return []
        expanded = {t: self._expand(t) for t in terms}
        hits = [
            Hit(
                self.guides[i],
                self._coverage(self._docs[i], expanded),
                self._bm25(i, expanded),
                self._coverage(self._names[i], expanded),
                sum(any(t in self._docs[i] for t in options) for options in expanded.values()),
            )
            for i in pool
        ]
        return sorted((h for h in hits if h.score > 0), key=lambda h: -h.score)

    def search(self, question: str, crop: str) -> list[Hit]:
        """Return one or two relevant guides, or an empty list when the app should abstain."""
        limits = self.thresholds
        ranked = self.rank(question, crop)[:MAX_GUIDES]
        if not ranked or ranked[0].coverage < limits.min_coverage:
            return []
        best = ranked[0].coverage
        rest = [
            h
            for h in ranked[1:]
            if h.coverage >= max(limits.min_coverage, limits.second_guide_ratio * best)
        ]
        return [ranked[0], *rest]
