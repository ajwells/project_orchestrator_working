---
id: TASK-033
branch: item/TASK-033-remove-board
base: main
made: 2026-12-03 05:55
---

## Commits
e2f7c94 TASK-033: remove the Board view

## Stat
 skill/planner/SKILL.md            |  2 +-
 skill/planner/assets/tracker.html | 51 ++++-----------------------------------------------
 2 files changed, 5 insertions(+), 48 deletions(-)

## Diff
```diff
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index e253b85..a256dc3 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -109,7 +109,7 @@ suggestion. It appears in the card without losing their answers.
 
 Read `references/tracker.md` before working with `.planner/`. In short: items are
 Markdown files with a small header, the page shows a roadmap, "Needs you" (reviews
-and triage), a board, requirements and activity. You propose: triage suggestions
+and triage), requirements and activity. You propose: triage suggestions
 (`suggest_*` fields), done with evidence, reorders. The user decides: planned,
 verified, links, order.
 
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 280fab4..e35140d 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -136,11 +136,7 @@
   .it { width: 100%; text-align: left; cursor: pointer; color: var(--ink); }
   button.it:hover { border-color: var(--accent); }
   .items.flat { margin-left: 0; }
-  /* TASK-023: board with a later column, requirement tree, activity feed, since you were last here */
-  .board.b6 { grid-template-columns: repeat(6, minmax(0, 1fr)); }
-  .board.b6 .col[data-col="later"] { border-style: dashed; }
-  @media (max-width: 900px) { .board.b6 { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
-  @media (max-width: 560px) { .board.b6 { grid-template-columns: minmax(0, 1fr); } }
+  /* TASK-023: requirement tree, activity feed, since you were last here (TASK-033: the Board view is gone) */
   .rqg .rqs { margin: 10px 0 0 42px; display: grid; gap: 4px; grid-template-columns: minmax(0, 1fr); }
   .rq { border-left: 2px solid var(--line); padding: 3px 0 5px 12px; min-width: 0; }
   .rq.bare .rqt { color: var(--muted); }
@@ -182,10 +178,6 @@
   .none { color: var(--muted); font-size: 13.5px; }
   .foot { color: var(--muted); font-size: 12.5px; margin-top: 14px; }
   .foot code, .none code, .soon code { font: 12px var(--mono); }
-  .board { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 10px; align-items: start; }
-  .col { background: var(--soft); border: 1px solid var(--line); border-radius: 10px; padding: 8px; display: grid; gap: 6px; min-height: 120px; }
-  .colh { font-size: 12px; font-weight: 650; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); padding: 2px 4px; }
-  .col .it { flex-wrap: wrap; } .col .it .t { white-space: normal; flex-basis: 100%; order: 2; }
   .feed { display: grid; gap: 2px; }
   .ev { font-size: 13.5px; padding: 6px 0; border-bottom: 1px solid var(--line); }
   .when { font: 12px var(--mono); color: var(--muted); margin-right: 10px; }
@@ -1293,14 +1285,6 @@
     </div>`;
   }
   /* ---------- Board, Requirements, Activity, since you were last here (TASK-023) ---------- */
-  const BOARD = ["inbox", "planned", "doing", "done", "verified", "later"];
-  function board() {
-    const col = s => { let its = I.filter(i => (i.h.status || "inbox") === s && !isHead(i));   /* BUG-018: headings aren't cards; their tasks carry the feature's ID */
-      if (s === "planned") its = its.sort((a, b) => (+a.h.rank || 1e9) - (+b.h.rank || 1e9));
-      return `<div class="col" data-col="${s}"><div class="colh">${s === "done" ? "review" : s} <small>${its.length}</small></div>${its.map(i => itemRow(i, true)).join("") || `<p class="none">—</p>`}</div>`; };
-    return `<div class="board b6">${BOARD.map(col).join("")}</div>
-      <p class="foot">Drag a card to another column to change its status. In <b>planned</b>, drag up and down to set the order: Claude takes the top one. <b>later</b> holds possible future tasks.</p>`;
-  }
   /* requirements: .planner/requirements/R1.md (id, title, then "- R1.1 text" bullets), and items' links: R1.1 */
   const RID = /^R\d+(?:\.\d+)*$/;
   const byNum = (a, b) => a.localeCompare(b, undefined, { numeric: true });
@@ -1832,7 +1816,7 @@
       return `<div class="strip on"><span class="dot"></span><b>Claude</b>&nbsp;connected · listening for your buttons${wrapBtn(qs)}${qs}</div>`;
     return `<div class="strip"><span class="dot"></span><b>Claude</b>&nbsp;not connected to this project. The page still works; ${Q.length ? "your requests wait in the queue and run when a session starts here" : "anything you ask Claude waits in the queue until a session starts here"}.${qs}</div>`;
   }
-  const VIEWS = [["roadmap", "Roadmap"], ["needs", "Needs you"], ["board", "Board"], ["reqs", "Requirements"], ["activity", "Activity"]];
+  const VIEWS = [["roadmap", "Roadmap"], ["needs", "Needs you"], ["reqs", "Requirements"], ["activity", "Activity"]];
   function render() {
     const name = (P && P.h.name) || "Planner";
     document.title = (waitingOn() ? "⚠ " : limitHit() ? "⏸ " : "") + name + " · " + ({ plan: "Plan", tracker: "Tracker", decisions: "Decisions", ask: "Ask Claude" }[UI.tab] || "Tracker");
@@ -1854,7 +1838,8 @@
     else if (UI.tab === "plan") body = planTab();
     else if (UI.tab === "decisions") body = decisionsTab();
     else if (UI.tab === "ask") body = askTab();
-    else body = ({ roadmap, needs, board, reqs, activity }[UI.view] || roadmap)();
+    else { if (UI.view === "board") UI.view = "roadmap";   /* TASK-033: the Board view is gone; a saved one opens the roadmap */
+      body = ({ roadmap, needs, reqs, activity }[UI.view] || roadmap)(); }
     const html = `
       <div class="top"><div class="topin">
         <div class="row1"><span class="proj">${esc(name)}</span>
@@ -2387,34 +2372,6 @@
       await askClaude("planchange", id, note);
     }, `${id} turned down; the plan stays as it is`);
   });
-  /* board: drag between columns = status; inside planned = order */
-  let dragId = null;
-  app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
-  app.addEventListener("dragend", e => { const c = e.target.closest("[data-drag]"); if (c) c.classList.remove("dragging"); document.querySelectorAll(".col.over").forEach(x => x.classList.remove("over")); });
-  app.addEventListener("dragover", e => {
-    const col = e.target.closest("[data-col]"); if (!col || !dragId) return;
-    e.preventDefault(); document.querySelectorAll(".col.over").forEach(x => x !== col && x.classList.remove("over")); col.classList.add("over");
-  });
-  app.addEventListener("drop", e => {
-    const col = e.target.closest("[data-col]"); if (!col || !dragId) return;
-    e.preventDefault();
-    const id = dragId, to = col.dataset.col, i = I.find(x => x.h.id === id); dragId = null;
-    if (!i) return;
-    if (to !== "planned") { if (i.h.status !== to) run(async () => { await change(id, { status: to }); if (to === "verified") await closeHeads([id]); }, `${id} → ${to === "done" ? "review" : to}`); return; }
-    /* order: put it before the card it was dropped on (or last) */
-    const over = e.target.closest("[data-drag]");
-    const planned = I.filter(x => x.h.status === "planned" && x.h.id !== id).sort((a, b) => (+a.h.rank || 1e9) - (+b.h.rank || 1e9));
-    let at = over ? planned.findIndex(x => x.h.id === over.dataset.drag) : planned.length;
-    if (over && at >= 0) { const r = over.getBoundingClientRect(); if (e.clientY > r.top + r.height / 2) at++; } else if (at < 0) at = planned.length;
-    planned.splice(at, 0, i);
-    run(async () => {
-      for (let k = 0; k < planned.length; k++) {
-        const x = planned[k], want = String(k + 1);
-        if (x.h.id === id) await change(id, i.h.status === "planned" ? { rank: want } : { status: "planned", rank: want }, i.h.status === "planned" ? `you moved it to #${want} in planned` : null);
-        else if (String(x.h.rank || "") !== want) await saveItem(x, { rank: want }, null);
-      }
-    }, `${id} is #${at + 1} in planned`);
-  });
 
   app.addEventListener("submit", async e => {
     if (e.target.id !== "qa") return;
```
