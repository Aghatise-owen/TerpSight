"""Tag and score events from 0 to 100, keeping the reasons.

Every v1 event is on campus, so the old 15-point location part is gone and
the remaining 80 points are rescaled to 100. A +5 bonus goes to events in the
next 3 days. Each score keeps its parts so the site can explain it.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta

# (type, points, pattern). First match wins, so order matters.
TYPES = [
    ("hackathon", 40, r"\bhack(athon|s)?\b"),
    ("career", 30, r"\b(career|internship|job|resume|recruit\w*|info(rmation)? session|fair)\b"),
    ("workshop", 25, r"\b(workshop|intro(duction)? to|bootcamp|hands-on|tutorial|meetup|data viz|lab session)\b"),
    ("phd", 10, r"\bph\.?d\.?\b|\b(dissertation|defense|proposal)\b"),
    ("research", 35, r"\b(research|symposium|showcase|poster)\b"),
    ("talk", 15, r""),  # default
]
TOPICS = [
    ("ai", 25, r"\b(AI|AIM|artificial intelligence|machine learning|ML|LLMs?|deep learning|neural|NLP|language models?|unlearning|generative)\b"),
    ("related", 18, r"\b(data|analytics|visuali[sz]ation|HCI|vision|robot\w*|python|R|SQL|tableau|GIS|ArcGIS|security|cyber|quantum)\b"),
    ("other", 10, r""),
]
BEGINNER_RE = re.compile(r"\b(intro(duction)?|beginners?|no experience|undergrad\w*|first[- ]year|101)\b", re.I)
EXPERT_RE = re.compile(r"\b(ph\.?d|dissertation|defense|proposal|seminar|colloquium)\b", re.I)

MAX_RAW = 40 + 25 + 15
SOON_BONUS = 5

TAG_LABELS = {
    "hackathon": "Hackathon", "career": "Career", "workshop": "Workshop",
    "research": "Research", "phd": "PhD talk", "talk": "Talk",
    "ai": "AI/ML", "related": "Data & more", "other": "CS",
}


def _first(rules, text):
    for name, points, pattern in rules:
        if not pattern or re.search(pattern, text, re.IGNORECASE):
            return name, points
    raise AssertionError("rules must end with a default")


def beginner_points(text: str, kind: str) -> int:
    if BEGINNER_RE.search(text) or kind in ("career", "workshop", "hackathon"):
        return 15
    if EXPERT_RE.search(text) or kind == "phd":
        return 0
    return 8


def score_event(event: dict, now: datetime) -> dict:
    text = f'{event["title"]} {event["description"][:400]}'
    kind, type_pts = _first(TYPES, text)
    topic, topic_pts = _first(TOPICS, text)
    begin_pts = beginner_points(text, kind)
    soon = timedelta(0) <= event["start"] - now <= timedelta(days=3)

    raw = type_pts + topic_pts + begin_pts
    score = round(raw / MAX_RAW * 100) + (SOON_BONUS if soon else 0)
    return dict(
        event,
        type=kind,
        topic=topic,
        tags=[TAG_LABELS[kind], TAG_LABELS[topic]],
        score=min(score, 100),
        breakdown={
            "type": {"label": TAG_LABELS[kind], "points": type_pts, "max": 40},
            "topic": {"label": TAG_LABELS[topic], "points": topic_pts, "max": 25},
            "beginner": {"points": begin_pts, "max": 15},
            "soon": SOON_BONUS if soon else 0,
            "raw": raw,
            "raw_max": MAX_RAW,
        },
    )
