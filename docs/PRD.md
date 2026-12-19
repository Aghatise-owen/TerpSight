# Terp Sight: Product Requirements (v1 draft)

Status: draft for Owen's review, 2026-12-19

## Problem
UMD CS students miss good free tech events because they are scattered across
the CS department calendar, the university calendar, club pages and email. The
useful ones (AI talks, Python workshops, career prep) are buried under faculty
meetings, sports and arts listings.

## The user (a named person, not "people")
**Maya, a first- or second-year UMD CS student** who wants internships and
research, has about 3 free evenings a week, and checks her phone between
classes. She does not want to read 10 websites or sign up for anything.

## The one thing that must work
Open the site and, in under 10 seconds, see this week's best free tech events
on campus, ranked, with a one-line reason for each.

## v1 features
1. **This Week**: events for the next 7 days, sorted by score, with tag
   filters (AI/ML, Career, Workshop, Talk, Research).
2. **Event detail**: why it scored what it did (the score broken into parts),
   time, place, a link to the official page, and an "Add to Google Calendar"
   button (a prefilled link; no sign-in, no Google API).
3. **Saved**: star events; they are kept in the browser (localStorage) and
   survive a refresh. An "I went" checkmark.
4. **Fresh data, no server**: a script pulls the UMD feeds once a day, cleans
   and scores them, and writes one events.json file the site reads.

## Out of scope for v1
- Accounts, logins, a database, or a backend server.
- Off-campus events (DC, Northern Virginia, online-only). Maybe v2.
- Club events from TerpLink, Handshake, email parsing. Maybe v2.
- Push notifications or emails.
- Anything that touches Owen's Conference Event Simulator, his scheduled
  tasks or his "CS Calender".

## Definition of done (v1)
- [ ] 2 UMD sources connected (CS department iCal + calendar.umd.edu iCal).
- [ ] Non-events filtered out (faculty meetings, committee meetings).
- [ ] Duplicates merged, past events hidden, times correct in Eastern time.
- [ ] Every event scored and tagged; score reason visible on the detail view.
- [ ] Tag filter works; empty week shows a friendly message.
- [ ] "Add to Google Calendar" link opens a correct prefilled event.
- [ ] Saved events survive a page refresh.
- [ ] Data refreshes daily by itself (GitHub Actions).
- [ ] Automated tests for the parser, filter and scoring pass in CI.
- [ ] Works on a phone and a laptop; passes a basic accessibility check.
- [ ] Deployed free on GitHub Pages; public repo with README + screenshots.
- [ ] Tested by 3 UMD students; problems found and fixed are logged.
