from datetime import date

import pytest

from kisan_sathi.ledger import find_numbers, parse, parse_with_model, parse_with_rules, read_date
from tests.conftest import FakeModel

TODAY = date(2026, 12, 23)


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("paanch sau", 500),
        ("do hazaar paanch sau", 2500),
        ("dhai hazaar", 2500),
        ("dedh sau", 150),
        ("sawa lakh", 125000),
        ("saadhe teen hazaar", 3500),
        ("ढाई हज़ार", 2500),
        ("six hundred and fifty", 650),
        ("2 hazaar 5 sau", 2500),
    ],
)
def test_number_words(text: str, value: float) -> None:
    assert [n.value for n in find_numbers(text.split())] == [value]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("sold today", "2026-12-23"),
        ("kal becha", "2026-12-22"),
        ("परसों बेचा", "2026-12-21"),
        ("on 5 December", "2026-12-05"),
        ("21/12/2026 ko", "2026-12-21"),
        ("30 December", "2025-12-30"),
    ],
)
def test_dates(text: str, expected: str) -> None:
    assert read_date(text, TODAY)[0].isoformat() == expected


def test_total_is_not_confused_with_quantity() -> None:
    entry = parse_with_rules("sold 40 kg wheat for 1200 rupees", TODAY)
    assert (entry.quantity, entry.unit, entry.amount, entry.type) == (40, "kg", 1200, "sale")


def test_rate_is_multiplied_by_code() -> None:
    entry = parse_with_rules("aaj 5 quintal gehu becha 2400 rupaye quintal ke bhav se", TODAY)
    assert (entry.quantity, entry.amount, entry.type) == (5, 12000, "sale")


def extraction(**changes: object) -> dict[str, object]:
    base = {
        "item": "wheat",
        "quantity": 5,
        "unit": "quintal",
        "price_per_unit": 2400,
        "total_price": None,
        "type": "sale",
    }
    return base | changes


def test_model_labels_and_code_calculates() -> None:
    entry = parse_with_model("5 quintal at 2400", TODAY, FakeModel(extracted=extraction()))
    assert entry is not None and entry.amount == 12000


def test_a_number_the_farmer_never_said_is_rejected() -> None:
    model = FakeModel(extracted=extraction(price_per_unit=2500))
    assert parse_with_model("sold 5 quintal wheat at 2400", TODAY, model) is None


def test_model_only_fills_what_rules_missed() -> None:
    model = FakeModel(extracted=extraction(item="mustard", type="purchase"))
    entry = parse("sold 5 quintal at 2400 per quintal", TODAY, model)
    assert (entry.method, entry.item, entry.type) == ("llm", "mustard", "sale")
    assert parse("sold 5 kg wheat for 100 rupees", TODAY, model).method == "rules"


def test_missing_model_falls_back_to_rules() -> None:
    assert parse("sold 5 kg wheat for 100 rupees", TODAY, FakeModel()).method == "rules"


def test_missing_values_are_flagged_not_guessed() -> None:
    entry = parse_with_rules("8 quintal gehu becha, paisa baad mein", TODAY)
    assert entry.amount is None and "amount_missing" in entry.warnings


@pytest.mark.parametrize(
    ("text", "amount", "warning"),
    [
        ("sold 100 kg potato at rs 1200 per quintal", 1200, None),
        ("sold 2 quintal wheat at 25 per kg", 5000, None),
        ("sold 5 quintal wheat at 2400", None, "amount_unclear"),
        ("bought DAP 2 bag 2700 mein, 200 bhada diya", None, "amount_unclear"),
        ("2 kilo beej 30 mein liya", 30, None),
        ("maine mazdoor ko 500 di", 500, None),
        ("wheat 9 quintal gone to the mill, 2450 each quintal", 22050, "type_missing"),
    ],
)
def test_amounts_found_in_review(text: str, amount: float | None, warning: str | None) -> None:
    entry = parse_with_rules(text, date(2026, 12, 23))
    assert entry.amount == amount
    assert entry.warnings == ([warning] if warning else [])


def test_day_before_yesterday() -> None:
    entry = parse_with_rules("day before yesterday sold wheat for 500", date(2026, 12, 23))
    assert entry.date == "2026-12-21"
