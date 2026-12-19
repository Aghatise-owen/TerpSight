# Terp Sight

**The best free tech events on the University of Maryland campus each week, ranked and explained for CS students.**

UMD's tech events are spread across the CS department calendar, the campus calendar and a pile of emails. The useful ones (AI talks, intro workshops, career prep) get buried under faculty meetings and basketball games. Terp Sight pulls the official feeds every morning, removes the noise, scores every event from 0 to 100 and shows you why.

**Live site:** https://aghatise-owen.github.io/TerpSight/ (once Pages is on)
**Status:** in progress, v1 build (see [docs/PLAN.md](docs/PLAN.md))

## What it does

- **This week:** events in the next 7 days, ranked by score, with tag filters (AI/ML, Workshop, Career…).
- **Event detail:** the score broken into its parts, the official link, and a one-tap "Add to Google Calendar".
- **Saved:** star events and tick "I went". Stored in your browser, so there's no account.

## How it works

```
 UMD CS iCal feed ─┐                                         ┌─> site/data/events.json ─> static site
                   ├─> parse ─> filter ─> dedupe ─> score ──┤      (GitHub Pages)
 UMD campus feeds ─┘   (Python, runs daily in GitHub Actions)└─> tests run first; deploy stops if they fail
```

| Step | File | What it handles |
|---|---|---|
| Parse | `pipeline/parse.py` | Turns iCal into one event shape; fixes time zones (campus feed has none), all-day events, cancelled events, Zoom links in room names |
| Clean | `pipeline/clean.py` | Drops internal meetings, non-tech campus events, past events and multi-week exhibits; merges duplicates across sources |
| Score | `pipeline/score.py` | Type + topic + beginner-friendliness, rescaled to 100, +5 if it's in the next 3 days. Keeps every part so the site can explain it |
| Build | `pipeline/build.py` | Fetches the feeds politely (2s apart, once a day); one broken feed doesn't take down the others |
| Site | `site/` | Plain HTML, CSS and JavaScript: no framework and no build step |

## Key decisions

Full log in [docs/DECISIONS.md](docs/DECISIONS.md).

1. **Official iCal feeds, not scraping.** Feeds are made for reuse and don't break when a site is redesigned.
2. **No server and no database.** A daily job writes one JSON file, so hosting is free, the site is fast and there's nothing to attack.
3. **Explainable scores.** A ranked list is only useful if students trust it, so every score shows its parts.
4. **Campus only for v1.** Prove the core works before adding more sources.

## Run it yourself

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pipeline.build          # fetch and score events
python -m http.server -d site     # open http://localhost:8000
pytest -q && node --test tests/lib.test.mjs   # run the tests
```

## Tests

The tests cover the ways real feeds break: floating and UTC times, all-day events, missing end times, malformed events, cancellations, duplicates across sources, past events, internal meetings, an empty feed, very long titles, and HTML injection in titles. The front-end helpers are tested in a non-Eastern time zone to prove times always show in College Park time.

## Data sources

- [UMD Department of Computer Science events](https://www.cs.umd.edu/events)
- [UMD campus calendar](https://calendar.umd.edu) (research and academics categories)

This is a student project, not affiliated with the University of Maryland. Always check the official event page.

---
Built by **Owen Uwadiae-Odigie** · UMD
