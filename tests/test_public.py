"""The public demo: many visitors, no login, one slow model."""

import dataclasses
import os
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import app as app_module
from app import create_app
from kisan_sathi.visitors import KEEP_SECONDS, Visitors
from tests.conftest import FakeModel, make_settings

ANU, BALA = {"X-Visitor": "a" * 36}, {"X-Visitor": "b" * 36}
SALE = {"date": "2026-12-01", "type": "sale", "item": "wheat", "amount": 100}


@pytest.fixture
def public(tmp_path: Path) -> TestClient:
    settings = dataclasses.replace(make_settings(tmp_path), public=True)
    return TestClient(create_app(settings, FakeModel()))


def test_visitors_never_see_each_others_data(public: TestClient) -> None:
    for visitor in (ANU, BALA):
        public.delete("/api/ledger", headers=visitor)  # the samples
    entry = public.post("/api/ledger", json=SALE, headers=ANU).json()
    assert public.get("/api/ledger", headers=BALA).json()["entries"] == []
    assert public.delete(f"/api/ledger/{entry['id']}", headers=BALA).status_code == 404
    assert public.delete("/api/data", headers=BALA).status_code == 204
    assert len(public.get("/api/ledger", headers=ANU).json()["entries"]) == 1
    assert "wheat" not in public.get("/api/ledger/export", headers=BALA).text


@pytest.mark.parametrize("headers", [{}, {"X-Visitor": "short"}, {"X-Visitor": "../" * 12}])
def test_a_missing_or_odd_visitor_id_is_refused(public: TestClient, headers: dict) -> None:
    for path in ("/api/ledger", "/api/profile", "/api/calendars", "/api/ledger/export"):
        assert public.get(path, headers=headers).status_code == 422


def test_data_is_deleted_after_a_day_without_a_visit(tmp_path: Path) -> None:
    visitors = Visitors(tmp_path)
    old = visitors.database("a" * 36)
    old.save_profile("Anu", "UP", "Kanpur", "hi")
    recent = visitors.database("b" * 36)
    past = time.time() - KEEP_SECONDS - 5
    os.utime(old.path, (past, past))
    visitors.database("c" * 36)
    assert not old.path.exists() and recent.path.exists()
    assert visitors.database("a" * 36).get_profile() is None


def test_extra_questions_are_refused_and_places_are_given_back(
    public: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    form = {"message": "late blight on potato", "lang": "en", "crop": "potato"}
    for _ in range(app_module.MAX_WAITING + 2):  # each finished answer frees its place
        assert public.post("/api/ask", data=form).status_code == 200
    monkeypatch.setattr(app_module, "MAX_WAITING", 0)
    full = TestClient(create_app(make_settings(tmp_path), FakeModel()))
    refused = full.post("/api/ask", data=form)
    assert (refused.status_code, refused.json()["error"]["code"]) == (429, "busy")


def test_samples_are_marked_and_do_not_come_back(public: TestClient) -> None:
    entries = public.get("/api/ledger", headers=ANU).json()["entries"]
    assert entries and all(e["created_at"] == "sample" for e in entries)
    assert public.post("/api/ledger", json=SALE, headers=ANU).json()["created_at"] != "sample"
    public.delete("/api/data", headers=ANU)
    assert public.get("/api/ledger", headers=ANU).json()["entries"] == []


def test_the_farmers_own_ledger_starts_empty(tmp_path: Path) -> None:
    own = TestClient(create_app(make_settings(tmp_path), FakeModel()))
    assert own.get("/api/ledger").json()["entries"] == []


def test_a_new_visitor_has_a_marked_sample_field_without_reminders(public: TestClient) -> None:
    [field] = public.get("/api/calendars", headers=ANU).json()
    assert field["sample"] and field["area"] == 2
    assert public.get("/api/nudges", headers=ANU).json() == []
    form = {"message": "when should I water wheat", "lang": "en", "crop": "wheat"}
    answer = public.post("/api/ask", data=form, headers=ANU).text
    assert "Sample farm" in answer
    seed = {"message": "how much wheat seed", "lang": "en", "crop": "wheat"}
    assert (
        "Sample farm \u00b7 For your field" in public.post("/api/ask", data=seed, headers=ANU).text
    )
    assert "Sample farm" not in public.post("/api/ask", data=form).text
