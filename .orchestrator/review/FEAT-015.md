---
id: FEAT-015
branch: item/FEAT-015-discover-later
base: main
made: 2026-12-02 08:03
---

## Commits
0535969 FEAT-015: Run a discovery round on a later feature moves it to the inbox first

## Stat
 skill/planner/assets/tracker.html   | 9 +++++++--
 skill/planner/references/tracker.md | 2 +-
 2 files changed, 8 insertions(+), 3 deletions(-)

## Diff
```diff
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 44318c8..d9d630c 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -866,7 +866,8 @@
         : `<span class="doff">Round ready: <code>${esc(r)}</code>. Open it from the server (the pages are in <code>${esc(pages)}/</code>)</span>`;
       return link + state;
     }
-    return i.h.type === "feature" && ["inbox", "planned"].includes(i.h.status) ? `<button class="rbtn" data-discover="${esc(id)}" title="Claude asks you a short round of questions about this feature. When you choose Propose the plan, a plan page shows exactly what will be written, and Approve the plan there plans it">Run a discovery round</button>` : "";
+    const fromLater = i.h.status === "later";   /* FEAT-015: a later feature can start its round too; it moves to the inbox first */
+    return i.h.type === "feature" && ["inbox", "planned", "later"].includes(i.h.status) ? `<button class="rbtn" data-discover="${esc(id)}" title="${fromLater ? "Moves it from later to the inbox first. Then " : ""}Claude asks you a short round of questions about this feature. When you choose Propose the plan, a plan page shows exactly what will be written, and Approve the plan there plans it">Run a discovery round</button>` : "";
   }
   function workBox(i) {
     if (["doing", "dismissed", "merged"].includes(i.h.status)) return "";
@@ -2171,7 +2172,11 @@
     if (d.discover) {
       const i = I.find(x => x.h.id === d.discover); if (!i) return;
       (UI.discovering = UI.discovering || {})[i.h.id] = { t: Date.now(), was: roundOf(i) }; saveUI();
-      run(() => askClaude("discover", d.discover), claudeOn() ? `Asked Claude for a discovery round on ${d.discover}` : `${d.discover}: the discovery round is queued until a Claude session connects`);
+      const fromLater = i.h.status === "later";   /* FEAT-015 */
+      run(async () => {
+        if (fromLater) await change(i.h.id, { status: "inbox" }, "you ran a discovery round, so it moved from later to the inbox");
+        await askClaude("discover", d.discover);
+      }, (fromLater ? `${d.discover} moved to the inbox; ` : "") + (claudeOn() ? `asked Claude for a discovery round on ${d.discover}` : `the discovery round on ${d.discover} is queued until a Claude session connects`).replace(/^./, c => fromLater ? c : c.toUpperCase()));
     }
     else if (d.roundopen) {   /* BUG-014: folder mode: open the round from .planner/rounds (or the pages: folder inside .planner) */
       const i = I.find(x => x.h.id === d.roundopen); if (!i) return;
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index b10a5ce..5a20490 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -147,7 +147,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-investigate-<ID>` | the user wants the cause found before any fix. Read the code, logs and history, reproduce it if you can, and change no code. Add `## Findings · YYYY-MM-DD HH:MM` to the item (above `## History`): what happens, the likely cause with file:line references, how sure you are, and which button would fit next (Propose a fix, Gather evidence, or plan it), without describing a fix. No fix, no code sketch and no "the fix is…" line: that belongs to Propose a fix. Keep earlier Findings sections. |
 | `planner-propose-<ID>` | the user wants a fix proposed, not made. Change no code. Add `## Proposed fix · YYYY-MM-DD HH:MM` to the item: the change in a few bullets (files, approach), why this one, the risks and how you'd test it, and a short diff sketch if it helps. The page shows **Approve & start** and **Not this…** under it. Approval sets `approved: Proposed fix · <time>` and sends `planner-start-<ID>` with `note: approved fix: …`: build that proposal, not a different one. **Not this…** arrives as a chat message: answer it, and write a new `## Proposed fix` section if asked. |
 | `planner-evidence-<ID>` | the user wants proof that something works or doesn't. Run the tests, scripts or replays that bear on it and change no code. Add `## Evidence gathered · YYYY-MM-DD HH:MM`: what you ran (exact commands), what came out, and what it shows. On a done item, this is extra proof for the review. |
-| `planner-discover-<ID>` | the user pressed **Run a discovery round** on a feature item. Build a short round about it; see "A feature's discovery round" below. |
+| `planner-discover-<ID>` | the user pressed **Run a discovery round** on a feature item. Build a short round about it; see "A feature's discovery round" below. On a `later` feature the page has already moved it to the inbox (with a history line), so handle it like any inbox feature. |
 | `planner-planchange-<PC>` | the user answered plan change `<PC>` on the Plan tab. `note: approve` (file now `status: approved`): apply its diff to the milestone files and log it. Any other note (file now `status: rejected`): change nothing; the note is why. See "A feature's discovery round" below. |
 | `planner-drop-<DROP>` | the user dropped a log or capture on Needs you; `note` is the file name. Read `drops/<DROP>.json`: `name`, `size`, `kind` (`text` with `parts: [{from, text}]`, where `from` is the first line number of each part, and `cut` when the middle of a big file was left out; or `binary` with `base64`). Draft one **inbox** item per distinct problem (group repeats of the same error into one, skip noise), each with `source: drop`, `drop: <DROP>`, `lines: 120-134, 300` (the real line numbers it points at), `suggest_*` triage, and a `## From the log` section: what happens, how often, and why you think it's a problem. For binary captures, point at offsets or frames in the text instead of `lines:`. Check existing items first and use `suggest_dup` rather than drafting a duplicate. Then write `drops/<DROP>.md` (`id: <DROP>`, `name:`, `items: BUG-004, BUG-005`) with a few lines on what you found and what you skipped: the page shows it next to the file. |
 | `planner-cancel-<ID>` | the user pressed **■ Stop** on the item in doing. Stop at a safe point: commit whatever is on the branch as `wip: <ID> stopped (<what was in progress>)` (even if tests fail), switch back to `main` (for a worktree item, leave the worktree), set `status: planned`, keep `branch:` (and `base:`/`worktree:`), update `## Progress` so a later start can resume, add a history line, and `progress --item <ID> --done`. Never merge, reset or delete anything. Then start the next queued item as usual. A later `start` on it: switch to its existing branch and carry on from the Progress note. |
```
