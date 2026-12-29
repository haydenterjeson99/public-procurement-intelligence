// Public imagery purchases in the Northeast: region map, state maps, detail panel, summaries and table.
// No libraries. Data comes from site/data/*.json, written by pipeline/site_data.py.
"use strict";

const SVGNS = "http://www.w3.org/2000/svg";
const LAT0 = 42.8, K = Math.cos(LAT0 * Math.PI / 180), S = 100;
// st: the open state (null on the opening map). county: the open county or planning region.
// peek: a state chosen on the opening map that has not been started.
const state = { view: "awards", mode: "records", st: null, county: null, place: null, peek: null };
let R, feats = {}, byCounty = {};
const loaded = {};  // state -> promise of its boundaries, fetched the first time it is opened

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
  if (!e.event_date) return e.deadline ? `responses due ${e.deadline}` : "date not stated";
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
  const [r, b] = await Promise.all([getJson("data/records.json"), getJson("data/region.json")]);
  R = r;
  addShapes(b);
  for (const [id, p] of Object.entries(R.places)) {
    if (isTop(p) || p.kind === "state") continue;
    for (const w of p.within) if (R.places[w] && isTop(R.places[w])) (byCounty[w] ||= []).push(id);
  }
  const m = R.meta;
  $("#last-checked").textContent = `Checked ${m.last_checked}`;
  for (const st of liveStates()) $("#state-select").add(new Option(m.states[st].name, st));
  wire();
  await route();
}

async function getJson(url) {
  const x = await fetch(url);
  if (!x.ok) throw new Error(`${url} answered ${x.status}`);
  return x.json();
}
function addShapes(fc) {
  for (const f of fc.features) {
    const bbox = [Infinity, Infinity, -Infinity, -Infinity];
    const id = f.properties.id;
    feats[id] = { id, kind: f.properties.kind, d: pathFor(f.geometry, bbox), bbox };
  }
}
function openShapes(st) {
  return (loaded[st] ||= getJson(`data/boundaries/${st}.json`).then(addShapes).catch((e) => { delete loaded[st]; throw e; }));
}
const S_ = (st) => R.meta.states[st];
const liveStates = () => Object.keys(R.meta.states).filter((st) => S_(st).live);
const shownStates = () => (state.st ? [state.st] : liveStates());
const isTop = (p) => p.kind === "county" || p.kind === "planning_region";
const isNested = (p) => (p.kind === "village" && p.state === "ny") || !!p.contained_in;  // drawn over the town it lies in
const topWord = (st) => S_(st).top_label.toLowerCase();

// the parts of the page around the map that change with the open state
function drawFrame() {
  const s = state.st && S_(state.st);
  document.title = s ? `${s.name} public imagery purchases` : "Public imagery purchases in the Northeast";
  $("#hsub").textContent = `What ${s ? s.name : "Northeast"} governments pay for aerial imagery, from public records`;
  $("#place-line").textContent = s ? `${s.name === "New York" ? "New York State" : s.name} · ${s.places_line}` : `${new Intl.ListFormat("en-US").format(liveStates().map((st) => S_(st).name))} started · ${Object.keys(R.meta.states).length} states planned`;
  $("#title-line").textContent = `Who buys aerial imagery in ${s ? s.name : "the Northeast"}, and for how much.`;
  drawBand();
  $("#attrib").innerHTML = shownStates().map((st) => {
    const b = S_(st).boundaries;
    return `${state.st ? "Boundaries" : esc(S_(st).name) + " boundaries"}: <a href="${esc(b.url)}">${esc(b.publisher)}</a>, published ${esc(b.publication_date)}, retrieved ${esc(b.retrieved_on)}, simplified for display. ${esc(b.use_limitation)}`;
  }).join("<br>");
  $("#state-select").value = state.st || "";
  $("#county-pick").hidden = !state.st;
  $("#color-mode").hidden = !state.st;
  if (s) {
    const sel = $("#county-select");
    sel.replaceChildren(new Option(`All of ${s.name}`, ""), ...counties().map((id) => new Option(R.places[id].name, id)));
    sel.value = state.county || "";
    $("#county-label").textContent = s.top_label;
  }
  $("#back").hidden = !state.st;
  $("#back").textContent = state.county ? "Back to the state" : "Back to the region";
}

function drawBand() {
  const tile = (v, k, hi) => `<div class="tile"><div class="v${hi ? " hi" : ""}">${esc(v)}</div><div class="k">${esc(k)}</div></div>`;
  if (!state.st) {  // each state's own count; states are never added together
    const live = liveStates(), open = allSolicitations().filter((x) => x.open).length;
    $("#band").innerHTML = tile(`${live.length} of ${Object.keys(R.meta.states).length}`, "States started", true)
      + live.map((st) => tile(S_(st).counts.projects, `Purchases tracked, ${S_(st).name}`)).join("") + tile(open, "Bids open now");
    $("#opp-pill").textContent = `${open} open`;
    return;
  }
  const mine = Object.values(R.projects).filter((p) => p.state === state.st);
  const buyers = new Set(mine.map((p) => p.buyer));
  const paid = mine.flatMap((p) => p.events).filter((e) => e.stage === "paid").length;
  const open = allSolicitations().filter((x) => x.open).length;
  $("#band").innerHTML = tile(mine.length, "Purchases tracked", true) + tile(buyers.size, "Governments buying")
    + tile(S_(state.st).counts.contracts, "Contracts, each counted once") + tile(paid, "Payment records found") + tile(open, "Bids open now");
  $("#opp-pill").textContent = `${open} open`;
}

const counties = (st = state.st) => Object.keys(R.places).filter((id) => R.places[id].state === st && isTop(R.places[id])).sort((a, b) => R.places[a].name.localeCompare(R.places[b].name));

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
  if (S_(id)) {  // a state on the opening map
    if (state.view === "opportunities") return allSolicitations(id).some((s) => s.open) ? "var(--buyer-3)" : S_(id).live ? "var(--then)" : "var(--fill-none)";
    return S_(id).live ? "var(--buyer-2)" : "var(--fill-none)";
  }
  const p = R.places[id];
  if (state.view === "opportunities") {
    const sol = solicitationsFor(id);
    if (sol.some((s) => s.open)) return "var(--buyer-3)";
    return sol.length ? "var(--then)" : "var(--fill-none)";
  }
  if (state.mode === "coverage") {
    const lbl = isTop(p) && !state.county ? countyCoverage(id) : p.coverage_label;
    return { reviewed: "var(--cov-reviewed)", partial: "var(--cov-partial)", blocked: "var(--cov-blocked)", none: "var(--fill-none)" }[coverageClass(lbl)];
  }
  const buyer = isTop(p) && !state.county ? countyBuyerProjects(id) : p.buyer_of;
  if (buyer.length) {
    const n = Math.max(contractsCount(buyer), 1);
    return n >= 3 ? "var(--buyer-3)" : n === 2 ? "var(--buyer-2)" : "var(--buyer-1)";
  }
  const area = isTop(p) && !state.county ? countyAreaProjects(id) : p.service_area_of;
  return area.length ? "url(#hatch)" : (isNested(p) ? "var(--village)" : "var(--fill-none)");
}

// ---------- solicitations ----------
const TODAY = new Date().toISOString().slice(0, 10);
function allSolicitations(st = state.st) {
  const out = [];
  for (const [pid, p] of Object.entries(R.projects)) for (const e of p.events) {
    if (e.stage !== "solicited" || (st && p.state !== st)) continue;
    out.push({ pid, title: p.title, buyer: p.buyer, buyer_jurisdiction: p.buyer_jurisdiction, e, open: !!e.deadline && e.deadline >= TODAY });
  }
  return out.sort((a, b) => (b.e.deadline || "").localeCompare(a.e.deadline || ""));
}
function solicitationsFor(id) {
  const p = R.places[id];
  return allSolicitations().filter((s) => s.buyer_jurisdiction === id || (isTop(p) && placesInCounty(id).includes(s.buyer_jurisdiction)));
}

// ---------- map ----------
function mkPath(id, cls) {
  const f = feats[id], p = R.places[id] || S_(id);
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
  if (S_(id)) return S_(id).live ? `${S_(id).counts.projects} purchases tracked.` : "Not started.";
  const p = R.places[id];
  const buyer = isTop(p) && !state.county ? countyBuyerProjects(id) : p.buyer_of;
  const area = isTop(p) && !state.county ? countyAreaProjects(id) : p.service_area_of;
  return `${buyer.length} purchase records as buyer, ${area.length} as service area. Coverage: ${p.coverage_label}.`;
}

function drawMap() {
  const gc = $("#layer-counties"), gm = $("#layer-munis"), gv = $("#layer-villages");
  gc.replaceChildren(); gm.replaceChildren(); gv.replaceChildren();
  let box;
  const around = (bs, share) => {
    const b = [Math.min(...bs.map((x) => x[0])), Math.min(...bs.map((x) => x[1])), Math.max(...bs.map((x) => x[2])), Math.max(...bs.map((x) => x[3]))];
    const pad = Math.max(b[2] - b[0], b[3] - b[1]) * share;
    return [b[0] - pad, b[1] - pad, b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad];
  };
  if (!state.st) {
    const ids = Object.keys(R.meta.states);
    for (const id of ids) {
      const el = mkPath(id, "county");
      el.style.fill = fillFor(id);
      gc.appendChild(el);
    }
    box = around(ids.map((id) => feats[id].bbox), 0.03);
  } else if (!state.county) {
    for (const id of counties()) {
      const el = mkPath(id, "county");
      el.style.fill = fillFor(id);
      gc.appendChild(el);
    }
    const m = S_(state.st).map_box;  // west, north, width, height in degrees
    box = m ? [...project([m[0], m[1]]), m[2] * K * S, m[3] * S] : around(counties().map((id) => feats[id].bbox), 0.03);
  } else {
    for (const id of counties()) {
      if (id === state.county) continue;
      const el = mkPath(id, "county dim");
      el.style.fill = "var(--fill-none)";
      gc.appendChild(el);
    }
    const ids = placesInCounty(state.county);
    for (const id of ids.filter((i) => !isNested(R.places[i]))) {
      const el = mkPath(id, "muni");
      el.style.fill = fillFor(id);
      gm.appendChild(el);
    }
    for (const id of ids.filter((i) => isNested(R.places[i]))) {
      const el = mkPath(id, "village");
      el.style.fill = fillFor(id);
      gv.appendChild(el);
    }
    const outline = mkPath(state.county, "ctx");
    outline.removeAttribute("tabindex"); outline.removeAttribute("role");
    gv.appendChild(outline);
    box = around([feats[state.county].bbox], 0.06);
  }
  $("#map").setAttribute("viewBox", box.map((v) => v.toFixed(1)).join(" "));
  // keep the service-area hatch at about the same screen size at every zoom
  const hs = (box[2] / 90).toFixed(3), pat = $("#hatch");
  pat.setAttribute("width", hs); pat.setAttribute("height", hs);
  pat.querySelector("rect").setAttribute("width", hs); pat.querySelector("rect").setAttribute("height", hs);
  const ln = pat.querySelector("line"); ln.setAttribute("y2", hs); ln.style.strokeWidth = (box[2] / 300).toFixed(3);
  const picked = state.place || (!state.st && state.peek);
  const sel = picked && document.querySelector(`#map path[data-id="${picked}"]`);
  if (sel) { sel.classList.add("selected"); sel.parentNode.appendChild(sel); }
  drawLegend();
}

function drawLegend() {
  const sw = (fill, text) => `<span><span class="swatch" style="background:${fill}"></span>${esc(text)}</span>`;
  let h = "";
  if (!state.st && state.view !== "opportunities") h = sw("var(--buyer-2)", "Started: open it to see its records") + sw("var(--fill-none)", "Not started");
  else if (state.view === "opportunities") h = sw("var(--buyer-3)", "Open bid") + sw("var(--then)", "Bid closed") + sw("var(--fill-none)", "No bid found");
  else if (state.mode === "coverage") h = sw("var(--cov-reviewed)", "Reviewed") + sw("var(--cov-partial)", "Partly reviewed") + sw("var(--cov-blocked)", "Blocked by site rules") + sw("var(--fill-none)", "Not reviewed");
  else h = sw("var(--buyer-1)", "Buyer: 1 contract or approval only") + sw("var(--buyer-2)", "Buyer: 2 contracts") + sw("var(--buyer-3)", "Buyer: 3 or more")
    + `<span><svg class="swatch" width="11" height="11"><rect width="11" height="11" fill="url(#hatch)"/></svg>Service area of another government's purchase</span>`
    + sw("var(--fill-none)", "No records found");
  if (state.county && placesInCounty(state.county).some((i) => isNested(R.places[i]))) h += `<span><span class="swatch" style="background:var(--surface);border:1px dashed var(--ink-2)"></span>${["ny", "vt"].includes(state.st) ? "Village, drawn over its town" : "City or borough inside a town"}</span>`;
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
    <div class="ev-top"><span class="ev-stage">${esc(e.revenue ? "Income expected in a budget" : e.committed ? "Money committed, not a payment" : e.single_payment ? "Payment" : e.stage === "paid" && e.date_precision === "year" ? "Spent that year" : STAGE[e.stage] || e.stage)}</span><span class="ev-amt">${e.amount == null ? "" : money(e.amount)}</span></div>
    <div class="ev-sub">${esc(fmtDate(e))}${kind && e.amount != null ? ` · ${esc(kind)}` : ""}${num ? ` · ${num}` : ""}</div>
    ${contributors.length ? `<div class="ev-sub">Share from ${esc(contributors.join(", "))}</div>` : ""}
    <div class="ev-sub">Source: ${srcs || "none"} · checked ${esc(e.last_checked)}</div>
    ${e.notes && !e.single_payment ? `<div class="ev-sub">${esc(e.notes)}</div>` : ""}
    ${e.link === "inferred" ? '<div class="ev-sub gap">Tied to this purchase by dates or context only</div>' : ""}
    ${ev ? `<details><summary>Show the quoted text</summary>${ev}</details>` : ""}
  </li>`;
}

function projectCard(pid, role) {
  const p = R.projects[pid];
  const areas = p.service_areas.length
    ? p.service_areas.map((a) => `${placeLink(a.jurisdiction)}${a.coverage === "partial" ? " (part)" : ""}`).join(", ")
    : "not named in the records found";
  const contracts = p.contracts.map((c) => `${esc(c.number)}: ${money(c.original)}${c.amendments ? ` plus ${money(c.amendments)} in amendments` : ""}${c.term_start || c.term_end ? `, ${esc(c.term_start || "?")} to ${esc(c.term_end || "?")}` : ""}`).join("<br>");
  const pays = p.events.filter((e) => e.single_payment);
  const paidLine = pays.length ? `<p class="meta">Paid so far: ${money(Math.round(pays.reduce((n, e) => n + e.amount * 100, 0)) / 100)} in ${pays.length} payments, ${esc(pays[0].event_date)} to ${esc(pays[pays.length - 1].event_date)}</p>` : "";
  const gaps = [];
  if (!p.paid_found) gaps.push("no payment record found");
  if (!p.area) gaps.push("no documented area, so no price per square mile");
  else if (!p.contracts.length) gaps.push("area documented but no contract price yet");
  const showDesc = p.product_description && !p.title.includes(p.product_description);
  return `<div class="card">
    <h4>${esc(p.title)}</h4>
    <p class="meta">${partyLine(p)}</p>
    ${showDesc ? `<p class="meta">${esc(p.product_description)}</p>` : ""}
    <p class="meta">${p.service_areas.some((a) => a.coverage === "unknown") ? "Places the buyer serves (area photographed not confirmed)" : "Area covered"}: ${areas}</p>
    ${p.notes && !/^from openbook-/.test(p.notes) ? `<p class="meta">${esc(p.notes)}</p>` : ""}
    ${contracts ? `<p class="meta">Contract ${contracts}</p>` : ""}
    ${paidLine}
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
  const cities = ids.filter((i) => ["city", "borough", "municipality", "village"].includes(R.places[i].kind) && !isNested(R.places[i])).sort(byName);
  const towns = ids.filter((i) => ["town", "township", "gore"].includes(R.places[i].kind)).sort(byName);
  const villages = ids.filter((i) => isNested(R.places[i]));
  const withVillages = villages.some((v) => R.places[v].kind === "village");
  const gores = towns.some((t) => R.places[t].kind === "gore") ? " and gores" : "";
  const mark = (i) => { const p = R.places[i]; return [p.buyer_of.length && "buyer", p.contributor_of.length && "contributor", p.service_area_of.length && "service area"].filter(Boolean).map((x) => ` (${x})`).join(""); };
  const li = (i) => `<li>${placeLink(i)}${esc(mark(i))}`;
  const townItems = towns.map((t) => {
    const vs = villages.filter((v) => R.places[v].within.includes(t)).sort(byName);
    return li(t) + (vs.length ? `<ul>${vs.map((v) => li(v) + "</li>").join("")}</ul>` : "") + "</li>";
  }).join("");
  return `<h3>Places in this ${topWord(state.st)}</h3>
    ${cities.length ? `<p class="meta">${cities.some((c) => R.places[c].kind === "village") ? "Cities, boroughs and villages" : cities.some((c) => R.places[c].kind === "municipality") ? "Cities, boroughs and home rule municipalities" : cities.some((c) => R.places[c].kind === "borough") ? "Cities and boroughs" : "Cities"}</p><ul class="munis">${cities.map((c) => li(c) + "</li>").join("")}</ul>` : ""}
    ${towns.length ? `<p class="meta">${withVillages ? `Towns${gores}, with their villages` : towns.some((t) => R.places[t].kind === "township") ? "Towns and townships" : `Towns${gores}`}</p><ul class="munis">${townItems}</ul>` : ""}`;
}
const byName = (a, b) => R.places[a].name.localeCompare(R.places[b].name);

function renderPanel() {
  const panel = $("#panel");
  if (state.view === "opportunities") { panel.innerHTML = opportunitiesPanel(); return; }
  const id = state.place || state.county;
  if (!state.st) { panel.innerHTML = regionPanel(); return; }
  if (!id) { panel.innerHTML = statePanel(); return; }
  const p = R.places[id];
  const inside = p.within.filter((w) => w !== p.county || !isNested(p)).map(placeLink);
  let h = `<h2>${esc(p.name)}</h2><p class="kind">${esc(label(p.kind))}${inside.length ? " in " + inside.join(", ") : ""}</p>`;
  if (p.notes) h += `<p class="note">${esc(p.notes)}</p>`;
  const buyer = p.buyer_of, area = p.service_area_of.filter((pid) => !buyer.includes(pid));
  h += `<h3>Purchases it made</h3>` + (buyer.length ? buyer.map((pid) => projectCard(pid, "buyer")).join("") : `<p class="empty">No purchase by this government found in the records searched so far.</p>`);
  const contrib = p.contributor_of || [];
  if (contrib.length) h += `<h3>Purchases it helped pay for</h3><p class="note">It agreed to pay part of another government's purchase. The amounts are upper limits; no payment record has been found.</p>` + contrib.map((pid) => projectCard(pid, "contributor")).join("");
  h += `<h3>Imagery that covers it</h3>` + (area.length ? `<p class="note">Bought by another government, with this place named in the area covered.</p>` + area.map((pid) => projectCard(pid, "area")).join("") : `<p class="empty">Not named in the area of any purchase found so far.</p>`);
  if (isTop(p)) {
    const inner = placesInCounty(id).filter((i) => R.places[i].buyer_of.length);
    if (inner.length) h += `<h3>Governments in this ${topWord(state.st)} that bought imagery</h3><ul>${inner.map((i) => `<li>${placeLink(i)}</li>`).join("")}</ul>`;
  }
  h += coverageBlock(p);
  if (isTop(p)) h += municipalityList(id);
  panel.innerHTML = h;
}

function regionPanel() {
  const all = Object.keys(R.meta.states), rest = all.filter((st) => !S_(st).live);
  const line = (st) => {
    const s = S_(st), tops = counties(st), searched = tops.filter((c) => countyCoverage(c).match(/^(Reviewed|Partly)/)).length;
    return `<div class="card"><h4>${placeLink(st + "-state")}</h4><p class="meta">${s.counts.projects} purchase${s.counts.projects === 1 ? "" : "s"} tracked, ${s.counts.sources} source documents</p>
      <p class="meta">${searched} of ${tops.length} ${esc(s.top_plural)} searched at least in part</p></div>`;
  };
  return `<h2>The Northeast</h2>
    ${state.peek ? `<p class="empty"><b>${esc(S_(state.peek).name)} has not been started.</b> Nothing has been searched there, so a blank here says nothing about what it buys.</p>` : ""}
    <p>Choose a state to open its map. Each state buys imagery its own way, so each keeps its own totals.</p>
    <h3>Started</h3>${liveStates().map(line).join("")}
    <h3>Not started</h3><p>${esc(rest.map((st) => S_(st).name).join(", "))}.</p>
    <p class="meta"><button class="linklike" data-view-go="database">See the database</button></p>`;
}

function statePanel() {
  const sid = `${state.st}-state`, s = S_(state.st);
  const its = R.places[sid];
  const stateProjects = Object.entries(R.projects).filter(([, p]) => p.buyer_jurisdiction === sid).map(([pid]) => pid);
  const groupProjects = Object.entries(R.projects).filter(([, p]) => p.state === state.st && !p.buyer_jurisdiction).map(([pid]) => pid);
  const c = s.counts;
  return `<h2>${esc(its.name)}</h2>
    <p>Choose a ${topWord(state.st)} on the map or in the list to see its records.</p>
    <p>${esc(s.how_it_buys)}</p>
    <p class="note">${esc(s.payment_note)}</p>
    <p class="meta">In the database: ${c.projects} purchases, ${c.verified_events} steps, ${c.contracts} contracts and ${c.sources} source documents. <button class="linklike" data-view-go="database">See the database</button></p>
    <h3>The state's own imagery contracts</h3>${stateProjects.map((pid) => projectCard(pid, "buyer")).join("")}
    ${groupProjects.length ? `<h3>Bought by regional groups</h3>${groupProjects.map((pid) => projectCard(pid, "buyer")).join("")}` : ""}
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
      ${shownStates().map((st) => `<p>${state.st ? "" : `<b>${esc(S_(st).name)}.</b> `}${esc(S_(st).no_bids)}</p>`).join("")}</div>`}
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
  upcoming_deadlines: "None found. The Opportunities tab says what has been searched.",
};

function renderSummary() {
  const order = ["awards_by_buyer", "awards_by_vendor", "awards_by_product", "comparable_unit_prices", "upcoming_deadlines"];
  $("#view-summary").innerHTML = `<div><h2>Summaries</h2><p class="note">From the SQL files in queries/. Groups with fewer than 5 contracts are marked "small sample".${state.st ? "" : " Each state is shown on its own; amounts are not added across states."}</p>` +
    shownStates().map((st) => (state.st ? "" : `<h2>${esc(S_(st).name)}</h2>`) + order.map((k) => {
      if (!R.summaries[k]) return "";
      const at = R.summaries[k].columns.indexOf("state");
      const q = { columns: R.summaries[k].columns.filter((_, i) => i !== at), rows: R.summaries[k].rows.filter((r) => r[at] === st).map((r) => r.filter((_, i) => i !== at)) };
      const [title, note] = SUMMARY_TITLES[k].map((t) => st === "ny" ? t : t.replace(/ For county upgrades.*$/, "").replace(/^For county upgrades.*$/, "The company named on the contract."));
      if (!q.rows.length) return `<h3>${esc(title)}</h3><p class="empty">${esc(SUMMARY_EMPTY[k] || "No rows.")}</p>`;
      const numCol = (c) => /amount|contracts|price/.test(c);
      return `<table><caption>${esc(title)}<br><span class="note">${esc(note)}</span></caption>
        <thead><tr>${q.columns.map((c) => `<th class="${numCol(c) ? "num" : ""}">${esc(label(c))}</th>`).join("")}</tr></thead>
        <tbody>${q.rows.map((r) => `<tr>${r.map((v, i) => `<td class="${numCol(q.columns[i]) ? "num" : ""}">${esc(/amount|price/.test(q.columns[i]) && v != null ? money(v) : label(v))}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
    }).join("")).join("") + "</div>";
}

function renderTable(showAll) {
  const ids = Object.keys(R.places).filter((id) => {
    const p = R.places[id];
    if (state.st && p.state !== state.st) return false;
    return showAll || isTop(p) || p.kind === "state" || p.buyer_of.length || p.service_area_of.length || p.coverage.length;
  }).sort((a, b) => {
    const pa = R.places[a], pb = R.places[b];
    const ca = pa.kind === "state" ? "" : (R.places[pa.county]?.name || pa.name), cb = pb.kind === "state" ? "" : (R.places[pb.county]?.name || pb.name);
    return (pa.state === pb.state ? 0 : pa.state === "ny" ? -1 : pb.state === "ny" ? 1 : pa.state.localeCompare(pb.state)) || ca.localeCompare(cb) || (isTop(pa) ? -1 : isTop(pb) ? 1 : pa.name.localeCompare(pb.name));
  });
  const total = Object.values(R.places).filter((p) => !state.st || p.state === state.st).length;
  $("#view-table").innerHTML = `<div><h2>Table view</h2>
    <p class="note">The same records as the map. Showing ${ids.length} of ${total} places.
    <label><input type="checkbox" id="show-all" ${showAll ? "checked" : ""}> Show all places</label></p>
    <table><caption class="note">Jurisdictions, purchases and coverage</caption>
    <thead><tr><th>Place</th>${state.st ? "" : "<th>State</th>"}<th>Kind</th><th>${state.st ? esc(S_(state.st).top_label) : "County or region"}</th><th>Lies in</th><th class="num">As buyer</th><th class="num">As service area</th><th>Coverage</th><th>Next source to check</th></tr></thead>
    <tbody>${ids.map((id) => { const p = R.places[id]; return `<tr><td>${placeLink(id)}</td>${state.st ? "" : `<td>${esc(S_(p.state).name)}</td>`}<td>${esc(label(p.kind))}</td><td>${p.county ? esc(R.places[p.county].name) : ""}</td>
      <td>${isNested(p) ? p.within.filter((w) => R.places[w].kind === "town").map((w) => esc(R.places[w].name)).join(", ") : ""}</td>
      <td class="num">${p.buyer_of.length}</td><td class="num">${p.service_area_of.length}</td><td>${esc(p.coverage_label)}</td><td>${esc(p.next_source)}</td></tr>`; }).join("")}</tbody></table></div>`;
  $("#show-all").addEventListener("change", (e) => renderTable(e.target.checked));
}

// ---------- database ----------
function renderDatabase() {
  const d = R.meta.database;
  const hidden = d.hidden_projects + d.hidden_events;
  const rowsHtml = d.tables.map((t) => `<tr><td><a href="${esc(t.csv)}" target="_blank" rel="noopener">${esc(t.name)}</a></td><td class="num">${t.rows.toLocaleString()}</td><td>${esc(t.note)}</td></tr>`).join("");
  // coverage by county or planning region: what has been searched, what was found, what is open
  const covTable = (st) => {
  const cs = counties(st).map((cid) => {
    const ids = [cid, ...placesInCounty(cid)];
    const bought = new Set(ids.flatMap((i) => R.places[i].buyer_of)).size;
    const leads = new Set(ids.flatMap((i) => R.places[i].leads.map((l) => l.lead_id))).size;
    const types = ids.flatMap((i) => R.places[i].coverage.filter((c) => c.status !== "not_started").map((c) => c.source_type));
    return { cid, cov: countyCoverage(cid), bought, leads, types };
  });
  const order = { "Reviewed": 0, "Partly reviewed": 1, "Blocked by site rules": 2 };
  cs.sort((a, b) => (order[a.cov] ?? 3) - (order[b.cov] ?? 3) || b.bought - a.bought || R.places[a.cid].name.localeCompare(R.places[b.cid].name));
  const searched = cs.filter((c) => /^(Reviewed|Partly)/.test(c.cov)).length;  // a blocked site does not count
  const covRows = cs.filter((c) => c.types.length || c.bought).map((c) => `<tr><td>${placeLink(c.cid)}</td><td><span class="badge ${coverageClass(c.cov)}">${esc(c.cov)}</span></td>
    <td>${esc([...new Set(c.types)].join("; ") || "None yet")}</td><td class="num">${c.bought}</td><td class="num">${c.leads}</td></tr>`).join("");
  const s = S_(st);
  return `<table><caption>${st === "ny" ? "Coverage by county" : `${esc(s.name)}: coverage by ${topWord(st)}`}<span class="note">${searched} of ${cs.length} ${esc(s.top_plural)} have had at least one source searched. ${esc(s.coverage_note)}</span></caption>
      <thead><tr><th>${esc(s.top_label)}</th><th>Status</th><th>Sources searched</th><th class="num">Purchases</th><th class="num">Open questions</th></tr></thead><tbody>${covRows}</tbody></table>`;
  };
  $("#view-database").innerHTML = `<div>
    <h2>The database</h2>
    <p>Everything on this site comes from one database, rebuilt from files in a public GitHub repository. The map and tables are views of it. Records hidden from the site stay in the database, and no record is ever deleted: the build stops if a record it has seen before goes missing.</p>
    <p><a href="${esc(d.repo)}" target="_blank" rel="noopener">Open the repository on GitHub</a> · <a href="${esc(d.repo)}/tree/main/data/export" target="_blank" rel="noopener">every table as a CSV file</a> · <a href="${esc(d.repo)}/blob/main/DATABASE.md" target="_blank" rel="noopener">how the database is set up</a></p>
    ${hidden ? `<p class="note">${hidden} record${hidden === 1 ? " is" : "s are"} in the database but not shown on this site (listed in data/verified/site.yaml).</p>` : `<p class="note">Every record in the database is shown on this site.</p>`}
    <table><caption>Tables<span class="note">Click a name to see the rows on GitHub.</span></caption>
      <thead><tr><th>Table</th><th class="num">Rows</th><th>What it holds</th></tr></thead><tbody>${rowsHtml}</tbody></table>
    ${shownStates().map(covTable).join("")}
  </div>`;
}

// ---------- navigation ----------
function setPlace(id) {  // id: a place, a state on the opening map, or null for the opening map
  const p = R.places[id] || (S_(id)?.live && R.places[`${id}-state`]);
  state.peek = !p && S_(id) ? id : null;
  state.st = p ? p.state : null;
  state.county = !p || p.kind === "state" ? null : isTop(p) ? id : p.county;
  state.place = !p || p.kind === "state" || isTop(p) ? null : id;
}

let turn = 0;
async function select(id) {
  const mine = ++turn;
  const st = R.places[id]?.state || (S_(id)?.live ? id : null);
  try { if (st) await openShapes(st); }
  catch (err) { showError(err); return; }
  if (mine !== turn) return;  // a later click won
  setPlace(id);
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
}
function renderView() {
  if (state.view === "database") renderDatabase();
  if (state.view === "summary") renderSummary();
  if (state.view === "table") renderTable(false);
}

function render() {
  drawFrame();
  drawMap();
  renderPanel();
  renderView();
}

function writeHash() {
  const id = state.place || state.county || (state.st && `${state.st}-state`);
  const h = `#view=${state.view}${id ? "&place=" + id : ""}`;
  if (location.hash !== h) history.replaceState(null, "", h);
}

async function route() {
  const mine = ++turn;
  const q = new URLSearchParams(location.hash.slice(1));
  const id = R.places[q.get("place")] ? q.get("place") : null;
  if (id) await openShapes(R.places[id].state);
  if (mine !== turn) return;
  setView(q.get("view") || "awards");
  setPlace(id);
  render();
}

function showError(err) {
  $("#panel").innerHTML = `<p class="gap">Could not load the data: ${esc(err.message)}. Serve the site folder over HTTP (see README).</p>`;
}

function wire() {
  $("#tabs").addEventListener("click", (e) => {
    const t = e.target.closest("[role=tab]"); if (!t) return;
    e.preventDefault();
    setView(t.dataset.view); writeHash(); render();
  });
  $("#tabs").addEventListener("keydown", (e) => {
    if (!["ArrowLeft", "ArrowRight"].includes(e.key)) return;
    const tabs = [...document.querySelectorAll("[role=tab]")];
    const i = tabs.indexOf(document.activeElement);
    const n = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
    n.focus(); n.click();
  });
  $("#county-select").addEventListener("change", (e) => select(e.target.value || `${state.st}-state`));
  $("#state-select").addEventListener("change", (e) => select(e.target.value || null));
  $("#back").addEventListener("click", () => select(state.county ? `${state.st}-state` : null));
  document.querySelectorAll("input[name=mode]").forEach((r) => r.addEventListener("change", (e) => { state.mode = e.target.value; drawMap(); }));
  $("#map").addEventListener("click", (e) => { const el = e.target.closest("path[data-id]"); if (el) select(el.dataset.id); });
  $("#map").addEventListener("keydown", (e) => {
    if (e.key !== "Enter" && e.key !== " ") return;
    const el = e.target.closest("path[data-id]"); if (el) { e.preventDefault(); select(el.dataset.id); }
  });
  document.body.addEventListener("click", (e) => {
    const b = e.target.closest("[data-goto]"); if (b) { select(b.dataset.goto); return; }
    const v = e.target.closest("[data-view-go]");
    if (v) { e.preventDefault(); setView(v.dataset.viewGo); writeHash(); render(); window.scrollTo({ top: $("#tabs").offsetTop, behavior: "smooth" }); }
  });
  window.addEventListener("hashchange", () => route().catch(showError));
}

load().catch(showError);
