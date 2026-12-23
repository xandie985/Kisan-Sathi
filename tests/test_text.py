import pytest

from kisan_sathi.text import key_text, normalize, tokens


@pytest.mark.parametrize(
    "spellings",
    [
        "गेहूँ गेहूं gehu gehun gehoon",
        "आलू aloo alu aalu",
        "कीटनाशक keetnashak kitnashak",
        "झुलसा jhulsa",
        "खाद khad khaad",
        "पानी pani paani",
    ],
)
def test_spellings_of_one_word_share_a_key(spellings: str) -> None:
    assert len(set(key_text(spellings).split())) == 1


def test_different_words_keep_different_keys() -> None:
    assert len(set(key_text("gehu aloo khad beej dawa pani").split())) == 6


def test_numbers_are_unified() -> None:
    assert normalize("₹१,२५,०००") == "₹125000"
    assert tokens("40kg @ 1,200.50") == ["40", "kg", "1200.50"]
