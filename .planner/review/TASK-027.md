---
id: TASK-027
branch: item/TASK-027-wrap-up-then-clear
base: main
made: 2026-12-01 08:40
---

## Commits
eb42ee7 TASK-027: Wrap up, then /clear (button, stages in the strip, serve_board.py wrapup, session-start picks up)

## Stat
 examples/msgdef/.planner/planner.html | 35 ++++++++++++++++++++++++++++++++---
 skill/planner/SKILL.md                |  1 +
 skill/planner/assets/tracker.html     | 35 ++++++++++++++++++++++++++++++++---
 skill/planner/references/tracker.md   | 22 ++++++++++++++++++++++
 skill/planner/scripts/planner.py      | 12 +++++++++++-
 skill/planner/scripts/serve_board.py  | 23 +++++++++++++++++++++++
 6 files changed, 121 insertions(+), 7 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 328d6d1..473668c 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -228,6 +228,8 @@
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
   .strip.waitp { background: var(--bad-soft); border-color: var(--bad); color: var(--ink); } .strip.waitp b { color: var(--bad); }
+  .strip.wrap { background: var(--soft); border-color: #d9a23a; } .strip.wrap b { color: #b7791f; } .strip.wrapok { border-color: var(--good); } .strip.wrapok b { color: var(--good); }
+  .wbtn { margin-left: 10px; font: inherit; font-size: 12.5px; padding: 1px 9px; border-radius: 999px; border: 1px solid var(--line); background: var(--card); color: var(--ink); cursor: pointer; white-space: nowrap; } .wbtn:hover { border-color: var(--muted); }
   .strip.waitp .dot { background: var(--bad); animation: wpulse 1s infinite; }
   /* BUG-012: a prompt open over 30 minutes may already be answered: grey */
   .strip.waitp.wold { background: var(--soft); border-color: var(--line); color: var(--muted); } .strip.waitp.wold b { color: var(--muted); }
@@ -1448,12 +1450,38 @@
     UI.stripOpen = false; saveUI();
     const el = app.querySelector(".strip"); if (el) el.outerHTML = strip();
   });
+  app.addEventListener("click", e => {   /* TASK-027: Wrap up (any [data-wrapup], also the context meter's suggestion) and Cancel */
+    const b = e.target.closest("[data-wrapup], [data-wrapcancel]"); if (!b) return;
+    if ("wrapcancel" in b.dataset) {
+      UI.wrapAsked = 0; saveUI();
+      run(() => askClaude("wrapup", "project", "cancel"), "Asked Claude to carry on instead of wrapping up");
+      return;
+    }
+    if (!confirm("Wrap up this session?\n\nClaude lets the running tasks finish (no new task starts), writes a progress note on everything in flight, then tells you it's safe to type /clear in the terminal. The next session picks up from there.")) return;
+    UI.wrapAsked = Date.now(); saveUI();
+    run(() => askClaude("wrapup", "project", ""), claudeOn() ? "Asked Claude to wrap up" : "Wrap up queued: Claude does it when a session connects");
+  });
   /* Ask Claude tab (FEAT-009): one running conversation about the whole project, in chat/project.md */
   function askTab() {
     return `<h2 class="sub">Ask Claude</h2>
       <p class="foot" style="margin:0 0 4px">Questions about the project as a whole: what's next, why the plan is shaped this way, what a decision means. Claude answers from the roadmap, the work in progress and queued, the decisions and recent activity. It doesn't create items or change code from here: <b>Make it an item</b> under one of your messages puts it in the quick-add box.</p>
       ${chatBox({ h: { id: "project" } })}`;
   }
+  /* TASK-027: Wrap up, then /clear. Claude reports the stages with serve_board.py wrapup (claude.json's wrapup);
+     "asked" is the page's own note until Claude picks the request up. */
+  const wrapBtn = qs => claudeOn() && !/data-wrapup/.test(qs) ? `<button class="wbtn" data-wrapup title="Get ready to clear Claude's context: running tasks finish, Claude writes notes, then you type /clear">Wrap up</button>` : "";
+  function wrapStrip(c, qs) {
+    const w = c.wrapup, cancel = `<button class="wbtn" data-wrapcancel title="Carry on in this session instead">Cancel</button>`;
+    if (!w || !w.state) {
+      if (UI.wrapAsked && Date.now() - UI.wrapAsked < 10 * 60e3 && claudeOn())
+        return `<div class="strip wrap"><span class="dot"></span><b>Wrap up asked</b>&nbsp;· Claude finishes what's running, then writes notes${cancel}${qs}</div>`;
+      return "";
+    }
+    if (w.state === "ready")
+      return `<div class="strip wrapok"><span class="dot"></span><b>Ready for /clear</b>&nbsp;· type <code>/clear</code> in the terminal. The next session picks up from the notes and the queue${w.message ? " · " + esc(w.message) : ""}${qs}</div>`;
+    const what = w.state === "notes" ? "writing progress notes on everything in flight" : (w.message || "finishing the running tasks first");
+    return `<div class="strip wrap"><span class="dot"></span><b>Wrapping up</b>&nbsp;· ${esc(what)}. No new task starts; anything you start waits for the next session${cancel}${qs}</div>`;
+  }
   function strip() {
     const c = claude || {}, age = Date.now() - (+c.heartbeat || 0);
     const what = e => `${e.event} ${e.item}`;
@@ -1466,20 +1494,21 @@
     const its = Object.entries(c.items || {}).filter(([, v]) => Date.now() - (+v.at || 0) < 15 * 60e3);
     const w = waitingOn(), hit = limitHit();
     if (w) return waitStrip(w, qs);
+    const wr = wrapStrip(c, qs); if (wr) return wr;   /* TASK-027 */
     if (hit) return `<div class="strip lim"><span class="dot"></span><b>Claude reached the ${hit.k === "seven_day" ? "weekly " : ""}usage limit${hit.reset ? " · back at " + atTime(hit.reset) : ""}.</b>&nbsp;${Q.length ? "Your requests wait in the queue." : "Anything you ask waits in the queue."}${qs}</div>`;
     if (stalled()) return `<div class="strip lim"><span class="dot"></span><b>Claude hasn't picked up your requests since ${atTime(QT)}</b>${qs}</div>`;
     const runs = stripRuns(its);
     if (c.state === "working" && age < 15 * 60e3 && runs.length > 1) {   /* BUG-009: one line, the latest step, and a dropdown of every running task */
       const now = Date.now(), top = runs.reduce((a, r) => (r.at || 0) > (a.at || 0) ? r : a), open = !!UI.stripOpen;
       return `<div class="strip live multi"><span class="dot"></span><span class="sn"><b>Claude</b>&nbsp;on ${runs.length} tasks ·</span><span class="slast" title="${esc(top.id + ": " + top.step)}">${esc(top.id)}: ${esc(top.step)}</span>`
-        + `<button class="sall ${open ? "on" : ""}" data-stripall aria-expanded="${open}" title="Every task Claude is running">▾ all ${runs.length}</button>${qs}`
+        + `<button class="sall ${open ? "on" : ""}" data-stripall aria-expanded="${open}" title="Every task Claude is running">▾ all ${runs.length}</button>${wrapBtn(qs)}${qs}`
         + (open ? `<div class="sdrop" role="list">${runs.map(r => `<button class="sdrow ${r.stale ? "stale" : ""}" role="listitem" data-item="${esc(r.id)}" data-striprow title="Open ${esc(r.id)}"><span class="wdot"></span><b>${esc(r.id)}</b><span class="sds">${esc(r.step)}</span><small>${r.at ? mins(now - r.at) + " ago" : "no step yet"}</small></button>`).join("")}</div>` : "")
         + `</div>`;
     }
     if (c.state === "working" && age < 15 * 60e3)
-      return `<div class="strip live"><span class="dot"></span><b>Claude</b>&nbsp;${c.item ? esc(c.item) + " · " : ""}${esc(c.step || "working")}${qs}</div>`;
+      return `<div class="strip live"><span class="dot"></span><b>Claude</b>&nbsp;${c.item ? esc(c.item) + " · " : ""}${esc(c.step || "working")}${wrapBtn(qs)}${qs}</div>`;
     if (c.state === "listening" && age < 30e3)
-      return `<div class="strip on"><span class="dot"></span><b>Claude</b>&nbsp;connected · listening for your buttons${qs}</div>`;
+      return `<div class="strip on"><span class="dot"></span><b>Claude</b>&nbsp;connected · listening for your buttons${wrapBtn(qs)}${qs}</div>`;
     return `<div class="strip"><span class="dot"></span><b>Claude</b>&nbsp;not connected to this project. The page still works; ${Q.length ? "your requests wait in the queue and run when a session starts here" : "anything you ask Claude waits in the queue until a session starts here"}.${qs}</div>`;
   }
   const VIEWS = [["roadmap", "Roadmap"], ["needs", "Needs you"], ["board", "Board"], ["reqs", "Requirements"], ["activity", "Activity"]];
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index e329f97..280b584 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -123,6 +123,7 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 - `reopen`: a done item came back with a note. Fix it on the same branch and mark it done again.
 - A test run failing on something outside your item: don't fix it there, file it with `planner.py failure` (see the reference).
 - `merge`: the user verified an item that has a branch. Merge it into `main`.
+- `wrapup`: the user pressed **Wrap up** to get ready for `/clear`: let running tasks finish, write Progress notes, stop the waiter, then say it's safe (`serve_board.py wrapup` shows each stage; see the reference).
 
 Fixes are only written when the user asks (Propose a fix or the chat).
 
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 328d6d1..473668c 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -228,6 +228,8 @@
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
   .strip.waitp { background: var(--bad-soft); border-color: var(--bad); color: var(--ink); } .strip.waitp b { color: var(--bad); }
+  .strip.wrap { background: var(--soft); border-color: #d9a23a; } .strip.wrap b { color: #b7791f; } .strip.wrapok { border-color: var(--good); } .strip.wrapok b { color: var(--good); }
+  .wbtn { margin-left: 10px; font: inherit; font-size: 12.5px; padding: 1px 9px; border-radius: 999px; border: 1px solid var(--line); background: var(--card); color: var(--ink); cursor: pointer; white-space: nowrap; } .wbtn:hover { border-color: var(--muted); }
   .strip.waitp .dot { background: var(--bad); animation: wpulse 1s infinite; }
   /* BUG-012: a prompt open over 30 minutes may already be answered: grey */
   .strip.waitp.wold { background: var(--soft); border-color: var(--line); color: var(--muted); } .strip.waitp.wold b { color: var(--muted); }
@@ -1448,12 +1450,38 @@
     UI.stripOpen = false; saveUI();
     const el = app.querySelector(".strip"); if (el) el.outerHTML = strip();
   });
+  app.addEventListener("click", e => {   /* TASK-027: Wrap up (any [data-wrapup], also the context meter's suggestion) and Cancel */
+    const b = e.target.closest("[data-wrapup], [data-wrapcancel]"); if (!b) return;
+    if ("wrapcancel" in b.dataset) {
+      UI.wrapAsked = 0; saveUI();
+      run(() => askClaude("wrapup", "project", "cancel"), "Asked Claude to carry on instead of wrapping up");
+      return;
+    }
+    if (!confirm("Wrap up this session?\n\nClaude lets the running tasks finish (no new task starts), writes a progress note on everything in flight, then tells you it's safe to type /clear in the terminal. The next session picks up from there.")) return;
+    UI.wrapAsked = Date.now(); saveUI();
+    run(() => askClaude("wrapup", "project", ""), claudeOn() ? "Asked Claude to wrap up" : "Wrap up queued: Claude does it when a session connects");
+  });
   /* Ask Claude tab (FEAT-009): one running conversation about the whole project, in chat/project.md */
   function askTab() {
     return `<h2 class="sub">Ask Claude</h2>
       <p class="foot" style="margin:0 0 4px">Questions about the project as a whole: what's next, why the plan is shaped this way, what a decision means. Claude answers from the roadmap, the work in progress and queued, the decisions and recent activity. It doesn't create items or change code from here: <b>Make it an item</b> under one of your messages puts it in the quick-add box.</p>
       ${chatBox({ h: { id: "project" } })}`;
   }
+  /* TASK-027: Wrap up, then /clear. Claude reports the stages with serve_board.py wrapup (claude.json's wrapup);
+     "asked" is the page's own note until Claude picks the request up. */
+  const wrapBtn = qs => claudeOn() && !/data-wrapup/.test(qs) ? `<button class="wbtn" data-wrapup title="Get ready to clear Claude's context: running tasks finish, Claude writes notes, then you type /clear">Wrap up</button>` : "";
+  function wrapStrip(c, qs) {
+    const w = c.wrapup, cancel = `<button class="wbtn" data-wrapcancel title="Carry on in this session instead">Cancel</button>`;
+    if (!w || !w.state) {
+      if (UI.wrapAsked && Date.now() - UI.wrapAsked < 10 * 60e3 && claudeOn())
+        return `<div class="strip wrap"><span class="dot"></span><b>Wrap up asked</b>&nbsp;· Claude finishes what's running, then writes notes${cancel}${qs}</div>`;
+      return "";
+    }
+    if (w.state === "ready")
+      return `<div class="strip wrapok"><span class="dot"></span><b>Ready for /clear</b>&nbsp;· type <code>/clear</code> in the terminal. The next session picks up from the notes and the queue${w.message ? " · " + esc(w.message) : ""}${qs}</div>`;
+    const what = w.state === "notes" ? "writing progress notes on everything in flight" : (w.message || "finishing the running tasks first");
+    return `<div class="strip wrap"><span class="dot"></span><b>Wrapping up</b>&nbsp;· ${esc(what)}. No new task starts; anything you start waits for the next session${cancel}${qs}</div>`;
+  }
   function strip() {
     const c = claude || {}, age = Date.now() - (+c.heartbeat || 0);
     const what = e => `${e.event} ${e.item}`;
@@ -1466,20 +1494,21 @@
     const its = Object.entries(c.items || {}).filter(([, v]) => Date.now() - (+v.at || 0) < 15 * 60e3);
     const w = waitingOn(), hit = limitHit();
     if (w) return waitStrip(w, qs);
+    const wr = wrapStrip(c, qs); if (wr) return wr;   /* TASK-027 */
     if (hit) return `<div class="strip lim"><span class="dot"></span><b>Claude reached the ${hit.k === "seven_day" ? "weekly " : ""}usage limit${hit.reset ? " · back at " + atTime(hit.reset) : ""}.</b>&nbsp;${Q.length ? "Your requests wait in the queue." : "Anything you ask waits in the queue."}${qs}</div>`;
     if (stalled()) return `<div class="strip lim"><span class="dot"></span><b>Claude hasn't picked up your requests since ${atTime(QT)}</b>${qs}</div>`;
     const runs = stripRuns(its);
     if (c.state === "working" && age < 15 * 60e3 && runs.length > 1) {   /* BUG-009: one line, the latest step, and a dropdown of every running task */
       const now = Date.now(), top = runs.reduce((a, r) => (r.at || 0) > (a.at || 0) ? r : a), open = !!UI.stripOpen;
       return `<div class="strip live multi"><span class="dot"></span><span class="sn"><b>Claude</b>&nbsp;on ${runs.length} tasks ·</span><span class="slast" title="${esc(top.id + ": " + top.step)}">${esc(top.id)}: ${esc(top.step)}</span>`
-        + `<button class="sall ${open ? "on" : ""}" data-stripall aria-expanded="${open}" title="Every task Claude is running">▾ all ${runs.length}</button>${qs}`
+        + `<button class="sall ${open ? "on" : ""}" data-stripall aria-expanded="${open}" title="Every task Claude is running">▾ all ${runs.length}</button>${wrapBtn(qs)}${qs}`
         + (open ? `<div class="sdrop" role="list">${runs.map(r => `<button class="sdrow ${r.stale ? "stale" : ""}" role="listitem" data-item="${esc(r.id)}" data-striprow title="Open ${esc(r.id)}"><span class="wdot"></span><b>${esc(r.id)}</b><span class="sds">${esc(r.step)}</span><small>${r.at ? mins(now - r.at) + " ago" : "no step yet"}</small></button>`).join("")}</div>` : "")
         + `</div>`;
     }
     if (c.state === "working" && age < 15 * 60e3)
-      return `<div class="strip live"><span class="dot"></span><b>Claude</b>&nbsp;${c.item ? esc(c.item) + " · " : ""}${esc(c.step || "working")}${qs}</div>`;
+      return `<div class="strip live"><span class="dot"></span><b>Claude</b>&nbsp;${c.item ? esc(c.item) + " · " : ""}${esc(c.step || "working")}${wrapBtn(qs)}${qs}</div>`;
     if (c.state === "listening" && age < 30e3)
-      return `<div class="strip on"><span class="dot"></span><b>Claude</b>&nbsp;connected · listening for your buttons${qs}</div>`;
+      return `<div class="strip on"><span class="dot"></span><b>Claude</b>&nbsp;connected · listening for your buttons${wrapBtn(qs)}${qs}</div>`;
     return `<div class="strip"><span class="dot"></span><b>Claude</b>&nbsp;not connected to this project. The page still works; ${Q.length ? "your requests wait in the queue and run when a session starts here" : "anything you ask Claude waits in the queue until a session starts here"}.${qs}</div>`;
   }
   const VIEWS = [["roadmap", "Roadmap"], ["needs", "Needs you"], ["board", "Board"], ["reqs", "Requirements"], ["activity", "Activity"]];
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 5bf87ba..43f8758 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -134,6 +134,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-explain-<ID>` | the user pressed Explain more on an item; `note` is `level N`. Append a section to `explain/<ID>.md` (create it with a `---` header holding `id: <ID>` and `updated:`): `## Level N · YYYY-MM-DD HH:MM`, then Markdown. Level 1: what it is, why it matters (cite their rounds and decisions), how it'll work, what's still open. For an inbox item (asked from triage), level 1 instead covers what it is, what it would take (rough effort, likely cause for a bug), where it fits the plan, and whether you'd plan, merge or dismiss it, so the user can decide. No fix or code sketch there: that belongs to Propose a fix. Each higher level goes deeper (design details, files, edge cases), never repeating earlier levels. Diagrams go in a fenced `html` block holding an `<svg viewBox=…>` (one `marker-end` path per arrow, text `fill="currentColor"`). Never rewrite earlier sections: they are kept and shown every time. |
 | `planner-chat-<ID>` | the user wrote on an item's chat; `note` is their message, already saved in `chat/<ID>.md`. Read the item, its explanation and the whole thread, then **append** `## Claude · YYYY-MM-DD HH:MM` and your reply in Markdown (short, conversational, diagrams in a fenced `html` block if they help). Never rewrite earlier messages. If the talk changes your triage view, update the `suggest_*` fields too and say so in the reply. Decisions stay the user's: don't change status or links from a chat. |
 | `planner-chat-project` | the user wrote in the **Ask Claude** tab: one running conversation about the project as a whole, saved in `chat/project.md` (same format as an item chat; `project` is never an item ID). Answer from the whole plan: `project.md` and the plan page, the milestones (roadmap), what's in progress (`doing`, `status/`) and queued (`planned` by rank, `queue/`), the decisions and recent activity (the items' History). Then **append** `## Claude · YYYY-MM-DD HH:MM` and a short Markdown reply. Write item and decision IDs plainly (`TASK-016`, `D-007`): the page turns them into links. Never create or change items or decisions, and never touch code from this chat. If the user asks for a change, answer and suggest making it an item: each of their messages has a **Make it an item** button that puts the text in the quick-add box, so it goes through triage. |
+| `planner-wrapup-project` | the user pressed **Wrap up** (from the strip, or the context meter's suggestion) to get ready for `/clear`. `note: cancel` means carry on instead: `serve_board.py wrapup --state off`, and start anything that was queued `after wrap-up`. Otherwise follow "Wrapping up" below. |
 | `planner-start-<ID>` | the user pressed ▶ Start. See "Starting an item" below. |
 | `planner-investigate-<ID>` | the user wants the cause found before any fix. Read the code, logs and history, reproduce it if you can, and change no code. Add `## Findings · YYYY-MM-DD HH:MM` to the item (above `## History`): what happens, the likely cause with file:line references, how sure you are, and which button would fit next (Propose a fix, Gather evidence, or plan it), without describing a fix. No fix, no code sketch and no "the fix is…" line: that belongs to Propose a fix. Keep earlier Findings sections. |
 | `planner-propose-<ID>` | the user wants a fix proposed, not made. Change no code. Add `## Proposed fix · YYYY-MM-DD HH:MM` to the item: the change in a few bullets (files, approach), why this one, the risks and how you'd test it, and a short diff sketch if it helps. The page shows **Approve & start** and **Not this…** under it. Approval sets `approved: Proposed fix · <time>` and sends `planner-start-<ID>` with `note: approved fix: …`: build that proposal, not a different one. **Not this…** arrives as a chat message: answer it, and write a new `## Proposed fix` section if asked. |
@@ -216,6 +217,27 @@ Plan tab, and approved changes are kept in a change log.
    the milestones and don't log it. Read the note; answer with a history line on the plan change, or a
    new plan change if the note says what to do instead, or another short round if it's unclear.
 
+### Wrapping up (`planner-wrapup-project`)
+
+The user wants a clean context: you get the session to a point where nothing is lost, then they type `/clear`.
+A web page can't type `/clear` and a session can't clear itself, so the page shows each stage and the user does
+the last step. Report the stages with `py <skill>/scripts/serve_board.py wrapup --planner .planner --state <stage> --message "…"`:
+
+1. **`finishing`**: no new task starts from now on. A `start` that arrives now gets `queued: after wrap-up` on the
+   item (a history line says it waits for the next session); leave the existing queue as it is. Let the tasks in
+   `doing` (yours and any helpers') reach a safe point: finish them if they're close, otherwise stop them as **■ Stop**
+   does (wip commit, back to planned, Progress note). Put what you're waiting for in `--message`
+   ("finishing TASK-028 first").
+2. **`notes`**: write a `## Progress` note (Now / Next / Blocked on) on every item still in flight. That means
+   anything in doing, and anything stopped or queued with work already on a branch. Also note the state of any
+   open round or unanswered chat in its item's history. Commit the `.planner` changes.
+3. **`ready`**: stop the waiter (so new presses wait in `.planner/queue/` for the next session), set
+   `--state ready`, and tell the user in one line that it's safe to type `/clear`. The page then says
+   "Ready for /clear".
+4. **The next session** starts with the SessionStart hook: `session-start` clears the wrap-up, says the last
+   session wrapped up, and lists what's queued. Start the server and the waiter, then pick up the queue in order,
+   starting with the items queued `after wrap-up`.
+
 ### Starting an item (`planner-start-<ID>`)
 
 1. If `note` says `queue after X` (the page has set `queued: after X` on the item), Claude is still busy with X. Leave it planned, and start it **as soon as X is done** (waiting for review), without waiting for the user's verify. If X is merged by then, branch from `main`; if not, stack it on X (below). When you start it, delete the `queued:` field.
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index 904a40e..76fed3a 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -369,12 +369,16 @@ def session_start(args):
         return 0  # not a planner project: say nothing
     # BUG-012: a new session has no permission prompt open; a cancelled one (Esc, the session
     # closed) never got its finish or refusal, so clear the list
+    # TASK-027: the previous session wrapped up for /clear: say so once, and clear it so the strip
+    # goes back to "connected" when this session's waiter starts
+    wrapped = None
     try:
         cp = os.path.join(root, "status", "claude.json")
         with open(cp, encoding="utf-8") as f:
             cst = json.load(f)
-        if isinstance(cst, dict) and "waiting" in cst:
+        if isinstance(cst, dict) and ("waiting" in cst or "wrapup" in cst):
             cst.pop("waiting", None)
+            wrapped = cst.pop("wrapup", None)
             with open(cp + ".tmp", "w", encoding="utf-8") as f:
                 json.dump(cst, f, indent=2, ensure_ascii=False)
             os.replace(cp + ".tmp", cp)
@@ -403,6 +407,12 @@ def session_start(args):
          f"    {py} \"{os.path.join(here, 'serve_board.py')}\" serve --dir {pages} --out {fb} --planner .planner",
          f"    {py} \"{os.path.join(here, 'serve_board.py')}\" wait --out {fb} --planner .planner",
          "Read the planner skill's references/tracker.md for how to handle each event.", ""]
+    if isinstance(wrapped, dict):
+        at = datetime.fromtimestamp(int(wrapped.get("at", 0)) / 1000).strftime("%Y-%m-%d %H:%M") if wrapped.get("at") else "?"
+        L.append(f"## The last session wrapped up for /clear ({wrapped.get('state', '?')} at {at})")
+        L.append("Pick up from each item's `## Progress` note and the queue below, in order (items queued `after wrap-up` "
+                 "start first). Tell the user in one line that you've picked up where the last session stopped.")
+        L.append("")
     if queue:
         L.append(f"## {len(queue)} request(s) queued while no session was connected")
         L.append("The waiter hands these to you first, oldest first. Tell the user you're picking them up.")
diff --git a/skill/planner/scripts/serve_board.py b/skill/planner/scripts/serve_board.py
index f365816..1470e24 100644
--- a/skill/planner/scripts/serve_board.py
+++ b/skill/planner/scripts/serve_board.py
@@ -35,6 +35,10 @@ Two commands, both run by Claude as background tasks:
          The Tracker's strip shows it; `wait` keeps it while it is fresh (15 min) instead of
          resetting it to "listening".
 
+  wrapup  The Wrap up stages for the Tracker's strip (`--state finishing|notes|ready|off`, `--message`):
+         running tasks finish, notes are written, then it says it's safe to type /clear. The next
+         session's session-start clears it.
+
   status Claude reports progress on a sent round; the page shows it live and,
          with --next, opens the next round automatically.
 
@@ -422,7 +426,26 @@ def main():
     g.add_argument("--item", help="the item being worked on, e.g. BUG-014")
     g.add_argument("--step", help='e.g. "running tests (3/5)"')
     g.add_argument("--done", action="store_true", help="finished with --item (or with everything): back to listening")
+    wu = sub.add_parser("wrapup", help="TASK-027: show the Wrap up stages on the Tracker (finishing, notes, ready for /clear, off)")
+    wu.add_argument("--planner", required=True)
+    wu.add_argument("--state", required=True, choices=["finishing", "notes", "ready", "off"])
+    wu.add_argument("--message", default="", help='e.g. "finishing TASK-028 first"')
     args = ap.parse_args()
+    if args.cmd == "wrapup":
+        pl = os.path.abspath(args.planner)
+        p = os.path.join(pl, "status", "claude.json")
+        if args.state == "off":
+            st = {}
+            try:
+                with open(p, encoding="utf-8") as fh:
+                    st = json.load(fh)
+            except Exception:
+                pass
+            if st.pop("wrapup", None) is not None:
+                write_atomic(p, json.dumps(st, indent=2, ensure_ascii=False))
+        else:
+            claude_status(pl, wrapup={"state": args.state, "message": args.message, "at": int(time.time() * 1000)})
+        return 0
     if args.cmd == "shot":
         import shutil
         pl = os.path.abspath(args.planner)
```
