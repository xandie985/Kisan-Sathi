import json

import pytest

from kisan_sathi.config import DATA_DIR
from kisan_sathi.retrieval import GuideIndex

INDEX = GuideIndex.from_folder(DATA_DIR)
GUIDES = json.loads((DATA_DIR / "guides.json").read_text(encoding="utf-8"))


def test_every_guide_is_complete_and_sourced() -> None:
    assert len({g["id"] for g in GUIDES}) == len(GUIDES)
    for guide in GUIDES:
        assert guide["id"] == f"{guide['crop']}.{guide['topic']}"
        assert guide["title"].keys() == {"en", "hi", "hinglish"}
        assert guide["body"]["en"] and guide["body"]["hi"]
        assert guide["source"]["url"].startswith("http")
        assert guide["source"]["publisher"]


@pytest.mark.parametrize("question", ["aloo me jhulsa rog", "आलू में झुलसा रोग", "potato late blight"])
def test_same_guide_for_every_script(question: str) -> None:
    assert INDEX.search(question, "potato")[0].guide["id"] == "potato.late_blight"


def test_naming_the_other_crop_switches_guides() -> None:
    assert INDEX.search("late blight on my potatoes", "wheat")[0].guide["crop"] == "potato"


@pytest.mark.parametrize(
    "question", ["best mobile phone under 10000", "dhan ki ropai kab karein", "", "???", "hello"]
)
def test_unrelated_questions_return_nothing(question: str) -> None:
    assert INDEX.search(question, "wheat") == []


def test_ordinals_do_not_block_an_answer() -> None:
    hits = GuideIndex.from_folder(DATA_DIR).search("gehu mein pehli sinchai kab", "wheat")
    assert hits[0].guide["id"] == "wheat.irrigation"
