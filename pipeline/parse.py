"""Turn an iCal (.ics) feed into a list of plain Python dicts.

Every source ends up in the same shape, so the rest of the pipeline never
has to care where an event came from.
"""
from __future__ import annotations

import re
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from icalendar import Calendar

# UMD is in College Park, Maryland. calendar.umd.edu publishes times with no
# time zone ("floating" times), so we pin them to Eastern time.
EASTERN = ZoneInfo("America/New_York")

URL_RE = re.compile(r"https?://\S+")
CANCELLED_RE = re.compile(r"\b(cancel+ed|postponed)\b", re.IGNORECASE)


def _to_datetime(value) -> tuple[datetime, bool]:
    """Return (aware datetime in Eastern time, is_all_day)."""
    if isinstance(value, datetime):
        if value.tzinfo is None:  # floating time: assume Eastern
            value = value.replace(tzinfo=EASTERN)
        return value.astimezone(EASTERN), False
    if isinstance(value, date):  # all-day event: no clock time
        return datetime.combine(value, time.min, tzinfo=EASTERN), True
    raise ValueError(f"Unsupported date value: {value!r}")


def _text(component, key: str) -> str:
    value = component.get(key)
    return " ".join(str(value).split()) if value is not None else ""


def clean_location(raw: str) -> str:
    """Strip meeting links out of the room name; note that there's a Zoom option."""
    room = URL_RE.sub("", raw).strip(" ,;-")
    if "zoom.us" in raw:
        return f"{room} (also on Zoom)" if room else "Zoom"
    return room


def parse_ics(text: str | bytes, source: str) -> list[dict]:
    """Parse one feed. Bad individual events are skipped, not fatal."""
    calendar = Calendar.from_ical(text)
    events = []
    for component in calendar.walk("VEVENT"):
        try:
            start, all_day = _to_datetime(component.decoded("DTSTART"))
            if component.get("DTEND") is not None:
                end, _ = _to_datetime(component.decoded("DTEND"))
            else:
                end = start
        except Exception:  # one malformed event must not break the feed
            continue

        title = _text(component, "SUMMARY")
        if not title:
            continue
        status = _text(component, "STATUS").upper()
        events.append(
            {
                "uid": _text(component, "UID"),
                "title": title,
                "start": start,
                "end": max(end, start),
                "all_day": all_day,
                "location": clean_location(_text(component, "LOCATION")),
                "url": _text(component, "URL"),
                "description": _text(component, "DESCRIPTION"),
                "source": source,
                "cancelled": status == "CANCELLED" or bool(CANCELLED_RE.search(title)),
            }
        )
    return events
