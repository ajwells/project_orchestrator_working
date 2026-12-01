---
id: FEAT-007
branch: item/FEAT-007-status-in-up-next
base: item/FEAT-006-screenshots
made: 2026-11-30 18:55
---

## Commits
aebf1e6 FEAT-007: the running task's step line in Up next too

## Stat
 examples/msgdef/.planner/planner.html | 4 ++--
 skill/planner/assets/tracker.html     | 4 ++--
 2 files changed, 4 insertions(+), 4 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 3d2ff05..d6ad5c1 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -184,7 +184,7 @@
   .qrow[draggable] { cursor: grab; } .qrow.dragging { opacity: .45; } .qrow.qover { border-color: var(--accent); box-shadow: 0 -2px 0 var(--accent); }
   .qk { min-width: 30px; font-size: 12px; color: var(--muted); text-align: center; } .grip { color: var(--muted); letter-spacing: -2px; }
   .qt { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; text-align: left; font-family: inherit; }
-  .qrow .sp { flex: 1; }
+  .qrow .sp { flex: 1; } .qlist .wline { margin: -2px 0 2px 50px; }  /* FEAT-007: the step line under a running task in Up next */
   .stk { font-size: 13px; margin: 8px 0 0; padding: 6px 10px; border-radius: 8px; background: var(--card); border: 1px dashed var(--line); }
   .sask { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
   pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
@@ -735,7 +735,7 @@
         <span class="qk">${k === -2 ? (late(i) ? "not picked up yet" : "starting") : k < 0 ? "now" : k + 1}</span>${k >= 0 ? `<span class="grip" title="Drag to change the order">⋮⋮</span>` : ""}
         <button class="lnk qt" data-item="${esc(i.h.id)}"><b>${esc(i.h.id)}</b> ${esc(i.h.title)}</button><span class="sp"></span>${startBtn(i, "more")}</div>`;
     return `<div class="ms upn"><div class="mh"><span class="mid">▶</span><span class="mname">Up next</span><span class="sp"></span><span class="cnt">${queued.length ? "drag to change the order" : "nothing queued"}</span></div>
-      <div class="qlist">${doing.map(i => row(i, -1)).join("")}${starting.map(i => row(i, -2)).join("")}${queued.map(row).join("")}</div></div>`;
+      <div class="qlist">${doing.map(i => row(i, -1) + workLine(i)).join("")}${starting.map(i => row(i, -2)).join("")}${queued.map(row).join("")}</div></div>`;
   }
   function roadmap() {
     const placed = new Set();
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 3d2ff05..d6ad5c1 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -184,7 +184,7 @@
   .qrow[draggable] { cursor: grab; } .qrow.dragging { opacity: .45; } .qrow.qover { border-color: var(--accent); box-shadow: 0 -2px 0 var(--accent); }
   .qk { min-width: 30px; font-size: 12px; color: var(--muted); text-align: center; } .grip { color: var(--muted); letter-spacing: -2px; }
   .qt { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; text-align: left; font-family: inherit; }
-  .qrow .sp { flex: 1; }
+  .qrow .sp { flex: 1; } .qlist .wline { margin: -2px 0 2px 50px; }  /* FEAT-007: the step line under a running task in Up next */
   .stk { font-size: 13px; margin: 8px 0 0; padding: 6px 10px; border-radius: 8px; background: var(--card); border: 1px dashed var(--line); }
   .sask { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
   pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
@@ -735,7 +735,7 @@
         <span class="qk">${k === -2 ? (late(i) ? "not picked up yet" : "starting") : k < 0 ? "now" : k + 1}</span>${k >= 0 ? `<span class="grip" title="Drag to change the order">⋮⋮</span>` : ""}
         <button class="lnk qt" data-item="${esc(i.h.id)}"><b>${esc(i.h.id)}</b> ${esc(i.h.title)}</button><span class="sp"></span>${startBtn(i, "more")}</div>`;
     return `<div class="ms upn"><div class="mh"><span class="mid">▶</span><span class="mname">Up next</span><span class="sp"></span><span class="cnt">${queued.length ? "drag to change the order" : "nothing queued"}</span></div>
-      <div class="qlist">${doing.map(i => row(i, -1)).join("")}${starting.map(i => row(i, -2)).join("")}${queued.map(row).join("")}</div></div>`;
+      <div class="qlist">${doing.map(i => row(i, -1) + workLine(i)).join("")}${starting.map(i => row(i, -2)).join("")}${queued.map(row).join("")}</div></div>`;
   }
   function roadmap() {
     const placed = new Set();
```
