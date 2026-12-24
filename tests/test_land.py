import json

import pytest

from kisan_sathi.config import DATA_DIR
from kisan_sathi.land import Land, amounts, take_land

GUIDES = {g["id"]: g for g in json.loads((DATA_DIR / "guides.json").read_text(encoding="utf-8"))}


@pytest.mark.parametrize(
    ("question", "lang", "land"),
    [
        ("How many kilos of seed do I need for 2 acres of land", "en", Land(2, "acre")),
        ("seed for two acres", "en", Land(2, "acre")),
        ("seed for 2.5 acre", "en", Land(2.5, "acre")),
        ("dhai acre mein kitna beej", "hinglish", Land(2.5, "acre")),
        ("3 एकड़ के लिए कितना बीज", "hi", Land(3, "acre")),
        ("२ एकड़ में कितना बीज", "hi", Land(2, "acre")),
        ("how much seed per acre", "en", Land(1, "acre")),
        ("5 bigha ke liye urea", "hinglish", Land(5, "bigha")),
        ("urea for 1 hectare", "en", Land(1, "hectare")),
        ("seed for 1/2 acre", "en", Land(None, "acre")),
        ("seed for 2-3 acres", "en", Land(None, "acre")),
        ("seed for 2 and a half acres", "en", Land(None, "acre")),
        ("2 acre wheat and 1 acre potato", "en", Land(None, "acre")),
    ],
)
def test_area_is_read_and_hidden_from_the_model(question: str, lang: str, land: Land) -> None:
    cleaned, found = take_land(question, lang)
    assert found == land
    assert not any(word in cleaned for word in ("acre", "एकड़", "bigha", "half"))


@pytest.mark.parametrize("question", ["when to water wheat", "beej kitna hai", "2 bags of urea"])
def test_a_question_without_an_area_is_unchanged(question: str) -> None:
    assert take_land(question, "en") == (question, None)


def test_two_acres_need_about_80_kg_of_seed() -> None:
    result = amounts(GUIDES["wheat.seed_rate_spacing"], Land(2, "acre"), "en")
    assert result == {
        "title": "For 2 acres",
        "lines": ["Seed, sown on time: about 81 kg", "Seed, sown late: about 101 kg"],
        "note": None,
    }


def test_bigha_is_not_converted() -> None:
    result = amounts(GUIDES["potato.fertilizer"], Land(5, "bigha"), "en")
    assert result["title"] == "For 1 acre"
    assert result["lines"][0] == "DAP at planting: about 70 kg"
    assert "bigha" in result["note"]


def test_nothing_to_work_out() -> None:
    assert amounts(GUIDES["wheat.irrigation"], Land(2, "acre"), "en") is None
    assert amounts(GUIDES["wheat.fertilizer"], Land(None, "acre"), "en") is None


def test_every_rate_is_stated_in_its_guide() -> None:
    for guide in GUIDES.values():
        for rate in guide.get("rates", []):
            for number in (rate["low"], rate["high"]):
                assert str(number) in guide["body"]["en"]
