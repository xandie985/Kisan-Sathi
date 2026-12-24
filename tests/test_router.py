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


def test_model_picks_among_candidates_when_search_is_unsure() -> None:
    second = UNSURE.rank(QUESTION, "potato")[1]
    picked = find_guides(QUESTION, "potato", UNSURE, FakeModel(extracted={"guide": 2}))
    assert picked == [second]


def test_model_can_decline_and_demo_mode_abstains() -> None:
    assert find_guides(QUESTION, "potato", UNSURE, FakeModel(extracted={"guide": 0})) == []
    assert find_guides(QUESTION, "potato", UNSURE, None) == []
