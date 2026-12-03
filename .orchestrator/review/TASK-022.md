---
id: TASK-022
branch: item/TASK-022-parallel
base: main
made: 2026-11-30 18:10
---

## Commits
9c842c4 TASK-022: Start while busy offers queue or parallel; planner.py worktree; progress per item
13fa43b FEAT-004: the OK'd mockup written up as the proposed fix
d717e36 FEAT-004: mockup in chat

## Stat
 examples/msgdef/.planner/planner.html | 27 +++++++++++++++++----------
 skill/planner/SKILL.md                |  4 ++--
 skill/planner/assets/tracker.html     | 27 +++++++++++++++++----------
 skill/planner/references/tracker.md   | 25 ++++++++++++++++++++++++-
 skill/planner/scripts/planner.py      | 45 ++++++++++++++++++++++++++++++++++++++++++++-
 skill/planner/scripts/serve_board.py  | 25 +++++++++++++++++++++----
 6 files changed, 125 insertions(+), 28 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 22e0c4a..f4acc80 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -157,6 +157,7 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .sask { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
   pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
   .dropz { border: 1.5px dashed var(--line); border-radius: 12px; padding: 12px 14px; margin: 4px 0 18px; font-size: 13.5px; color: var(--muted); transition: background .15s, border-color .15s; }
   .dropz b { color: var(--ink); } .dropz.over { border-color: var(--accent); background: var(--accent-soft); }
@@ -578,6 +579,10 @@
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
   function startBtn(i, cls) {
     if (i.h.status !== "planned") return "";
+    if (UI.startAsk === i.h.id) {
+      const busy = I.filter(x => x.h.status === "doing").map(x => x.h.id).join(", ");
+      return `<span class="sask">Claude is on ${esc(busy)}:</span><button class="${cls} go" data-startq="${esc(i.h.id)}" title="Start it once ${esc(busy)} is done (the default)">Queue after it</button><button class="${cls}" data-startp="${esc(i.h.id)}" title="Claude starts it now in its own git worktree, alongside ${esc(busy)}">⇉ Start now, in parallel</button><button class="${cls}" data-startx title="Don't start it">✕</button>`;
+    }
     const t = UI.starting[i.h.id];
     if (i.h.queued)
       return `<button class="${cls} wait" disabled title="Claude starts it ${esc(i.h.queued)}">Queued · ${esc(i.h.queued)}</button>`;
@@ -864,6 +869,9 @@
     const lined = I.filter(i => i.h.queued && i.h.status === "planned");
     const tip = [...Q.map(e => what(e) + " (waiting for a Claude session)"), ...lined.map(i => `start ${i.h.id} (${i.h.queued})`)];
     const qs = `<span class="sp"></span>${tip.length ? `<span class="qn" title="Queued for Claude:&#10;${esc(tip.join("\n"))}">${tip.length} queued</span>` : "queue empty"}`;
+    const its = Object.entries(c.items || {}).filter(([, v]) => Date.now() - (+v.at || 0) < 15 * 60e3);
+    if (c.state === "working" && age < 15 * 60e3 && its.length > 1)
+      return `<div class="strip live"><span class="dot"></span><b>Claude</b>&nbsp;on ${its.length} tasks · ${its.map(([k, v]) => `${esc(k)}: ${esc(v.step || "working")}`).join(" · ")}${qs}</div>`;
     if (c.state === "working" && age < 15 * 60e3)
       return `<div class="strip live"><span class="dot"></span><b>Claude</b>&nbsp;${c.item ? esc(c.item) + " · " : ""}${esc(c.step || "working")}${qs}</div>`;
     if (c.state === "listening" && age < 30e3)
@@ -943,18 +951,17 @@
       if (d.tri === "later") run(() => later(i), `${i.h.id} kept for later (Roadmap, bottom)`);
       if (d.tri === "merge") run(() => merge(i, i.h.suggest_dup), `${i.h.id} merged into ${i.h.suggest_dup}`);
     }
-    else if (d.start) {
-      const id = d.start, busy = I.filter(x => x.h.status === "doing" && x.h.id !== id);
-      let note = "start";
-      if (busy.length) {
-        if (!confirm(`Claude is already on ${busy.map(x => x.h.id).join(", ")}. Queue ${id} to start when that's done?`)) return;
-        note = "queue after " + busy.map(x => x.h.id).join(", ");
-      }
-      UI.starting[id] = Date.now(); saveUI();
+    else if (d.start || d.startq || d.startp) {
+      const id = d.start || d.startq || d.startp, busy = I.filter(x => x.h.status === "doing" && x.h.id !== id).map(x => x.h.id).join(", ");
+      if (d.start && busy) { UI.startAsk = id; saveUI(); render(); return; }   /* ask: queue or parallel */
+      UI.startAsk = null; UI.starting[id] = Date.now(); saveUI();
       const i = I.find(x => x.h.id === id);
-      run(async () => { await saveItem(i, busy.length ? { queued: "after " + busy.map(x => x.h.id).join(", ") } : {}, `you pressed Start${busy.length ? " (queued after " + busy.map(x => x.h.id).join(", ") + ")" : ""}`); await askClaude("start", id, note); },
-          claudeOn() ? `Asked Claude to start ${id}` : `${id} queued: Claude starts it when a session connects`);
+      const par = !!d.startp && busy, queue = !!d.startq && busy;
+      const note = par ? "parallel with " + busy : queue ? "queue after " + busy : "start";
+      run(async () => { await saveItem(i, queue ? { queued: "after " + busy } : {}, `you pressed Start${queue ? ` (queued after ${busy})` : par ? ` (in parallel with ${busy})` : ""}`); await askClaude("start", id, note); },
+          !claudeOn() ? `${id} queued: Claude starts it when a session connects` : par ? `Asked Claude to start ${id} now, alongside ${busy}` : queue ? `${id} queued after ${busy}` : `Asked Claude to start ${id}`);
     }
+    else if ("startx" in d) { UI.startAsk = null; saveUI(); render(); }
     else if ("changefolder" in d) {
       if (!("showDirectoryPicker" in window)) { flashMsg = "This browser can't open folders: use Chrome or Edge"; flashErr = true; render(); return; }
       clearInterval(timer); const back = FS; FS = null; showConnect("pick", null, back);
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index 839da0d..c9a7211 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -111,7 +111,7 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 - `triage`: the user quick-added an item. Fill in your `suggest_*` fields.
 - `explain`: append a saved section to `explain/<ID>.md`, going deeper each time.
 - `chat`: a message on an item. Append your reply to `chat/<ID>.md`.
-- `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with a summary and evidence, and save its diff (`planner.py review`).
+- `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with a summary and evidence, and save its diff (`planner.py review`). `note: parallel with X` means its own worktree (`planner.py worktree`) and a background helper; see the reference.
 - `investigate`, `propose`, `evidence`: look into an item without changing code. Add a `## Findings`, `## Proposed fix` or `## Evidence gathered` section; an approved proposal arrives as `start`.
 - `drop`: the user dropped a log or capture. Draft inbox items from `drops/<id>.json`, each pointing at its lines, then a `drops/<id>.md` note.
 - `reopen`: a done item came back with a note. Fix it on the same branch and mark it done again.
@@ -122,7 +122,7 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 
 - `scripts/serve_board.py`: page server (Send, Explain, live status, Tracker files) and the event waiter.
 - `scripts/build_round.py`: ROUND data → page.
-- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page) and `failure` (a test failure outside your item → inbox).
+- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page), `failure` (a test failure outside your item → inbox) and `worktree` (parallel work).
 - `assets/round.html`: the one renderer behind every round, explore and plan page.
 - `assets/tracker.html`: the Tracker.
 - `references/rounds.md`: ROUND fields, question types, sketches, plan pages.
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 22e0c4a..f4acc80 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -157,6 +157,7 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .sask { font-size: 12.5px; color: var(--muted); white-space: nowrap; }
   pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
   .dropz { border: 1.5px dashed var(--line); border-radius: 12px; padding: 12px 14px; margin: 4px 0 18px; font-size: 13.5px; color: var(--muted); transition: background .15s, border-color .15s; }
   .dropz b { color: var(--ink); } .dropz.over { border-color: var(--accent); background: var(--accent-soft); }
@@ -578,6 +579,10 @@
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
   function startBtn(i, cls) {
     if (i.h.status !== "planned") return "";
+    if (UI.startAsk === i.h.id) {
+      const busy = I.filter(x => x.h.status === "doing").map(x => x.h.id).join(", ");
+      return `<span class="sask">Claude is on ${esc(busy)}:</span><button class="${cls} go" data-startq="${esc(i.h.id)}" title="Start it once ${esc(busy)} is done (the default)">Queue after it</button><button class="${cls}" data-startp="${esc(i.h.id)}" title="Claude starts it now in its own git worktree, alongside ${esc(busy)}">⇉ Start now, in parallel</button><button class="${cls}" data-startx title="Don't start it">✕</button>`;
+    }
     const t = UI.starting[i.h.id];
     if (i.h.queued)
       return `<button class="${cls} wait" disabled title="Claude starts it ${esc(i.h.queued)}">Queued · ${esc(i.h.queued)}</button>`;
@@ -864,6 +869,9 @@
     const lined = I.filter(i => i.h.queued && i.h.status === "planned");
     const tip = [...Q.map(e => what(e) + " (waiting for a Claude session)"), ...lined.map(i => `start ${i.h.id} (${i.h.queued})`)];
     const qs = `<span class="sp"></span>${tip.length ? `<span class="qn" title="Queued for Claude:&#10;${esc(tip.join("\n"))}">${tip.length} queued</span>` : "queue empty"}`;
+    const its = Object.entries(c.items || {}).filter(([, v]) => Date.now() - (+v.at || 0) < 15 * 60e3);
+    if (c.state === "working" && age < 15 * 60e3 && its.length > 1)
+      return `<div class="strip live"><span class="dot"></span><b>Claude</b>&nbsp;on ${its.length} tasks · ${its.map(([k, v]) => `${esc(k)}: ${esc(v.step || "working")}`).join(" · ")}${qs}</div>`;
     if (c.state === "working" && age < 15 * 60e3)
       return `<div class="strip live"><span class="dot"></span><b>Claude</b>&nbsp;${c.item ? esc(c.item) + " · " : ""}${esc(c.step || "working")}${qs}</div>`;
     if (c.state === "listening" && age < 30e3)
@@ -943,18 +951,17 @@
       if (d.tri === "later") run(() => later(i), `${i.h.id} kept for later (Roadmap, bottom)`);
       if (d.tri === "merge") run(() => merge(i, i.h.suggest_dup), `${i.h.id} merged into ${i.h.suggest_dup}`);
     }
-    else if (d.start) {
-      const id = d.start, busy = I.filter(x => x.h.status === "doing" && x.h.id !== id);
-      let note = "start";
-      if (busy.length) {
-        if (!confirm(`Claude is already on ${busy.map(x => x.h.id).join(", ")}. Queue ${id} to start when that's done?`)) return;
-        note = "queue after " + busy.map(x => x.h.id).join(", ");
-      }
-      UI.starting[id] = Date.now(); saveUI();
+    else if (d.start || d.startq || d.startp) {
+      const id = d.start || d.startq || d.startp, busy = I.filter(x => x.h.status === "doing" && x.h.id !== id).map(x => x.h.id).join(", ");
+      if (d.start && busy) { UI.startAsk = id; saveUI(); render(); return; }   /* ask: queue or parallel */
+      UI.startAsk = null; UI.starting[id] = Date.now(); saveUI();
       const i = I.find(x => x.h.id === id);
-      run(async () => { await saveItem(i, busy.length ? { queued: "after " + busy.map(x => x.h.id).join(", ") } : {}, `you pressed Start${busy.length ? " (queued after " + busy.map(x => x.h.id).join(", ") + ")" : ""}`); await askClaude("start", id, note); },
-          claudeOn() ? `Asked Claude to start ${id}` : `${id} queued: Claude starts it when a session connects`);
+      const par = !!d.startp && busy, queue = !!d.startq && busy;
+      const note = par ? "parallel with " + busy : queue ? "queue after " + busy : "start";
+      run(async () => { await saveItem(i, queue ? { queued: "after " + busy } : {}, `you pressed Start${queue ? ` (queued after ${busy})` : par ? ` (in parallel with ${busy})` : ""}`); await askClaude("start", id, note); },
+          !claudeOn() ? `${id} queued: Claude starts it when a session connects` : par ? `Asked Claude to start ${id} now, alongside ${busy}` : queue ? `${id} queued after ${busy}` : `Asked Claude to start ${id}`);
     }
+    else if ("startx" in d) { UI.startAsk = null; saveUI(); render(); }
     else if ("changefolder" in d) {
       if (!("showDirectoryPicker" in window)) { flashMsg = "This browser can't open folders: use Chrome or Edge"; flashErr = true; render(); return; }
       clearInterval(timer); const back = FS; FS = null; showConnect("pick", null, back);
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index e560742..d80d744 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -113,7 +113,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-propose-<ID>` | the user wants a fix proposed, not made. Change no code. Add `## Proposed fix · YYYY-MM-DD HH:MM` to the item: the change in a few bullets (files, approach), why this one, the risks and how you'd test it, and a short diff sketch if it helps. The page shows **Approve & start** and **Not this…** under it. Approval sets `approved: Proposed fix · <time>` and sends `planner-start-<ID>` with `note: approved fix: …`: build that proposal, not a different one. **Not this…** arrives as a chat message: answer it, and write a new `## Proposed fix` section if asked. |
 | `planner-evidence-<ID>` | the user wants proof that something works or doesn't. Run the tests, scripts or replays that bear on it and change no code. Add `## Evidence gathered · YYYY-MM-DD HH:MM`: what you ran (exact commands), what came out, and what it shows. On a done item, this is extra proof for the review. |
 | `planner-drop-<DROP>` | the user dropped a log or capture on Needs you; `note` is the file name. Read `drops/<DROP>.json`: `name`, `size`, `kind` (`text` with `parts: [{from, text}]`, where `from` is the first line number of each part, and `cut` when the middle of a big file was left out; or `binary` with `base64`). Draft one **inbox** item per distinct problem (group repeats of the same error into one, skip noise), each with `source: drop`, `drop: <DROP>`, `lines: 120-134, 300` (the real line numbers it points at), `suggest_*` triage, and a `## From the log` section: what happens, how often, and why you think it's a problem. For binary captures, point at offsets or frames in the text instead of `lines:`. Check existing items first and use `suggest_dup` rather than drafting a duplicate. Then write `drops/<DROP>.md` (`id: <DROP>`, `name:`, `items: BUG-004, BUG-005`) with a few lines on what you found and what you skipped: the page shows it next to the file. |
-| `planner-merge-<ID>` | the user verified an item that has a `branch:`. `git switch main`, `git merge --no-ff <branch>`, delete the branch, add a history line. On a conflict, stop and explain it in the item's chat. |
+| `planner-merge-<ID>` | the user verified an item that has a `branch:`. `git switch main`, `git merge --no-ff <branch>`, delete the branch (after `planner.py worktree --remove` if the item has a `worktree:`), add a history line. On a conflict, stop and explain it in the item's chat. |
 | `planner-reopen-<ID>` | the user sent a done item back (status is now `doing`); `note` says what isn't right. Read the item, fix it, and mark it done again with new `## Evidence`. If the note is empty, ask on a round page what's wrong. |
 
 ### Starting an item (`planner-start-<ID>`)
@@ -138,6 +138,29 @@ after handling every event**, or the page shows Claude as not connected.
 
 One item at a time: never start a second item while one is in doing, unless the user asked for parallel work.
 
+### Parallel starts (`note: parallel with X`)
+
+When the user presses Start while you're busy, the page asks: **Queue after it** (the default:
+`note: queue after X`, handled above) or **⇉ Start now, in parallel** (`note: parallel with X`).
+For a parallel start:
+
+1. `py <skill>/scripts/planner.py worktree --repo . --item <ID>` makes a git worktree at
+   `<repo>-worktrees/<ID>` on a new `item/<ID>-<slug>` branch from main, and writes `branch:` and
+   `worktree:` on the item. Set `status: doing` and add a history line, as for any start.
+2. Hand the work to a background helper (the Agent tool) and keep the waiter running yourself. Tell
+   the helper: work and commit only inside the worktree path; report steps with
+   `serve_board.py progress --planner <repo>/.planner --item <ID> --step …`; when finished, write
+   `## Summary` and `## Evidence` on the item, run `planner.py review`, set `status: done`, and
+   `progress --item <ID> --done`. If there's no helper to hand it to, alternate between the two
+   items, reporting progress for each.
+3. **The `.planner` that counts is the main repo's.** The worktree has its own checked-out copy;
+   never edit or commit `.planner` files there, or the merge will conflict with the page's writes.
+4. On `planner-merge-<ID>`: merge from the main repo as usual, then
+   `planner.py worktree --repo . --item <ID> --remove` and delete the branch.
+
+`progress` keeps one step per item, so the strip shows "Claude on 2 tasks · TASK-022: … · BUG-002: …".
+`progress --item <ID> --done` ends just that item; without `--item` it clears everything.
+
 ### Test failures outside the item
 
 When a test run you make while working on an item fails on something that item didn't cause
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index c5d788f..9e70b65 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -380,6 +380,44 @@ def failure(args):
     print(iid)
 
 
+def worktree(args):
+    """Parallel work: give an item its own git worktree (next to the repo) on its own branch,
+    and record it on the item (worktree:, branch:). --remove takes it away after the merge."""
+    repo = os.path.abspath(args.repo)
+    root = os.path.join(repo, ".planner")
+    it = next((h for h, _ in items(root) if h.get("id") == args.item), None)
+    if not it:
+        sys.exit(f"no item {args.item}")
+    path = os.path.join(os.path.dirname(repo), os.path.basename(repo) + "-worktrees", args.item)
+    if args.remove:
+        wt = it.get("worktree") or path
+        if os.path.isdir(wt):
+            git(repo, "worktree", "remove", wt)
+        git(repo, "worktree", "prune")
+        try:
+            os.rmdir(os.path.dirname(wt))  # the <repo>-worktrees folder, once it's empty
+        except OSError:
+            pass
+        print(f"removed {wt}")
+        return
+    slug = re.sub(r"[^a-z0-9]+", "-", (it.get("title") or "").lower()).strip("-")[:30].rstrip("-") or "work"
+    branch = (it.get("branch") or "").split(" ")[0] or f"item/{args.item}-{slug}"
+    exists = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", branch], capture_output=True).returncode == 0
+    if not os.path.isdir(path):
+        git(repo, "worktree", "add", path, branch) if exists else git(repo, "worktree", "add", "-b", branch, path, args.base or "main")
+    p = os.path.join(root, "items", args.item + ".md")
+    text = open(p, encoding="utf-8").read()
+    head, sep, body = text.partition("\n---\n")
+    for k, v in (("branch", branch), ("worktree", path)):
+        if re.search(rf"^{k}:", head, re.M):
+            head = re.sub(rf"^{k}:.*$", lambda m, k=k, v=v: f"{k}: {v}", head, flags=re.M)  # v may hold backslashes
+        else:
+            head += f"\n{k}: {v}"
+    with open(p, "w", encoding="utf-8", newline="\n") as fh:
+        fh.write(head + sep + body)
+    print(path)
+
+
 def main():
     ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
     sub = ap.add_subparsers(dest="cmd", required=True)
@@ -405,6 +443,11 @@ def main():
     fl.add_argument("--note", help="one line on why it's not part of --during")
     fl.add_argument("--links"); fl.add_argument("--priority"); fl.add_argument("--why")
     fl.add_argument("--tail", type=int, default=40, help="lines of output to keep")
+    wt = sub.add_parser("worktree", help="parallel work: give an item its own git worktree (or --remove it)")
+    wt.add_argument("--repo", required=True)
+    wt.add_argument("--item", required=True)
+    wt.add_argument("--base", help="branch to start from (default main)")
+    wt.add_argument("--remove", action="store_true")
     rv = sub.add_parser("review", help="write .planner/review/<ID>.md (the item branch's diff) for the item page")
     rv.add_argument("--repo", required=True)
     rv.add_argument("--item", required=True)
@@ -413,7 +456,7 @@ def main():
     args = ap.parse_args()
     if not os.path.isfile(PAGE):
         sys.exit(f"missing {PAGE}")
-    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review, "failure": failure}[args.cmd](args)
+    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review, "failure": failure, "worktree": worktree}[args.cmd](args)
 
 
 if __name__ == "__main__":
diff --git a/skill/planner/scripts/serve_board.py b/skill/planner/scripts/serve_board.py
index dfb14fc..7b0ae6b 100644
--- a/skill/planner/scripts/serve_board.py
+++ b/skill/planner/scripts/serve_board.py
@@ -351,14 +351,31 @@ def main():
     g.add_argument("--planner", required=True)
     g.add_argument("--item", help="the item being worked on, e.g. BUG-014")
     g.add_argument("--step", help='e.g. "running tests (3/5)"')
-    g.add_argument("--done", action="store_true", help="finished: back to listening")
+    g.add_argument("--done", action="store_true", help="finished with --item (or with everything): back to listening")
     args = ap.parse_args()
     if args.cmd == "progress":
+        pl = os.path.abspath(args.planner)
+        st = {}
+        try:
+            with open(os.path.join(pl, "status", "claude.json"), encoding="utf-8") as fh:
+                st = json.load(fh)
+        except Exception:
+            pass
+        now = int(time.time() * 1000)
+        its = {k: v for k, v in (st.get("items") or {}).items() if now - int(v.get("at", 0)) < 15 * 60e3}
         if args.done:
-            claude_status(os.path.abspath(args.planner), state="listening", step="", item="", set_at=0)
+            its.pop(args.item or st.get("item") or "", None)
+            if args.item is None:
+                its = {}
+            if its:  # another item is still being worked on (parallel): show that one
+                k = max(its, key=lambda k: its[k].get("at", 0))
+                claude_status(pl, state="working", item=k, step=its[k].get("step", ""), set_at=its[k].get("at", now), items=its)
+            else:
+                claude_status(pl, state="listening", step="", item="", set_at=0, items={})
         else:
-            claude_status(os.path.abspath(args.planner), state="working", item=args.item or "", step=args.step or "",
-                          set_at=int(time.time() * 1000))
+            if args.item:
+                its[args.item] = {"step": args.step or "", "at": now}
+            claude_status(pl, state="working", item=args.item or "", step=args.step or "", set_at=now, items=its)
         return 0
     if args.cmd == "status":
         set_status(os.path.abspath(args.out), args.board, args.message, args.state, args.next)
```
