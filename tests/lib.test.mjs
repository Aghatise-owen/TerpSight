// Front-end helper tests. Run with: node --test tests/
import { test } from "node:test";
import assert from "node:assert/strict";
import { calendarLink, esc, formatWhen, inWeek } from "../site/lib.js";

const ev = { title: "Intro to Python", start: "2027-02-09T13:00:00-05:00", end: "2027-02-09T14:00:00-05:00", all_day: false, location: "", url: "", score: 72 };

test("calendar link uses UTC times", () => {
  const url = new URL(calendarLink(ev));
  assert.equal(url.searchParams.get("dates"), "20270209T180000Z/20270209T190000Z");
  assert.equal(url.searchParams.get("text"), "Intro to Python");
});

test("all-day calendar link ends the next day", () => {
  const url = new URL(calendarLink({ ...ev, all_day: true, start: "2026-12-22T00:00:00-05:00", end: "2026-12-22T00:00:00-05:00" }));
  assert.equal(url.searchParams.get("dates"), "20261222/20261223");
});

test("times show in Eastern time whatever the computer's zone", () => {
  assert.equal(formatWhen(ev), "Tue, Feb 9 · 1:00 PM – 2:00 PM");
});

test("this week window", () => {
  const now = new Date("2027-02-05T12:00:00-05:00");
  assert.ok(inWeek(ev, now));
  assert.ok(!inWeek(ev, new Date("2027-01-20T12:00:00-05:00")));
  assert.ok(!inWeek(ev, new Date("2027-02-10T12:00:00-05:00")));
});

test("titles are escaped so a feed can't inject HTML", () => {
  assert.equal(esc('<img src=x onerror="alert(1)">'), "&lt;img src=x onerror=&quot;alert(1)&quot;&gt;");
});
