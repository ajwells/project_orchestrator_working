---
id: FEAT-024
branch: item/FEAT-024-done-view-v2
base: main
made: 2026-12-03 18:00
---

## Commits
4a51843 FEAT-024: refresh the example's copy of the Tracker
917c25d FEAT-024: replayed onto the project-orchestrator layout (FEAT-021)

## Stat
 examples/msgdef/.orchestrator/orchestrator.html | 64 ++++++++++++++++++++++++++++++++++++++++++---
 skill/project-orchestrator/assets/tracker.html  | 64 ++++++++++++++++++++++++++++++++++++++++++---
 2 files changed, 122 insertions(+), 6 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.orchestrator/orchestrator.html b/examples/msgdef/.orchestrator/orchestrator.html
index 486a242..69cbf61 100644
--- a/examples/msgdef/.orchestrator/orchestrator.html
+++ b/examples/msgdef/.orchestrator/orchestrator.html
@@ -42,6 +42,12 @@
   .conn .cdot { width: 8px; height: 8px; border-radius: 50%; background: var(--good); }
   .conn.bad { color: var(--bad); } .conn.bad .cdot { background: var(--bad); animation: cpulse 1.2s ease-in-out infinite; }
   @keyframes cpulse { 50% { opacity: .35; } }
+  /* FEAT-024: the Done view */
+  .dsearch input { width: 100%; box-sizing: border-box; font: 14px var(--ui); padding: 9px 12px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--card); color: var(--ink); margin: 0 0 10px; }
+  .dgrp { margin: 14px 0 0; } .dgh { font: 600 11.5px var(--ui); letter-spacing: .06em; text-transform: uppercase; color: var(--muted); margin: 0 0 6px; }
+  button.dgh { background: none; border: 0; padding: 0; cursor: pointer; } .drow .dwhen { color: var(--muted); font-size: 12px; min-width: 52px; text-align: right; }
+  .dgrp .items { margin: 0; }
+  .drow.dropped .t, .drow.dropped .iid { text-decoration: line-through; opacity: .6; }
   /* FEAT-023: the settings menu */
   .setw { position: relative; } .setbtn.on { color: var(--accent); border-color: var(--accent); }
   .setpanel { position: absolute; right: 0; top: calc(100% + 6px); width: min(460px, 90vw); z-index: 8; background: var(--card); border: 1px solid var(--line);
@@ -1363,6 +1369,58 @@
     }).join("");
     return intro + `<p class="foot">${groups.size} group${groups.size > 1 ? "s" : ""} · ${nReq} requirement${nReq === 1 ? "" : "s"}${nBare ? ` · ${nBare} with no items yet` : ""}</p>` + out;
   }
+  /* FEAT-024: the Done view: every verified (or merged) item, and dismissed ones marked as dropped, newest first:
+     Today, This week, then one group per month (only the newest month open). Items waiting for your review stay in
+     Needs you. Search looks through the ID, the title and the item's text; filters by type. */
+  const DONE_ST = ["verified", "merged", "dismissed"];
+  const doneItems = () => I.filter(i => DONE_ST.includes(i.h.status) && i.h.type !== "area");
+  function doneAt(i) {
+    const h = histOf(i).filter(e => e.t);
+    const hit = [...h].reverse().find(e => i.h.status === "dismissed" ? /dismiss|drop/i.test(e.text) : /verif|merged/i.test(e.text));
+    return (hit || h[h.length - 1] || { t: i.h.created || "" }).t;
+  }
+  const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
+  function doneView() {
+    const all = doneItems().map(i => ({ i, t: doneAt(i) })).sort((a, b) => b.t.localeCompare(a.t) || b.i.h.id.localeCompare(a.i.h.id));
+    const f = ["bug", "feature", "task"].includes(UI.dtype) ? UI.dtype : "all", q = String(UI.dq || "").trim().toLowerCase();
+    const hay = i => (i.h.id + " " + (i.h.title || "") + " " + (i.body || "")).toLowerCase();
+    const shown = all.filter(({ i }) => (f === "all" || i.h.type === f) && (!q || q.split(/\s+/).every(w => hay(i).includes(w))));
+    const n = ty => all.filter(({ i }) => !ty || i.h.type === ty).length;
+    const head = `<div class="dsearch"><input data-dq type="search" placeholder="Search ID, title or text (summary, evidence, findings)…" value="${esc(UI.dq || "")}" autocomplete="off"></div>
+      <div class="dfil">${[["all", "All", ""], ["bug", "Bugs", "bug"], ["feature", "Features", "feature"], ["task", "Tasks", "task"]].map(([k, t, ty]) => `<button class="${f === k ? "on" : ""}" data-dtype="${k}">${t}<small>${n(ty)}</small></button>`).join("")}</div>`;
+    if (!all.length) return head + `<p class="none">Nothing finished yet. Items land here when you verify them (or dismiss them).</p>`;
+    if (!shown.length) return head + `<p class="none">Nothing matches${q ? ` "${esc(UI.dq.trim())}"` : ""}.</p>`;
+    const now = new Date(), p2 = x => String(x).padStart(2, "0"), day = d => `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())}`;
+    const today = day(now), wk = day(new Date(now.getTime() - 6 * 864e5));
+    const groups = [];
+    const put = (key, label, row) => { let g = groups.find(x => x.key === key); if (!g) groups.push(g = { key, label, rows: [] }); g.rows.push(row); };
+    for (const r of shown) {
+      const d = r.t.slice(0, 10);
+      if (d === today) put("today", "Today", r);
+      else if (d && d >= wk) put("week", "This week", r);
+      else if (d) put("m:" + d.slice(0, 7), `${MONTHS[+d.slice(5, 7) - 1]} ${d.slice(0, 4)}`, r);
+      else put("m:?", "No date", r);
+    }
+    const firstMonth = (groups.find(g => g.key.startsWith("m:")) || {}).key;
+    const when = t => t.slice(0, 10) === today ? t.slice(11) : (() => { const d = t.slice(0, 10); return d ? `${+d.slice(8)} ${MONTHS[+d.slice(5, 7) - 1].slice(0, 3)}` : "—"; })();
+    const row = ({ i, t }) => { const drop = i.h.status === "dismissed";
+      return `<button class="it drow ${drop ? "dropped" : ""}" data-item="${esc(i.h.id)}" title="Open ${esc(i.h.id)}"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><span class="t">${esc(i.h.title)}</span>
+        ${i.h.area ? `<span class="meta area" title="Area: ${esc(areaName(i.h.area))}">${esc(i.h.area)}</span>` : ""}<span class="st ${drop ? "dismissed" : "verified"}">${drop ? "dropped" : "verified"}</span><span class="dwhen">${esc(when(t))}</span></button>`; };
+    return head + groups.map(g => {
+      const fold = g.key.startsWith("m:"), open = !fold || q || plFold("done:" + g.key, g.key === firstMonth);
+      return `<div class="dgrp">${fold ? `<button class="fold dgh" data-fold="done:${esc(g.key)}">${open ? "▾" : "▸"} ${esc(g.label)} · ${g.rows.length}</button>`
+        : `<div class="dgh">${esc(g.label)} · ${g.rows.length}</div>`}${open ? `<div class="items">${g.rows.map(row).join("")}</div>` : ""}</div>`;
+    }).join("") + `<p class="foot">${shown.length === all.length ? `All ${all.length} finished items.` : `${shown.length} of ${all.length} finished items.`}</p>`;
+  }
+  app.addEventListener("click", e => {
+    const b = e.target.closest("[data-dtype]"); if (!b) return;
+    UI.dtype = b.dataset.dtype; saveUI(); render();
+  });
+  app.addEventListener("input", e => {
+    if (!("dq" in e.target.dataset)) return;
+    const el = e.target, pos = el.selectionStart; UI.dq = el.value; saveUI(); render();
+    const n = app.querySelector("[data-dq]"); if (n && document.activeElement !== n) { n.focus(); try { n.setSelectionRange(pos, pos); } catch { } }
+  });
   /* one feed of every item's and decision's ## History lines, newest first */
   const whoOf = t => /^(you\b|created by you)/i.test(t) ? "you" : /^(claude\b|created by claude)/i.test(t) ? "claude" : "";
   function histOf(doc) {
@@ -1890,7 +1948,7 @@
       return `<div class="strip on"><span class="dot"></span><b>Claude</b>&nbsp;connected · listening for your buttons${wrapBtn(qs)}${qs}</div>`;
     return `<div class="strip"><span class="dot"></span><b>Claude</b>&nbsp;not connected to this project. The page still works; ${Q.length ? "your requests wait in the queue and run when a session starts here" : "anything you ask Claude waits in the queue until a session starts here"}.${qs}</div>`;
   }
-  const VIEWS = [["roadmap", "Roadmap"], ["needs", "Needs you"], ["reqs", "Requirements"], ["activity", "Activity"]];
+  const VIEWS = [["roadmap", "Roadmap"], ["needs", "Needs you"], ["done", "Done"], ["reqs", "Requirements"], ["activity", "Activity"]];
   function render() {
     const name = (P && P.h.name) || "Project Orchestrator";
     document.title = (waitingOn() ? "⚠ " : limitHit() ? "⏸ " : "") + name + " · " + ({ plan: "Plan", tracker: "Tracker", decisions: "Decisions", ask: "Ask Claude" }[UI.tab] || "Tracker");
@@ -1913,7 +1971,7 @@
     else if (UI.tab === "decisions") body = decisionsTab();
     else if (UI.tab === "ask") body = askTab();
     else { if (UI.view === "board") UI.view = "roadmap";   /* TASK-033: the Board view is gone; a saved one opens the roadmap */
-      body = ({ roadmap, needs, reqs, activity }[UI.view] || roadmap)(); }
+      body = ({ roadmap, needs, done: doneView, reqs, activity }[UI.view] || roadmap)(); }
     const html = `
       <div class="top"><div class="topin">
         <div class="row1"><span class="proj">${esc(name)}</span>
@@ -1921,7 +1979,7 @@
           <span class="sp"></span>${inbox + review ? `<button class="badge" data-view="needs" title="Waiting on you">needs you ${inbox + review}</button>` : ""}
           ${connDot()}${settingsMenu()}</div>
         ${strip()}
-        ${tr ? `<div class="views">${VIEWS.map(([k, t]) => `<button class="vt ${UI.view === k && !UI.item ? "on" : ""}" data-view="${k}">${t}${k === "needs" && inbox + review ? `<small>${inbox + review}</small>` : ""}</button>`).join("")}</div>` : `<div style="height:12px"></div>`}
+        ${tr ? `<div class="views">${VIEWS.map(([k, t]) => `<button class="vt ${UI.view === k && !UI.item ? "on" : ""}" data-view="${k}">${t}${k === "needs" && inbox + review ? `<small>${inbox + review}</small>` : k === "done" ? `<small>${doneItems().length}</small>` : ""}</button>`).join("")}</div>` : `<div style="height:12px"></div>`}
       </div></div>
       <main>
         ${tr && !UI.item ? `<form class="qa" id="qa"><select id="qatype" aria-label="Type"><option value="bug">Bug</option><option value="feature">Feature</option><option value="task">Task</option></select>
diff --git a/skill/project-orchestrator/assets/tracker.html b/skill/project-orchestrator/assets/tracker.html
index 486a242..69cbf61 100644
--- a/skill/project-orchestrator/assets/tracker.html
+++ b/skill/project-orchestrator/assets/tracker.html
@@ -42,6 +42,12 @@
   .conn .cdot { width: 8px; height: 8px; border-radius: 50%; background: var(--good); }
   .conn.bad { color: var(--bad); } .conn.bad .cdot { background: var(--bad); animation: cpulse 1.2s ease-in-out infinite; }
   @keyframes cpulse { 50% { opacity: .35; } }
+  /* FEAT-024: the Done view */
+  .dsearch input { width: 100%; box-sizing: border-box; font: 14px var(--ui); padding: 9px 12px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--card); color: var(--ink); margin: 0 0 10px; }
+  .dgrp { margin: 14px 0 0; } .dgh { font: 600 11.5px var(--ui); letter-spacing: .06em; text-transform: uppercase; color: var(--muted); margin: 0 0 6px; }
+  button.dgh { background: none; border: 0; padding: 0; cursor: pointer; } .drow .dwhen { color: var(--muted); font-size: 12px; min-width: 52px; text-align: right; }
+  .dgrp .items { margin: 0; }
+  .drow.dropped .t, .drow.dropped .iid { text-decoration: line-through; opacity: .6; }
   /* FEAT-023: the settings menu */
   .setw { position: relative; } .setbtn.on { color: var(--accent); border-color: var(--accent); }
   .setpanel { position: absolute; right: 0; top: calc(100% + 6px); width: min(460px, 90vw); z-index: 8; background: var(--card); border: 1px solid var(--line);
@@ -1363,6 +1369,58 @@
     }).join("");
     return intro + `<p class="foot">${groups.size} group${groups.size > 1 ? "s" : ""} · ${nReq} requirement${nReq === 1 ? "" : "s"}${nBare ? ` · ${nBare} with no items yet` : ""}</p>` + out;
   }
+  /* FEAT-024: the Done view: every verified (or merged) item, and dismissed ones marked as dropped, newest first:
+     Today, This week, then one group per month (only the newest month open). Items waiting for your review stay in
+     Needs you. Search looks through the ID, the title and the item's text; filters by type. */
+  const DONE_ST = ["verified", "merged", "dismissed"];
+  const doneItems = () => I.filter(i => DONE_ST.includes(i.h.status) && i.h.type !== "area");
+  function doneAt(i) {
+    const h = histOf(i).filter(e => e.t);
+    const hit = [...h].reverse().find(e => i.h.status === "dismissed" ? /dismiss|drop/i.test(e.text) : /verif|merged/i.test(e.text));
+    return (hit || h[h.length - 1] || { t: i.h.created || "" }).t;
+  }
+  const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
+  function doneView() {
+    const all = doneItems().map(i => ({ i, t: doneAt(i) })).sort((a, b) => b.t.localeCompare(a.t) || b.i.h.id.localeCompare(a.i.h.id));
+    const f = ["bug", "feature", "task"].includes(UI.dtype) ? UI.dtype : "all", q = String(UI.dq || "").trim().toLowerCase();
+    const hay = i => (i.h.id + " " + (i.h.title || "") + " " + (i.body || "")).toLowerCase();
+    const shown = all.filter(({ i }) => (f === "all" || i.h.type === f) && (!q || q.split(/\s+/).every(w => hay(i).includes(w))));
+    const n = ty => all.filter(({ i }) => !ty || i.h.type === ty).length;
+    const head = `<div class="dsearch"><input data-dq type="search" placeholder="Search ID, title or text (summary, evidence, findings)…" value="${esc(UI.dq || "")}" autocomplete="off"></div>
+      <div class="dfil">${[["all", "All", ""], ["bug", "Bugs", "bug"], ["feature", "Features", "feature"], ["task", "Tasks", "task"]].map(([k, t, ty]) => `<button class="${f === k ? "on" : ""}" data-dtype="${k}">${t}<small>${n(ty)}</small></button>`).join("")}</div>`;
+    if (!all.length) return head + `<p class="none">Nothing finished yet. Items land here when you verify them (or dismiss them).</p>`;
+    if (!shown.length) return head + `<p class="none">Nothing matches${q ? ` "${esc(UI.dq.trim())}"` : ""}.</p>`;
+    const now = new Date(), p2 = x => String(x).padStart(2, "0"), day = d => `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())}`;
+    const today = day(now), wk = day(new Date(now.getTime() - 6 * 864e5));
+    const groups = [];
+    const put = (key, label, row) => { let g = groups.find(x => x.key === key); if (!g) groups.push(g = { key, label, rows: [] }); g.rows.push(row); };
+    for (const r of shown) {
+      const d = r.t.slice(0, 10);
+      if (d === today) put("today", "Today", r);
+      else if (d && d >= wk) put("week", "This week", r);
+      else if (d) put("m:" + d.slice(0, 7), `${MONTHS[+d.slice(5, 7) - 1]} ${d.slice(0, 4)}`, r);
+      else put("m:?", "No date", r);
+    }
+    const firstMonth = (groups.find(g => g.key.startsWith("m:")) || {}).key;
+    const when = t => t.slice(0, 10) === today ? t.slice(11) : (() => { const d = t.slice(0, 10); return d ? `${+d.slice(8)} ${MONTHS[+d.slice(5, 7) - 1].slice(0, 3)}` : "—"; })();
+    const row = ({ i, t }) => { const drop = i.h.status === "dismissed";
+      return `<button class="it drow ${drop ? "dropped" : ""}" data-item="${esc(i.h.id)}" title="Open ${esc(i.h.id)}"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><span class="t">${esc(i.h.title)}</span>
+        ${i.h.area ? `<span class="meta area" title="Area: ${esc(areaName(i.h.area))}">${esc(i.h.area)}</span>` : ""}<span class="st ${drop ? "dismissed" : "verified"}">${drop ? "dropped" : "verified"}</span><span class="dwhen">${esc(when(t))}</span></button>`; };
+    return head + groups.map(g => {
+      const fold = g.key.startsWith("m:"), open = !fold || q || plFold("done:" + g.key, g.key === firstMonth);
+      return `<div class="dgrp">${fold ? `<button class="fold dgh" data-fold="done:${esc(g.key)}">${open ? "▾" : "▸"} ${esc(g.label)} · ${g.rows.length}</button>`
+        : `<div class="dgh">${esc(g.label)} · ${g.rows.length}</div>`}${open ? `<div class="items">${g.rows.map(row).join("")}</div>` : ""}</div>`;
+    }).join("") + `<p class="foot">${shown.length === all.length ? `All ${all.length} finished items.` : `${shown.length} of ${all.length} finished items.`}</p>`;
+  }
+  app.addEventListener("click", e => {
+    const b = e.target.closest("[data-dtype]"); if (!b) return;
+    UI.dtype = b.dataset.dtype; saveUI(); render();
+  });
+  app.addEventListener("input", e => {
+    if (!("dq" in e.target.dataset)) return;
+    const el = e.target, pos = el.selectionStart; UI.dq = el.value; saveUI(); render();
+    const n = app.querySelector("[data-dq]"); if (n && document.activeElement !== n) { n.focus(); try { n.setSelectionRange(pos, pos); } catch { } }
+  });
   /* one feed of every item's and decision's ## History lines, newest first */
   const whoOf = t => /^(you\b|created by you)/i.test(t) ? "you" : /^(claude\b|created by claude)/i.test(t) ? "claude" : "";
   function histOf(doc) {
@@ -1890,7 +1948,7 @@
       return `<div class="strip on"><span class="dot"></span><b>Claude</b>&nbsp;connected · listening for your buttons${wrapBtn(qs)}${qs}</div>`;
     return `<div class="strip"><span class="dot"></span><b>Claude</b>&nbsp;not connected to this project. The page still works; ${Q.length ? "your requests wait in the queue and run when a session starts here" : "anything you ask Claude waits in the queue until a session starts here"}.${qs}</div>`;
   }
-  const VIEWS = [["roadmap", "Roadmap"], ["needs", "Needs you"], ["reqs", "Requirements"], ["activity", "Activity"]];
+  const VIEWS = [["roadmap", "Roadmap"], ["needs", "Needs you"], ["done", "Done"], ["reqs", "Requirements"], ["activity", "Activity"]];
   function render() {
     const name = (P && P.h.name) || "Project Orchestrator";
     document.title = (waitingOn() ? "⚠ " : limitHit() ? "⏸ " : "") + name + " · " + ({ plan: "Plan", tracker: "Tracker", decisions: "Decisions", ask: "Ask Claude" }[UI.tab] || "Tracker");
@@ -1913,7 +1971,7 @@
     else if (UI.tab === "decisions") body = decisionsTab();
     else if (UI.tab === "ask") body = askTab();
     else { if (UI.view === "board") UI.view = "roadmap";   /* TASK-033: the Board view is gone; a saved one opens the roadmap */
-      body = ({ roadmap, needs, reqs, activity }[UI.view] || roadmap)(); }
+      body = ({ roadmap, needs, done: doneView, reqs, activity }[UI.view] || roadmap)(); }
     const html = `
       <div class="top"><div class="topin">
         <div class="row1"><span class="proj">${esc(name)}</span>
@@ -1921,7 +1979,7 @@
           <span class="sp"></span>${inbox + review ? `<button class="badge" data-view="needs" title="Waiting on you">needs you ${inbox + review}</button>` : ""}
           ${connDot()}${settingsMenu()}</div>
         ${strip()}
-        ${tr ? `<div class="views">${VIEWS.map(([k, t]) => `<button class="vt ${UI.view === k && !UI.item ? "on" : ""}" data-view="${k}">${t}${k === "needs" && inbox + review ? `<small>${inbox + review}</small>` : ""}</button>`).join("")}</div>` : `<div style="height:12px"></div>`}
+        ${tr ? `<div class="views">${VIEWS.map(([k, t]) => `<button class="vt ${UI.view === k && !UI.item ? "on" : ""}" data-view="${k}">${t}${k === "needs" && inbox + review ? `<small>${inbox + review}</small>` : k === "done" ? `<small>${doneItems().length}</small>` : ""}</button>`).join("")}</div>` : `<div style="height:12px"></div>`}
       </div></div>
       <main>
         ${tr && !UI.item ? `<form class="qa" id="qa"><select id="qatype" aria-label="Type"><option value="bug">Bug</option><option value="feature">Feature</option><option value="task">Task</option></select>
```
