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

function projectCard(pid, role) {
  const p = R.projects[pid];
  const areas = p.service_areas.length
    ? p.service_areas.map((a) => `${placeLink(a.jurisdiction)}${a.coverage === "partial" ? " (part)" : ""}`).join(", ")
    : '<span class="gap">Not stated in the sources found</span>';
  const contracts = p.contracts.map((c) => `${esc(c.number)}: ${money(c.original)}${c.amendments ? ` plus ${money(c.amendments)} in amendments` : ""}, ${esc(c.term_start || "?")} to ${esc(c.term_end || "?")}`).join("<br>");
  const rows = p.events.map((e) => {
    const srcs = [...new Set(e.evidence.map((v) => v.source_id))].map(sourceLink).join(", ");
    const ev = e.evidence.map((v) => `<blockquote>${esc(v.passage)}<br><span class="note">${esc(v.field)}, ${sourceLink(v.source_id)}${v.locator ? ", " + esc(v.locator) : ""}</span></blockquote>`).join("");
    return `<tr><td>${esc(e.stage)}</td><td>${esc(fmtDate(e))}</td>
      <td class="num">${e.amount == null ? "" : money(e.amount)}<br><span class="note">${esc(amountLabel(e))}</span></td>
      <td>${e.openbook_url ? `<a href="${esc(e.openbook_url)}" target="_blank" rel="noopener">${esc(e.identifier)}</a><br><span class="note">Open Book</span>` : esc(e.identifier || "")}${e.link === "inferred" ? '<br><span class="gap">link to this purchase is inferred</span>' : ""}</td>
      <td>${srcs}<br><span class="note">checked ${esc(e.last_checked)}</span>${ev ? `<details><summary>Passages</summary>${ev}</details>` : ""}</td></tr>`;
  }).join("");
  const gaps = [];
  if (!p.paid_found) gaps.push("No payment record found.");
  if (!p.area) gaps.push("No documented area, so no unit price.");
  else if (!p.contracts.length) gaps.push("Area is documented but no contract price yet, so no unit price.");
  return `<div class="card">
    <h4>${esc(p.title)}</h4>
    <p class="meta">Buyer: ${p.buyer_jurisdiction && R.places[p.buyer_jurisdiction] ? placeLink(p.buyer_jurisdiction) : esc(p.buyer)} · ${esc(label(p.product_category))}${p.origin === "import" ? " · from Open Book" : ""}</p>
    <p class="meta">Service area: ${areas}</p>
    ${contracts ? `<p class="meta">Contract: ${contracts}</p>` : ""}
    ${p.area ? `<p class="meta">Area documented: <span class="num">${esc(p.area.value.toLocaleString())}</span> ${esc(p.area.unit)}</p>` : ""}
    ${p.product_description ? `<p class="meta">${esc(p.product_description)}</p>` : ""}
    <table><caption class="note">Events (each stage is a separate record)</caption>
      <thead><tr><th>Stage</th><th>Date</th><th class="num">Amount</th><th>Number</th><th>Source</th></tr></thead>
      <tbody>${rows}</tbody></table>
    <p class="meta gap">${gaps.join(" ")}</p>
  </div>`;
}

function coverageBlock(p) {
  const cov = p.coverage.length
    ? `<table><thead><tr><th>Source type</th><th>Dates</th><th>Status</th><th>Gaps</th></tr></thead><tbody>${p.coverage.map((c) => `<tr><td>${esc(c.source_type)}</td><td>${esc(c.date_from || "")}${c.date_to ? " to " + esc(c.date_to) : ""}</td><td>${esc(c.status)}</td><td>${esc(c.gaps || "")}</td></tr>`).join("")}</tbody></table>`
    : "";
  return `<h3>Coverage</h3><p><span class="badge ${coverageClass(p.coverage_label)}">${esc(p.coverage_label)}</span></p>${cov}
    <p class="meta"><b>Next source to check:</b> ${esc(p.next_source)}</p>
    ${p.leads.length ? `<details><summary>Open leads (${p.leads.length})</summary><ul>${p.leads.map((l) => `<li>${esc(l.lead_id)}: ${esc(l.question)}</li>`).join("")}</ul></details>` : ""}`;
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
  h += `<h3>As buyer</h3>` + (buyer.length ? buyer.map((pid) => projectCard(pid, "buyer")).join("") : `<p class="empty">No purchase by this government found in the sources checked.</p>`);
  const contrib = p.contributor_of || [];
  if (contrib.length) h += `<h3>As contributor</h3><p class="note">Agreed to pay part of the cost of a purchase another government made. Amounts are ceilings; no payment record found.</p>` + contrib.map((pid) => projectCard(pid, "contributor")).join("");
  h += `<h3>As service area</h3>` + (area.length ? `<p class="note">Named in the coverage area of a purchase another government made.</p>` + area.map((pid) => projectCard(pid, "area")).join("") : `<p class="empty">Not named as a service area in any record found.</p>`);
  if (p.kind === "county") {
    const inner = placesInCounty(id).filter((i) => R.places[i].buyer_of.length);
    if (inner.length) h += `<h3>Buyers inside this county</h3><ul>${inner.map((i) => `<li>${placeLink(i)}</li>`).join("")}</ul>`;
  }
  h += coverageBlock(p);
  if (p.kind === "county") h += municipalityList(id);
  panel.innerHTML = h;
}

function statePanel() {
  const its = R.places["ny-state"];
  const stateProjects = Object.entries(R.projects).filter(([, p]) => p.buyer_jurisdiction === "ny-state").map(([pid]) => pid);
  return `<h2>New York State</h2>
    <p>Pick a county on the map or from the list. Counties pay the state (ITS) to upgrade the free statewide imagery; ITS buys the imagery from vendors.</p>
    <p class="note">${esc(R.meta.payment_note)}</p>
    <p class="meta">${R.meta.counts.projects} purchases, ${R.meta.counts.verified_events} verified events, ${R.meta.counts.contracts} contracts, ${R.meta.counts.sources} sources.</p>
    <h3>State purchases</h3>${stateProjects.map((pid) => projectCard(pid, "buyer")).join("")}
    ${coverageBlock(its)}`;
}

function opportunitiesPanel() {
  const all = allSolicitations();
  const open = all.filter((x) => x.open), closed = all.filter((x) => !x.open);
  const row = (x) => `<tr><td>${x.buyer_jurisdiction && R.places[x.buyer_jurisdiction] ? placeLink(x.buyer_jurisdiction) : esc(x.buyer)}</td>
    <td>${esc(x.title)}<br><span class="note">${esc(x.e.identifier || "")}</span></td>
    <td class="num">${esc(x.e.event_date || "")}</td><td class="num">${esc(x.e.deadline || "")}</td>
    <td>${[...new Set(x.e.evidence.map((v) => v.source_id))].map(sourceLink).join(", ")}</td></tr>`;
  const table = (rows) => `<table><thead><tr><th>Buyer</th><th>What</th><th class="num">Issued</th><th class="num">Due</th><th>Source</th></tr></thead><tbody>${rows.map(row).join("")}</tbody></table>`;
  return `<h2>Opportunities</h2>
    ${open.length ? `<h3>Open now</h3>${table(open)}` : `<div class="empty"><p><b>No open imagery bid found on ${esc(R.meta.last_checked)}.</b></p>
      <p>The NYS Contract Reporter's open ads were searched for orthoimagery, imagery, aerial, LiDAR, planimetric, photogrammetry, Pictometry, oblique and change detection. None was an imagery bid.</p>
      <p class="gap">County purchasing pages and BidNet Direct have not been searched, so a county bid posted only there would be missed.</p></div>`}
    <h3>Closed</h3>
    ${closed.length ? `<p class="note">A bid counts as open only while its dated deadline has not passed.</p>${table(closed)}` : `<p class="empty">None found.</p>`}`;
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
  document.body.addEventListener("click", (e) => { const b = e.target.closest("[data-goto]"); if (b) select(b.dataset.goto); });
  window.addEventListener("hashchange", route);
}

load().catch((err) => {
  $("#panel").innerHTML = `<p class="gap">Could not load the data: ${esc(err.message)}. Serve the site folder over HTTP (see README).</p>`;
});
