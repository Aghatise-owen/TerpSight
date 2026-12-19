# Data sources (checked 2026-12-19)

Both v1 sources publish **iCal feeds** (an .ics file: the standard text format
calendar apps use to share events). That means no scraping of web pages and
no API key.

## 1. UMD CS department calendar
- Feed: `https://www.cs.umd.edu/events/ical/umdcs_calendar.ics`
- 277 events (Nov 2025 to May 2027); 29 upcoming as of today.
- Rich fields: title, start/end with time zone, location, official URL,
  description on most events.
- Catch: most upcoming entries are internal (CS APT Meeting, FFL, Instructional
  Faculty Meeting, Education Committee). Needs a filter. The good items are
  talks, PhD proposals/defenses and seminars.
- Polite use: robots.txt asks for 2 seconds between requests. We fetch once a
  day, so that is fine.

## 2. UMD campus calendar (calendar.umd.edu)
- Feed per category: `https://calendar.umd.edu/category/export/<category>`
- Best categories for us: `research` (36 events: AIM AI talks, Intro to Python,
  Intro to R, Data Viz with Tableau) and `academics` (76, overlaps research).
  `current-students` is mostly sports and arts.
- Catch: thin feed. Only title, start, end. No location, no link, and times
  have no time zone (we treat them as Eastern). Same event appears in several
  categories, so we dedupe by its UID (unique id).
- Possible fix for missing links/locations: read each event's public page.
  Decide in Phase 2; keep v1 simple first.

## Terms
Neither site posts specific terms for the feeds. They are published for the
public to subscribe to. We will: credit each source on the site, link to the
official event page, fetch at most daily, and not copy long descriptions.

## Candidates for v2 (not verified yet)
- TerpLink (student clubs, includes many tech club events).
- Bitcamp, Technica and other UMD hackathon sites.
