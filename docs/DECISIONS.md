# Decision log (for interviews: "why did you do it this way?")

1. **iCal feeds, not scraping.** Both UMD calendars publish feeds. Feeds are
   stable and meant for reuse; scraped HTML breaks when a site is redesigned.
2. **No backend or database.** A daily script writes one JSON file; the site
   is static. Free, fast, nothing to hack or keep running.
3. **Saved events in the browser.** No accounts means no passwords to protect
   and zero sign-up friction for students.
4. **Campus only for v1.** Prove the core works before adding more sources
   (advice from Maxwell Myers' live session).
5. **Treat calendar.umd.edu times as Eastern.** Its feed has no time zone;
   without this, events would show at the wrong hour for some users.
6. **Location points dropped, score rescaled to 100.** Every v1 event is on
   campus, so 15 identical points told students nothing. (Owen, 2026-12-19)
7. **Data is built in CI, not committed.** The deploy job fetches fresh
   events each run, so the repo history has code only, with no daily bot commits.
8. **Tests gate the deploy.** If a test fails, the old site stays up instead
   of a broken one.
9. **Escape every feed string before showing it.** Feed text comes from
   other people's systems; escaping blocks HTML injection.
