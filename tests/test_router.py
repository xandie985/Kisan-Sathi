import pytest

from kisan_sathi.config import DATA_DIR
from kisan_sathi.retrieval import GuideIndex, Thresholds
from kisan_sathi.router import find_guides
from tests.conftest import FakeModel

INDEX = GuideIndex.from_folder(DATA_DIR)
UNSURE = GuideIndex(INDEX.guides, thresholds=Thresholds(min_coverage=1.1))
QUESTION = "late blight on potato"


def test_confident_search_does_not_call_the_model() -> None:
    model = FakeModel(extracted={"guide": 0})
    assert find_guides(QUESTION, "potato", INDEX, model)[0].guide["id"] == "potato.late_blight"


def test_model_picks_from_the_list_when_search_is_unsure() -> None:
    second = UNSURE.pool(QUESTION, "potato")[1]
    picked = find_guides(QUESTION, "potato", UNSURE, FakeModel(extracted={"guide": 2}))
    assert [h.guide for h in picked] == [second]


def test_model_can_decline_and_demo_mode_abstains() -> None:
    assert find_guides(QUESTION, "potato", UNSURE, FakeModel(extracted={"guide": 0})) == []
    assert find_guides(QUESTION, "potato", UNSURE, None) == []


@pytest.mark.parametrize("crop", ["wheat", "potato"])
@pytest.mark.parametrize(
    "question",
    ["how often should I water", "when to water the crop", "paani kab dein", "पानी कब दें"],
)
def test_everyday_watering_questions_find_irrigation(question: str, crop: str) -> None:
    hits = find_guides(question, crop, INDEX, FakeModel(extracted={"guide": 0}))
    assert hits[0].guide["id"] == f"{crop}.irrigation"


def test_one_shared_word_in_the_text_is_not_enough() -> None:
    # The sowing guide mentions Diwali once.
    assert INDEX.search("when is diwali", "wheat")
    assert find_guides("when is diwali", "wheat", INDEX, FakeModel(extracted={"guide": 0})) == []


@pytest.mark.parametrize(
    "question",
    [
        "my plants are dying",
        "the plants look bad, what to spray",
        "my potato crop is sick",
        "फसल बीमार है",
        "paudhe mar rahe hain, kya dawa dalu",
    ],
)
def test_a_complaint_without_a_sign_is_refused(question: str) -> None:
    assert find_guides(question, "potato", INDEX, FakeModel(extracted={"guide": 1})) == []


def test_a_complaint_with_a_sign_is_answered() -> None:
    hits = find_guides("potato leaves dying with black patches", "potato", INDEX, None)
    assert hits[0].guide["id"] in ("potato.late_blight", "potato.early_blight")
