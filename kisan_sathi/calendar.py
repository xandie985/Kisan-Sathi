"""Crop calendar arithmetic and reminders. Pure functions; no database, no clock."""

import json
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any

TEMPLATES_PATH = Path(__file__).parent / "data" / "crop_calendar.json"

STATE_ORDER = {"overdue": 0, "today": 1, "upcoming": 2}

NUDGE_TEXT = {
    "en": {
        "today": "{crop}: due now - {action}",
        "upcoming": "{crop}: in {days} day(s) - {action}",
        "overdue": "{crop}: overdue by {days} day(s) - {action}",
    },
    "hi": {
        "today": "{crop}: अभी करने का समय है - {action}",
        "upcoming": "{crop}: {days} दिन बाद - {action}",
        "overdue": "{crop}: {days} दिन से बाकी - {action}",
    },
    "hinglish": {
        "today": "{crop}: abhi karne ka samay hai - {action}",
        "upcoming": "{crop}: {days} din baad - {action}",
        "overdue": "{crop}: {days} din se baaki - {action}",
    },
}


@lru_cache
def load_templates(path: Path = TEMPLATES_PATH) -> dict[str, Any]:
    """Read the crop calendar JSON once per path. Treat the result as read-only."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_tasks(
    crop: str, sow_date: date, templates: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    """Date each stage of a crop; day_offset and window are days after sowing."""
    templates = load_templates() if templates is None else templates
    if crop not in templates:
        raise ValueError(f"unknown crop: {crop}")

    def after_sowing(days: int) -> str:
        return (sow_date + timedelta(days=days)).isoformat()

    return [
        {
            "stage": stage["key"],
            "action": dict(stage["action"]),
            "advice": dict(stage["advice"]),
            "target_date": after_sowing(stage["day_offset"]),
            "window_start": after_sowing(stage["window"][0]),
            "window_end": after_sowing(stage["window"][1]),
        }
        for stage in templates[crop]["stages"]
    ]


def _state_and_days(task: dict[str, Any], today: date) -> tuple[str, int]:
    """Days counts to the window opening (upcoming) or since it closed (overdue)."""
    start = date.fromisoformat(task["window_start"])
    end = date.fromisoformat(task["window_end"])
    if today < start:
        return "upcoming", (start - today).days
    if today > end:
        return "overdue", (today - end).days
    return "today", 0


def build_nudges(
    calendars: list[dict[str, Any]],
    lang: str,
    today: date,
    templates: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """One nudge per calendar for its earliest pending task, most urgent first."""
    if lang not in NUDGE_TEXT:
        raise ValueError(f"unknown language: {lang}")
    templates = load_templates() if templates is None and calendars else templates or {}
    nudges = []
    for calendar in calendars:
        pending = [task for task in calendar["tasks"] if task["status"] == "pending"]
        if not pending:
            continue
        task = min(pending, key=lambda t: (t["target_date"], t["window_start"]))
        state, days = _state_and_days(task, today)
        crop = templates.get(calendar["crop"], {}).get("display", {}).get(lang, calendar["crop"])
        if calendar.get("variety"):
            crop = f"{crop} ({calendar['variety']})"
        text = NUDGE_TEXT[lang][state].format(crop=crop, days=days, action=task["action"][lang])
        nudges.append(
            {
                "calendar_id": calendar["id"],
                "crop": calendar["crop"],
                "task_id": task["id"],
                "text": text,
                "state": state,
                "days": days,
            }
        )
    # Longest overdue first; soonest upcoming first.
    return sorted(
        nudges,
        key=lambda n: (
            STATE_ORDER[n["state"]],
            -n["days"] if n["state"] == "overdue" else n["days"],
        ),
    )
