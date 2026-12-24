"""Text normalisation shared by safety triage, retrieval and the ledger.

Farmers write the same word many ways: "गेहूँ", "गेहूं", "gehu", "gehun", "gehoon". `keys()` maps
Devanagari and Latin text into one rough phonetic spelling, so rules and search work across scripts
without a language model.
"""

import re
import unicodedata

_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_VOWELS = dict(zip("अआइईउऊऋएऐओऔऑऍ", "a aa i ii u uu ri e ai o au o e".split(), strict=False))
_MATRAS = dict(zip("ािीुूृेैोौॉॅ", "aa i ii u uu ri e ai o au o e".split(), strict=False))
_CONSONANTS = dict(
    zip(
        "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
        "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l".split(),
        strict=False,
    )
)
_VIRAMA, _NUKTA = "्", "़"
_NASALS = "ंँ"

# Applied in order to Latin spellings (typed or transliterated).
_PHONETIC = [
    (r"chh", "ch"),
    (r"ph", "f"),
    (r"sh", "s"),
    (r"w", "v"),
    (r"z", "j"),
    (r"q", "k"),
    (r"x", "ks"),
    (r"ck", "k"),
    (r"a{2,}", "a"),
    (r"(?:ee|ii|ea)", "i"),
    (r"(?:oo|uu|ou)", "u"),
    (r"(?:ai|ay|ey|ei)", "e"),
    (r"(?:au|ao)", "o"),
    (r"([b-df-hj-np-tv-z])\1+", r"\1"),
    (r"(?<=[aeiou])(?:n|m|nh)$", ""),
    (r"(?<=.{2})y$", "i"),
    (r"(?<=.{2})h$", ""),
]
_PHONETIC = [(re.compile(pattern), repl) for pattern, repl in _PHONETIC]
# The inherent vowel is silent in the middle of a word: kitAnaashak -> kitnashak.
_CONS = "[b-df-hj-np-tv-z]+"
_SILENT_SCHWA = re.compile(rf"(?<=[aeiou])({_CONS})A(?={_CONS}[aeiou])")
_TOKEN = re.compile(r"\d+(?:\.\d+)?|[a-z]+|[\u0900-\u097f]+")


def normalize(text: str) -> str:
    """Lower-case, unify Unicode forms, use Western digits, and drop thousands separators."""
    text = unicodedata.normalize("NFKC", text).lower().translate(_DIGITS)
    text = re.sub(r"[’'`]", "", text)
    return re.sub(r"(?<=\d),(?=\d)", "", text)


def tokens(text: str) -> list[str]:
    """Split into number, Latin and Devanagari tokens (so "40kg" gives "40", "kg")."""
    return _TOKEN.findall(normalize(text))


def token_spans(text: str) -> list[tuple[str, int, int]]:
    """Tokens with their positions in the original text."""
    found = _TOKEN.finditer(text.lower().translate(_DIGITS))
    return [(normalize(m.group()), m.start(), m.end()) for m in found]


def transliterate(word: str) -> str:
    """Convert a Devanagari word to an approximate Latin spelling."""
    word = unicodedata.normalize("NFD", word).replace(_NUKTA, "")
    out: list[str] = []
    for i, char in enumerate(word):
        following = word[i + 1] if i + 1 < len(word) else ""
        if char in _CONSONANTS:
            out.append(_CONSONANTS[char])
            if following and following not in _MATRAS and following != _VIRAMA:
                out.append("A")  # inherent vowel, often silent
        elif char in _VOWELS:
            out.append(_VOWELS[char])
        elif char in _MATRAS:
            out.append(_MATRAS[char])
        elif char in _NASALS:
            out.append("n")
        elif char == "ः":
            out.append("h")
    return _SILENT_SCHWA.sub(r"\1", "".join(out)).lower()


def key(token: str) -> str:
    """Rough phonetic key of one token. Numbers are returned unchanged."""
    if token[0].isdigit():
        return token
    if "\u0900" <= token[0] <= "\u097f":
        token = transliterate(token)
    for pattern, repl in _PHONETIC:
        token = pattern.sub(repl, token)
    return token


def keys(text: str) -> list[str]:
    """Phonetic keys of every token in the text."""
    return [k for k in (key(t) for t in tokens(text)) if k]


def key_text(text: str) -> str:
    """Phonetic keys joined by spaces, for matching phrases with regular expressions."""
    return " ".join(keys(text))
