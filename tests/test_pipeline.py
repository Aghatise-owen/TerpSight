"""Tests for the data pipeline. Each test is one way real feeds can break."""
from datetime import datetime, timedelta
from pathlib import Path

from pipeline.clean import clean, dedupe
from pipeline.parse import EASTERN, clean_location, parse_ics
from pipeline.score import score_event

FIXTURES = Path(__file__).parent / "fixtures"
NOW = datetime(2026, 12, 19, 9, 0, tzinfo=EASTERN)


def ics(*events: str) -> str:
    body = "\n".join(f"BEGIN:VEVENT\n{e.strip()}\nEND:VEVENT" for e in events)
    return f"BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:test\n{body}\nEND:VCALENDAR\n"


def one(source="cs", **fields):
    lines = {"UID": "x1", "SUMMARY": "Talk", "DTSTART": "20261221T140000Z", "DTEND": "20261221T150000Z"}
    lines.update({k.upper(): v for k, v in fields.items()})
    text = "\n".join(f"{k}:{v}" for k, v in lines.items() if v is not None)
    return parse_ics(ics(text), source)


# ---------- parsing ----------

def test_parses_real_cs_feed():
    events = parse_ics((FIXTURES / "cs_sample_full.ics").read_bytes(), "cs")
    assert len(events) > 200
    assert all(e["start"].tzinfo is not None for e in events)


def test_parses_real_campus_feed():
    events = parse_ics((FIXTURES / "campus_research_full.ics").read_bytes(), "campus")
    assert any("Python" in e["title"] for e in events)


def test_floating_time_is_treated_as_eastern():
    # calendar.umd.edu sends times with no zone; 1 PM must stay 1 PM in College Park.
    [e] = one("campus", DTSTART="20270209T130000", DTEND="20270209T140000")
    assert e["start"].hour == 13 and e["start"].utcoffset() == timedelta(hours=-5)


def test_utc_time_is_converted_to_eastern():
    [e] = one(DTSTART="20261221T190000Z", DTEND="20261221T200000Z")
    assert e["start"].hour == 14


def test_all_day_event():
    [e] = one(**{"DTSTART;VALUE=DATE": "20261222", "DTEND;VALUE=DATE": "20261223"}, DTSTART=None, DTEND=None)
    assert e["all_day"] is True


def test_missing_end_uses_start():
    [e] = parse_ics(ics("UID:a\nSUMMARY:Talk\nDTSTART:20261221T140000Z"), "cs")
    assert e["end"] == e["start"]


def test_event_without_date_is_skipped_not_fatal():
    events = parse_ics(ics("UID:a\nSUMMARY:No date", "UID:b\nSUMMARY:Ok\nDTSTART:20261221T140000Z"), "cs")
    assert [e["title"] for e in events] == ["Ok"]


def test_cancelled_by_status_or_title():
    assert one(STATUS="CANCELLED")[0]["cancelled"]
    assert one(SUMMARY="CANCELLED: AI Seminar")[0]["cancelled"]
    assert not one()[0]["cancelled"]


def test_zoom_link_removed_from_location():
    assert clean_location("IRB-4107 https://umd.zoom.us/j/123?pwd=abc") == "IRB-4107 (also on Zoom)"
    assert clean_location("IRB 0318") == "IRB 0318"


# ---------- cleaning ----------

def test_past_events_are_hidden():
    past = one(DTSTART="20261201T140000Z", DTEND="20261201T150000Z")
    assert clean(past, NOW) == []


def test_event_in_progress_is_kept():
    ongoing = one(DTSTART="20261219T130000Z", DTEND="20261219T180000Z")
    assert len(clean(ongoing, NOW)) == 1


def test_internal_meetings_are_filtered():
    titles = ["CS APT Meeting", "Computer Science FFL", "Education Committee Meeting - IRB 0318"]
    events = [e for t in titles for e in one(SUMMARY=t)]
    assert clean(events, NOW) == []


def test_campus_events_need_a_tech_keyword():
    basketball = one("campus", SUMMARY="Maryland Men's Basketball v. UCLA")
    python = one("campus", SUMMARY="Intro to Python")
    assert [e["title"] for e in clean(basketball + python, NOW)] == ["Intro to Python"]


def test_duplicate_across_sources_is_merged_and_keeps_richer_fields():
    campus = one("campus", SUMMARY="AIM Seminar with Dr. David Blei")
    cs = one("cs", SUMMARY="AIM Seminar With Dr. David Blei", LOCATION="Iribe 4105", URL="https://www.cs.umd.edu/e")
    [merged] = dedupe(campus + cs)
    assert merged["location"] == "Iribe 4105"
    assert sorted(merged["sources"]) == ["campus", "cs"]


def test_multi_week_exhibits_are_dropped():
    exhibit = one("campus", SUMMARY="Data exhibit", **{"DTSTART;VALUE=DATE": "20261201", "DTEND;VALUE=DATE": "20270105"}, DTSTART=None, DTEND=None)
    assert clean(exhibit, NOW) == []


def test_empty_feed_gives_empty_list():
    assert clean(parse_ics(ics(), "cs"), NOW) == []


def test_very_long_title_survives():
    long_title = "AI " + "x" * 500
    [e] = clean(one(SUMMARY=long_title), NOW)
    assert e["title"] == long_title


# ---------- scoring ----------

def scored(title, start="20270209T180000Z", source="campus"):
    [e] = one(source, SUMMARY=title, DTSTART=start, DTEND=start)
    return score_event(e, NOW)


def test_scores_stay_between_0_and_100():
    for title in ["Hackathon: AI for beginners", "PhD Defense", "Talk", "Career fair"]:
        assert 0 <= scored(title)["score"] <= 100


def test_beginner_workshop_beats_phd_proposal():
    assert scored("Intro to Python")["score"] > scored("PhD Proposal: Efficient AI Training")["score"]


def test_perfect_event_reaches_100_with_bonus():
    e = scored("AI Hackathon for beginners", start="20261220T180000Z")
    assert e["score"] == 100 and e["breakdown"]["soon"] == 5


def test_breakdown_adds_up():
    e = scored("AIM Virtual Talk Series")
    b = e["breakdown"]
    assert b["raw"] == b["type"]["points"] + b["topic"]["points"] + b["beginner"]["points"]
    assert e["score"] == round(b["raw"] / b["raw_max"] * 100) + b["soon"]


def test_tags():
    assert scored("Intro to Python")["tags"] == ["Workshop", "Data & more"]
    assert scored("AIM Seminar")["tags"] == ["Talk", "AI/ML"]
