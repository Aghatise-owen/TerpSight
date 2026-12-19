"""Filter, de-duplicate and window the parsed events."""
from __future__ import annotations

import re
from datetime import datetime, timedelta

# Internal department business that students can't (or don't want to) attend.
INTERNAL_RE = re.compile(
    r"\b(meeting|committee|APT|FFL|faculty|staff|retreat|town hall|"
    r"teaching|course design|syllabus|grading|assignments?|student feedback|"
    r"office hours)\b",
    re.IGNORECASE,
)

# For the campus-wide calendar, keep only events that look like tech.
TECH_RE = re.compile(
    r"\b(AI|AIM|artificial intelligence|machine learning|ML|LLMs?|deep learning|"
    r"neural|NLP|language models?|data|analytics|python|R|SQL|tableau|"
    r"computer|computing|computational|software|coding|programming|cyber|"
    r"security|robot\w*|quantum|algorithm\w*|hackathon|tech|ArcGIS|GIS|"
    r"visuali[sz]ation|data viz|HCI|vision)\b",
    re.IGNORECASE,
)


def is_internal(event: dict) -> bool:
    return bool(INTERNAL_RE.search(event["title"]))


def is_relevant(event: dict) -> bool:
    """CS department events are relevant by default; campus events need a tech keyword."""
    if event["source"] == "cs":
        return True
    return bool(TECH_RE.search(f'{event["title"]} {event["description"]}'))


def _key(event: dict) -> tuple[str, str]:
    title = re.sub(r"[^a-z0-9]+", " ", event["title"].lower()).strip()
    return title, event["start"].date().isoformat()


def dedupe(events: list[dict]) -> list[dict]:
    """Merge events with the same title on the same day.

    The CS feed is richer, so its copy wins; blank fields are filled from the
    other copy.
    """
    merged: dict[tuple[str, str], dict] = {}
    rank = {"cs": 0}
    for event in sorted(events, key=lambda e: rank.get(e["source"], 1)):
        key = _key(event)
        if key not in merged:
            merged[key] = dict(event, sources=[event["source"]])
            continue
        kept = merged[key]
        for field in ("location", "url", "description"):
            if not kept[field] and event[field]:
                kept[field] = event[field]
        if event["source"] not in kept["sources"]:
            kept["sources"].append(event["source"])
    return list(merged.values())


def clean(events: list[dict], now: datetime, days_ahead: int = 120) -> list[dict]:
    """Full cleaning step: drop junk, past and far-future events, then dedupe."""
    horizon = now + timedelta(days=days_ahead)
    kept = [
        e
        for e in events
        if e["end"] >= now
        and e["start"] <= horizon
        and not is_internal(e)
        and is_relevant(e)
        # Multi-week exhibits clutter a weekly list.
        and (e["end"] - e["start"]) <= timedelta(days=3)
    ]
    return sorted(dedupe(kept), key=lambda e: e["start"])
