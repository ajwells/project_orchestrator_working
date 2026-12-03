---
id: FEAT-003
branch: item/FEAT-003-queue-controls
base: item/FEAT-002-continue-queue
made: 2026-11-30 18:18
---

## Commits
16a0d0b FEAT-003: Up next with drag to reorder, Stop, unqueue, start a queued task in parallel
f1b6ab8 BUG-005 triage; BUG-003 proposed fix

## Stat
 examples/msgdef/.planner/planner.html | 90 +++++++++++++++++++++++++++++++++++++++++++++++++++++--
 skill/planner/SKILL.md                |  1 +
 skill/planner/assets/tracker.html     | 90 +++++++++++++++++++++++++++++++++++++++++++++++++++++--
 skill/planner/references/tracker.md   | 10 +++++++
 4 files changed, 185 insertions(+), 6 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 61e4749..2ba7894 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -157,6 +157,14 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .more.ico { min-width: 0; padding-left: 9px; padding-right: 9px; } .more.stop { color: var(--bad); border-color: var(--bad); }
+  .upn .mid { color: var(--good); } .upn .sp { flex: 1; }
+  .qlist { margin: 10px 0 0 42px; display: grid; gap: 6px; grid-template-columns: minmax(0, 1fr); }
+  .qrow { display: flex; gap: 8px; align-items: center; padding: 5px 8px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); font-size: 14px; min-width: 0; }
+  .qrow[draggable] { cursor: grab; } .qrow.dragging { opacity: .45; } .qrow.qover { border-color: var(--accent); box-shadow: 0 -2px 0 var(--accent); }
+  .qk { min-width: 30px; font-size: 12px; color: var(--muted); text-align: center; } .grip { color: var(--muted); letter-spacing: -2px; }
+  .qt { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; text-align: left; font-family: inherit; }
+  .qrow .sp { flex: 1; }
   .stk { font-size: 13px; margin: 8px 0 0; padding: 6px 10px; border-radius: 8px; background: var(--card); border: 1px dashed var(--line); }
   .sask { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
   pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
@@ -320,7 +328,7 @@
   /* ---------- state ---------- */
   let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
-  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {};
+  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
   let flashMsg = "", flashErr = false;
 
@@ -589,7 +597,14 @@
           + `<span class="foot" style="margin:0">${kinds.length > 1 ? "Not ready for a fix? Claude can look first. Nothing in the code changes." : "Claude checks it again and adds what it finds."}</span>`}</div></div>`;
   }
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
+  function stopBtn(i, cls) {
+    if (i.h.status !== "doing") return "";
+    const t = UI.stopping[i.h.id];
+    if (t && Date.now() - t < 30 * 60e3) return `<button class="${cls} wait" disabled title="Claude saves the work on the branch and moves it back to planned">Stopping…</button>`;
+    return `<button class="${cls} stop" data-stop="${esc(i.h.id)}" title="Claude stops: commits the unfinished work to the branch, moves the task back to planned. Nothing is merged or deleted">■ Stop</button>`;
+  }
   function startBtn(i, cls) {
+    if (i.h.status === "doing") return stopBtn(i, cls);
     if (i.h.status !== "planned") return "";
     if (UI.startAsk === i.h.id) {
       const busy = I.filter(x => x.h.status === "doing").map(x => x.h.id).join(", ");
@@ -597,7 +612,7 @@
     }
     const t = UI.starting[i.h.id];
     if (i.h.queued)
-      return `<button class="${cls} wait" disabled title="Claude starts it ${esc(i.h.queued)}">Queued · ${esc(i.h.queued)}</button>`;
+      return `<button class="${cls} wait" disabled title="Claude starts it ${esc(i.h.queued)}">Queued · ${esc(i.h.queued)}</button><button class="${cls} ico" data-qpar="${esc(i.h.id)}" title="Start it now, in parallel (its own worktree)">⇉</button><button class="${cls} ico" data-unqueue="${esc(i.h.id)}" title="Take it out of the queue (back to ▶ Start)">✕</button>`;
     if (Q.some(e => e.event === "start" && e.item === i.h.id))
       return `<button class="${cls} wait" disabled title="Waiting in the queue for a Claude session">Queued</button>`;
     if (t && Date.now() - t < 30 * 60e3)
@@ -610,6 +625,28 @@
   }
   const coming = (ms, what) => `<div class="soon"><b>Arrives in ${ms}.</b> ${what}</div>`;
 
+  /* the queue as one ordered list: what Claude is on, then each queued task after the one it names */
+  function queueOrder() {
+    const doing = I.filter(i => i.h.status === "doing");
+    const queued = I.filter(i => i.h.status === "planned" && i.h.queued);
+    const after = i => list(String(i.h.queued).replace(/^after\s+/i, ""));
+    const out = [], seen = new Set();
+    const take = id => queued.filter(q => !seen.has(q.h.id) && after(q).includes(id)).sort((a, b) => (+a.h.rank || 0) - (+b.h.rank || 0));
+    const walk = id => { for (const q of take(id)) { seen.add(q.h.id); out.push(q); walk(q.h.id); } };
+    for (const d of doing) walk(d.h.id);
+    for (const i of I.filter(i => !["doing", "planned"].includes(i.h.status))) walk(i.h.id);   /* after a done / verified one */
+    for (const q of queued.filter(q => !seen.has(q.h.id)).sort((a, b) => (+a.h.rank || 0) - (+b.h.rank || 0))) { seen.add(q.h.id); out.push(q); walk(q.h.id); }
+    return { doing, queued: out };
+  }
+  function upNext() {
+    const { doing, queued } = queueOrder();
+    if (!doing.length && !queued.length) return "";
+    const row = (i, k) => `<div class="qrow" ${k >= 0 ? `draggable="true" data-qdrag="${esc(i.h.id)}"` : ""}>
+        <span class="qk">${k < 0 ? "now" : k + 1}</span>${k >= 0 ? `<span class="grip" title="Drag to change the order">⋮⋮</span>` : ""}
+        <button class="lnk qt" data-item="${esc(i.h.id)}"><b>${esc(i.h.id)}</b> ${esc(i.h.title)}</button><span class="sp"></span>${startBtn(i, "more")}</div>`;
+    return `<div class="ms upn"><div class="mh"><span class="mid">▶</span><span class="mname">Up next</span><span class="sp"></span><span class="cnt">${queued.length ? "drag to change the order" : "nothing queued"}</span></div>
+      <div class="qlist">${doing.map(i => row(i, -1)).join("")}${queued.map(row).join("")}</div></div>`;
+  }
   function roadmap() {
     const placed = new Set();
     const ms = M.map(m => {
@@ -622,7 +659,7 @@
     const cur = ms.find(x => x.open.length) || ms.find(x => !x.total);
     const loose = I.filter(i => !["inbox", "later", "dismissed", "merged"].includes(i.h.status) && !placed.has(i.h.id) && !CLOSED.includes(i.h.status));
     if (!M.length) return `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
-    return ms.map(x => {
+    return upNext() + ms.map(x => {
       const pct = x.total ? Math.round(100 * x.closed.length / x.total) : 0;
       const dw = bullets(x.m.body, "Done when");
       const fo = UI.open[x.m.h.id];
@@ -974,6 +1011,32 @@
       run(async () => { await saveItem(i, queue ? { queued: "after " + busy } : {}, `you pressed Start${queue ? ` (queued after ${busy})` : par ? ` (in parallel with ${busy})` : ""}`); await askClaude("start", id, note); },
           !claudeOn() ? `${id} queued: Claude starts it when a session connects` : par ? `Asked Claude to start ${id} now, alongside ${busy}` : queue ? `${id} queued after ${busy}` : `Asked Claude to start ${id}`);
     }
+    else if (d.stop) {
+      const i = I.find(x => x.h.id === d.stop); if (!i) return;
+      if (!confirm(`Stop ${i.h.id}? Claude saves the unfinished work on its branch and moves it back to planned. Nothing is merged or deleted; ▶ Start carries on from there.`)) return;
+      UI.stopping[i.h.id] = Date.now(); saveUI();
+      run(async () => { await saveItem(i, {}, "you pressed Stop"); await askClaude("cancel", i.h.id); },
+          claudeOn() ? `Asked Claude to stop ${i.h.id}` : `${i.h.id}: Stop is queued until a Claude session connects`);
+    }
+    else if (d.unqueue) {
+      const i = I.find(x => x.h.id === d.unqueue); if (!i) return;
+      const was = i.h.queued, behind = I.filter(x => x.h.status === "planned" && x.h.queued && list(String(x.h.queued).replace(/^after\s+/i, "")).includes(i.h.id));
+      run(async () => {
+        for (const x of behind) await saveItem(x, { queued: was }, `the task in front (${i.h.id}) left the queue; now ${was}`);
+        await saveItem(i, { queued: null }, "you took it out of the queue");
+      }, `${i.h.id} is out of the queue`);
+    }
+    else if (d.qpar) {
+      const i = I.find(x => x.h.id === d.qpar); if (!i) return;
+      const was = i.h.queued, busy = I.filter(x => x.h.status === "doing").map(x => x.h.id).join(", ") || "nothing";
+      const behind = I.filter(x => x.h.status === "planned" && x.h.queued && list(String(x.h.queued).replace(/^after\s+/i, "")).includes(i.h.id));
+      UI.starting[i.h.id] = Date.now(); saveUI();
+      run(async () => {
+        for (const x of behind) await saveItem(x, { queued: was }, `the task in front (${i.h.id}) started in parallel; now ${was}`);
+        await saveItem(i, { queued: null }, `you started it now, in parallel with ${busy}`);
+        await askClaude("start", i.h.id, "parallel with " + busy);
+      }, `Asked Claude to start ${i.h.id} now, in parallel`);
+    }
     else if ("startx" in d) { UI.startAsk = null; saveUI(); render(); }
     else if ("changefolder" in d) {
       if (!("showDirectoryPicker" in window)) { flashMsg = "This browser can't open folders: use Chrome or Edge"; flashErr = true; render(); return; }
@@ -1116,6 +1179,27 @@
     document.querySelectorAll(".dropz.over").forEach(z => z.classList.remove("over"));
     if (document.querySelector("[data-dropzone]") && e.dataTransfer.files.length) dropFiles(e.dataTransfer.files).catch(err => flash("Couldn't save the file: " + err.message, true)); });
   app.addEventListener("change", e => { const t = e.target.closest("[data-dropfile]"); if (t && t.files.length) dropFiles(t.files).catch(err => flash("Couldn't save the file: " + err.message, true)); });
+  /* Up next: drag a queued task to a new place; the "queued: after …" chain is rewritten to match */
+  let qDrag = null;
+  app.addEventListener("dragstart", e => { const r = e.target.closest && e.target.closest("[data-qdrag]"); if (!r) return; qDrag = r.dataset.qdrag; e.dataTransfer.effectAllowed = "move"; r.classList.add("dragging"); });
+  app.addEventListener("dragend", () => { qDrag = null; document.querySelectorAll(".qrow.dragging, .qrow.qover").forEach(x => x.classList.remove("dragging", "qover")); });
+  app.addEventListener("dragover", e => { if (!qDrag) return; const r = e.target.closest("[data-qdrag]"); if (!r) return; e.preventDefault();
+    document.querySelectorAll(".qrow.qover").forEach(x => x !== r && x.classList.remove("qover")); r.classList.add("qover"); });
+  app.addEventListener("drop", e => {
+    if (!qDrag) return; const r = e.target.closest("[data-qdrag]"); if (!r) return; e.preventDefault();
+    const { doing, queued } = queueOrder(), moving = queued.find(x => x.h.id === qDrag); qDrag = null; if (!moving) return;
+    const rest = queued.filter(x => x !== moving);
+    let at = rest.findIndex(x => x.h.id === r.dataset.qdrag); if (at < 0) at = rest.length;
+    const box = r.getBoundingClientRect(); if (r.dataset.qdrag !== moving.h.id && e.clientY > box.top + box.height / 2) at++;
+    rest.splice(at, 0, moving);
+    const head = doing.length ? "after " + doing.map(x => x.h.id).join(", ") : (queued[0] && queued[0].h.queued) || "";
+    run(async () => {
+      for (let k = 0; k < rest.length; k++) {
+        const want = k === 0 ? head : "after " + rest[k - 1].h.id, x = rest[k];
+        if (x.h.queued !== want) await saveItem(x, { queued: want }, x === moving ? `you moved it to #${k + 1} in the queue (${want})` : null);
+      }
+    }, `${moving.h.id} is #${rest.indexOf(moving) + 1} in the queue`);
+  });
   /* board: drag between columns = status; inside planned = order */
   let dragId = null;
   app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index c9a7211..fcf0f0d 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -114,6 +114,7 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 - `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with a summary and evidence, and save its diff (`planner.py review`). `note: parallel with X` means its own worktree (`planner.py worktree`) and a background helper; see the reference.
 - `investigate`, `propose`, `evidence`: look into an item without changing code. Add a `## Findings`, `## Proposed fix` or `## Evidence gathered` section; an approved proposal arrives as `start`.
 - `drop`: the user dropped a log or capture. Draft inbox items from `drops/<id>.json`, each pointing at its lines, then a `drops/<id>.md` note.
+- `cancel`: ■ Stop on the item in doing. Commit the work as wip on its branch, move it back to planned (keep the branch), then take the next in the queue.
 - `reopen`: a done item came back with a note. Fix it on the same branch and mark it done again.
 - A test run failing on something outside your item: don't fix it there, file it with `planner.py failure` (see the reference).
 - `merge`: the user verified an item that has a branch. Merge it into `main`.
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 61e4749..2ba7894 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -157,6 +157,14 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .more.ico { min-width: 0; padding-left: 9px; padding-right: 9px; } .more.stop { color: var(--bad); border-color: var(--bad); }
+  .upn .mid { color: var(--good); } .upn .sp { flex: 1; }
+  .qlist { margin: 10px 0 0 42px; display: grid; gap: 6px; grid-template-columns: minmax(0, 1fr); }
+  .qrow { display: flex; gap: 8px; align-items: center; padding: 5px 8px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); font-size: 14px; min-width: 0; }
+  .qrow[draggable] { cursor: grab; } .qrow.dragging { opacity: .45; } .qrow.qover { border-color: var(--accent); box-shadow: 0 -2px 0 var(--accent); }
+  .qk { min-width: 30px; font-size: 12px; color: var(--muted); text-align: center; } .grip { color: var(--muted); letter-spacing: -2px; }
+  .qt { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; text-align: left; font-family: inherit; }
+  .qrow .sp { flex: 1; }
   .stk { font-size: 13px; margin: 8px 0 0; padding: 6px 10px; border-radius: 8px; background: var(--card); border: 1px dashed var(--line); }
   .sask { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
   pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
@@ -320,7 +328,7 @@
   /* ---------- state ---------- */
   let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
-  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {};
+  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
   let flashMsg = "", flashErr = false;
 
@@ -589,7 +597,14 @@
           + `<span class="foot" style="margin:0">${kinds.length > 1 ? "Not ready for a fix? Claude can look first. Nothing in the code changes." : "Claude checks it again and adds what it finds."}</span>`}</div></div>`;
   }
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
+  function stopBtn(i, cls) {
+    if (i.h.status !== "doing") return "";
+    const t = UI.stopping[i.h.id];
+    if (t && Date.now() - t < 30 * 60e3) return `<button class="${cls} wait" disabled title="Claude saves the work on the branch and moves it back to planned">Stopping…</button>`;
+    return `<button class="${cls} stop" data-stop="${esc(i.h.id)}" title="Claude stops: commits the unfinished work to the branch, moves the task back to planned. Nothing is merged or deleted">■ Stop</button>`;
+  }
   function startBtn(i, cls) {
+    if (i.h.status === "doing") return stopBtn(i, cls);
     if (i.h.status !== "planned") return "";
     if (UI.startAsk === i.h.id) {
       const busy = I.filter(x => x.h.status === "doing").map(x => x.h.id).join(", ");
@@ -597,7 +612,7 @@
     }
     const t = UI.starting[i.h.id];
     if (i.h.queued)
-      return `<button class="${cls} wait" disabled title="Claude starts it ${esc(i.h.queued)}">Queued · ${esc(i.h.queued)}</button>`;
+      return `<button class="${cls} wait" disabled title="Claude starts it ${esc(i.h.queued)}">Queued · ${esc(i.h.queued)}</button><button class="${cls} ico" data-qpar="${esc(i.h.id)}" title="Start it now, in parallel (its own worktree)">⇉</button><button class="${cls} ico" data-unqueue="${esc(i.h.id)}" title="Take it out of the queue (back to ▶ Start)">✕</button>`;
     if (Q.some(e => e.event === "start" && e.item === i.h.id))
       return `<button class="${cls} wait" disabled title="Waiting in the queue for a Claude session">Queued</button>`;
     if (t && Date.now() - t < 30 * 60e3)
@@ -610,6 +625,28 @@
   }
   const coming = (ms, what) => `<div class="soon"><b>Arrives in ${ms}.</b> ${what}</div>`;
 
+  /* the queue as one ordered list: what Claude is on, then each queued task after the one it names */
+  function queueOrder() {
+    const doing = I.filter(i => i.h.status === "doing");
+    const queued = I.filter(i => i.h.status === "planned" && i.h.queued);
+    const after = i => list(String(i.h.queued).replace(/^after\s+/i, ""));
+    const out = [], seen = new Set();
+    const take = id => queued.filter(q => !seen.has(q.h.id) && after(q).includes(id)).sort((a, b) => (+a.h.rank || 0) - (+b.h.rank || 0));
+    const walk = id => { for (const q of take(id)) { seen.add(q.h.id); out.push(q); walk(q.h.id); } };
+    for (const d of doing) walk(d.h.id);
+    for (const i of I.filter(i => !["doing", "planned"].includes(i.h.status))) walk(i.h.id);   /* after a done / verified one */
+    for (const q of queued.filter(q => !seen.has(q.h.id)).sort((a, b) => (+a.h.rank || 0) - (+b.h.rank || 0))) { seen.add(q.h.id); out.push(q); walk(q.h.id); }
+    return { doing, queued: out };
+  }
+  function upNext() {
+    const { doing, queued } = queueOrder();
+    if (!doing.length && !queued.length) return "";
+    const row = (i, k) => `<div class="qrow" ${k >= 0 ? `draggable="true" data-qdrag="${esc(i.h.id)}"` : ""}>
+        <span class="qk">${k < 0 ? "now" : k + 1}</span>${k >= 0 ? `<span class="grip" title="Drag to change the order">⋮⋮</span>` : ""}
+        <button class="lnk qt" data-item="${esc(i.h.id)}"><b>${esc(i.h.id)}</b> ${esc(i.h.title)}</button><span class="sp"></span>${startBtn(i, "more")}</div>`;
+    return `<div class="ms upn"><div class="mh"><span class="mid">▶</span><span class="mname">Up next</span><span class="sp"></span><span class="cnt">${queued.length ? "drag to change the order" : "nothing queued"}</span></div>
+      <div class="qlist">${doing.map(i => row(i, -1)).join("")}${queued.map(row).join("")}</div></div>`;
+  }
   function roadmap() {
     const placed = new Set();
     const ms = M.map(m => {
@@ -622,7 +659,7 @@
     const cur = ms.find(x => x.open.length) || ms.find(x => !x.total);
     const loose = I.filter(i => !["inbox", "later", "dismissed", "merged"].includes(i.h.status) && !placed.has(i.h.id) && !CLOSED.includes(i.h.status));
     if (!M.length) return `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
-    return ms.map(x => {
+    return upNext() + ms.map(x => {
       const pct = x.total ? Math.round(100 * x.closed.length / x.total) : 0;
       const dw = bullets(x.m.body, "Done when");
       const fo = UI.open[x.m.h.id];
@@ -974,6 +1011,32 @@
       run(async () => { await saveItem(i, queue ? { queued: "after " + busy } : {}, `you pressed Start${queue ? ` (queued after ${busy})` : par ? ` (in parallel with ${busy})` : ""}`); await askClaude("start", id, note); },
           !claudeOn() ? `${id} queued: Claude starts it when a session connects` : par ? `Asked Claude to start ${id} now, alongside ${busy}` : queue ? `${id} queued after ${busy}` : `Asked Claude to start ${id}`);
     }
+    else if (d.stop) {
+      const i = I.find(x => x.h.id === d.stop); if (!i) return;
+      if (!confirm(`Stop ${i.h.id}? Claude saves the unfinished work on its branch and moves it back to planned. Nothing is merged or deleted; ▶ Start carries on from there.`)) return;
+      UI.stopping[i.h.id] = Date.now(); saveUI();
+      run(async () => { await saveItem(i, {}, "you pressed Stop"); await askClaude("cancel", i.h.id); },
+          claudeOn() ? `Asked Claude to stop ${i.h.id}` : `${i.h.id}: Stop is queued until a Claude session connects`);
+    }
+    else if (d.unqueue) {
+      const i = I.find(x => x.h.id === d.unqueue); if (!i) return;
+      const was = i.h.queued, behind = I.filter(x => x.h.status === "planned" && x.h.queued && list(String(x.h.queued).replace(/^after\s+/i, "")).includes(i.h.id));
+      run(async () => {
+        for (const x of behind) await saveItem(x, { queued: was }, `the task in front (${i.h.id}) left the queue; now ${was}`);
+        await saveItem(i, { queued: null }, "you took it out of the queue");
+      }, `${i.h.id} is out of the queue`);
+    }
+    else if (d.qpar) {
+      const i = I.find(x => x.h.id === d.qpar); if (!i) return;
+      const was = i.h.queued, busy = I.filter(x => x.h.status === "doing").map(x => x.h.id).join(", ") || "nothing";
+      const behind = I.filter(x => x.h.status === "planned" && x.h.queued && list(String(x.h.queued).replace(/^after\s+/i, "")).includes(i.h.id));
+      UI.starting[i.h.id] = Date.now(); saveUI();
+      run(async () => {
+        for (const x of behind) await saveItem(x, { queued: was }, `the task in front (${i.h.id}) started in parallel; now ${was}`);
+        await saveItem(i, { queued: null }, `you started it now, in parallel with ${busy}`);
+        await askClaude("start", i.h.id, "parallel with " + busy);
+      }, `Asked Claude to start ${i.h.id} now, in parallel`);
+    }
     else if ("startx" in d) { UI.startAsk = null; saveUI(); render(); }
     else if ("changefolder" in d) {
       if (!("showDirectoryPicker" in window)) { flashMsg = "This browser can't open folders: use Chrome or Edge"; flashErr = true; render(); return; }
@@ -1116,6 +1179,27 @@
     document.querySelectorAll(".dropz.over").forEach(z => z.classList.remove("over"));
     if (document.querySelector("[data-dropzone]") && e.dataTransfer.files.length) dropFiles(e.dataTransfer.files).catch(err => flash("Couldn't save the file: " + err.message, true)); });
   app.addEventListener("change", e => { const t = e.target.closest("[data-dropfile]"); if (t && t.files.length) dropFiles(t.files).catch(err => flash("Couldn't save the file: " + err.message, true)); });
+  /* Up next: drag a queued task to a new place; the "queued: after …" chain is rewritten to match */
+  let qDrag = null;
+  app.addEventListener("dragstart", e => { const r = e.target.closest && e.target.closest("[data-qdrag]"); if (!r) return; qDrag = r.dataset.qdrag; e.dataTransfer.effectAllowed = "move"; r.classList.add("dragging"); });
+  app.addEventListener("dragend", () => { qDrag = null; document.querySelectorAll(".qrow.dragging, .qrow.qover").forEach(x => x.classList.remove("dragging", "qover")); });
+  app.addEventListener("dragover", e => { if (!qDrag) return; const r = e.target.closest("[data-qdrag]"); if (!r) return; e.preventDefault();
+    document.querySelectorAll(".qrow.qover").forEach(x => x !== r && x.classList.remove("qover")); r.classList.add("qover"); });
+  app.addEventListener("drop", e => {
+    if (!qDrag) return; const r = e.target.closest("[data-qdrag]"); if (!r) return; e.preventDefault();
+    const { doing, queued } = queueOrder(), moving = queued.find(x => x.h.id === qDrag); qDrag = null; if (!moving) return;
+    const rest = queued.filter(x => x !== moving);
+    let at = rest.findIndex(x => x.h.id === r.dataset.qdrag); if (at < 0) at = rest.length;
+    const box = r.getBoundingClientRect(); if (r.dataset.qdrag !== moving.h.id && e.clientY > box.top + box.height / 2) at++;
+    rest.splice(at, 0, moving);
+    const head = doing.length ? "after " + doing.map(x => x.h.id).join(", ") : (queued[0] && queued[0].h.queued) || "";
+    run(async () => {
+      for (let k = 0; k < rest.length; k++) {
+        const want = k === 0 ? head : "after " + rest[k - 1].h.id, x = rest[k];
+        if (x.h.queued !== want) await saveItem(x, { queued: want }, x === moving ? `you moved it to #${k + 1} in the queue (${want})` : null);
+      }
+    }, `${moving.h.id} is #${rest.indexOf(moving) + 1} in the queue`);
+  });
   /* board: drag between columns = status; inside planned = order */
   let dragId = null;
   app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index dd7c8c0..ae37505 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -113,6 +113,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-propose-<ID>` | the user wants a fix proposed, not made. Change no code. Add `## Proposed fix · YYYY-MM-DD HH:MM` to the item: the change in a few bullets (files, approach), why this one, the risks and how you'd test it, and a short diff sketch if it helps. The page shows **Approve & start** and **Not this…** under it. Approval sets `approved: Proposed fix · <time>` and sends `planner-start-<ID>` with `note: approved fix: …`: build that proposal, not a different one. **Not this…** arrives as a chat message: answer it, and write a new `## Proposed fix` section if asked. |
 | `planner-evidence-<ID>` | the user wants proof that something works or doesn't. Run the tests, scripts or replays that bear on it and change no code. Add `## Evidence gathered · YYYY-MM-DD HH:MM`: what you ran (exact commands), what came out, and what it shows. On a done item, this is extra proof for the review. |
 | `planner-drop-<DROP>` | the user dropped a log or capture on Needs you; `note` is the file name. Read `drops/<DROP>.json`: `name`, `size`, `kind` (`text` with `parts: [{from, text}]`, where `from` is the first line number of each part, and `cut` when the middle of a big file was left out; or `binary` with `base64`). Draft one **inbox** item per distinct problem (group repeats of the same error into one, skip noise), each with `source: drop`, `drop: <DROP>`, `lines: 120-134, 300` (the real line numbers it points at), `suggest_*` triage, and a `## From the log` section: what happens, how often, and why you think it's a problem. For binary captures, point at offsets or frames in the text instead of `lines:`. Check existing items first and use `suggest_dup` rather than drafting a duplicate. Then write `drops/<DROP>.md` (`id: <DROP>`, `name:`, `items: BUG-004, BUG-005`) with a few lines on what you found and what you skipped: the page shows it next to the file. |
+| `planner-cancel-<ID>` | the user pressed **■ Stop** on the item in doing. Stop at a safe point: commit whatever is on the branch as `wip: <ID> stopped (<what was in progress>)` (even if tests fail), switch back to `main` (for a worktree item, leave the worktree), set `status: planned`, keep `branch:` (and `base:`/`worktree:`), update `## Progress` so a later start can resume, add a history line, and `progress --item <ID> --done`. Never merge, reset or delete anything. Then start the next queued item as usual. A later `start` on it: switch to its existing branch and carry on from the Progress note. |
 | `planner-merge-<ID>` | the user verified an item that has a `branch:`. `git switch main`, `git merge --no-ff <branch>`, delete the branch (after `planner.py worktree --remove` if the item has a `worktree:`), add a history line. On a conflict, stop and explain it in the item's chat. |
 | `planner-reopen-<ID>` | the user sent a done item back (status is now `doing`); `note` says what isn't right. Read the item, fix it, and mark it done again with new `## Evidence`. If the note is empty, ask on a round page what's wrong. |
 
@@ -138,6 +139,15 @@ after handling every event**, or the page shows Claude as not connected.
 
 One item at a time: never start a second item while one is in doing, unless the user asked for parallel work.
 
+### The queue (`queued:`)
+
+The page keeps the queue as a chain: each waiting item says `queued: after <ID>`. You (on the page)
+can **unqueue** a task (✕: its `queued:` is cleared and the task behind it takes over its place in the
+chain), **start a queued task now, in parallel** (⇉: `queued:` cleared, `start` with
+`note: parallel with …`), and **reorder** the list by dragging in **Up next** (the chain is rewritten).
+None of that needs Claude: when an item finishes, reread the items and start the one whose `queued:`
+names it (or names an item that's no longer doing). Don't rely on the order of earlier `start` events.
+
 ### Stacked branches (the queue doesn't wait for reviews)
 
 When X is done but not merged and the next queued item starts, it builds on X's unmerged code:
```
