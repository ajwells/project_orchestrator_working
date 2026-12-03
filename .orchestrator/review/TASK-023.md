---
id: TASK-023
branch: item/TASK-023-board-requirements-activity-ta
base: main
made: 2026-11-30 22:49
---

## Commits
02083ef TASK-023: Board, Requirements, Activity tabs; since you were last here

## Stat
 examples/msgdef/.planner/planner.html | 147 +++++++++++++++++++++++++++++++++++++++++++++++-------
 skill/planner/assets/tracker.html     | 147 +++++++++++++++++++++++++++++++++++++++++++++++-------
 2 files changed, 258 insertions(+), 36 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index fd2b4af..4ca7839 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -101,6 +101,28 @@
   .it { width: 100%; text-align: left; cursor: pointer; color: var(--ink); }
   button.it:hover { border-color: var(--accent); }
   .items.flat { margin-left: 0; }
+  /* TASK-023: board with a later column, requirement tree, activity feed, since you were last here */
+  .board.b6 { grid-template-columns: repeat(6, minmax(0, 1fr)); }
+  .board.b6 .col[data-col="later"] { border-style: dashed; }
+  @media (max-width: 900px) { .board.b6 { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
+  @media (max-width: 560px) { .board.b6 { grid-template-columns: minmax(0, 1fr); } }
+  .rqg .rqs { margin: 10px 0 0 42px; display: grid; gap: 4px; grid-template-columns: minmax(0, 1fr); }
+  .rq { border-left: 2px solid var(--line); padding: 3px 0 5px 12px; min-width: 0; }
+  .rq.bare .rqt { color: var(--muted); }
+  .rqh { display: flex; gap: 10px; align-items: baseline; font-size: 13.5px; min-width: 0; }
+  .rqid { font: 600 12px var(--mono); color: var(--accent); flex: none; min-width: 38px; }
+  .rqt { flex: 1; min-width: 0; }
+  .rqn { font-size: 12px; color: var(--muted); flex: none; white-space: nowrap; }
+  .items.rqi { margin: 5px 0 2px 0; }
+  .ev .who { font-size: 11px; font-weight: 600; border-radius: 999px; padding: 0 7px; margin-right: 8px; background: var(--soft); color: var(--muted); }
+  .ev .who.claude { background: var(--accent-soft); color: var(--accent); }
+  .amore { margin-top: 12px; } .amore small { font-weight: 400; color: var(--muted); }
+  .since { border: 1px solid color-mix(in srgb, var(--accent) 40%, var(--line)); background: var(--accent-soft); border-radius: var(--radius); padding: 12px 16px; margin-bottom: 12px; font-size: 13.5px; }
+  .sinh { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; } .sinh .sp { flex: 1; } .sinh small { color: var(--muted); }
+  .sing { margin-top: 8px; } .sint { font-weight: 600; font-size: 13px; } .sint small { font-weight: 400; color: var(--muted); margin-left: 4px; }
+  .sine { display: flex; gap: 10px; align-items: baseline; padding: 2px 0 2px 12px; min-width: 0; }
+  .sine .t { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
+  .sine .when { margin: 0; }
   /* T4 decisions (TASK-018) */
   .dfil { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 6px; }
   .dfil button { font: 600 12.5px var(--ui); border: 1px solid var(--line); background: var(--card); color: var(--muted); border-radius: 999px; padding: 4px 12px; cursor: pointer; }
@@ -386,7 +408,7 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, RQ = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -394,8 +416,8 @@
 
   async function load(force) {
     const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
-    const dpf = await FS.list("drops").catch(() => []);
-    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort()]));
+    const dpf = await FS.list("drops").catch(() => []), rqf = await FS.list("requirements").catch(() => []);
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf, rqf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort()]));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -430,6 +452,7 @@
     M = (await readAll("milestones", mf)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     I = (await readAll("items", itf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     D = (await readAll("decisions", df)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
+    RQ = (await readAll("requirements", rqf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     X = {}; C = {}; R = {}; DR = {};
     DROPS = dpf.filter(f => f.name.endsWith(".json")).map(f => ({ id: f.name.slice(0, -5), mtime: f.mtime })).sort((a, b) => b.id.localeCompare(a.id));
     for (const f of dpf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("drops/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) DR[d.h.id] = d; }
@@ -794,8 +817,8 @@
     });
     const cur = ms.find(x => x.open.length) || ms.find(x => !x.total);
     const loose = I.filter(i => !["inbox", "later", "dismissed", "merged"].includes(i.h.status) && !placed.has(i.h.id) && !CLOSED.includes(i.h.status));
-    if (!M.length) return `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
-    return upNext() + ms.map(x => {
+    if (!M.length) return sinceBox() + `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
+    return sinceBox() + upNext() + ms.map(x => {
       const pct = x.total ? Math.round(100 * x.closed.length / x.total) : 0;
       const dw = bullets(x.m.body, "Done when");
       const fo = UI.open[x.m.h.id];
@@ -898,29 +921,117 @@
         <button class="btn" data-tri="dismiss" data-id="${esc(i.h.id)}">Dismiss</button></div>`}
     </div>`;
   }
+  /* ---------- Board, Requirements, Activity, since you were last here (TASK-023) ---------- */
+  const BOARD = ["inbox", "planned", "doing", "done", "verified", "later"];
   function board() {
     const col = s => { let its = I.filter(i => (i.h.status || "inbox") === s);
       if (s === "planned") its = its.sort((a, b) => (+a.h.rank || 1e9) - (+b.h.rank || 1e9));
       return `<div class="col" data-col="${s}"><div class="colh">${s === "done" ? "review" : s} <small>${its.length}</small></div>${its.map(i => itemRow(i, true)).join("") || `<p class="none">—</p>`}</div>`; };
-    return `<div class="board">${LIFE.map(col).join("")}</div>
-      <p class="foot">Drag a card to another column to change its status. In <b>planned</b>, drag up and down to set the order: Claude takes the top one.</p>`;
+    return `<div class="board b6">${BOARD.map(col).join("")}</div>
+      <p class="foot">Drag a card to another column to change its status. In <b>planned</b>, drag up and down to set the order: Claude takes the top one. <b>later</b> holds possible future tasks.</p>`;
   }
+  /* requirements: .planner/requirements/R1.md (id, title, then "- R1.1 text" bullets), and items' links: R1.1 */
+  const RID = /^R\d+(?:\.\d+)*$/;
+  const byNum = (a, b) => a.localeCompare(b, undefined, { numeric: true });
   function reqs() {
     const by = {};
-    I.forEach(i => list(i.h.links).filter(l => /^R\d/.test(l)).forEach(r => (by[r] = by[r] || []).push(i)));
-    const keys = Object.keys(by).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
-    return coming("T5", "The full requirement tree from the plan, with each requirement's items and status.")
-      + (keys.length ? keys.map(r => `<h3 class="sub">${esc(r)} <small>${by[r].length}</small></h3><div class="items flat">${by[r].map(itemRow).join("")}</div>`).join("")
-        : `<p class="none">No item links to a requirement yet (a link like <code>R2.2</code> in an item's <code>links:</code>).</p>`);
+    I.filter(i => !["dismissed", "merged"].includes(i.h.status)).forEach(i => list(i.h.links).filter(l => RID.test(l)).forEach(r => (by[r] = by[r] || []).push(i)));
+    const groups = new Map();
+    for (const g of RQ) {
+      const rs = new Map();
+      for (const l of g.body.split(/\r?\n/)) { const m = l.match(/^\s*[-*]\s+(R\d+(?:\.\d+)+)\b[\s:·—–-]*(.*)$/); if (m) rs.set(m[1], m[2].trim()); }
+      groups.set(g.h.id, { id: g.h.id, title: g.h.title || g.h.name || "", rs });
+    }
+    for (const r of Object.keys(by)) {
+      const top = r.split(".")[0];
+      if (!groups.has(top)) groups.set(top, { id: top, title: "", rs: new Map() });
+      if (r !== top && !groups.get(top).rs.has(r)) groups.get(top).rs.set(r, null);
+    }
+    const intro = `<p class="foot" style="margin-top:0">Each requirement with the items that link to it (<code>links: R2.2</code>). Done counts closed items: done (in review) or verified.</p>`;
+    if (!groups.size) return `<div class="card2"><h3>No requirements yet</h3>
+      <p class="none">They come from the plan's requirement tree: one file per group in <code>.planner/requirements/</code>, such as <code>R2.md</code> with <code>id: R2</code>, <code>title: Raw bytes to fields</code> and a bullet per requirement (<code>- R2.2 Checksums: CRC-16, …</code>). Items point at them with <code>links: R2.2</code>.</p>
+      <p class="none">Ask Claude to write them from the approved plan. Until then, linking an item to an ID like <code>R2.2</code> is enough to start the tree.</p></div>`;
+    const count = its => { const c = its.filter(i => CLOSED.includes(i.h.status)).length; return { c, n: its.length }; };
+    const bar = ({ c, n }) => `<span class="bar"><i style="width:${n ? Math.round(100 * c / n) : 0}%"></i></span><span class="cnt">${n ? `${c} / ${n} done` : "no items"}</span>`;
+    let nReq = 0, nBare = 0;
+    const out = [...groups.values()].sort((a, b) => byNum(a.id, b.id)).map(g => {
+      const ids = [...g.rs.keys()].sort(byNum), own = by[g.id] || [];
+      const all = [...new Set([...own, ...ids.flatMap(r => by[r] || [])])];
+      nReq += ids.length; nBare += ids.filter(r => !(by[r] || []).length).length;
+      return `<div class="ms rqg"><div class="mh"><span class="mid">${esc(g.id)}</span><span class="mname">${g.title ? esc(g.title) : `<span class="none">no title (not in <code>requirements/</code>)</span>`}</span>${bar(count(all))}</div>
+        ${own.length ? `<div class="items">${own.map(i => itemRow(i)).join("")}</div>` : ""}
+        <div class="rqs">${ids.map(r => { const its = by[r] || [], t = g.rs.get(r);
+          return `<div class="rq ${its.length ? "" : "bare"}"><div class="rqh"><span class="rqid">${esc(r)}</span><span class="rqt">${t ? esc(t) : `<span class="none">not in <code>requirements/</code></span>`}</span>${its.length ? `<span class="rqn">${count(its).c} / ${its.length} done</span>` : `<span class="rqn none">no items</span>`}</div>
+            ${its.length ? `<div class="items rqi">${its.map(i => itemRow(i)).join("")}</div>` : ""}</div>`; }).join("")}</div></div>`;
+    }).join("");
+    return intro + `<p class="foot">${groups.size} group${groups.size > 1 ? "s" : ""} · ${nReq} requirement${nReq === 1 ? "" : "s"}${nBare ? ` · ${nBare} with no items yet` : ""}</p>` + out;
+  }
+  /* one feed of every item's and decision's ## History lines, newest first */
+  const whoOf = t => /^(you\b|created by you)/i.test(t) ? "you" : /^(claude\b|created by claude)/i.test(t) ? "claude" : "";
+  function histOf(doc) {
+    return bullets(doc.body, "History").map(line => { const m = line.match(/^(\d{4}-\d\d-\d\d(?: \d\d:\d\d)?)\s+(.*)$/); return { t: m ? m[1] : "", text: m ? m[2] : line }; });
   }
   function activity() {
-    const ev = [];
-    I.forEach(i => bullets(i.body, "History").forEach(line => { const m = line.match(/^(\d{4}-\d\d-\d\d(?: \d\d:\d\d)?)\s+(.*)$/); ev.push({ t: m ? m[1] : "", text: m ? m[2] : line, i }); }));
-    ev.sort((a, b) => b.t.localeCompare(a.t));
-    return coming("T5", "Claude's work and your decisions in one feed, plus “since you were last here”.")
-      + (ev.length ? `<div class="feed">${ev.slice(0, 100).map(e => `<div class="ev"><span class="when">${esc(e.t)}</span><button class="lnk" data-item="${esc(e.i.h.id)}">${esc(e.i.h.id)}</button> ${esc(e.text)}</div>`).join("")}</div>`
-        : `<p class="none">No history yet.</p>`);
+    const ev = []; let k = 0;
+    I.forEach(i => histOf(i).forEach(e => ev.push({ ...e, doc: i, dec: false, who: whoOf(e.text), k: k++ })));
+    D.forEach(d => histOf(d).forEach(e => ev.push({ ...e, doc: d, dec: true, who: whoOf(e.text), k: k++ })));
+    ev.sort((a, b) => b.t.localeCompare(a.t) || b.k - a.k);
+    const f = ["you", "claude"].includes(UI.afilter) ? UI.afilter : "all";
+    const shown = f === "all" ? ev : ev.filter(e => e.who === f), lim = Math.max(50, +UI.alimit || 50);
+    const n = w => ev.filter(e => !w || e.who === w).length;
+    const fil = `<div class="dfil">${[["all", "All", ""], ["you", "You", "you"], ["claude", "Claude", "claude"]].map(([key, t, w]) => `<button class="${f === key ? "on" : ""}" data-afilter="${key}">${t}<small>${n(w)}</small></button>`).join("")}</div>`;
+    if (!ev.length) return fil + `<p class="none">No history yet. Every item and decision keeps a <code>## History</code>; its lines show up here.</p>`;
+    const row = e => `<div class="ev"><span class="when">${esc(e.t || "—")}</span>${e.who ? `<span class="who ${e.who}">${e.who === "you" ? "you" : "Claude"}</span>` : ""}<button class="lnk" ${e.dec ? "data-dec" : "data-item"}="${esc(e.doc.h.id)}" title="${esc(e.doc.h.title || "")}">${esc(e.doc.h.id)}</button> ${esc(e.text)}</div>`;
+    return fil + (shown.length ? `<div class="feed">${shown.slice(0, lim).map(row).join("")}</div>
+      ${shown.length > lim ? `<button class="rbtn amore" data-amore>Show more <small>(${Math.min(50, shown.length - lim)} of ${shown.length - lim} left)</small></button>` : `<p class="foot">That's all ${shown.length}.</p>`}`
+      : `<p class="none">Nothing from ${f === "you" ? "you" : "Claude"} yet.</p>`);
+  }
+  /* since you were last here: the previous visit's time is kept in localStorage, per project */
+  let VISIT = null;
+  const visitKey = () => "planner-visit:" + ((P && P.h.name) || (FS && FS.name) || "");
+  const stampOf = ms => { const d = new Date(ms), p2 = n => String(n).padStart(2, "0"); return `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())} ${p2(d.getHours())}:${p2(d.getMinutes())}`; };
+  function markVisit() {
+    if (!VISIT || !FS || document.visibilityState === "hidden") return;
+    try { localStorage.setItem(VISIT.key, JSON.stringify({ last: Date.now(), dismissed: VISIT.dismissed })); } catch { }
+  }
+  function visitInfo() {
+    const key = visitKey();
+    if (!VISIT || VISIT.key !== key) {
+      let v = {}; try { v = JSON.parse(localStorage.getItem(key) || "{}") || {}; } catch { v = {}; }
+      VISIT = { key, prev: +v.last || 0, dismissed: v.dismissed || "" };   /* prev stays fixed for this visit */
+      markVisit();
+    }
+    return VISIT;
+  }
+  setInterval(markVisit, 60e3);
+  addEventListener("pagehide", markVisit);
+  document.addEventListener("visibilitychange", markVisit);
+  function sinceGroups() {
+    const v = visitInfo(); if (!v.prev) return [];   /* first visit: nothing to compare with */
+    const from = stampOf(v.prev), fresh = t => !!t && t.length > 10 && t >= from && t > v.dismissed;
+    const latest = (doc, re) => histOf(doc).filter(e => re.test(e.text)).map(e => e.t).sort().pop() || "";
+    return [
+      ["Claude finished", "to review", I.filter(i => i.h.status === "done").map(i => ({ doc: i, t: latest(i, /^claude\b.*\bdone\b/i) }))],
+      ["New in the inbox", "", I.filter(i => i.h.status === "inbox").map(i => ({ doc: i, t: (histOf(i)[0] || {}).t || "" }))],
+      ["Decisions waiting for your OK", "", proposedDecs().map(d => ({ doc: d, dec: true, t: histOf(d).map(e => e.t).sort().pop() || d.h.date || "" }))],
+      ["Merged", "into main", I.map(i => ({ doc: i, t: latest(i, /^claude\b.*\bmerged\b/i) }))]
+    ].map(([title, note, es]) => ({ title, note, es: es.filter(e => fresh(e.t)).sort((a, b) => b.t.localeCompare(a.t)) })).filter(g => g.es.length);
+  }
+  function sinceBox() {
+    const gs = sinceGroups(); if (!gs.length) return "";
+    const ago = Date.now() - VISIT.prev, when = ago < 36e5 ? mins(ago) : ago < 864e5 ? Math.round(ago / 36e5) + " h" : Math.round(ago / 864e5) + " days";
+    return `<div class="since"><div class="sinh"><b>Since you were last here</b><small>${esc(when)} ago · ${esc(stampOf(VISIT.prev))}</small><span class="sp"></span><button class="rbtn sm" data-sincex title="Hide this until something new happens">Dismiss</button></div>
+      ${gs.map(g => `<div class="sing"><div class="sint">${esc(g.title)} <small>${g.es.length}${g.note ? " · " + esc(g.note) : ""}</small></div>
+        ${g.es.map(e => `<div class="sine"><button class="lnk" ${e.dec ? "data-dec" : "data-item"}="${esc(e.doc.h.id)}">${esc(e.doc.h.id)}</button><span class="t">${esc(e.doc.h.title || "")}</span><span class="when">${esc(e.t.slice(11))}</span></div>`).join("")}</div>`).join("")}</div>`;
   }
+  app.addEventListener("click", e => {
+    const b = e.target.closest("[data-afilter], [data-amore], [data-sincex]"); if (!b) return;
+    const d = b.dataset;
+    if (d.afilter) { UI.afilter = d.afilter; UI.alimit = 50; }
+    else if ("amore" in d) UI.alimit = Math.max(50, +UI.alimit || 50) + 50;
+    else if ("sincex" in d) { VISIT.dismissed = sinceGroups().flatMap(g => g.es.map(x => x.t)).sort().pop() || VISIT.dismissed; markVisit(); }
+    saveUI(); render();
+  });
   function mdLite(body) {
     const out = []; let ul = false, raw2 = null, tb = null;
     const cells = l => l.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index fd2b4af..4ca7839 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -101,6 +101,28 @@
   .it { width: 100%; text-align: left; cursor: pointer; color: var(--ink); }
   button.it:hover { border-color: var(--accent); }
   .items.flat { margin-left: 0; }
+  /* TASK-023: board with a later column, requirement tree, activity feed, since you were last here */
+  .board.b6 { grid-template-columns: repeat(6, minmax(0, 1fr)); }
+  .board.b6 .col[data-col="later"] { border-style: dashed; }
+  @media (max-width: 900px) { .board.b6 { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
+  @media (max-width: 560px) { .board.b6 { grid-template-columns: minmax(0, 1fr); } }
+  .rqg .rqs { margin: 10px 0 0 42px; display: grid; gap: 4px; grid-template-columns: minmax(0, 1fr); }
+  .rq { border-left: 2px solid var(--line); padding: 3px 0 5px 12px; min-width: 0; }
+  .rq.bare .rqt { color: var(--muted); }
+  .rqh { display: flex; gap: 10px; align-items: baseline; font-size: 13.5px; min-width: 0; }
+  .rqid { font: 600 12px var(--mono); color: var(--accent); flex: none; min-width: 38px; }
+  .rqt { flex: 1; min-width: 0; }
+  .rqn { font-size: 12px; color: var(--muted); flex: none; white-space: nowrap; }
+  .items.rqi { margin: 5px 0 2px 0; }
+  .ev .who { font-size: 11px; font-weight: 600; border-radius: 999px; padding: 0 7px; margin-right: 8px; background: var(--soft); color: var(--muted); }
+  .ev .who.claude { background: var(--accent-soft); color: var(--accent); }
+  .amore { margin-top: 12px; } .amore small { font-weight: 400; color: var(--muted); }
+  .since { border: 1px solid color-mix(in srgb, var(--accent) 40%, var(--line)); background: var(--accent-soft); border-radius: var(--radius); padding: 12px 16px; margin-bottom: 12px; font-size: 13.5px; }
+  .sinh { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; } .sinh .sp { flex: 1; } .sinh small { color: var(--muted); }
+  .sing { margin-top: 8px; } .sint { font-weight: 600; font-size: 13px; } .sint small { font-weight: 400; color: var(--muted); margin-left: 4px; }
+  .sine { display: flex; gap: 10px; align-items: baseline; padding: 2px 0 2px 12px; min-width: 0; }
+  .sine .t { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
+  .sine .when { margin: 0; }
   /* T4 decisions (TASK-018) */
   .dfil { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 6px; }
   .dfil button { font: 600 12.5px var(--ui); border: 1px solid var(--line); background: var(--card); color: var(--muted); border-radius: 999px; padding: 4px 12px; cursor: pointer; }
@@ -386,7 +408,7 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, RQ = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -394,8 +416,8 @@
 
   async function load(force) {
     const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
-    const dpf = await FS.list("drops").catch(() => []);
-    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort()]));
+    const dpf = await FS.list("drops").catch(() => []), rqf = await FS.list("requirements").catch(() => []);
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf, rqf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort()]));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -430,6 +452,7 @@
     M = (await readAll("milestones", mf)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     I = (await readAll("items", itf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     D = (await readAll("decisions", df)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
+    RQ = (await readAll("requirements", rqf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     X = {}; C = {}; R = {}; DR = {};
     DROPS = dpf.filter(f => f.name.endsWith(".json")).map(f => ({ id: f.name.slice(0, -5), mtime: f.mtime })).sort((a, b) => b.id.localeCompare(a.id));
     for (const f of dpf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("drops/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) DR[d.h.id] = d; }
@@ -794,8 +817,8 @@
     });
     const cur = ms.find(x => x.open.length) || ms.find(x => !x.total);
     const loose = I.filter(i => !["inbox", "later", "dismissed", "merged"].includes(i.h.status) && !placed.has(i.h.id) && !CLOSED.includes(i.h.status));
-    if (!M.length) return `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
-    return upNext() + ms.map(x => {
+    if (!M.length) return sinceBox() + `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
+    return sinceBox() + upNext() + ms.map(x => {
       const pct = x.total ? Math.round(100 * x.closed.length / x.total) : 0;
       const dw = bullets(x.m.body, "Done when");
       const fo = UI.open[x.m.h.id];
@@ -898,29 +921,117 @@
         <button class="btn" data-tri="dismiss" data-id="${esc(i.h.id)}">Dismiss</button></div>`}
     </div>`;
   }
+  /* ---------- Board, Requirements, Activity, since you were last here (TASK-023) ---------- */
+  const BOARD = ["inbox", "planned", "doing", "done", "verified", "later"];
   function board() {
     const col = s => { let its = I.filter(i => (i.h.status || "inbox") === s);
       if (s === "planned") its = its.sort((a, b) => (+a.h.rank || 1e9) - (+b.h.rank || 1e9));
       return `<div class="col" data-col="${s}"><div class="colh">${s === "done" ? "review" : s} <small>${its.length}</small></div>${its.map(i => itemRow(i, true)).join("") || `<p class="none">—</p>`}</div>`; };
-    return `<div class="board">${LIFE.map(col).join("")}</div>
-      <p class="foot">Drag a card to another column to change its status. In <b>planned</b>, drag up and down to set the order: Claude takes the top one.</p>`;
+    return `<div class="board b6">${BOARD.map(col).join("")}</div>
+      <p class="foot">Drag a card to another column to change its status. In <b>planned</b>, drag up and down to set the order: Claude takes the top one. <b>later</b> holds possible future tasks.</p>`;
   }
+  /* requirements: .planner/requirements/R1.md (id, title, then "- R1.1 text" bullets), and items' links: R1.1 */
+  const RID = /^R\d+(?:\.\d+)*$/;
+  const byNum = (a, b) => a.localeCompare(b, undefined, { numeric: true });
   function reqs() {
     const by = {};
-    I.forEach(i => list(i.h.links).filter(l => /^R\d/.test(l)).forEach(r => (by[r] = by[r] || []).push(i)));
-    const keys = Object.keys(by).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
-    return coming("T5", "The full requirement tree from the plan, with each requirement's items and status.")
-      + (keys.length ? keys.map(r => `<h3 class="sub">${esc(r)} <small>${by[r].length}</small></h3><div class="items flat">${by[r].map(itemRow).join("")}</div>`).join("")
-        : `<p class="none">No item links to a requirement yet (a link like <code>R2.2</code> in an item's <code>links:</code>).</p>`);
+    I.filter(i => !["dismissed", "merged"].includes(i.h.status)).forEach(i => list(i.h.links).filter(l => RID.test(l)).forEach(r => (by[r] = by[r] || []).push(i)));
+    const groups = new Map();
+    for (const g of RQ) {
+      const rs = new Map();
+      for (const l of g.body.split(/\r?\n/)) { const m = l.match(/^\s*[-*]\s+(R\d+(?:\.\d+)+)\b[\s:·—–-]*(.*)$/); if (m) rs.set(m[1], m[2].trim()); }
+      groups.set(g.h.id, { id: g.h.id, title: g.h.title || g.h.name || "", rs });
+    }
+    for (const r of Object.keys(by)) {
+      const top = r.split(".")[0];
+      if (!groups.has(top)) groups.set(top, { id: top, title: "", rs: new Map() });
+      if (r !== top && !groups.get(top).rs.has(r)) groups.get(top).rs.set(r, null);
+    }
+    const intro = `<p class="foot" style="margin-top:0">Each requirement with the items that link to it (<code>links: R2.2</code>). Done counts closed items: done (in review) or verified.</p>`;
+    if (!groups.size) return `<div class="card2"><h3>No requirements yet</h3>
+      <p class="none">They come from the plan's requirement tree: one file per group in <code>.planner/requirements/</code>, such as <code>R2.md</code> with <code>id: R2</code>, <code>title: Raw bytes to fields</code> and a bullet per requirement (<code>- R2.2 Checksums: CRC-16, …</code>). Items point at them with <code>links: R2.2</code>.</p>
+      <p class="none">Ask Claude to write them from the approved plan. Until then, linking an item to an ID like <code>R2.2</code> is enough to start the tree.</p></div>`;
+    const count = its => { const c = its.filter(i => CLOSED.includes(i.h.status)).length; return { c, n: its.length }; };
+    const bar = ({ c, n }) => `<span class="bar"><i style="width:${n ? Math.round(100 * c / n) : 0}%"></i></span><span class="cnt">${n ? `${c} / ${n} done` : "no items"}</span>`;
+    let nReq = 0, nBare = 0;
+    const out = [...groups.values()].sort((a, b) => byNum(a.id, b.id)).map(g => {
+      const ids = [...g.rs.keys()].sort(byNum), own = by[g.id] || [];
+      const all = [...new Set([...own, ...ids.flatMap(r => by[r] || [])])];
+      nReq += ids.length; nBare += ids.filter(r => !(by[r] || []).length).length;
+      return `<div class="ms rqg"><div class="mh"><span class="mid">${esc(g.id)}</span><span class="mname">${g.title ? esc(g.title) : `<span class="none">no title (not in <code>requirements/</code>)</span>`}</span>${bar(count(all))}</div>
+        ${own.length ? `<div class="items">${own.map(i => itemRow(i)).join("")}</div>` : ""}
+        <div class="rqs">${ids.map(r => { const its = by[r] || [], t = g.rs.get(r);
+          return `<div class="rq ${its.length ? "" : "bare"}"><div class="rqh"><span class="rqid">${esc(r)}</span><span class="rqt">${t ? esc(t) : `<span class="none">not in <code>requirements/</code></span>`}</span>${its.length ? `<span class="rqn">${count(its).c} / ${its.length} done</span>` : `<span class="rqn none">no items</span>`}</div>
+            ${its.length ? `<div class="items rqi">${its.map(i => itemRow(i)).join("")}</div>` : ""}</div>`; }).join("")}</div></div>`;
+    }).join("");
+    return intro + `<p class="foot">${groups.size} group${groups.size > 1 ? "s" : ""} · ${nReq} requirement${nReq === 1 ? "" : "s"}${nBare ? ` · ${nBare} with no items yet` : ""}</p>` + out;
+  }
+  /* one feed of every item's and decision's ## History lines, newest first */
+  const whoOf = t => /^(you\b|created by you)/i.test(t) ? "you" : /^(claude\b|created by claude)/i.test(t) ? "claude" : "";
+  function histOf(doc) {
+    return bullets(doc.body, "History").map(line => { const m = line.match(/^(\d{4}-\d\d-\d\d(?: \d\d:\d\d)?)\s+(.*)$/); return { t: m ? m[1] : "", text: m ? m[2] : line }; });
   }
   function activity() {
-    const ev = [];
-    I.forEach(i => bullets(i.body, "History").forEach(line => { const m = line.match(/^(\d{4}-\d\d-\d\d(?: \d\d:\d\d)?)\s+(.*)$/); ev.push({ t: m ? m[1] : "", text: m ? m[2] : line, i }); }));
-    ev.sort((a, b) => b.t.localeCompare(a.t));
-    return coming("T5", "Claude's work and your decisions in one feed, plus “since you were last here”.")
-      + (ev.length ? `<div class="feed">${ev.slice(0, 100).map(e => `<div class="ev"><span class="when">${esc(e.t)}</span><button class="lnk" data-item="${esc(e.i.h.id)}">${esc(e.i.h.id)}</button> ${esc(e.text)}</div>`).join("")}</div>`
-        : `<p class="none">No history yet.</p>`);
+    const ev = []; let k = 0;
+    I.forEach(i => histOf(i).forEach(e => ev.push({ ...e, doc: i, dec: false, who: whoOf(e.text), k: k++ })));
+    D.forEach(d => histOf(d).forEach(e => ev.push({ ...e, doc: d, dec: true, who: whoOf(e.text), k: k++ })));
+    ev.sort((a, b) => b.t.localeCompare(a.t) || b.k - a.k);
+    const f = ["you", "claude"].includes(UI.afilter) ? UI.afilter : "all";
+    const shown = f === "all" ? ev : ev.filter(e => e.who === f), lim = Math.max(50, +UI.alimit || 50);
+    const n = w => ev.filter(e => !w || e.who === w).length;
+    const fil = `<div class="dfil">${[["all", "All", ""], ["you", "You", "you"], ["claude", "Claude", "claude"]].map(([key, t, w]) => `<button class="${f === key ? "on" : ""}" data-afilter="${key}">${t}<small>${n(w)}</small></button>`).join("")}</div>`;
+    if (!ev.length) return fil + `<p class="none">No history yet. Every item and decision keeps a <code>## History</code>; its lines show up here.</p>`;
+    const row = e => `<div class="ev"><span class="when">${esc(e.t || "—")}</span>${e.who ? `<span class="who ${e.who}">${e.who === "you" ? "you" : "Claude"}</span>` : ""}<button class="lnk" ${e.dec ? "data-dec" : "data-item"}="${esc(e.doc.h.id)}" title="${esc(e.doc.h.title || "")}">${esc(e.doc.h.id)}</button> ${esc(e.text)}</div>`;
+    return fil + (shown.length ? `<div class="feed">${shown.slice(0, lim).map(row).join("")}</div>
+      ${shown.length > lim ? `<button class="rbtn amore" data-amore>Show more <small>(${Math.min(50, shown.length - lim)} of ${shown.length - lim} left)</small></button>` : `<p class="foot">That's all ${shown.length}.</p>`}`
+      : `<p class="none">Nothing from ${f === "you" ? "you" : "Claude"} yet.</p>`);
+  }
+  /* since you were last here: the previous visit's time is kept in localStorage, per project */
+  let VISIT = null;
+  const visitKey = () => "planner-visit:" + ((P && P.h.name) || (FS && FS.name) || "");
+  const stampOf = ms => { const d = new Date(ms), p2 = n => String(n).padStart(2, "0"); return `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())} ${p2(d.getHours())}:${p2(d.getMinutes())}`; };
+  function markVisit() {
+    if (!VISIT || !FS || document.visibilityState === "hidden") return;
+    try { localStorage.setItem(VISIT.key, JSON.stringify({ last: Date.now(), dismissed: VISIT.dismissed })); } catch { }
+  }
+  function visitInfo() {
+    const key = visitKey();
+    if (!VISIT || VISIT.key !== key) {
+      let v = {}; try { v = JSON.parse(localStorage.getItem(key) || "{}") || {}; } catch { v = {}; }
+      VISIT = { key, prev: +v.last || 0, dismissed: v.dismissed || "" };   /* prev stays fixed for this visit */
+      markVisit();
+    }
+    return VISIT;
+  }
+  setInterval(markVisit, 60e3);
+  addEventListener("pagehide", markVisit);
+  document.addEventListener("visibilitychange", markVisit);
+  function sinceGroups() {
+    const v = visitInfo(); if (!v.prev) return [];   /* first visit: nothing to compare with */
+    const from = stampOf(v.prev), fresh = t => !!t && t.length > 10 && t >= from && t > v.dismissed;
+    const latest = (doc, re) => histOf(doc).filter(e => re.test(e.text)).map(e => e.t).sort().pop() || "";
+    return [
+      ["Claude finished", "to review", I.filter(i => i.h.status === "done").map(i => ({ doc: i, t: latest(i, /^claude\b.*\bdone\b/i) }))],
+      ["New in the inbox", "", I.filter(i => i.h.status === "inbox").map(i => ({ doc: i, t: (histOf(i)[0] || {}).t || "" }))],
+      ["Decisions waiting for your OK", "", proposedDecs().map(d => ({ doc: d, dec: true, t: histOf(d).map(e => e.t).sort().pop() || d.h.date || "" }))],
+      ["Merged", "into main", I.map(i => ({ doc: i, t: latest(i, /^claude\b.*\bmerged\b/i) }))]
+    ].map(([title, note, es]) => ({ title, note, es: es.filter(e => fresh(e.t)).sort((a, b) => b.t.localeCompare(a.t)) })).filter(g => g.es.length);
+  }
+  function sinceBox() {
+    const gs = sinceGroups(); if (!gs.length) return "";
+    const ago = Date.now() - VISIT.prev, when = ago < 36e5 ? mins(ago) : ago < 864e5 ? Math.round(ago / 36e5) + " h" : Math.round(ago / 864e5) + " days";
+    return `<div class="since"><div class="sinh"><b>Since you were last here</b><small>${esc(when)} ago · ${esc(stampOf(VISIT.prev))}</small><span class="sp"></span><button class="rbtn sm" data-sincex title="Hide this until something new happens">Dismiss</button></div>
+      ${gs.map(g => `<div class="sing"><div class="sint">${esc(g.title)} <small>${g.es.length}${g.note ? " · " + esc(g.note) : ""}</small></div>
+        ${g.es.map(e => `<div class="sine"><button class="lnk" ${e.dec ? "data-dec" : "data-item"}="${esc(e.doc.h.id)}">${esc(e.doc.h.id)}</button><span class="t">${esc(e.doc.h.title || "")}</span><span class="when">${esc(e.t.slice(11))}</span></div>`).join("")}</div>`).join("")}</div>`;
   }
+  app.addEventListener("click", e => {
+    const b = e.target.closest("[data-afilter], [data-amore], [data-sincex]"); if (!b) return;
+    const d = b.dataset;
+    if (d.afilter) { UI.afilter = d.afilter; UI.alimit = 50; }
+    else if ("amore" in d) UI.alimit = Math.max(50, +UI.alimit || 50) + 50;
+    else if ("sincex" in d) { VISIT.dismissed = sinceGroups().flatMap(g => g.es.map(x => x.t)).sort().pop() || VISIT.dismissed; markVisit(); }
+    saveUI(); render();
+  });
   function mdLite(body) {
     const out = []; let ul = false, raw2 = null, tb = null;
     const cells = l => l.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
```
