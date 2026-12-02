---
id: TASK-031
branch: item/TASK-031-roadmap-with-areas
base: main
made: 2026-12-02 08:27
---

## Commits
425e17e TASK-031: Roadmap with areas: open milestones on top, areas with their open work below, closed milestones folded

## Stat
 skill/planner/assets/tracker.html | 57 +++++++++++++++++++++++++++++++++++++++++----------------
 1 file changed, 41 insertions(+), 16 deletions(-)

## Diff
```diff
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 353c9ea..7fc5a74 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -402,6 +402,11 @@
   .st.dismissed, .st.merged { text-decoration: line-through; }
   .st.later { background: var(--soft); color: var(--muted); border: 1px dashed var(--line); }
   .ms.lat { border-style: dashed; } .ms.lat .mid { color: var(--muted); }
+  /* TASK-031: areas below the current milestone */
+  .areash { font-size: 13px; font-weight: 650; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; margin: 22px 0 8px 4px; }
+  .areash span { font-weight: 400; text-transform: none; letter-spacing: 0; margin-left: 8px; }
+  .ms.area { padding: 12px 18px; } .ms.area .mid { color: var(--muted); min-width: 64px; } .ms.area.noarea { border-style: dashed; }
+  .msdone { margin-top: 22px; } .msin { margin: 10px 0 0; } .msin .ms { margin-bottom: 8px; }
   /* connect */
   .connect { max-width: 560px; margin: 90px auto; background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); padding: 28px 30px; }
   .connect h1 { font-size: 22px; margin: 0 0 8px; letter-spacing: -.01em; }
@@ -1074,30 +1079,50 @@
     }
     return out.join("");
   }
+  function msBox(x, cur) {
+    const pct = x.total ? Math.round(100 * x.closed.length / x.total) : 0;
+    const dw = bullets(x.m.body, "Done when");
+    const fo = UI.open[x.m.h.id];
+    return `<div class="ms ${x === cur ? "cur" : ""} ${x.total && !x.open.length ? "complete" : ""}">
+        <div class="mh"><span class="mid">${esc(x.m.h.id)}</span><span class="mname">${esc(x.m.h.name)}</span>
+          <span class="bar"><i style="width:${pct}%"></i></span><span class="cnt">${x.total ? `${x.closed.length} / ${x.total} closed` : "no items"}</span></div>
+        ${dw.length ? `<div class="dw"><b>Done when:</b> ${dw.map(esc).join(" · ")}</div>` : ""}
+        ${x.open.length || x.closed.length ? `<div class="items">${groupRows(x.open, x.closed, x.shown = new Set())}
+          ${x.closed.some(i => !x.shown.has(i)) ? `<button class="fold" data-fold="${esc(x.m.h.id)}">${fo ? "▾" : "▸"} ${x.closed.filter(i => !x.shown.has(i)).length} closed</button>${fo ? groupRows(x.closed.filter(i => !x.shown.has(i))) : ""}` : ""}</div>` : ""}
+      </div>`;
+  }
   function roadmap() {
     const placed = new Set();
+    const shows = i => !["inbox", "later", "dismissed", "merged", "split"].includes(i.h.status) && !isHead(i);
+    const ord = i => (i.h.status === "doing" ? 0 : 1e6) + (+i.h.rank || 1e5);
     const ms = M.map(m => {
-      const its = I.filter(i => !["inbox", "later", "dismissed", "merged", "split"].includes(i.h.status) && !isHead(i) && list(i.h.links).includes(m.h.id));
+      const its = I.filter(i => shows(i) && list(i.h.links).includes(m.h.id));
       its.forEach(i => placed.add(i.h.id));
       const closed = its.filter(i => CLOSED.includes(i.h.status));
-      const ord = i => (i.h.status === "doing" ? 0 : 1e6) + (+i.h.rank || 1e5);
       return { m, open: its.filter(i => !CLOSED.includes(i.h.status)).sort((a, b) => ord(a) - ord(b)), closed, total: its.length };
     });
     const cur = ms.find(x => x.open.length) || ms.find(x => !x.total);
-    const loose = I.filter(i => !["inbox", "later", "dismissed", "merged", "split"].includes(i.h.status) && !isHead(i) && !placed.has(i.h.id) && !CLOSED.includes(i.h.status));
-    if (!M.length) return sinceBox() + `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
-    return sinceBox() + upNext() + ms.map(x => {
-      const pct = x.total ? Math.round(100 * x.closed.length / x.total) : 0;
-      const dw = bullets(x.m.body, "Done when");
-      const fo = UI.open[x.m.h.id];
-      return `<div class="ms ${x === cur ? "cur" : ""} ${x.total && !x.open.length ? "complete" : ""}">
-        <div class="mh"><span class="mid">${esc(x.m.h.id)}</span><span class="mname">${esc(x.m.h.name)}</span>
-          <span class="bar"><i style="width:${pct}%"></i></span><span class="cnt">${x.total ? `${x.closed.length} / ${x.total} closed` : "no items"}</span></div>
-        ${dw.length ? `<div class="dw"><b>Done when:</b> ${dw.map(esc).join(" · ")}</div>` : ""}
-        ${x.open.length || x.closed.length ? `<div class="items">${groupRows(x.open, x.closed, x.shown = new Set())}
-          ${x.closed.some(i => !x.shown.has(i)) ? `<button class="fold" data-fold="${esc(x.m.h.id)}">${fo ? "▾" : "▸"} ${x.closed.filter(i => !x.shown.has(i)).length} closed</button>${fo ? groupRows(x.closed.filter(i => !x.shown.has(i))) : ""}` : ""}</div>` : ""}
-      </div>`;
-    }).join("") + (loose.length ? `<div class="ms"><div class="mh"><span class="mid">—</span><span class="mname">Not on a milestone</span></div><div class="items">${groupRows(loose)}</div></div>` : "")
+    const loose = I.filter(i => shows(i) && !placed.has(i.h.id) && !CLOSED.includes(i.h.status));
+    if (!M.length && !A.length) return sinceBox() + `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
+    if (!A.length) return sinceBox() + upNext() + ms.map(x => msBox(x, cur)).join("")
+      + (loose.length ? `<div class="ms"><div class="mh"><span class="mid">—</span><span class="mname">Not on a milestone</span></div><div class="items">${groupRows(loose)}</div></div>` : "")
+      + laterSection();
+    /* TASK-031 (D-088): open milestones on top, then every area with its open work, closed milestones folded at the bottom.
+       A milestone's open tasks also show under their area ("a big milestone's tasks show in two places") */
+    const live = ms.filter(x => x.open.length || !x.total), done = ms.filter(x => x.total && !x.open.length);
+    const open = I.filter(i => shows(i) && !CLOSED.includes(i.h.status)).sort((a, b) => ord(a) - ord(b));
+    const known = new Set(A.map(a => a.h.id));
+    const areaBox = (id, name, its, cls = "", tip = "") => `<div class="ms area ${cls}"><div class="mh"><span class="mid">${esc(id)}</span><span class="mname" ${tip ? `title="${esc(tip)}"` : ""}>${esc(name)}</span>
+        <span class="cnt">${its.length ? `${its.length} open` : "nothing open"}</span></div>${its.length ? `<div class="items">${groupRows(its)}</div>` : ""}</div>`;
+    const noArea = open.filter(i => !known.has(i.h.area));
+    const fo = UI.open.__closedms;
+    return sinceBox() + upNext() + live.map(x => msBox(x, cur)).join("")
+      + `<h3 class="areash">Areas <span>never close · open work in each</span></h3>`
+      + A.map(a => areaBox(a.h.id, a.h.name || a.h.id, open.filter(i => i.h.area === a.h.id), "", bullets(a.body, "What's in it").join(" · "))).join("")
+      + (noArea.length ? areaBox("—", "No area yet", noArea, "noarea") : "")
+      + (done.length ? `<div class="ms lat msdone"><div class="mh"><span class="mid">✓</span><span class="mname">Closed milestones</span><span class="cnt">${done.length} closed</span></div>
+        <div class="items"><button class="fold" data-fold="__closedms">${fo ? "▾" : "▸"} ${fo ? "hide" : "show"} ${done.length}</button></div>
+        ${fo ? `<div class="msin">${done.map(x => msBox(x, cur)).join("")}</div>` : ""}</div>` : "")
       + laterSection();
   }
   function laterSection() {
```
