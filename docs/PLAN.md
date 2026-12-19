# Terp Sight: Plan

## Recommended stack (simplest that still impresses)
| Part | Choice | Why |
|---|---|---|
| Data pipeline | Python script + `icalendar` library | Readable, one small dependency, easy to test |
| Tests | `pytest` | Standard Python testing; proves the edge cases work |
| Scheduler | GitHub Actions, daily | Free; runs the script and commits fresh events.json |
| Website | Plain HTML, CSS, JavaScript (no framework) | No build step, loads fast, every line is explainable |
| Hosting | GitHub Pages | Free, built into the repo |
| Design | Owen's portfolio style (UMD red/gold/black, Barlow fonts) | Consistent personal brand |

Installs needed later (ask Owen first): Python 3 (check if already there),
`icalendar`, `pytest`. Nothing else.

## Tasks
### Phase 1: Plan
- [x] Verify data sources (DATA_SOURCES.md)
- [x] Draft PRD + definition of done (PRD.md)
- [x] Owen confirms stack and scoring
- [ ] Kiro writes spec (requirements/design/tasks) from PRD.md; Claude reviews
- [x] Create public GitHub repo `TerpSight` (Owen's OK first)

### Phase 2: Build
- [x] Fetch both feeds; parse to one event shape
- [x] Filter internal meetings; dedupe; hide past; fix time zones
- [x] Tagging + scoring (see SCORING below)
- [x] Write events.json
- [x] Real site in Owen's style (skipped the storyboard: the design already existed)
- [x] Saved list (localStorage) + Google Calendar link
- [x] GitHub Actions: daily refresh + tests on every push
- [ ] Deploy to GitHub Pages

### Phase 3: Break
Empty week, duplicates, past events, cancelled events, offline, time zones and
all-day events, very long titles, phone vs laptop. Each gets a test.

### Phase 4: Explain
3 student tests, README with screenshots, STAR story, resume bullet.

## SCORING (0 to 100, proposed)
- Type: hackathon 40, research 35, career 30, workshop 25, talk 15
- Topic: AI/ML 25, related (data, HCI, vision) 18, other CS 10
- Beginner friendly: 0 to 15 (keyword rules, e.g. "Intro to", "no experience")
- On campus: every v1 event is on campus, so we drop the 15 points and
  rescale to 100. (Owen confirmed 2026-12-19.)
- PhD proposals/defenses count as "PhD talk" (10): very technical for most students.
- +5 if it happens within 3 days (replaces "registration closes", which the
  feeds don't include)
