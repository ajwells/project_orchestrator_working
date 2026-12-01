---
id: FEAT-002
branch: item/FEAT-002-continue-queue
base: main
made: 2026-11-30 18:15
---

## Commits
3cfa554 FEAT-002: queue continues on done; stacked branches, merge oldest first, review against the base

## Stat
 examples/msgdef/.planner/planner.html | 29 +++++++++++++++++++++++------
 skill/planner/assets/tracker.html     | 29 +++++++++++++++++++++++------
 skill/planner/references/tracker.md   | 22 ++++++++++++++++++++--
 skill/planner/scripts/planner.py      |  8 ++++++++
 4 files changed, 74 insertions(+), 14 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index f4acc80..61e4749 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -157,6 +157,7 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .stk { font-size: 13px; margin: 8px 0 0; padding: 6px 10px; border-radius: 8px; background: var(--card); border: 1px dashed var(--line); }
   .sask { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
   pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
   .dropz { border: 1.5px dashed var(--line); border-radius: 12px; padding: 12px 14px; margin: 4px 0 18px; font-size: 13.5px; color: var(--muted); transition: background .15s, border-color .15s; }
@@ -510,8 +511,19 @@
     return `<form class="rnote" data-reopen="${esc(i.h.id)}"><input data-rnote placeholder="What isn't right? Claude gets this note (optional)" maxlength="500" autofocus>
       <button class="rbtn">Reopen</button><button type="button" class="rbtn" data-cancel>Cancel</button></form>`;
   }
-  const verifyLabel = i => i.h.branch && !/merged/.test(i.h.branch) ? "✓ Merge & done" : "✓ Verify";
-  const verifyBtn = i => `<button class="rbtn ok" data-verify="${esc(i.h.id)}" title="${i.h.branch && !/merged/.test(i.h.branch) ? `Confirm it's done; Claude merges ${esc(i.h.branch)} into main` : "Confirm it's done"}">${verifyLabel(i)}</button>`;
+  /* stacked branches (FEAT-002): an item whose "base:" is another item's unmerged branch builds on it.
+     below(i) = the unmerged items under it, oldest first; merging i merges those first. */
+  const brOf = i => (i.h.branch || "").split(" ")[0];
+  function below(i, seen = new Set()) {
+    const b = (i.h.base || "").trim(); if (!b || b === "main") return [];
+    const parent = I.find(x => brOf(x) === b && !/merged/.test(x.h.branch || "") && !["verified", "dismissed", "merged"].includes(x.h.status));
+    if (!parent || seen.has(parent.h.id)) return [];
+    seen.add(parent.h.id);
+    return [...below(parent, seen), parent];
+  }
+  const verifyLabel = i => { const st = below(i).map(x => x.h.id);
+    return i.h.branch && !/merged/.test(i.h.branch) ? `✓ Merge & done${st.length ? ` (also merges ${st.join(", ")})` : ""}` : "✓ Verify"; };
+  const verifyBtn = i => `<button class="rbtn ok" data-verify="${esc(i.h.id)}" title="${i.h.branch && !/merged/.test(i.h.branch) ? `Confirm it's done; Claude merges ${below(i).map(x => esc(brOf(x)) + ", then ").join("")}${esc(brOf(i))} into main` : "Confirm it's done"}">${verifyLabel(i)}</button>`;
   function reviewRow(i) {
     return `<div><div class="rvr">${itemRow(i)}${verifyBtn(i)}
       <button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back to doing">Reopen</button></div>
@@ -775,7 +787,7 @@
   }
   function changesBox(i) {
     const r = R[i.h.id];
-    if (!r) return `<p class="none">${i.h.branch ? `Claude hasn't saved the changes for <code>${esc(i.h.branch)}</code> yet. To see them yourself: <code>git diff main...${esc(i.h.branch.split(" ")[0])}</code>` : "This item has no branch, so there's no diff to show."}</p>`;
+    if (!r) return `<p class="none">${i.h.branch ? `Claude hasn't saved the changes for <code>${esc(i.h.branch)}</code> yet. To see them yourself: <code>git diff ${esc(below(i).length ? i.h.base : "main")}...${esc(i.h.branch.split(" ")[0])}</code>` : "This item has no branch, so there's no diff to show."}</p>`;
     const ss = sections(r.body), get = h => (ss.find(s => s.h === h) || {}).text || "";
     const fence = /^(`{3,})diff\n([\s\S]*?)^\1\s*$/m.exec(r.body), diff = fence ? fence[2] : "";
     const commits = get("Commits").split("\n").filter(l => l.trim() && l !== "(none)");
@@ -821,6 +833,7 @@
     const acc = list(i.h.accepted), all = ev.pts.length && ev.pts.every(pt => acc.includes(pt.key));
     return `<div class="rvcard"><div class="rvt">Ready for your review</div>
         <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the evidence and the changes below.</p>`}</div>
+        ${below(i).length ? `<p class="stk">Builds on ${below(i).map(x => `<button class="lnk" data-item="${esc(x.h.id)}">${esc(x.h.id)}</button>`).join(", ")}, not merged yet. The changes below are only ${esc(i.h.id)}'s; <b>Merge &amp; done</b> merges ${below(i).length > 1 ? "those" : "it"} first.</p>` : ""}
         ${evidenceBox(i, ev)}
         <div class="ract"><span>${all ? "You accepted the evidence. " : ""}${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
           ${verifyBtn(i)}<button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back with a note">Reopen</button></div>
@@ -1013,11 +1026,15 @@
     else if (d.verify) {
       const i = I.find(x => x.h.id === d.verify); if (!i) return;
       UI.reopening = null;
-      run(async () => { await change(i.h.id, { status: "verified" }, "you verified it"); if (i.h.branch) await askClaude("merge", i.h.id); },
-          `${i.h.id} verified${i.h.branch ? `; Claude merges ${i.h.branch}` : ""}`);
+      const st = below(i);   /* stacked: the unmerged items it builds on go first, oldest first */
+      if (st.some(x => x.h.status !== "done") && !confirm(`${i.h.id} builds on ${st.map(x => x.h.id).join(", ")}, which ${st.length > 1 ? "aren't" : "isn't"} finished yet. Merge them all anyway?`)) return;
+      run(async () => {
+        for (const x of st) { await change(x.h.id, { status: "verified" }, `you verified it (with ${i.h.id}, which builds on it)`); await askClaude("merge", x.h.id, `before ${i.h.id}`); }
+        await change(i.h.id, { status: "verified" }, "you verified it"); if (i.h.branch) await askClaude("merge", i.h.id, st.length ? "after " + st.map(x => x.h.id).join(", ") : "");
+      }, `${i.h.id} verified${i.h.branch ? `; Claude merges ${[...st.map(x => x.h.id), i.h.id].join(", then ")}` : ""}`);
     }
     else if ("verifyall" in d) {
-      const its = I.filter(i => i.h.status === "done");
+      const its = I.filter(i => i.h.status === "done").sort((a, b) => below(a).length - below(b).length);   /* bottom of a stack first */
       if (!its.length || !confirm(`Mark all ${its.length} items verified?`)) return;
       run(async () => { for (const i of its) { await change(i.h.id, { status: "verified" }, "you verified it"); if (i.h.branch) await askClaude("merge", i.h.id); } }, `${its.length} items verified`);
     }
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index f4acc80..61e4749 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -157,6 +157,7 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .stk { font-size: 13px; margin: 8px 0 0; padding: 6px 10px; border-radius: 8px; background: var(--card); border: 1px dashed var(--line); }
   .sask { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
   pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
   .dropz { border: 1.5px dashed var(--line); border-radius: 12px; padding: 12px 14px; margin: 4px 0 18px; font-size: 13.5px; color: var(--muted); transition: background .15s, border-color .15s; }
@@ -510,8 +511,19 @@
     return `<form class="rnote" data-reopen="${esc(i.h.id)}"><input data-rnote placeholder="What isn't right? Claude gets this note (optional)" maxlength="500" autofocus>
       <button class="rbtn">Reopen</button><button type="button" class="rbtn" data-cancel>Cancel</button></form>`;
   }
-  const verifyLabel = i => i.h.branch && !/merged/.test(i.h.branch) ? "✓ Merge & done" : "✓ Verify";
-  const verifyBtn = i => `<button class="rbtn ok" data-verify="${esc(i.h.id)}" title="${i.h.branch && !/merged/.test(i.h.branch) ? `Confirm it's done; Claude merges ${esc(i.h.branch)} into main` : "Confirm it's done"}">${verifyLabel(i)}</button>`;
+  /* stacked branches (FEAT-002): an item whose "base:" is another item's unmerged branch builds on it.
+     below(i) = the unmerged items under it, oldest first; merging i merges those first. */
+  const brOf = i => (i.h.branch || "").split(" ")[0];
+  function below(i, seen = new Set()) {
+    const b = (i.h.base || "").trim(); if (!b || b === "main") return [];
+    const parent = I.find(x => brOf(x) === b && !/merged/.test(x.h.branch || "") && !["verified", "dismissed", "merged"].includes(x.h.status));
+    if (!parent || seen.has(parent.h.id)) return [];
+    seen.add(parent.h.id);
+    return [...below(parent, seen), parent];
+  }
+  const verifyLabel = i => { const st = below(i).map(x => x.h.id);
+    return i.h.branch && !/merged/.test(i.h.branch) ? `✓ Merge & done${st.length ? ` (also merges ${st.join(", ")})` : ""}` : "✓ Verify"; };
+  const verifyBtn = i => `<button class="rbtn ok" data-verify="${esc(i.h.id)}" title="${i.h.branch && !/merged/.test(i.h.branch) ? `Confirm it's done; Claude merges ${below(i).map(x => esc(brOf(x)) + ", then ").join("")}${esc(brOf(i))} into main` : "Confirm it's done"}">${verifyLabel(i)}</button>`;
   function reviewRow(i) {
     return `<div><div class="rvr">${itemRow(i)}${verifyBtn(i)}
       <button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back to doing">Reopen</button></div>
@@ -775,7 +787,7 @@
   }
   function changesBox(i) {
     const r = R[i.h.id];
-    if (!r) return `<p class="none">${i.h.branch ? `Claude hasn't saved the changes for <code>${esc(i.h.branch)}</code> yet. To see them yourself: <code>git diff main...${esc(i.h.branch.split(" ")[0])}</code>` : "This item has no branch, so there's no diff to show."}</p>`;
+    if (!r) return `<p class="none">${i.h.branch ? `Claude hasn't saved the changes for <code>${esc(i.h.branch)}</code> yet. To see them yourself: <code>git diff ${esc(below(i).length ? i.h.base : "main")}...${esc(i.h.branch.split(" ")[0])}</code>` : "This item has no branch, so there's no diff to show."}</p>`;
     const ss = sections(r.body), get = h => (ss.find(s => s.h === h) || {}).text || "";
     const fence = /^(`{3,})diff\n([\s\S]*?)^\1\s*$/m.exec(r.body), diff = fence ? fence[2] : "";
     const commits = get("Commits").split("\n").filter(l => l.trim() && l !== "(none)");
@@ -821,6 +833,7 @@
     const acc = list(i.h.accepted), all = ev.pts.length && ev.pts.every(pt => acc.includes(pt.key));
     return `<div class="rvcard"><div class="rvt">Ready for your review</div>
         <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the evidence and the changes below.</p>`}</div>
+        ${below(i).length ? `<p class="stk">Builds on ${below(i).map(x => `<button class="lnk" data-item="${esc(x.h.id)}">${esc(x.h.id)}</button>`).join(", ")}, not merged yet. The changes below are only ${esc(i.h.id)}'s; <b>Merge &amp; done</b> merges ${below(i).length > 1 ? "those" : "it"} first.</p>` : ""}
         ${evidenceBox(i, ev)}
         <div class="ract"><span>${all ? "You accepted the evidence. " : ""}${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
           ${verifyBtn(i)}<button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back with a note">Reopen</button></div>
@@ -1013,11 +1026,15 @@
     else if (d.verify) {
       const i = I.find(x => x.h.id === d.verify); if (!i) return;
       UI.reopening = null;
-      run(async () => { await change(i.h.id, { status: "verified" }, "you verified it"); if (i.h.branch) await askClaude("merge", i.h.id); },
-          `${i.h.id} verified${i.h.branch ? `; Claude merges ${i.h.branch}` : ""}`);
+      const st = below(i);   /* stacked: the unmerged items it builds on go first, oldest first */
+      if (st.some(x => x.h.status !== "done") && !confirm(`${i.h.id} builds on ${st.map(x => x.h.id).join(", ")}, which ${st.length > 1 ? "aren't" : "isn't"} finished yet. Merge them all anyway?`)) return;
+      run(async () => {
+        for (const x of st) { await change(x.h.id, { status: "verified" }, `you verified it (with ${i.h.id}, which builds on it)`); await askClaude("merge", x.h.id, `before ${i.h.id}`); }
+        await change(i.h.id, { status: "verified" }, "you verified it"); if (i.h.branch) await askClaude("merge", i.h.id, st.length ? "after " + st.map(x => x.h.id).join(", ") : "");
+      }, `${i.h.id} verified${i.h.branch ? `; Claude merges ${[...st.map(x => x.h.id), i.h.id].join(", then ")}` : ""}`);
     }
     else if ("verifyall" in d) {
-      const its = I.filter(i => i.h.status === "done");
+      const its = I.filter(i => i.h.status === "done").sort((a, b) => below(a).length - below(b).length);   /* bottom of a stack first */
       if (!its.length || !confirm(`Mark all ${its.length} items verified?`)) return;
       run(async () => { for (const i of its) { await change(i.h.id, { status: "verified" }, "you verified it"); if (i.h.branch) await askClaude("merge", i.h.id); } }, `${its.length} items verified`);
     }
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index d80d744..dd7c8c0 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -118,9 +118,9 @@ after handling every event**, or the page shows Claude as not connected.
 
 ### Starting an item (`planner-start-<ID>`)
 
-1. If `note` says `queue after X` (the page has set `queued: after X` on the item), Claude is still busy with X. Leave it planned, and start it once X is verified and merged, so it builds on X. When you start it, delete the `queued:` field.
+1. If `note` says `queue after X` (the page has set `queued: after X` on the item), Claude is still busy with X. Leave it planned, and start it **as soon as X is done** (waiting for review), without waiting for the user's verify. If X is merged by then, branch from `main`; if not, stack it on X (below). When you start it, delete the `queued:` field.
 2. Run `git status`. With uncommitted changes, don't branch or stash: ask in the item's chat (`chat/<ID>.md`) what to do with them, and stop.
-3. `git switch -c item/<ID>-<short-slug>` from `main`. Set `status: doing` and `branch:` in the header, and add a history line.
+3. `git switch -c item/<ID>-<short-slug>` from `main`, or from X's branch when stacking. Set `status: doing` and `branch:` in the header (plus `base: <X's branch>` when stacking), and add a history line.
 4. Keep a `## Progress` section on the item as you go: **Now**, **Next** and **Blocked on**, a line each. A new session reads it to pick up where you stopped.
 5. Report each step with `serve_board.py progress` (below), so the strip shows `Claude · <ID> · <step>`.
 6. When it's finished: commit on the branch, set `status: done`, replace `## Progress` with:
@@ -138,6 +138,24 @@ after handling every event**, or the page shows Claude as not connected.
 
 One item at a time: never start a second item while one is in doing, unless the user asked for parallel work.
 
+### Stacked branches (the queue doesn't wait for reviews)
+
+When X is done but not merged and the next queued item starts, it builds on X's unmerged code:
+
+- Branch from X's branch and write `base: item/X-…` on the new item. Its page says "Builds on X, not
+  merged yet", and `planner.py review` compares it with X's branch, so the review shows only its own
+  changes.
+- **Merging goes oldest first.** Merge & done on a stacked item verifies the items it builds on too,
+  and sends their `planner-merge-<ID>` events first (`note: before <ID>`), then its own
+  (`note: after X`). Merge them in that order. After X is merged, the later item's diff against
+  `main` is just its own.
+- **Reopen of an earlier item:** fix it on its own branch, commit, then `git merge` that branch into
+  each item stacked on it (oldest first), so they build on the fixed code, and rerun `planner.py review`
+  for each. Finish the item you're on first unless the user stops it. On a conflict, stop and explain
+  it in the later item's chat.
+- **At most 3 unmerged done items** in a stack (`max_unmerged: 3` in `project.md` changes it). At the
+  limit, wait for a review before starting the next, and say so in the strip with `progress`.
+
 ### Parallel starts (`note: parallel with X`)
 
 When the user presses Start while you're busy, the page asks: **Queue after it** (the default:
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index 9e70b65..429fb48 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -304,6 +304,14 @@ def review(args):
     if not branch:
         sys.exit(f"{args.item} has no branch: field")
     base = args.base or "main"
+    stacked = (it.get("base") or "").split(" ")[0]
+    if not args.base and stacked and stacked != "main":
+        # FEAT-002: built on another item's branch. Compare with it while it's unmerged, so the
+        # review shows only this item's own changes.
+        has = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", stacked], capture_output=True).returncode == 0
+        merged = has and subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", stacked, "main"], capture_output=True).returncode == 0
+        if has and not merged:
+            base = stacked
     rng = f"{base}...{branch}"
     excl = ["--", ".", ":(exclude).planner"]
     stat = git(repo, "diff", "--stat=100", rng, *excl).rstrip()
```
