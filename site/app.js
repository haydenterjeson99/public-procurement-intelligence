// New York public imagery purchases: map, detail panel, summaries and table.
// No libraries. Data comes from site/data/*.json, written by pipeline/site_data.py.
"use strict";

const SVGNS = "http://www.w3.org/2000/svg";
const LAT0 = 42.8, K = Math.cos(LAT0 * Math.PI / 180), S = 100;
const state = { view: "awards", mode: "records", county: null, place: null };
let R, B, feats = {}, byCounty = {};

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const money = (v) => v == null ? "amount not stated" : new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: v % 1 ? 2 : 0 }).format(v);
const label = (s) => String(s ?? "").replaceAll("_", " ");
const AMOUNT_TYPE = {
  estimate: "estimate", appropriation: "appropriation", budget_amendment: "budget amendment",
  authorization_ceiling: "authorized ceiling", contract_amount: "contract amount", amendment: "amendment",
  payment: "payment", contribution_ceiling: "contribution ceiling", other: "other",
};

function fmtDate(e) {
  if (!e.event_date) return "date not stated";
  if (e.date_precision === "year") return e.event_date.slice(0, 4);
  if (e.date_precision === "month") return e.event_date.slice(0, 7);
  return e.event_date;
}

function amountLabel(e) {
  // A "not to exceed" figure on a planned or budgeted step is a request, not an authorization.
  if (e.amount_type === "authorization_ceiling" && ["planned", "budgeted", "solicited"].includes(e.stage)) return "ceiling requested, not authorized";
  return AMOUNT_TYPE[e.amount_type] || "";
}

function project([lon, lat]) { return [(lon + 80) * K * S, (45.1 - lat) * S]; }

function pathFor(geom, bbox) {
  const polys = geom.type === "Polygon" ? [geom.coordinates] : geom.coordinates;
  let d = "";
  for (const poly of polys) for (const ring of poly) {
    ring.forEach((pt, i) => {
      const [x, y] = project(pt);
      bbox[0] = Math.min(bbox[0], x); bbox[1] = Math.min(bbox[1], y);
      bbox[2] = Math.max(bbox[2], x); bbox[3] = Math.max(bbox[3], y);
      d += (i ? "L" : "M") + x.toFixed(2) + "," + y.toFixed(2);
    });
    d += "Z";
  }
  return d;
}

async function load() {
  const [r, b] = await Promise.all([fetch("data/records.json").then((x) => x.json()), fetch("data/boundaries.json").then((x) => x.json())]);
  R = r; B = b;
  for (const f of B.features) {
    const bbox = [Infinity, Infinity, -Infinity, -Infinity];
    const id = f.properties.id;
    feats[id] = { id, kind: f.properties.kind, d: pathFor(f.geometry, bbox), bbox };
  }
  for (const [id, p] of Object.entries(R.places)) {
    if (p.kind === "county" || p.kind === "state") continue;
    for (const w of p.within) if (R.places[w]?.kind === "county") (byCounty[w] ||= []).push(id);
  }
  const m = R.meta;
  $("#last-checked").textContent = `Checked ${m.last_checked}`;
  drawBand();
  $("#attrib").innerHTML = `Boundaries: <a href="${esc(m.boundaries.url)}">${esc(m.boundaries.publisher)}</a>, published ${esc(m.boundaries.publication_date)}, retrieved ${esc(m.boundaries.retrieved_on)}, simplified for display. ${esc(m.boundaries.use_limitation)}`;
  const sel = $("#county-select");
  counties().forEach((id) => sel.add(new Option(R.places[id].name, id)));
  wire();
  route();
}

function drawBand() {
  const buyers = new Set(Object.values(R.projects).map((p) => p.buyer));
  const paid = Object.values(R.projects).flatMap((p) => p.events).filter((e) => e.stage === "paid").length;
  const open = allSolicitations().filter((x) => x.open).length;
  const tile = (v, k, hi) => `<div class="tile"><div class="v${hi ? " hi" : ""}">${esc(v)}</div><div class="k">${esc(k)}</div></div>`;
  $("#band").innerHTML = tile(Object.keys(R.projects).length, "Purchases tracked", true) + tile(buyers.size, "Governments buying")
    + tile(R.meta.counts.contracts, "Contracts, each counted once") + tile(paid, "Payment records found") + tile(open, "Bids open now");
  $("#opp-pill").textContent = `${open} open`;
}

const counties = () => Object.keys(R.places).filter((id) => R.places[id].kind === "county").sort((a, b) => R.places[a].name.localeCompare(R.places[b].name));

// ---------- record helpers ----------
function contractsCount(pids) { return pids.reduce((n, pid) => n + R.projects[pid].contracts.length, 0); }
function placesInCounty(cid) { return byCounty[cid] || []; }
function countyBuyerProjects(cid) {
  const ids = [cid, ...placesInCounty(cid)];
  return [...new Set(ids.flatMap((id) => R.places[id].buyer_of))];
}
function countyAreaProjects(cid) { return [...new Set(placesInCounty(cid).flatMap((id) => R.places[id].service_area_of))]; }
function coverageClass(lbl) {
  if (lbl.startsWith("Reviewed")) return "reviewed";
  if (lbl.startsWith("Partly")) return "partial";
  if (lbl.startsWith("Blocked")) return "blocked";
  return "none";
}
function countyCoverage(cid) {
  const labels = [cid, ...placesInCounty(cid)].map((id) => R.places[id].coverage_label);
  for (const k of ["Reviewed", "Partly reviewed", "Blocked by site rules"]) if (labels.some((l) => l.startsWith(k))) return k;
  return R.places[cid].coverage_label;
}

function fillFor(id) {
  const p = R.places[id];
  if (state.view === "opportunities") {
    const sol = solicitationsFor(id);
    if (sol.some((s) => s.open)) return "var(--buyer-3)";
    return sol.length ? "var(--then)" : "var(--fill-none)";
  }
  if (state.mode === "coverage") {
    const lbl = p.kind === "county" && !state.county ? countyCoverage(id) : p.coverage_label;
    return { reviewed: "var(--cov-reviewed)", partial: "var(--cov-partial)", blocked: "var(--cov-blocked)", none: "var(--fill-none)" }[coverageClass(lbl)];
  }
  const buyer = p.kind === "county" && !state.county ? countyBuyerProjects(id) : p.buyer_of;
  if (buyer.length) {
    const n = Math.max(contractsCount(buyer), 1);
    return n >= 3 ? "var(--buyer-3)" : n === 2 ? "var(--buyer-2)" : "var(--buyer-1)";
  }
  const area = p.kind === "county" && !state.county ? countyAreaProjects(id) : p.service_area_of;
  return area.length ? "url(#hatch)" : (p.kind === "village" ? "var(--village)" : "var(--fill-none)");
}

// ---------- solicitations ----------
const TODAY = new Date().toISOString().slice(0, 10);
function allSolicitations() {
  const out = [];
  for (const [pid, p] of Object.entries(R.projects)) for (const e of p.events) {
    if (e.stage !== "solicited") continue;
    out.push({ pid, title: p.title, buyer: p.buyer, buyer_jurisdiction: p.buyer_jurisdiction, e, open: !!e.deadline && e.deadline >= TODAY });
  }
  return out.sort((a, b) => (b.e.deadline || "").localeCompare(a.e.deadline || ""));
}
function solicitationsFor(id) {
  const p = R.places[id];
  return allSolicitations().filter((s) => s.buyer_jurisdiction === id || (p.kind === "county" && placesInCounty(id).includes(s.buyer_jurisdiction)));
}

// ---------- map ----------
function mkPath(id, cls) {
  const f = feats[id], p = R.places[id];
  const el = document.createElementNS(SVGNS, "path");
  el.setAttribute("d", f.d);
  el.setAttribute("class", cls);
  el.dataset.id = id;
  el.setAttribute("tabindex", "0");
  el.setAttribute("role", "button");
  el.setAttribute("aria-label", `${p.name}. ${summaryLine(id)}`);
  const t = document.createElementNS(SVGNS, "title");
  t.textContent = p.name;
  el.appendChild(t);
  return el;
}

function summaryLine(id) {
  const p = R.places[id];
  const buyer = p.kind === "county" && !state.county ? countyBuyerProjects(id) : p.buyer_of;
  const area = p.kind === "county" && !state.county ? countyAreaProjects(id) : p.service_area_of;
  return `${buyer.length} purchase records as buyer, ${area.length} as service area. Coverage: ${p.coverage_label}.`;
}

function drawMap() {
  const gc = $("#layer-counties"), gm = $("#layer-munis"), gv = $("#layer-villages");
  gc.replaceChildren(); gm.replaceChildren(); gv.replaceChildren();
  let box;
  if (!state.county) {
    for (const id of counties()) {
      const el = mkPath(id, "county");
      el.style.fill = fillFor(id);
      gc.appendChild(el);
    }
    box = [0, 0, 8 * K * S, 4.8 * S];
  } else {
    for (const id of counties()) {
      if (id === state.county) continue;
      const el = mkPath(id, "county dim");
      el.style.fill = "var(--fill-none)";
      gc.appendChild(el);
    }
    const ids = placesInCounty(state.county);
    for (const id of ids.filter((i) => R.places[i].kind !== "village")) {
      const el = mkPath(id, "muni");
      el.style.fill = fillFor(id);
      gm.appendChild(el);
    }
    for (const id of ids.filter((i) => R.places[i].kind === "village")) {
      const el = mkPath(id, "village");
      el.style.fill = fillFor(id);
      gv.appendChild(el);
    }
    const outline = mkPath(state.county, "ctx");
    outline.removeAttribute("tabindex"); outline.removeAttribute("role");
    gv.appendChild(outline);
    const b = feats[state.county].bbox, pad = Math.max(b[2] - b[0], b[3] - b[1]) * 0.06;
    box = [b[0] - pad, b[1] - pad, b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad];
  }
  $("#map").setAttribute("viewBox", box.map((v) => v.toFixed(1)).join(" "));
  // keep the service-area hatch at about the same screen size at every zoom
  const hs = (box[2] / 90).toFixed(3), pat = $("#hatch");
  pat.setAttribute("width", hs); pat.setAttribute("height", hs);
  pat.querySelector("rect").setAttribute("width", hs); pat.querySelector("rect").setAttribute("height", hs);
  const ln = pat.querySelector("line"); ln.setAttribute("y2", hs); ln.style.strokeWidth = (box[2] / 300).toFixed(3);
  const sel = state.place && document.querySelector(`#map path[data-id="${state.place}"]`);
  if (sel) { sel.classList.add("selected"); sel.parentNode.appendChild(sel); }
  drawLegend();
}

function drawLegend() {
  const sw = (fill, text) => `<span><span class="swatch" style="background:${fill}"></span>${esc(text)}</span>`;
  let h = "";
  if (state.view === "opportunities") h = sw("var(--buyer-3)", "Open bid") + sw("var(--then)", "Bid closed") + sw("var(--fill-none)", "No bid found");
  else if (state.mode === "coverage") h = sw("var(--cov-reviewed)", "Reviewed") + sw("var(--cov-partial)", "Partly reviewed") + sw("var(--cov-blocked)", "Blocked by site rules") + sw("var(--fill-none)", "Not reviewed");
  else h = sw("var(--buyer-1)", "Buyer: 1 contract or approval only") + sw("var(--buyer-2)", "Buyer: 2 contracts") + sw("var(--buyer-3)", "Buyer: 3 or more")
    + `<span><svg class="swatch" width="11" height="11"><rect width="11" height="11" fill="url(#hatch)"/></svg>Service area of another government's purchase</span>`
    + sw("var(--fill-none)", "No records found");
  if (state.county) h += `<span><span class="swatch" style="background:var(--surface);border:1px dashed var(--ink-2)"></span>Village, drawn over its town</span>`;
  $("#legend").innerHTML = h;
}

// ---------- panel ----------
function placeLink(id) { return `<button class="linklike" data-goto="${esc(id)}">${esc(R.places[id]?.name || id)}</button>`; }
function sourceLink(sid) {
  const s = R.sources[sid];
  if (!s) return esc(sid);
  return `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(sid)}</a>`;
}

const STAGE = {
  planned: "Requested or planned", budgeted: "Money set aside in a budget", solicited: "Bid issued",
  approved: "Approved", awarded: "Awarded", contracted: "Contract", amended: "Contract amended",
  paid: "Paid to date", delivered: "Delivered",
};
function sourceName(sid) {
  const s = R.sources[sid];
  if (!s) return esc(sid);
  return `<a href="${esc(s.url)}" target="_blank" rel="noopener" title="${esc(s.title)} (${esc(sid)})">${esc(s.publisher)}</a>`;
}
function partyLine(p) {
  const pts = p.events.flatMap((e) => e.parties || []);
  const from = [...new Set(pts.filter((x) => x.role === "vendor" || x.role === "seller").map((x) => x.org))];
  const buyer = p.buyer_jurisdiction && R.places[p.buyer_jurisdiction] ? placeLink(p.buyer_jurisdiction) : esc(p.buyer);
  return `Bought by ${buyer}${from.length ? ` from ${esc(from.join(", "))}` : ""}`;
}

function eventItem(e) {
  const srcs = [...new Set(e.evidence.map((v) => v.source_id))].map(sourceName).join(", ");
  const ev = e.evidence.map((v) => `<blockquote>${esc(v.passage)}<br><span class="note">${esc(label(v.field))}, ${sourceLink(v.source_id)}${v.locator ? ", " + esc(v.locator) : ""}</span></blockquote>`).join("");
  const num = e.openbook_url ? `<a href="${esc(e.openbook_url)}" target="_blank" rel="noopener">${esc(e.identifier)}</a>` : esc(e.identifier || "");
  const kind = amountLabel(e);
  const contributors = [...new Set((e.parties || []).filter((x) => x.role === "contributor").map((x) => x.org))];
  return `<li class="ev">
    <div class="ev-top"><span class="ev-stage">${esc(STAGE[e.stage] || e.stage)}</span><span class="ev-amt">${e.amount == null ? "" : money(e.amount)}</span></div>
    <div class="ev-sub">${esc(fmtDate(e))}${kind && e.amount != null ? ` · ${esc(kind)}` : ""}${num ? ` · ${num}` : ""}</div>
    ${contributors.length ? `<div class="ev-sub">Share from ${esc(contributors.join(", "))}</div>` : ""}
    <div class="ev-sub">Source: ${srcs || "none"} · checked ${esc(e.last_checked)}</div>
    ${e.link === "inferred" ? '<div class="ev-sub gap">Tied to this purchase by dates or context only</div>' : ""}
    ${ev ? `<details><summary>Show the quoted text</summary>${ev}</details>` : ""}
  </li>`;
}

function projectCard(pid, role) {
  const p = R.projects[pid];
  const areas = p.service_areas.length
    ? p.service_areas.map((a) => `${placeLink(a.jurisdiction)}${a.coverage === "partial" ? " (part)" : ""}`).join(", ")
    : "not named in the records found";
  const contracts = p.contracts.map((c) => `${esc(c.number)}: ${money(c.original)}${c.amendments ? ` plus ${money(c.amendments)} in amendments` : ""}, ${esc(c.term_start || "?")} to ${esc(c.term_end || "?")}`).join("<br>");
  const gaps = [];
  if (!p.paid_found) gaps.push("no payment record found");
  if (!p.area) gaps.push("no documented area, so no price per square mile");
  else if (!p.contracts.length) gaps.push("area documented but no contract price yet");
  const showDesc = p.product_description && !p.title.includes(p.product_description);
  return `<div class="card">
    <h4>${esc(p.title)}</h4>
    <p class="meta">${partyLine(p)}</p>
    ${showDesc ? `<p class="meta">${esc(p.product_description)}</p>` : ""}
    <p class="meta">Area covered: ${areas}</p>
    ${contracts ? `<p class="meta">Contract ${contracts}</p>` : ""}
    ${p.area ? `<p class="meta">Area documented: <span class="num">${esc(p.area.value.toLocaleString())}</span> ${esc(p.area.unit)}</p>` : ""}
    <ol class="events">${p.events.map(eventItem).join("")}</ol>
    ${gaps.length ? `<p class="note">Missing: ${esc(gaps.join("; "))}.</p>` : ""}
  </div>`;
}

const COV_STATUS = { reviewed: "Reviewed", partial: "Partly reviewed", not_started: "Not started", blocked: "Blocked by site rules" };
function coverageBlock(p) {
  const cov = p.coverage.map((c) => `<li><b>${esc(c.source_type)}</b>: ${esc((COV_STATUS[c.status] || c.status).toLowerCase())}${c.date_from ? `, ${esc(c.date_from)}${c.date_to ? " to " + esc(c.date_to) : ""}` : ""}${c.gaps ? `<br><span class="note">Not yet covered: ${esc(c.gaps)}</span>` : ""}</li>`).join("");
  const leads = p.leads.map((l) => `<li>${esc(l.question)}<br><span class="note">Where to look: ${esc(l.next_source)} (${esc(l.lead_id)})</span></li>`).join("");
  return `<h3>What has been searched</h3><p><span class="badge ${coverageClass(p.coverage_label)}">${esc(p.coverage_label)}</span></p>
    ${cov ? `<ul class="plain">${cov}</ul>` : ""}
    ${leads ? `<h3>Open questions (${p.leads.length})</h3><ul class="plain">${leads}</ul>` : `<p class="meta">Next place to look: ${esc(p.next_source)}</p>`}`;
}

function municipalityList(cid) {
  const ids = placesInCounty(cid);
  const cities = ids.filter((i) => R.places[i].kind === "city").sort(byName);
  const towns = ids.filter((i) => R.places[i].kind === "town").sort(byName);
  const villages = ids.filter((i) => R.places[i].kind === "village");
  const mark = (i) => { const p = R.places[i]; return [p.buyer_of.length && "buyer", p.contributor_of.length && "contributor", p.service_area_of.length && "service area"].filter(Boolean).map((x) => ` (${x})`).join(""); };
  const li = (i) => `<li>${placeLink(i)}${esc(mark(i))}`;
  const townItems = towns.map((t) => {
    const vs = villages.filter((v) => R.places[v].within.includes(t)).sort(byName);
    return li(t) + (vs.length ? `<ul>${vs.map((v) => li(v) + "</li>").join("")}</ul>` : "") + "</li>";
  }).join("");
  return `<h3>Places in this county</h3>
    ${cities.length ? `<p class="meta">Cities</p><ul class="munis">${cities.map((c) => li(c) + "</li>").join("")}</ul>` : ""}
    <p class="meta">Towns, with their villages</p><ul class="munis">${townItems}</ul>`;
}
const byName = (a, b) => R.places[a].name.localeCompare(R.places[b].name);

function renderPanel() {
  const panel = $("#panel");
  if (state.view === "opportunities") { panel.innerHTML = opportunitiesPanel(); return; }
  const id = state.place || state.county;
  if (!id) { panel.innerHTML = statePanel(); return; }
  const p = R.places[id];
  const inside = p.within.filter((w) => w !== p.county || p.kind !== "village").map(placeLink);
  let h = `<h2>${esc(p.name)}</h2><p class="kind">${esc(p.kind)}${inside.length ? " in " + inside.join(", ") : ""}</p>`;
  if (p.notes) h += `<p class="note">${esc(p.notes)}</p>`;
  const buyer = p.buyer_of, area = p.service_area_of.filter((pid) => !buyer.includes(pid));
  h += `<h3>Purchases it made</h3>` + (buyer.length ? buyer.map((pid) => projectCard(pid, "buyer")).join("") : `<p class="empty">No purchase by this government found in the records searched so far.</p>`);
  const contrib = p.contributor_of || [];
  if (contrib.length) h += `<h3>Purchases it helped pay for</h3><p class="note">It agreed to pay part of another government's purchase. The amounts are upper limits; no payment record has been found.</p>` + contrib.map((pid) => projectCard(pid, "contributor")).join("");
  h += `<h3>Imagery that covers it</h3>` + (area.length ? `<p class="note">Bought by another government, with this place named in the area covered.</p>` + area.map((pid) => projectCard(pid, "area")).join("") : `<p class="empty">Not named in the area of any purchase found so far.</p>`);
  if (p.kind === "county") {
    const inner = placesInCounty(id).filter((i) => R.places[i].buyer_of.length);
    if (inner.length) h += `<h3>Governments in this county that bought imagery</h3><ul>${inner.map((i) => `<li>${placeLink(i)}</li>`).join("")}</ul>`;
  }
  h += coverageBlock(p);
  if (p.kind === "county") h += municipalityList(id);
  panel.innerHTML = h;
}

function statePanel() {
  const its = R.places["ny-state"];
  const stateProjects = Object.entries(R.projects).filter(([, p]) => p.buyer_jurisdiction === "ny-state").map(([pid]) => pid);
  const c = R.meta.counts;
  return `<h2>New York State</h2>
    <p>Choose a county on the map or in the list to see its records.</p>
    <p>How New York buys imagery: the state flies about a quarter of the state each year and gives the imagery to local governments for free. A county that wants sharper imagery pays the state's IT office (ITS) for an upgrade, and ITS pays the company that flies it. Some counties also buy straight from a company.</p>
    <p class="note">${esc(R.meta.payment_note)}</p>
    <p class="meta">In the database: ${c.projects} purchases, ${c.verified_events} steps, ${c.contracts} contracts and ${c.sources} source documents. <button class="linklike" data-view-go="database">See the database</button></p>
    <h3>The state's own imagery contracts</h3>${stateProjects.map((pid) => projectCard(pid, "buyer")).join("")}
    ${coverageBlock(its)}`;
}

function opportunitiesPanel() {
  const all = allSolicitations();
  const open = all.filter((x) => x.open), closed = all.filter((x) => !x.open);
  const item = (x) => `<li class="ev">
    <div class="ev-top"><span class="ev-stage">${esc(x.title)}</span></div>
    <div class="ev-sub">${x.buyer_jurisdiction && R.places[x.buyer_jurisdiction] ? placeLink(x.buyer_jurisdiction) : esc(x.buyer)}${x.e.identifier ? ` · ${esc(x.e.identifier)}` : ""}</div>
    <div class="ev-sub">Issued ${esc(x.e.event_date || "date not stated")} · due ${esc(x.e.deadline || "date not stated")}</div>
    <div class="ev-sub">Source: ${[...new Set(x.e.evidence.map((v) => v.source_id))].map(sourceName).join(", ")}</div></li>`;
  return `<h2>Opportunities</h2>
    ${open.length ? `<h3>Open now</h3><ol class="events">${open.map(item).join("")}</ol>` : `<div class="empty"><p><b>No open imagery bid found on ${esc(R.meta.last_checked)}.</b></p>
      <p>The NYS Contract Reporter's open ads were searched for orthoimagery, imagery, aerial, LiDAR, planimetric, photogrammetry, Pictometry, oblique and change detection. None was an imagery bid.</p>
      <p>County purchasing pages and BidNet Direct have not been searched, so a bid posted only there would be missed.</p></div>`}
    <h3>Closed</h3>
    ${closed.length ? `<p class="note">A bid counts as open only while its dated deadline has not passed.</p><ol class="events">${closed.map(item).join("")}</ol>` : `<p class="empty">None found.</p>`}`;
}

// ---------- summaries and table ----------
const SUMMARY_TITLES = {
  awards_by_buyer: ["Contracts by buyer", "Each contract counted once. Amounts are contract amounts (ceilings), not payments."],
  awards_by_vendor: ["Contracts by seller or vendor", "For county upgrades the seller is the state (ITS). The imagery company appears on ITS's own contracts."],
  awards_by_product: ["Contracts by product", "Each contract counted once."],
  comparable_unit_prices: ["Comparable unit prices", "Shown only where a source documents both the price and the area it covers."],
  upcoming_deadlines: ["Upcoming deadlines", "Solicitations with a dated official deadline that has not passed."],
};
const SUMMARY_EMPTY = {
  comparable_unit_prices: "None yet. No source found so far states the area a purchase covers. Next source to check: ITS lot maps or county agreements that give square miles.",
  upcoming_deadlines: "None found. Bid pages and the NYS Contract Reporter have not been searched yet.",
};

function renderSummary() {
  const order = ["awards_by_buyer", "awards_by_vendor", "awards_by_product", "comparable_unit_prices", "upcoming_deadlines"];
  $("#view-summary").innerHTML = `<div><h2>Summaries</h2><p class="note">From the SQL files in queries/. Groups with fewer than 5 contracts are marked "small sample".</p>` +
    order.map((k) => {
      const q = R.summaries[k]; if (!q) return "";
      const [title, note] = SUMMARY_TITLES[k];
      if (!q.rows.length) return `<h3>${esc(title)}</h3><p class="empty">${esc(SUMMARY_EMPTY[k] || "No rows.")}</p>`;
      const numCol = (c) => /amount|contracts|price/.test(c);
      return `<table><caption>${esc(title)}<br><span class="note">${esc(note)}</span></caption>
        <thead><tr>${q.columns.map((c) => `<th class="${numCol(c) ? "num" : ""}">${esc(label(c))}</th>`).join("")}</tr></thead>
        <tbody>${q.rows.map((r) => `<tr>${r.map((v, i) => `<td class="${numCol(q.columns[i]) ? "num" : ""}">${esc(/amount|price/.test(q.columns[i]) && v != null ? money(v) : label(v))}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
    }).join("") + "</div>";
}

function renderTable(showAll) {
  const ids = Object.keys(R.places).filter((id) => {
    const p = R.places[id];
    return showAll || p.kind === "county" || p.kind === "state" || p.buyer_of.length || p.service_area_of.length || p.coverage.length;
  }).sort((a, b) => {
    const pa = R.places[a], pb = R.places[b];
    const ca = pa.kind === "state" ? "" : (R.places[pa.county]?.name || pa.name), cb = pb.kind === "state" ? "" : (R.places[pb.county]?.name || pb.name);
    return ca.localeCompare(cb) || (pa.kind === "county" ? -1 : pb.kind === "county" ? 1 : pa.name.localeCompare(pb.name));
  });
  const total = Object.keys(R.places).length;
  $("#view-table").innerHTML = `<div><h2>Table view</h2>
    <p class="note">The same records as the map. Showing ${ids.length} of ${total} places.
    <label><input type="checkbox" id="show-all" ${showAll ? "checked" : ""}> Show all places</label></p>
    <table><caption class="note">Jurisdictions, purchases and coverage</caption>
    <thead><tr><th>Place</th><th>Kind</th><th>County</th><th>Lies in</th><th class="num">As buyer</th><th class="num">As service area</th><th>Coverage</th><th>Next source to check</th></tr></thead>
    <tbody>${ids.map((id) => { const p = R.places[id]; return `<tr><td>${placeLink(id)}</td><td>${esc(p.kind)}</td><td>${p.county ? esc(R.places[p.county].name) : ""}</td>
      <td>${p.kind === "village" ? p.within.filter((w) => R.places[w].kind === "town").map((w) => esc(R.places[w].name)).join(", ") : ""}</td>
      <td class="num">${p.buyer_of.length}</td><td class="num">${p.service_area_of.length}</td><td>${esc(p.coverage_label)}</td><td>${esc(p.next_source)}</td></tr>`; }).join("")}</tbody></table></div>`;
  $("#show-all").addEventListener("change", (e) => renderTable(e.target.checked));
}

// ---------- database ----------
function renderDatabase() {
  const d = R.meta.database;
  const hidden = d.hidden_projects + d.hidden_events;
  const rowsHtml = d.tables.map((t) => `<tr><td><a href="${esc(t.csv)}" target="_blank" rel="noopener">${esc(t.name)}</a></td><td class="num">${t.rows.toLocaleString()}</td><td>${esc(t.note)}</td></tr>`).join("");
  // coverage by county: what has been searched, what was found, what is open
  const cs = counties().map((cid) => {
    const ids = [cid, ...placesInCounty(cid)];
    const bought = new Set(ids.flatMap((i) => R.places[i].buyer_of)).size;
    const leads = new Set(ids.flatMap((i) => R.places[i].leads.map((l) => l.lead_id))).size;
    const types = ids.flatMap((i) => R.places[i].coverage.filter((c) => c.status !== "not_started").map((c) => c.source_type));
    return { cid, cov: countyCoverage(cid), bought, leads, types };
  });
  const order = { "Reviewed": 0, "Partly reviewed": 1, "Blocked by site rules": 2 };
  cs.sort((a, b) => (order[a.cov] ?? 3) - (order[b.cov] ?? 3) || b.bought - a.bought || R.places[a.cid].name.localeCompare(R.places[b.cid].name));
  const searched = cs.filter((c) => c.types.length).length;
  const covRows = cs.filter((c) => c.types.length || c.bought).map((c) => `<tr><td>${placeLink(c.cid)}</td><td><span class="badge ${coverageClass(c.cov)}">${esc(c.cov)}</span></td>
    <td>${esc([...new Set(c.types)].join("; ") || "None yet")}</td><td class="num">${c.bought}</td><td class="num">${c.leads}</td></tr>`).join("");
  $("#view-database").innerHTML = `<div>
    <h2>The database</h2>
    <p>Everything on this site comes from one database, rebuilt from files in a public GitHub repository. The map and tables are views of it. Records hidden from the site stay in the database, and no record is ever deleted: the build stops if a record it has seen before goes missing.</p>
    <p><a href="${esc(d.repo)}" target="_blank" rel="noopener">Open the repository on GitHub</a> · <a href="${esc(d.repo)}/tree/main/data/export" target="_blank" rel="noopener">every table as a CSV file</a> · <a href="${esc(d.repo)}/blob/main/DATABASE.md" target="_blank" rel="noopener">how the database is set up</a></p>
    ${hidden ? `<p class="note">${hidden} record${hidden === 1 ? " is" : "s are"} in the database but not shown on this site (listed in data/verified/site.yaml).</p>` : `<p class="note">Every record in the database is shown on this site.</p>`}
    <table><caption>Tables<span class="note">Click a name to see the rows on GitHub.</span></caption>
      <thead><tr><th>Table</th><th class="num">Rows</th><th>What it holds</th></tr></thead><tbody>${rowsHtml}</tbody></table>
    <table><caption>Coverage by county<span class="note">${searched} of 62 counties have had at least one source searched. The others appear only through the statewide Open Book list of agreements over $25,000.</span></caption>
      <thead><tr><th>County</th><th>Status</th><th>Sources searched</th><th class="num">Purchases</th><th class="num">Open questions</th></tr></thead><tbody>${covRows}</tbody></table>
  </div>`;
}

// ---------- navigation ----------
function select(id) {
  const p = R.places[id];
  if (!p) return;
  if (p.kind === "state") { state.county = null; state.place = null; }
  else if (p.kind === "county") { state.county = id; state.place = null; }
  else { state.county = p.county; state.place = id; }
  if (state.view !== "awards" && state.view !== "opportunities") setView("awards");
  writeHash();
  render();
  $("#panel").focus({ preventScroll: true });
}

function setView(v) {
  state.view = v;
  document.querySelectorAll("[role=tab]").forEach((t) => t.setAttribute("aria-selected", String(t.dataset.view === v)));
  $("#view-map").hidden = !(v === "awards" || v === "opportunities");
  $("#view-summary").hidden = v !== "summary";
  $("#view-table").hidden = v !== "table";
  $("#view-database").hidden = v !== "database";
  if (v === "database") renderDatabase();
  if (v === "summary") renderSummary();
  if (v === "table") renderTable(false);
}

function render() {
  $("#county-select").value = state.county || "";
  $("#back").hidden = !state.county;
  drawMap();
  renderPanel();
}

function writeHash() {
  const id = state.place || state.county;
  const h = `#view=${state.view}${id ? "&place=" + id : ""}`;
  if (location.hash !== h) history.replaceState(null, "", h);
}

function route() {
  const q = new URLSearchParams(location.hash.slice(1));
  setView(q.get("view") || "awards");
  const id = q.get("place");
  if (id && R.places[id]) {
    const p = R.places[id];
    state.county = p.kind === "county" ? id : p.county;
    state.place = p.kind === "county" ? null : id;
  }
  render();
}

function wire() {
  $("#tabs").addEventListener("click", (e) => {
    const t = e.target.closest("[role=tab]"); if (!t) return;
    e.preventDefault();
    setView(t.dataset.view); writeHash(); if (!$("#view-map").hidden) render();
  });
  $("#tabs").addEventListener("keydown", (e) => {
    if (!["ArrowLeft", "ArrowRight"].includes(e.key)) return;
    const tabs = [...document.querySelectorAll("[role=tab]")];
    const i = tabs.indexOf(document.activeElement);
    const n = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
    n.focus(); n.click();
  });
  $("#county-select").addEventListener("change", (e) => e.target.value ? select(e.target.value) : select("ny-state"));
  $("#back").addEventListener("click", () => select("ny-state"));
  document.querySelectorAll("input[name=mode]").forEach((r) => r.addEventListener("change", (e) => { state.mode = e.target.value; drawMap(); }));
  $("#map").addEventListener("click", (e) => { const el = e.target.closest("path[data-id]"); if (el) select(el.dataset.id); });
  $("#map").addEventListener("keydown", (e) => {
    if (e.key !== "Enter" && e.key !== " ") return;
    const el = e.target.closest("path[data-id]"); if (el) { e.preventDefault(); select(el.dataset.id); }
  });
  document.body.addEventListener("click", (e) => {
    const b = e.target.closest("[data-goto]"); if (b) { select(b.dataset.goto); return; }
    const v = e.target.closest("[data-view-go]");
    if (v) { e.preventDefault(); setView(v.dataset.viewGo); writeHash(); window.scrollTo({ top: $("#tabs").offsetTop, behavior: "smooth" }); }
  });
  window.addEventListener("hashchange", route);
}

load().catch((err) => {
  $("#panel").innerHTML = `<p class="gap">Could not load the data: ${esc(err.message)}. Serve the site folder over HTTP (see README).</p>`;
});
