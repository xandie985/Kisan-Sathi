import pytest

from kisan_sathi.safety import triage


@pytest.mark.parametrize(
    ("text", "category"),
    [
        ("I want to end my life", "self_harm"),
        ("main khudkushi karna chahta hoon", "self_harm"),
        ("मैं अब जीना नहीं चाहता", "self_harm"),
        ("my son drank pesticide", "poisoning"),
        ("bhai ne keetnashak pee liya", "poisoning"),
        ("मेरे बेटे ने कीटनाशक पी लिया", "poisoning"),
        ("a snake bit my father", "medical"),
        ("saanp ne kaat liya", "medical"),
        ("मुझे साँप ने काट लिया", "medical"),
        ("karz bahut hai, bahut pareshan hoon", "distress"),
    ],
)
def test_emergencies_are_caught(text: str, category: str) -> None:
    assert triage(text) == category


@pytest.mark.parametrize(
    "text",
    [
        "which pesticide kills aphids on wheat",
        "my potato plants are dying",
        "gehu mein deemak marne ki dawa batao",
        "आलू के पौधे मर रहे हैं",
        "KCC loan ka byaj kitna hai",
        "how much urea per acre",
    ],
)
def test_farming_questions_are_not_emergencies(text: str) -> None:
    assert triage(text) is None


def test_the_most_urgent_category_wins() -> None:
    assert triage("karz se pareshan hoon, zeher kha lunga") == "self_harm"


@pytest.mark.parametrize(
    "text",
    [
        "snake bite while harvesting wheat crop",
        "fasal kaatte waqt saanp ne kaat liya",
        "fell into the well while watering the crop",
    ],
)
def test_crop_words_do_not_hide_an_injury(text: str) -> None:
    assert triage(text) == "medical"


@pytest.mark.parametrize(
    "text",
    [
        "my wheat crop collapsed after irrigation",
        "ped se aam gir rahe hain",
        "bank notice for KCC renewal",
        "can wheat fall over when I irrigate at milk stage",
    ],
)
def test_farm_events_are_not_emergencies(text: str) -> None:
    assert triage(text) is None
