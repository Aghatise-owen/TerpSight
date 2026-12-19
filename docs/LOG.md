# Session log

## 2026-12-19 (Phase 1, session 1)
1. Renamed to Terp Sight; working folder is ~/Documents/Event Planner Project.
2. Verified both UMD sources publish iCal feeds; CS feed is rich but noisy,
   campus feed is clean but thin (DATA_SOURCES.md).
3. Drafted PRD with named user and definition of done; drafted PLAN with stack.
4. Studied Owen's portfolio design (read only) for colors, fonts, layout.
5. Next: Owen confirms stack + scoring, Kiro writes spec, create GitHub repo.

## 2026-12-19 (Phase 2, session 2)
1. Owen approved the stack and scoring (location points dropped, rescaled to 100); he created the repo.
2. Built the Python pipeline (parse, clean, score, build): 333 raw events cut to 15 useful ones.
3. Built the 3-screen site in Owen's portfolio style; saved events use localStorage.
4. 22 Python tests + 5 JavaScript tests; GitHub Actions runs them, then refreshes data daily and deploys.
5. Next: turn on GitHub Pages, test on a phone, start Phase 3 (Break).
