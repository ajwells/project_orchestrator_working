---
id: TASK-018
branch: item/TASK-018-decisions-tab-grouped-by-area
base: main
made: 2026-11-30 19:01
---

## Commits
d700f09 TASK-018: Decisions tab grouped by area, with filters, superseded links and a page per decision

## Stat
 examples/msgdef/.planner/planner.html | 96 +++++++++++++++++++++++++++++++++++++++++++++++++++----
 skill/planner/assets/tracker.html     | 96 +++++++++++++++++++++++++++++++++++++++++++++++++++----
 2 files changed, 180 insertions(+), 12 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 99e7e1f..e3315b9 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -101,6 +101,24 @@
   .it { width: 100%; text-align: left; cursor: pointer; color: var(--ink); }
   button.it:hover { border-color: var(--accent); }
   .items.flat { margin-left: 0; }
+  /* T4 decisions (TASK-018) */
+  .dfil { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 6px; }
+  .dfil button { font: 600 12.5px var(--ui); border: 1px solid var(--line); background: var(--card); color: var(--muted); border-radius: 999px; padding: 4px 12px; cursor: pointer; }
+  .dfil button:hover { color: var(--ink); border-color: var(--accent); }
+  .dfil button.on { background: var(--accent-soft); border-color: var(--accent); color: var(--accent); }
+  .dfil small { font-weight: 500; margin-left: 4px; }
+  .drow { flex-wrap: wrap; row-gap: 2px; }
+  .drow:hover, .drow:focus-visible { border-color: var(--accent); outline: none; }
+  .drow.sup .t { text-decoration: line-through; color: var(--muted); }
+  .drow .dsrc { font-size: 12px; color: var(--muted); flex: none; }
+  .drow .dlink { font-size: 12.5px; color: var(--muted); flex: none; }
+  .st.d-accepted { background: var(--good-soft); color: var(--good); }
+  .st.d-proposed { background: var(--warn-soft); color: var(--warn); }
+  .st.d-rejected { background: color-mix(in srgb, var(--bad) 14%, transparent); color: var(--bad); }
+  .st.d-superseded { background: var(--soft); color: var(--muted); }
+  .dlinks { display: grid; gap: 6px; margin: 12px 0 4px; font-size: 13.5px; }
+  .dlinks .lnk { font-size: 13px; }
+  .ipage h2.sup { text-decoration: line-through; color: var(--muted); }
   .soon { background: var(--accent-soft); border-radius: 10px; padding: 10px 14px; font-size: 13.5px; margin: 0 0 16px; }
   .sub { font-size: 13px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin: 22px 0 8px; }
   .sub small { font-size: 12px; margin-left: 4px; }
@@ -972,13 +990,64 @@
           ${bullets(m.body, "What gets built").length ? `<div class="dw"><b>Builds:</b> ${bullets(m.body, "What gets built").map(esc).join(" · ")}</div>` : ""}
           ${bullets(m.body, "Done when").length ? `<div class="dw"><b>Done when:</b> ${bullets(m.body, "Done when").map(esc).join(" · ")}</div>` : ""}</div>`).join("");
   }
+  /* ---------- Decisions tab (T4): grouped by area, filters, superseded links, a page per decision ---------- */
+  const DSTAT = { accepted: "accepted", proposed: "waiting for OK", rejected: "rejected", superseded: "superseded" };
+  const DFILTERS = [["all", "All"], ["accepted", "Accepted"], ["proposed", "Waiting for OK"], ["superseded", "Superseded"], ["rejected", "Rejected"]];
+  const dStatus = d => String(d.h.status || "accepted").toLowerCase();
+  const dChip = d => `<span class="st d-${esc(dStatus(d))}">${esc(DSTAT[dStatus(d)] || dStatus(d))}</span>`;
+  function dSource(d) {
+    const s = String(d.h.source || "").trim(), r = /^round:([^#\s]+)(?:#(\d+))?/i.exec(s);
+    if (d.h.kind === "lesson") return "a lesson" + (/^claude$/i.test(s) ? " Claude learned" : "");
+    if (r) return `from round ${r[1]}${r[2] ? `, question ${r[2]}` : ""}`;
+    if (/^claude$/i.test(s)) return "Claude's call";
+    if (/^you$/i.test(s)) return "your call";
+    return s;
+  }
+  const dFind = id => D.find(x => x.h.id === id);
+  const dLink = id => `<button class="lnk" data-dec="${esc(id)}" title="${esc((dFind(id) || { h: { title: "not found" } }).h.title)}">${esc(id)}</button>`;
+  /* both directions, so a link shows even when only one of the two files says so */
+  const dReplacedBy = d => [...new Set([...list(d.h.superseded_by), ...D.filter(x => list(x.h.supersedes).includes(d.h.id)).map(x => x.h.id)])];
+  const dReplaces = d => [...new Set([...list(d.h.supersedes), ...D.filter(x => list(x.h.superseded_by).includes(d.h.id)).map(x => x.h.id)])];
   function decisionsTab() {
-    const by = {};
-    D.forEach(d => (by[d.h.area || "General"] = by[d.h.area || "General"] || []).push(d));
-    return coming("T4", "Round answers logged as decisions automatically, Claude's choices waiting for your OK, and superseded links.")
-      + (D.length ? Object.keys(by).sort().map(a => `<h3 class="sub">${esc(a)}</h3><div class="items flat">${by[a].map(d =>
-          `<div class="it"><span class="iid task">${esc(d.h.id)}</span><span class="t" ${d.h.status === "superseded" ? 'style="text-decoration:line-through"' : ""}>${esc(d.h.title || "")}</span><span class="st">${esc(d.h.status || "")}</span></div>`).join("")}</div>`).join("")
-        : `<p class="none">No decisions recorded yet (files in <code>.planner/decisions/</code>).</p>`);
+    if (!D.length) return `<p class="none">No decisions recorded yet. Round answers, your calls and Claude's (once you OK them) land in <code>.planner/decisions/</code>.</p>`;
+    const f = DFILTERS.some(([k]) => k === UI.dfilter) ? UI.dfilter : "all";
+    const keep = d => f === "all" ? dStatus(d) !== "superseded" : dStatus(d) === f;
+    const n = k => D.filter(d => k === "all" ? dStatus(d) !== "superseded" : dStatus(d) === k).length;
+    const shown = D.filter(keep), by = {};
+    shown.forEach(d => { const a = String(d.h.area || "general").trim().toLowerCase() || "general"; (by[a] = by[a] || []).push(d); });
+    const row = d => {
+      const rb = dReplacedBy(d), rp = dReplaces(d), sup = dStatus(d) === "superseded";
+      return `<div class="it drow ${sup ? "sup" : ""}" data-dec="${esc(d.h.id)}" role="button" tabindex="0">
+        <span class="iid task">${esc(d.h.id)}</span><span class="t">${esc(d.h.title || "")}</span>
+        ${rb.length ? `<span class="dlink">→ replaced by ${rb.map(dLink).join(", ")}</span>` : ""}
+        ${rp.length ? `<span class="dlink">replaces ${rp.map(dLink).join(", ")}</span>` : ""}
+        ${dChip(d)}<span class="meta">${esc(d.h.made || "")}</span><span class="dsrc">${esc(dSource(d))}</span></div>`;
+    };
+    const hidden = f === "all" ? n("superseded") : 0;
+    return `<div class="dfil">${DFILTERS.map(([k, t]) => `<button class="${k === f ? "on" : ""}" data-dfilter="${k}">${t}<small>${n(k)}</small></button>`).join("")}</div>
+      ${shown.length ? Object.keys(by).sort((a, b) => a.localeCompare(b)).map(a => `<h3 class="sub">${esc(a)}<small>${by[a].length}</small></h3><div class="items flat">${by[a].map(row).join("")}</div>`).join("")
+        : `<p class="none" style="margin-top:16px">No ${esc((DFILTERS.find(([k]) => k === f) || [, ""])[1].toLowerCase())} decisions.</p>`}
+      ${hidden ? `<p class="foot">${hidden} superseded decision${hidden > 1 ? "s" : ""} hidden. <button class="lnk" data-dfilter="superseded">Show superseded</button></p>` : ""}`;
+  }
+  function decisionPage(id) {
+    const d = dFind(id);
+    if (!d) return `<button class="back" data-dback>← Back</button><p class="none">No decision ${esc(id)}.</p>`;
+    const ss = sections(d.body), sec = re => ss.find(s => re.test(s.h));
+    const hist = sec(/^history$/i), known = [/^decision$/i, /^why$/i, /^alternatives$/i];
+    const rest = ss.filter(s => s !== hist && !known.some(re => re.test(s.h)));
+    const rb = dReplacedBy(d), rp = dReplaces(d), sup = dStatus(d) === "superseded";
+    const keys = ["area", "status", "source", "made", "kind"].filter(k => d.h[k]).concat(Object.keys(d.h).filter(k => !["id", "title", "area", "status", "source", "made", "kind", "supersedes", "superseded_by"].includes(k)));
+    const val = k => k === "source" ? `${esc(dSource(d))} <small class="none">(${esc(d.h.source)})</small>` : k === "status" ? dChip(d) : esc(d.h[k]);
+    const linkLine = (lbl, ids) => ids.length ? `<div>${lbl} ${ids.map(x => `${dLink(x)} <span class="none">${esc((dFind(x) || { h: { title: "(no such decision)" } }).h.title)}</span>`).join(" · ")}</div>` : "";
+    return `<button class="back" data-dback>← Back</button>
+      <div class="ipage"><div class="ih"><span class="iid task">${esc(d.h.id)}</span><h2 class="${sup ? "sup" : ""}">${esc(d.h.title || "")}</h2>${dChip(d)}</div>
+        ${rb.length || rp.length ? `<div class="dlinks">${linkLine("→ Replaced by", rb)}${linkLine("Replaces", rp)}</div>` : ""}
+        <div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${val(k)}</span>`).join("")}</div>
+        <div class="md">${known.map(re => { const s = sec(re); return s ? `<h4>${esc(s.h)}</h4>${mdLite(s.text) || `<p class="none">(empty)</p>`}` : ""; }).join("")}
+          ${rest.length ? mdLite(joinSecs(rest)) : ""}
+          ${!ss.some(s => s !== hist) ? `<p class="none">No details written.</p>` : ""}</div>
+        ${hist ? `<details class="dhist" open><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}
+        <p class="foot">File: <code>.planner/${esc(d.file)}</code></p></div>`;
   }
   function strip() {
     const c = claude || {}, age = Date.now() - (+c.heartbeat || 0);
@@ -1013,6 +1082,7 @@
     const tr = UI.tab === "tracker";
     let body;
     if (UI.item && tr) body = itemPage(UI.item);
+    else if (UI.decision && UI.tab === "decisions") body = decisionPage(UI.decision);
     else if (UI.tab === "plan") body = planTab();
     else if (UI.tab === "decisions") body = decisionsTab();
     else body = ({ roadmap, needs, board, reqs, activity }[UI.view] || roadmap)();
@@ -1054,6 +1124,20 @@
     else return;
     saveUI(); render();
   });
+  /* Decisions tab (TASK-018): filters, a page per decision, links between them */
+  app.addEventListener("click", e => {
+    const el = e.target.closest("[data-dec], [data-dfilter], [data-dback], [data-tab]"); if (!el) return;
+    const d = el.dataset;
+    if (d.tab) { if (UI.decision) { UI.decision = null; saveUI(); render(); } return; }   /* the tab itself goes back to the list */
+    if (d.dfilter) UI.dfilter = d.dfilter;
+    else if (d.dec) { UI.tab = "decisions"; UI.decision = d.dec; scrollTo(0, 0); }
+    else if ("dback" in d) UI.decision = null;
+    saveUI(); render();
+  });
+  app.addEventListener("keydown", e => {
+    const el = e.target.closest && e.target.closest(".drow[data-dec]");
+    if (el && e.target === el && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); el.click(); }
+  });
   /* ---------- T1 interactions ---------- */
   const flash = (msg, err) => { flashMsg = msg; flashErr = !!err; render(); setTimeout(() => { if (flashMsg === msg) { flashMsg = ""; render(); } }, 6000); };
   const run = async (fn, ok) => {
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 99e7e1f..e3315b9 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -101,6 +101,24 @@
   .it { width: 100%; text-align: left; cursor: pointer; color: var(--ink); }
   button.it:hover { border-color: var(--accent); }
   .items.flat { margin-left: 0; }
+  /* T4 decisions (TASK-018) */
+  .dfil { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 6px; }
+  .dfil button { font: 600 12.5px var(--ui); border: 1px solid var(--line); background: var(--card); color: var(--muted); border-radius: 999px; padding: 4px 12px; cursor: pointer; }
+  .dfil button:hover { color: var(--ink); border-color: var(--accent); }
+  .dfil button.on { background: var(--accent-soft); border-color: var(--accent); color: var(--accent); }
+  .dfil small { font-weight: 500; margin-left: 4px; }
+  .drow { flex-wrap: wrap; row-gap: 2px; }
+  .drow:hover, .drow:focus-visible { border-color: var(--accent); outline: none; }
+  .drow.sup .t { text-decoration: line-through; color: var(--muted); }
+  .drow .dsrc { font-size: 12px; color: var(--muted); flex: none; }
+  .drow .dlink { font-size: 12.5px; color: var(--muted); flex: none; }
+  .st.d-accepted { background: var(--good-soft); color: var(--good); }
+  .st.d-proposed { background: var(--warn-soft); color: var(--warn); }
+  .st.d-rejected { background: color-mix(in srgb, var(--bad) 14%, transparent); color: var(--bad); }
+  .st.d-superseded { background: var(--soft); color: var(--muted); }
+  .dlinks { display: grid; gap: 6px; margin: 12px 0 4px; font-size: 13.5px; }
+  .dlinks .lnk { font-size: 13px; }
+  .ipage h2.sup { text-decoration: line-through; color: var(--muted); }
   .soon { background: var(--accent-soft); border-radius: 10px; padding: 10px 14px; font-size: 13.5px; margin: 0 0 16px; }
   .sub { font-size: 13px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin: 22px 0 8px; }
   .sub small { font-size: 12px; margin-left: 4px; }
@@ -972,13 +990,64 @@
           ${bullets(m.body, "What gets built").length ? `<div class="dw"><b>Builds:</b> ${bullets(m.body, "What gets built").map(esc).join(" · ")}</div>` : ""}
           ${bullets(m.body, "Done when").length ? `<div class="dw"><b>Done when:</b> ${bullets(m.body, "Done when").map(esc).join(" · ")}</div>` : ""}</div>`).join("");
   }
+  /* ---------- Decisions tab (T4): grouped by area, filters, superseded links, a page per decision ---------- */
+  const DSTAT = { accepted: "accepted", proposed: "waiting for OK", rejected: "rejected", superseded: "superseded" };
+  const DFILTERS = [["all", "All"], ["accepted", "Accepted"], ["proposed", "Waiting for OK"], ["superseded", "Superseded"], ["rejected", "Rejected"]];
+  const dStatus = d => String(d.h.status || "accepted").toLowerCase();
+  const dChip = d => `<span class="st d-${esc(dStatus(d))}">${esc(DSTAT[dStatus(d)] || dStatus(d))}</span>`;
+  function dSource(d) {
+    const s = String(d.h.source || "").trim(), r = /^round:([^#\s]+)(?:#(\d+))?/i.exec(s);
+    if (d.h.kind === "lesson") return "a lesson" + (/^claude$/i.test(s) ? " Claude learned" : "");
+    if (r) return `from round ${r[1]}${r[2] ? `, question ${r[2]}` : ""}`;
+    if (/^claude$/i.test(s)) return "Claude's call";
+    if (/^you$/i.test(s)) return "your call";
+    return s;
+  }
+  const dFind = id => D.find(x => x.h.id === id);
+  const dLink = id => `<button class="lnk" data-dec="${esc(id)}" title="${esc((dFind(id) || { h: { title: "not found" } }).h.title)}">${esc(id)}</button>`;
+  /* both directions, so a link shows even when only one of the two files says so */
+  const dReplacedBy = d => [...new Set([...list(d.h.superseded_by), ...D.filter(x => list(x.h.supersedes).includes(d.h.id)).map(x => x.h.id)])];
+  const dReplaces = d => [...new Set([...list(d.h.supersedes), ...D.filter(x => list(x.h.superseded_by).includes(d.h.id)).map(x => x.h.id)])];
   function decisionsTab() {
-    const by = {};
-    D.forEach(d => (by[d.h.area || "General"] = by[d.h.area || "General"] || []).push(d));
-    return coming("T4", "Round answers logged as decisions automatically, Claude's choices waiting for your OK, and superseded links.")
-      + (D.length ? Object.keys(by).sort().map(a => `<h3 class="sub">${esc(a)}</h3><div class="items flat">${by[a].map(d =>
-          `<div class="it"><span class="iid task">${esc(d.h.id)}</span><span class="t" ${d.h.status === "superseded" ? 'style="text-decoration:line-through"' : ""}>${esc(d.h.title || "")}</span><span class="st">${esc(d.h.status || "")}</span></div>`).join("")}</div>`).join("")
-        : `<p class="none">No decisions recorded yet (files in <code>.planner/decisions/</code>).</p>`);
+    if (!D.length) return `<p class="none">No decisions recorded yet. Round answers, your calls and Claude's (once you OK them) land in <code>.planner/decisions/</code>.</p>`;
+    const f = DFILTERS.some(([k]) => k === UI.dfilter) ? UI.dfilter : "all";
+    const keep = d => f === "all" ? dStatus(d) !== "superseded" : dStatus(d) === f;
+    const n = k => D.filter(d => k === "all" ? dStatus(d) !== "superseded" : dStatus(d) === k).length;
+    const shown = D.filter(keep), by = {};
+    shown.forEach(d => { const a = String(d.h.area || "general").trim().toLowerCase() || "general"; (by[a] = by[a] || []).push(d); });
+    const row = d => {
+      const rb = dReplacedBy(d), rp = dReplaces(d), sup = dStatus(d) === "superseded";
+      return `<div class="it drow ${sup ? "sup" : ""}" data-dec="${esc(d.h.id)}" role="button" tabindex="0">
+        <span class="iid task">${esc(d.h.id)}</span><span class="t">${esc(d.h.title || "")}</span>
+        ${rb.length ? `<span class="dlink">→ replaced by ${rb.map(dLink).join(", ")}</span>` : ""}
+        ${rp.length ? `<span class="dlink">replaces ${rp.map(dLink).join(", ")}</span>` : ""}
+        ${dChip(d)}<span class="meta">${esc(d.h.made || "")}</span><span class="dsrc">${esc(dSource(d))}</span></div>`;
+    };
+    const hidden = f === "all" ? n("superseded") : 0;
+    return `<div class="dfil">${DFILTERS.map(([k, t]) => `<button class="${k === f ? "on" : ""}" data-dfilter="${k}">${t}<small>${n(k)}</small></button>`).join("")}</div>
+      ${shown.length ? Object.keys(by).sort((a, b) => a.localeCompare(b)).map(a => `<h3 class="sub">${esc(a)}<small>${by[a].length}</small></h3><div class="items flat">${by[a].map(row).join("")}</div>`).join("")
+        : `<p class="none" style="margin-top:16px">No ${esc((DFILTERS.find(([k]) => k === f) || [, ""])[1].toLowerCase())} decisions.</p>`}
+      ${hidden ? `<p class="foot">${hidden} superseded decision${hidden > 1 ? "s" : ""} hidden. <button class="lnk" data-dfilter="superseded">Show superseded</button></p>` : ""}`;
+  }
+  function decisionPage(id) {
+    const d = dFind(id);
+    if (!d) return `<button class="back" data-dback>← Back</button><p class="none">No decision ${esc(id)}.</p>`;
+    const ss = sections(d.body), sec = re => ss.find(s => re.test(s.h));
+    const hist = sec(/^history$/i), known = [/^decision$/i, /^why$/i, /^alternatives$/i];
+    const rest = ss.filter(s => s !== hist && !known.some(re => re.test(s.h)));
+    const rb = dReplacedBy(d), rp = dReplaces(d), sup = dStatus(d) === "superseded";
+    const keys = ["area", "status", "source", "made", "kind"].filter(k => d.h[k]).concat(Object.keys(d.h).filter(k => !["id", "title", "area", "status", "source", "made", "kind", "supersedes", "superseded_by"].includes(k)));
+    const val = k => k === "source" ? `${esc(dSource(d))} <small class="none">(${esc(d.h.source)})</small>` : k === "status" ? dChip(d) : esc(d.h[k]);
+    const linkLine = (lbl, ids) => ids.length ? `<div>${lbl} ${ids.map(x => `${dLink(x)} <span class="none">${esc((dFind(x) || { h: { title: "(no such decision)" } }).h.title)}</span>`).join(" · ")}</div>` : "";
+    return `<button class="back" data-dback>← Back</button>
+      <div class="ipage"><div class="ih"><span class="iid task">${esc(d.h.id)}</span><h2 class="${sup ? "sup" : ""}">${esc(d.h.title || "")}</h2>${dChip(d)}</div>
+        ${rb.length || rp.length ? `<div class="dlinks">${linkLine("→ Replaced by", rb)}${linkLine("Replaces", rp)}</div>` : ""}
+        <div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${val(k)}</span>`).join("")}</div>
+        <div class="md">${known.map(re => { const s = sec(re); return s ? `<h4>${esc(s.h)}</h4>${mdLite(s.text) || `<p class="none">(empty)</p>`}` : ""; }).join("")}
+          ${rest.length ? mdLite(joinSecs(rest)) : ""}
+          ${!ss.some(s => s !== hist) ? `<p class="none">No details written.</p>` : ""}</div>
+        ${hist ? `<details class="dhist" open><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}
+        <p class="foot">File: <code>.planner/${esc(d.file)}</code></p></div>`;
   }
   function strip() {
     const c = claude || {}, age = Date.now() - (+c.heartbeat || 0);
@@ -1013,6 +1082,7 @@
     const tr = UI.tab === "tracker";
     let body;
     if (UI.item && tr) body = itemPage(UI.item);
+    else if (UI.decision && UI.tab === "decisions") body = decisionPage(UI.decision);
     else if (UI.tab === "plan") body = planTab();
     else if (UI.tab === "decisions") body = decisionsTab();
     else body = ({ roadmap, needs, board, reqs, activity }[UI.view] || roadmap)();
@@ -1054,6 +1124,20 @@
     else return;
     saveUI(); render();
   });
+  /* Decisions tab (TASK-018): filters, a page per decision, links between them */
+  app.addEventListener("click", e => {
+    const el = e.target.closest("[data-dec], [data-dfilter], [data-dback], [data-tab]"); if (!el) return;
+    const d = el.dataset;
+    if (d.tab) { if (UI.decision) { UI.decision = null; saveUI(); render(); } return; }   /* the tab itself goes back to the list */
+    if (d.dfilter) UI.dfilter = d.dfilter;
+    else if (d.dec) { UI.tab = "decisions"; UI.decision = d.dec; scrollTo(0, 0); }
+    else if ("dback" in d) UI.decision = null;
+    saveUI(); render();
+  });
+  app.addEventListener("keydown", e => {
+    const el = e.target.closest && e.target.closest(".drow[data-dec]");
+    if (el && e.target === el && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); el.click(); }
+  });
   /* ---------- T1 interactions ---------- */
   const flash = (msg, err) => { flashMsg = msg; flashErr = !!err; render(); setTimeout(() => { if (flashMsg === msg) { flashMsg = ""; render(); } }, 6000); };
   const run = async (fn, ok) => {
```
