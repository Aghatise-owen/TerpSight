// Terp Sight front end: three views on one page, picked by the URL hash.
//   #/            This week (ranked list + tag filter)
//   #/event/<id>  Event detail (score explained, calendar link)
//   #/saved       Saved events (kept in this browser)
import { calendarLink, esc, formatWhen, inWeek, loadSaved, storeSaved } from "./lib.js";

const view = document.getElementById("view");
const state = { data: null, tag: "All", saved: loadSaved() };
const FILTERS = ["All", "AI/ML", "Workshop", "Career", "Talk", "Research", "Hackathon"];

const byId = (id) => state.data.events.find((e) => e.id === id);
const isSaved = (id) => Boolean(state.saved[id]);

function starButton(e) {
  const on = isSaved(e.id);
  return `<button class="star" type="button" data-star="${esc(e.id)}" aria-pressed="${on}"
    aria-label="${on ? "Remove from saved" : "Save"}: ${esc(e.title)}">${on ? "★" : "☆"}</button>`;
}

function row(e) {
  return `<article class="row ${e.cancelled ? "cancelled" : ""}">
    <div class="num ${e.score >= 60 ? "hi" : ""}" aria-label="Score ${e.score} out of 100">${e.score}</div>
    <div>
      <h3><a href="#/event/${esc(e.id)}">${esc(e.title)}</a></h3>
      <div class="meta">${esc(formatWhen(e))}${e.location ? " · " + esc(e.location) : ""}</div>
      <div class="bar" aria-hidden="true"><i style="width:${e.score}%"></i></div>
      ${e.cancelled ? '<span class="chip cancel">Cancelled</span>' : ""}
      ${e.tags.map((t, i) => `<span class="chip ${i === 0 ? "gold" : ""}">${esc(t)}</span>`).join("")}
    </div>
    ${starButton(e)}
  </article>`;
}

function weekView() {
  const now = new Date();
  const matches = (e) => state.tag === "All" || e.tags.includes(state.tag);
  const live = state.data.events.filter((e) => new Date(e.end) >= now && matches(e));
  const week = live.filter((e) => inWeek(e, now)).sort((a, b) => b.score - a.score);
  const later = live.filter((e) => !inWeek(e, now)).slice(0, 8);

  const filters = `<div class="filters" role="group" aria-label="Filter by tag">${FILTERS.map(
    (f) => `<button type="button" data-tag="${esc(f)}" aria-pressed="${state.tag === f}">${esc(f)}</button>`
  ).join("")}</div>`;

  const weekBlock = week.length
    ? week.map(row).join("")
    : `<div class="empty"><b>Quiet week${state.tag === "All" ? "" : " for " + esc(state.tag)}.</b>
       <span class="mut">Nothing in the next 7 days. Here's what's coming up next.</span></div>`;

  view.innerHTML = `<h2>This week</h2>${filters}${weekBlock}
    ${later.length ? `<h2 style="margin-top:36px">Coming up</h2>${later.map(row).join("")}` : ""}`;
}

function detailView(id) {
  const e = byId(id);
  if (!e) {
    view.innerHTML = `<a class="back" href="#/">← This week</a><p>That event isn't listed anymore. It may be over.</p>`;
    return;
  }
  const b = e.breakdown;
  const part = (label, pts, max) => `<li><span>${esc(label)}</span>
    <span class="bar" aria-hidden="true"><i style="width:${(pts / max) * 100}%"></i></span><b>${pts}/${max}</b></li>`;
  view.innerHTML = `<a class="back" href="#/">← This week</a>
  <article class="detail">
    <div class="sc">${e.score}<span class="mut" style="font-size:24px"> / 100</span></div>
    ${e.cancelled ? '<span class="chip cancel" style="width:max-content">Cancelled</span>' : ""}
    <h2>${esc(e.title)}</h2>
    <div>${esc(formatWhen(e))}${e.location ? "<br>" + esc(e.location) : ""}</div>
    ${e.summary ? `<p class="mut">${esc(e.summary)}${e.summary.length >= 280 ? "…" : ""}</p>` : ""}
    <h3 style="font-size:24px">Why it scored ${e.score}</h3>
    <ul class="why">
      ${part("Type: " + b.type.label, b.type.points, b.type.max)}
      ${part("Topic: " + b.topic.label, b.topic.points, b.topic.max)}
      ${part("Beginner friendly", b.beginner.points, b.beginner.max)}
    </ul>
    <p class="mut" style="margin:0">${b.raw} of ${b.raw_max} points, scaled to 100${b.soon ? `, plus ${b.soon} because it's in the next 3 days` : ""}.</p>
    <div class="actions">
      ${e.url ? `<a class="btn" href="${esc(e.url)}" target="_blank" rel="noopener">Official page</a>` : ""}
      <a class="btn alt" href="${esc(calendarLink(e))}" target="_blank" rel="noopener">Add to Google Calendar</a>
      <button class="btn alt" type="button" data-star="${esc(e.id)}">${isSaved(e.id) ? "★ Saved" : "☆ Save"}</button>
    </div>
    <p class="mut" style="margin:0;font-size:14px">From ${esc(e.sources.join(" and "))}</p>
  </article>`;
}

function savedView() {
  // Saved entries keep a copy of the event, so they still show after it leaves the feed.
  const items = Object.values(state.saved).sort((a, b) => a.event.start.localeCompare(b.event.start));
  if (!items.length) {
    view.innerHTML = `<h2>Saved</h2><div class="empty"><b>Nothing saved yet.</b>
      <span class="mut">Tap ☆ on any event to keep it here. It stays in this browser, no account needed.</span></div>`;
    return;
  }
  view.innerHTML = `<h2>Saved</h2>${items
    .map(({ event: e, went }) => `${row(e)}<label class="went"><input type="checkbox" data-went="${esc(e.id)}" ${went ? "checked" : ""}> I went</label>`)
    .join("")}`;
}

function render() {
  const hash = location.hash || "#/";
  const tab = hash.startsWith("#/saved") ? "saved" : "week";
  document.querySelectorAll(".tabs a").forEach((a) => {
    if (a.dataset.tab === tab) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  const n = Object.keys(state.saved).length;
  document.getElementById("savedCount").textContent = n || "";
  if (!state.data) return;
  if (hash.startsWith("#/event/")) detailView(decodeURIComponent(hash.slice(8)));
  else if (tab === "saved") savedView();
  else weekView();
}

document.addEventListener("click", (ev) => {
  const tag = ev.target.closest("[data-tag]");
  if (tag) { state.tag = tag.dataset.tag; render(); return; }
  const star = ev.target.closest("[data-star]");
  if (star) {
    const id = star.dataset.star;
    if (isSaved(id)) delete state.saved[id];
    else {
      const event = byId(id) || state.saved[id]?.event;
      if (event) state.saved[id] = { event, went: false };
    }
    storeSaved(state.saved);
    render();
  }
});
document.addEventListener("change", (ev) => {
  const box = ev.target.closest("[data-went]");
  if (box && state.saved[box.dataset.went]) {
    state.saved[box.dataset.went].went = box.checked;
    storeSaved(state.saved);
  }
});
window.addEventListener("hashchange", () => { render(); window.scrollTo(0, 0); });

async function load() {
  render();
  try {
    const res = await fetch("data/events.json", { cache: "no-cache" });
    if (!res.ok) throw new Error(res.status);
    state.data = await res.json();
    const updated = new Date(state.data.generated_at).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" });
    document.getElementById("sources").innerHTML = `Updated ${esc(updated)}. Sources: ${Object.entries(state.data.sources)
      .map(([name, s]) => `<a href="${esc(s.home)}">${esc(name)}</a>${s.ok ? "" : " (not reachable today)"}`)
      .join(" and ")}.`;
    render();
  } catch {
    // Offline or the data file is missing: saved events still work.
    state.data = { events: [], sources: {} };
    render();
    if (!location.hash.startsWith("#/saved")) {
      view.insertAdjacentHTML("afterbegin", `<div class="empty" style="margin-bottom:16px"><b>Couldn't load events.</b>
        <span class="mut">Check your connection and refresh. Your saved events are still here.</span></div>`);
    }
  }
}
load();
