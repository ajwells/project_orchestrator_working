---
id: TASK-017
branch: item/TASK-017-claude-s-choices-and-lessons-n
base: main
made: 2026-11-30 19:00
---

## Commits
dd3c83b TASK-017: Claude's choices and lessons wait in Needs you as decisions to OK

## Stat
 examples/msgdef/.planner/planner.html | 52 +++++++++++++++++++++++++++++++++++++++++++++++++++-
 skill/planner/assets/tracker.html     | 52 +++++++++++++++++++++++++++++++++++++++++++++++++++-
 skill/planner/references/tracker.md   |  3 +++
 3 files changed, 105 insertions(+), 2 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 99e7e1f..02f3065 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -153,6 +153,12 @@
   .rbtn { font: 600 13px var(--ui); border-radius: 8px; padding: 7px 12px; cursor: pointer; border: 1px solid var(--line); background: var(--card); color: var(--ink); white-space: nowrap; }
   .rbtn.ok { background: var(--good); border-color: var(--good); color: #fff; }
   .rbtn:hover { filter: brightness(.96); }
+  /* decisions to OK (TASK-017): Claude's own calls and lessons */
+  .dok .it .st.lesson { background: var(--accent-soft); color: var(--accent); }
+  .dok .meta { white-space: nowrap; }
+  .dokb { margin: 4px 0 6px 12px; padding: 8px 12px; border-left: 2px solid var(--line); font-size: 13.5px; }
+  .dokb .dkh { font: 700 11px var(--ui); color: var(--muted); letter-spacing: .04em; text-transform: uppercase; margin-top: 6px; }
+  .dokb .dkh:first-child { margin-top: 0; }
   .rnote { display: flex; gap: 6px; margin: 0 0 4px; }
   .rnote input { flex: 1; font: 14px var(--ui); color: var(--ink); background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 7px 9px; }
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
@@ -772,12 +778,32 @@
       <label>Links <small>milestones ${esc(ms)} · requirements like R2.2</small><input data-f="links" value="${esc(i.h.links || i.h.suggest_links || "")}" placeholder="M1, R2.2"></label>
       <div class="efb"><button class="btn primary">${compact ? "Save & plan" : "Save"}</button><button type="button" class="btn" data-cancel>Cancel</button></div></form>`;
   }
+  /* Claude's own calls and lessons (TASK-017): proposed decisions wait in Needs you until you OK them */
+  const proposedDecs = () => D.filter(d => d.h.status === "proposed");
+  const decPart = (body, head) => { const m = String(body).match(new RegExp("^##\\s+" + head + "\\s*$([\\s\\S]*?)(?=^##\\s|$(?![\\s\\S]))", "mi")); return m ? m[1].trim() : ""; };
+  function decRow(d) {
+    const id = d.h.id, open = UI.open["dec:" + id], lesson = d.h.kind === "lesson";
+    const dec = decPart(d.body, "Decision"), why = decPart(d.body, "Why");
+    return `<div><div class="rvr"><button class="it" data-fold="dec:${esc(id)}" title="${open ? "Fold" : "Show the decision and why"}"><span class="iid task">${esc(id)}</span><span class="t">${esc(d.h.title || "")}</span>
+        ${d.h.area ? `<span class="meta">${esc(d.h.area)}</span>` : ""}<span class="st ${lesson ? "lesson" : ""}">${lesson ? "lesson" : "Claude's call"}</span></button>
+      <button class="rbtn ok" data-dok="${esc(id)}" title="It counts from now on">✓ OK</button><button class="rbtn" data-dno="${esc(id)}" title="Turn it down with a note for Claude">Not this…</button></div>
+      ${open ? `<div class="dokb"><div class="dkh">Decision</div><div class="md">${dec ? mdLite(dec) : `<span class="none">—</span>`}</div><div class="dkh">Why</div><div class="md">${why ? mdLite(why) : `<span class="none">—</span>`}</div></div>` : ""}
+      ${UI.dnoting === id ? `<form class="rnote" data-dreject="${esc(id)}"><input data-rnote placeholder="What's wrong with it? Claude gets this note" maxlength="500" autofocus>
+        <button class="rbtn">Turn down</button><button type="button" class="rbtn" data-dnocancel>Cancel</button></form>` : ""}</div>`;
+  }
+  function decisionsOk() {
+    const ds = proposedDecs(); if (!ds.length) return "";
+    return `<div class="rhead"><h3 class="sub">Decisions to OK <small>${ds.length}</small></h3>${ds.length > 1 ? `<button class="rbtn" data-dokall>✓ OK all ${ds.length}</button>` : ""}</div>
+      <p class="foot" style="margin-top:0">Calls Claude made on its own and lessons it learned. Claude carried on with them, but they only count once you OK them. Click one to read it; <b>Not this…</b> turns it down with a note for Claude.</p>
+      <div class="rv dok">${ds.map(decRow).join("")}</div>`;
+  }
   function needs() {
     const inbox = I.filter(i => i.h.status === "inbox"), review = I.filter(i => i.h.status === "done");
     let out = "";
     if (review.length) out += `<div class="rhead"><h3 class="sub">To review <small>${review.length}</small></h3>${review.length > 1 ? `<button class="rbtn" data-verifyall>✓ Verify all ${review.length}</button>` : ""}</div>
       <p class="foot" style="margin-top:0">Claude marked these done. Open one to read Claude's summary and the changes, then <b>✓ Merge &amp; done</b> (or <b>✓ Verify</b> when there's no branch), or <b>Reopen</b> it with a note for Claude.</p>
       <div class="rv">${review.map(reviewRow).join("")}</div>`;
+    out += decisionsOk();
     out += dropZone();
     out += `<div class="trh"><h3 class="sub">Triage <small>${inbox.length}</small></h3><span class="sp"></span>${inbox.length > 1 ? `<div class="seg"><button class="${UI.table ? "" : "on"}" data-table="0">One at a time</button><button class="${UI.table ? "on" : ""}" data-table="1">Table</button></div>` : ""}</div>`;
     if (!inbox.length) return out + `<p class="none">The inbox is empty. Nice.</p>`;
@@ -999,7 +1025,7 @@
   function render() {
     const name = (P && P.h.name) || "Planner";
     document.title = name + " · " + ({ plan: "Plan", tracker: "Tracker", decisions: "Decisions" }[UI.tab] || "Tracker");
-    const inbox = I.filter(i => i.h.status === "inbox").length, review = I.filter(i => i.h.status === "done").length;
+    const inbox = I.filter(i => i.h.status === "inbox").length, review = I.filter(i => i.h.status === "done").length + proposedDecs().length;
     const focus = document.activeElement && document.activeElement.id === "qat";
     const draft = document.getElementById("qat") ? document.getElementById("qat").value : "";
     const qtype = document.getElementById("qatype") ? document.getElementById("qatype").value : "bug";
@@ -1242,6 +1268,30 @@
     run(() => change(i.h.id, c), `${i.h.id} saved`);
   });
 
+  /* decisions to OK (TASK-017) */
+  app.addEventListener("click", e => {
+    const b = e.target.closest("button"); if (!b) return;
+    const d = b.dataset, dec = id => D.find(x => x.h.id === id);
+    if (d.dok) { const x = dec(d.dok); if (x) run(() => saveItem(x, { status: "accepted" }, "you OK'd it"), `${x.h.id} OK'd`); }
+    else if ("dokall" in d) {
+      const ds = proposedDecs(); if (!ds.length || !confirm(`OK all ${ds.length} decisions?`)) return;
+      run(async () => { for (const x of ds) await saveItem(x, { status: "accepted" }, "you OK'd it"); }, `${ds.length} decisions OK'd`);
+    }
+    else if (d.dno) { UI.dnoting = UI.dnoting === d.dno ? null : d.dno; UI.reopening = null; saveUI(); render();
+      const f = document.querySelector("[data-dreject] [data-rnote]"); if (f) f.focus(); }
+    else if ("dnocancel" in d) { UI.dnoting = null; saveUI(); render(); }
+  });
+  app.addEventListener("submit", e => {
+    const id = e.target.dataset.dreject; if (!id) return;
+    e.preventDefault();
+    const x = D.find(y => y.h.id === id); if (!x) return;
+    const note = (e.target.querySelector("[data-rnote]").value || "").trim();
+    UI.dnoting = null; saveUI();
+    run(async () => {
+      await saveItem(x, { status: "rejected" }, `you turned it down${note ? ": " + note.replace(/\s+/g, " ") : ""}`);
+      await askClaude("decision", id, note);
+    }, `${id} turned down${claudeOn() ? "; Claude was told" : "; Claude will see it when a session connects"}`);
+  });
   /* files dragged in from the desktop: onto the drop zone (anywhere on Needs you); never let the browser open them */
   const hasFiles = e => e.dataTransfer && [...(e.dataTransfer.types || [])].includes("Files");
   document.addEventListener("dragover", e => { if (!hasFiles(e)) return; e.preventDefault();
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 99e7e1f..02f3065 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -153,6 +153,12 @@
   .rbtn { font: 600 13px var(--ui); border-radius: 8px; padding: 7px 12px; cursor: pointer; border: 1px solid var(--line); background: var(--card); color: var(--ink); white-space: nowrap; }
   .rbtn.ok { background: var(--good); border-color: var(--good); color: #fff; }
   .rbtn:hover { filter: brightness(.96); }
+  /* decisions to OK (TASK-017): Claude's own calls and lessons */
+  .dok .it .st.lesson { background: var(--accent-soft); color: var(--accent); }
+  .dok .meta { white-space: nowrap; }
+  .dokb { margin: 4px 0 6px 12px; padding: 8px 12px; border-left: 2px solid var(--line); font-size: 13.5px; }
+  .dokb .dkh { font: 700 11px var(--ui); color: var(--muted); letter-spacing: .04em; text-transform: uppercase; margin-top: 6px; }
+  .dokb .dkh:first-child { margin-top: 0; }
   .rnote { display: flex; gap: 6px; margin: 0 0 4px; }
   .rnote input { flex: 1; font: 14px var(--ui); color: var(--ink); background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 7px 9px; }
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
@@ -772,12 +778,32 @@
       <label>Links <small>milestones ${esc(ms)} · requirements like R2.2</small><input data-f="links" value="${esc(i.h.links || i.h.suggest_links || "")}" placeholder="M1, R2.2"></label>
       <div class="efb"><button class="btn primary">${compact ? "Save & plan" : "Save"}</button><button type="button" class="btn" data-cancel>Cancel</button></div></form>`;
   }
+  /* Claude's own calls and lessons (TASK-017): proposed decisions wait in Needs you until you OK them */
+  const proposedDecs = () => D.filter(d => d.h.status === "proposed");
+  const decPart = (body, head) => { const m = String(body).match(new RegExp("^##\\s+" + head + "\\s*$([\\s\\S]*?)(?=^##\\s|$(?![\\s\\S]))", "mi")); return m ? m[1].trim() : ""; };
+  function decRow(d) {
+    const id = d.h.id, open = UI.open["dec:" + id], lesson = d.h.kind === "lesson";
+    const dec = decPart(d.body, "Decision"), why = decPart(d.body, "Why");
+    return `<div><div class="rvr"><button class="it" data-fold="dec:${esc(id)}" title="${open ? "Fold" : "Show the decision and why"}"><span class="iid task">${esc(id)}</span><span class="t">${esc(d.h.title || "")}</span>
+        ${d.h.area ? `<span class="meta">${esc(d.h.area)}</span>` : ""}<span class="st ${lesson ? "lesson" : ""}">${lesson ? "lesson" : "Claude's call"}</span></button>
+      <button class="rbtn ok" data-dok="${esc(id)}" title="It counts from now on">✓ OK</button><button class="rbtn" data-dno="${esc(id)}" title="Turn it down with a note for Claude">Not this…</button></div>
+      ${open ? `<div class="dokb"><div class="dkh">Decision</div><div class="md">${dec ? mdLite(dec) : `<span class="none">—</span>`}</div><div class="dkh">Why</div><div class="md">${why ? mdLite(why) : `<span class="none">—</span>`}</div></div>` : ""}
+      ${UI.dnoting === id ? `<form class="rnote" data-dreject="${esc(id)}"><input data-rnote placeholder="What's wrong with it? Claude gets this note" maxlength="500" autofocus>
+        <button class="rbtn">Turn down</button><button type="button" class="rbtn" data-dnocancel>Cancel</button></form>` : ""}</div>`;
+  }
+  function decisionsOk() {
+    const ds = proposedDecs(); if (!ds.length) return "";
+    return `<div class="rhead"><h3 class="sub">Decisions to OK <small>${ds.length}</small></h3>${ds.length > 1 ? `<button class="rbtn" data-dokall>✓ OK all ${ds.length}</button>` : ""}</div>
+      <p class="foot" style="margin-top:0">Calls Claude made on its own and lessons it learned. Claude carried on with them, but they only count once you OK them. Click one to read it; <b>Not this…</b> turns it down with a note for Claude.</p>
+      <div class="rv dok">${ds.map(decRow).join("")}</div>`;
+  }
   function needs() {
     const inbox = I.filter(i => i.h.status === "inbox"), review = I.filter(i => i.h.status === "done");
     let out = "";
     if (review.length) out += `<div class="rhead"><h3 class="sub">To review <small>${review.length}</small></h3>${review.length > 1 ? `<button class="rbtn" data-verifyall>✓ Verify all ${review.length}</button>` : ""}</div>
       <p class="foot" style="margin-top:0">Claude marked these done. Open one to read Claude's summary and the changes, then <b>✓ Merge &amp; done</b> (or <b>✓ Verify</b> when there's no branch), or <b>Reopen</b> it with a note for Claude.</p>
       <div class="rv">${review.map(reviewRow).join("")}</div>`;
+    out += decisionsOk();
     out += dropZone();
     out += `<div class="trh"><h3 class="sub">Triage <small>${inbox.length}</small></h3><span class="sp"></span>${inbox.length > 1 ? `<div class="seg"><button class="${UI.table ? "" : "on"}" data-table="0">One at a time</button><button class="${UI.table ? "on" : ""}" data-table="1">Table</button></div>` : ""}</div>`;
     if (!inbox.length) return out + `<p class="none">The inbox is empty. Nice.</p>`;
@@ -999,7 +1025,7 @@
   function render() {
     const name = (P && P.h.name) || "Planner";
     document.title = name + " · " + ({ plan: "Plan", tracker: "Tracker", decisions: "Decisions" }[UI.tab] || "Tracker");
-    const inbox = I.filter(i => i.h.status === "inbox").length, review = I.filter(i => i.h.status === "done").length;
+    const inbox = I.filter(i => i.h.status === "inbox").length, review = I.filter(i => i.h.status === "done").length + proposedDecs().length;
     const focus = document.activeElement && document.activeElement.id === "qat";
     const draft = document.getElementById("qat") ? document.getElementById("qat").value : "";
     const qtype = document.getElementById("qatype") ? document.getElementById("qatype").value : "bug";
@@ -1242,6 +1268,30 @@
     run(() => change(i.h.id, c), `${i.h.id} saved`);
   });
 
+  /* decisions to OK (TASK-017) */
+  app.addEventListener("click", e => {
+    const b = e.target.closest("button"); if (!b) return;
+    const d = b.dataset, dec = id => D.find(x => x.h.id === id);
+    if (d.dok) { const x = dec(d.dok); if (x) run(() => saveItem(x, { status: "accepted" }, "you OK'd it"), `${x.h.id} OK'd`); }
+    else if ("dokall" in d) {
+      const ds = proposedDecs(); if (!ds.length || !confirm(`OK all ${ds.length} decisions?`)) return;
+      run(async () => { for (const x of ds) await saveItem(x, { status: "accepted" }, "you OK'd it"); }, `${ds.length} decisions OK'd`);
+    }
+    else if (d.dno) { UI.dnoting = UI.dnoting === d.dno ? null : d.dno; UI.reopening = null; saveUI(); render();
+      const f = document.querySelector("[data-dreject] [data-rnote]"); if (f) f.focus(); }
+    else if ("dnocancel" in d) { UI.dnoting = null; saveUI(); render(); }
+  });
+  app.addEventListener("submit", e => {
+    const id = e.target.dataset.dreject; if (!id) return;
+    e.preventDefault();
+    const x = D.find(y => y.h.id === id); if (!x) return;
+    const note = (e.target.querySelector("[data-rnote]").value || "").trim();
+    UI.dnoting = null; saveUI();
+    run(async () => {
+      await saveItem(x, { status: "rejected" }, `you turned it down${note ? ": " + note.replace(/\s+/g, " ") : ""}`);
+      await askClaude("decision", id, note);
+    }, `${id} turned down${claudeOn() ? "; Claude was told" : "; Claude will see it when a session connects"}`);
+  });
   /* files dragged in from the desktop: onto the drop zone (anywhere on Needs you); never let the browser open them */
   const hasFiles = e => e.dataTransfer && [...(e.dataTransfer.types || [])].includes("Files");
   document.addEventListener("dragover", e => { if (!hasFiles(e)) return; e.preventDefault();
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 9c54453..20eb88b 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -114,6 +114,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-evidence-<ID>` | the user wants proof that something works or doesn't. Run the tests, scripts or replays that bear on it and change no code. Add `## Evidence gathered · YYYY-MM-DD HH:MM`: what you ran (exact commands), what came out, and what it shows. On a done item, this is extra proof for the review. |
 | `planner-drop-<DROP>` | the user dropped a log or capture on Needs you; `note` is the file name. Read `drops/<DROP>.json`: `name`, `size`, `kind` (`text` with `parts: [{from, text}]`, where `from` is the first line number of each part, and `cut` when the middle of a big file was left out; or `binary` with `base64`). Draft one **inbox** item per distinct problem (group repeats of the same error into one, skip noise), each with `source: drop`, `drop: <DROP>`, `lines: 120-134, 300` (the real line numbers it points at), `suggest_*` triage, and a `## From the log` section: what happens, how often, and why you think it's a problem. For binary captures, point at offsets or frames in the text instead of `lines:`. Check existing items first and use `suggest_dup` rather than drafting a duplicate. Then write `drops/<DROP>.md` (`id: <DROP>`, `name:`, `items: BUG-004, BUG-005`) with a few lines on what you found and what you skipped: the page shows it next to the file. |
 | `planner-cancel-<ID>` | the user pressed **■ Stop** on the item in doing. Stop at a safe point: commit whatever is on the branch as `wip: <ID> stopped (<what was in progress>)` (even if tests fail), switch back to `main` (for a worktree item, leave the worktree), set `status: planned`, keep `branch:` (and `base:`/`worktree:`), update `## Progress` so a later start can resume, add a history line, and `progress --item <ID> --done`. Never merge, reset or delete anything. Then start the next queued item as usual. A later `start` on it: switch to its existing branch and carry on from the Progress note. |
+| `planner-decision-<ID>` | the user turned down a proposed decision (`decisions/<ID>.md` is now `status: rejected`); `note` says why. Read the decision and the note. Answer in the decision's `## History`, or write a new proposed decision that `supersedes: <ID>`, and adapt your work to it (undo or change what the call led to). If the note is empty, ask on a round page what's wrong. |
 | `planner-merge-<ID>` | the user verified an item that has a `branch:`. `git switch main`, `git merge --no-ff <branch>`, delete the branch (after `planner.py worktree --remove` if the item has a `worktree:`), add a history line. On a conflict, stop and explain it in the item's chat. |
 | `planner-reopen-<ID>` | the user sent a done item back (status is now `doing`); `note` says what isn't right. Read the item, fix it, and mark it done again with new `## Evidence`. If the note is empty, ask on a round page what's wrong. |
 
@@ -227,3 +228,5 @@ Each item should also have a short `## What it is` section (two or three sentenc
 - Only the user changes what an item links to; suggestions go in `suggest_*`.
 - `later` means a possible future task the user kept but didn't plan: never start one, and don't count it on a milestone. If an inbox item looks like one, say so in `suggest_why`; the user presses Later.
 - Item files are the source of truth; the page re-reads them every 2 s.
+
+When you make a call on your own or learn a lesson, write a proposed decision. Whenever you choose something the user didn't (a library, a default, a file layout, a trade-off), write a decision file with `status: proposed` and `source: claude`, leaving `kind:` out. When you learn a lesson worth keeping (a gotcha, a rule that would have saved time), write one with `kind: lesson`. Use `planner.py decide ... --status proposed` (see Decisions above), or write the file in the decision format by hand. Then carry on with your work: don't wait. The decision waits in the page's Needs you under **Decisions to OK**, and only counts once the user OKs it (`status: accepted`). If they turn it down, you get `planner-decision-<ID>`.
```
