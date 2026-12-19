// Small pure helpers, kept apart from the page code so they're easy to test.

export const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const TZ = "America/New_York"; // every event is in College Park

export function formatWhen(e) {
  const start = new Date(e.start);
  const day = start.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric", timeZone: TZ });
  if (e.all_day) return `${day} · all day`;
  const t = (d) => d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZone: TZ });
  const end = new Date(e.end);
  return end > start ? `${day} · ${t(start)} – ${t(end)}` : `${day} · ${t(start)}`;
}

export function inWeek(e, now = new Date()) {
  const weekEnd = new Date(now.getTime() + 7 * 24 * 3600 * 1000);
  return new Date(e.start) <= weekEnd && new Date(e.end) >= now;
}

// Google Calendar "template" link: opens a prefilled event, no API or sign-in on our side.
export function calendarLink(e) {
  const stamp = (iso) => new Date(iso).toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
  const ymd = (iso) => iso.slice(0, 10).replace(/-/g, "");
  let dates;
  if (e.all_day) {
    // Event times are Eastern-local ISO strings, so the first 10 characters are the local date.
    // Google wants an exclusive end date, which is exactly what iCal all-day events give us.
    let end = ymd(e.end);
    if (e.end <= e.start) {
      const [y, m, d] = e.start.slice(0, 10).split("-").map(Number);
      end = new Date(Date.UTC(y, m - 1, d + 1)).toISOString().slice(0, 10).replace(/-/g, "");
    }
    dates = `${ymd(e.start)}/${end}`;
  } else {
    dates = `${stamp(e.start)}/${stamp(e.end > e.start ? e.end : e.start)}`;
  }
  const params = new URLSearchParams({
    action: "TEMPLATE",
    text: e.title,
    dates,
    location: e.location || "University of Maryland, College Park",
    details: `${e.url ? e.url + "\n\n" : ""}Found on Terp Sight (score ${e.score}/100).`,
  });
  return `https://calendar.google.com/calendar/render?${params}`;
}

const KEY = "terpsight-saved-v1";
export function loadSaved() {
  try {
    const value = JSON.parse(localStorage.getItem(KEY) || "{}");
    return value && typeof value === "object" ? value : {};
  } catch {
    return {}; // corrupted or blocked storage: start fresh rather than crash
  }
}
export function storeSaved(saved) {
  try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch { /* private mode: keep in memory */ }
}
