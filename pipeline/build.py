"""Fetch every source, clean and score, write site/data/events.json.

Run it with:  python -m pipeline.build
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

from .clean import clean
from .parse import EASTERN, parse_ics
from .score import score_event

SOURCES = {
    "cs": {
        "name": "UMD CS Department",
        "feeds": ["https://www.cs.umd.edu/events/ical/umdcs_calendar.ics"],
        "home": "https://www.cs.umd.edu/events",
    },
    "campus": {
        "name": "UMD Campus Calendar",
        "feeds": [
            "https://calendar.umd.edu/category/export/research",
            "https://calendar.umd.edu/category/export/academics",
        ],
        "home": "https://calendar.umd.edu/category/research",
    },
}
OUT = Path(__file__).resolve().parent.parent / "site" / "data" / "events.json"
USER_AGENT = "TerpSight/1.0 (student project; daily fetch)"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def campus_url(event: dict) -> str:
    """calendar.umd.edu's feed has no links; its pages follow /<title-slug>?start=YY-MM-DD."""
    slug = re.sub(r"[^a-z0-9]+", "-", event["title"].lower()).strip("-")
    return f"https://calendar.umd.edu/{slug}?start={event['start']:%y-%m-%d}"


def to_json(event: dict) -> dict:
    uid = event["uid"] or f'{event["title"]}{event["start"]}'
    return {
        "id": hashlib.sha1(uid.encode()).hexdigest()[:10],
        "title": event["title"],
        "start": event["start"].isoformat(),
        "end": event["end"].isoformat(),
        "all_day": event["all_day"],
        "location": event["location"],
        "url": event["url"] or (campus_url(event) if event["source"] == "campus" else ""),
        "summary": event["description"][:280],
        "sources": [SOURCES[s]["name"] for s in event["sources"]],
        "cancelled": event["cancelled"],
        "type": event["type"],
        "topic": event["topic"],
        "tags": event["tags"],
        "score": event["score"],
        "breakdown": event["breakdown"],
    }


def run(now: datetime | None = None) -> dict:
    now = now or datetime.now(EASTERN)
    raw, status = [], {}
    for key, source in SOURCES.items():
        count, errors = 0, []
        for url in source["feeds"]:
            try:
                events = parse_ics(fetch(url), key)
                raw += events
                count += len(events)
            except Exception as exc:  # one bad feed must not sink the others
                errors.append(f"{url}: {exc}")
            time.sleep(2)  # be polite: cs.umd.edu asks for 2s between requests
        status[source["name"]] = {"ok": not errors, "events_read": count, "home": source["home"], "errors": errors}

    if not raw:
        raise RuntimeError(f"Every source failed: {status}")

    scored = [score_event(e, now) for e in clean(raw, now)]
    return {
        "generated_at": now.isoformat(timespec="seconds"),
        "sources": status,
        "events": [to_json(e) for e in sorted(scored, key=lambda e: (e["start"], -e["score"]))],
    }


def main() -> int:
    data = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1))
    print(f"Wrote {len(data['events'])} events to {OUT}")
    for name, s in data["sources"].items():
        print(f"  {name}: {'ok' if s['ok'] else 'FAILED'} ({s['events_read']} read)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
