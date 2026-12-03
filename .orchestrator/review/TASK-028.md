---
id: TASK-028
branch: item/TASK-028-context-meter-in-the-status-st
base: main
made: 2026-12-01 08:39
---

## Commits
6006a8b TASK-028: context meter in the status strip

## Stat
 examples/msgdef/.planner/planner.html | 25 +++++++++++++++++++++----
 skill/planner/assets/tracker.html     | 25 +++++++++++++++++++++----
 skill/planner/references/tracker.md   |  7 +++++++
 skill/planner/scripts/planner.py      | 18 ++++++++++++++++--
 4 files changed, 65 insertions(+), 10 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 328d6d1..ea73e07 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -44,6 +44,12 @@
   /* Claude status strip */
   .strip { display: flex; align-items: center; gap: 8px; margin: 10px 0 0; padding: 7px 12px; border-radius: 9px; background: var(--soft);
     border: 1px solid var(--line); font-size: 13.5px; color: var(--muted); }
+  /* TASK-028: the context meter, amber "wrap up soon" from 75%, red "wrap up now" from 85%, and its Wrap up suggestion */
+  .strip .ctx { font-size: 12px; color: var(--muted); white-space: nowrap; cursor: help; margin-left: 10px; }
+  .strip .ctx.amber { color: var(--warn); font-weight: 600; } .strip .ctx.red { color: var(--bad); font-weight: 600; }
+  .strip .wsug { font: inherit; font-size: 12px; font-weight: 600; white-space: nowrap; cursor: pointer; margin-left: 6px; padding: 1px 9px;
+    border-radius: 999px; border: 1px solid var(--warn); background: var(--warn-soft); color: var(--warn); }
+  .strip .wsug.red { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); }
   /* BUG-011: usage % from the status line, and the usage limit */
   .strip .use { font-size: 12px; color: var(--muted); white-space: nowrap; cursor: help; margin-left: 10px; }
   .strip .use.hi { color: var(--warn); font-weight: 600; }
@@ -488,9 +494,9 @@
     const ut = await FS.read("status/usage.json").catch(() => null);
     if (ut !== load.ut) { load.ut = ut; try { U = ut ? JSON.parse(ut) : null; } catch { U = null; } }
     QT = qf.length ? Math.min(...qf.map(f => +f.mtime || Date.now())) : 0;
-    const un = usageNow(), lim = limitHit() ? "limit" : "";
-    if (un || lim || stalled()) c = c || {};
-    if (c) { c.__u = (un ? un.k + ":" + un.pct + ":" + ut : "") + "|" + (stalled() ? QT : ""); c.__lim = lim; }
+    const un = usageNow(), lim = limitHit() ? "limit" : "", cx = !!(U && U.context);   /* TASK-028: the context % only redraws the strip */
+    if (un || lim || stalled() || cx) c = c || {};
+    if (c) { c.__u = (un || cx ? (un ? un.k + ":" + un.pct : "") + ":" + ut : "") + "|" + (stalled() ? QT : ""); c.__lim = lim; }
     const old = claude || {}, wasOn = claudeOn();
     const cChanged = JSON.stringify(c) !== JSON.stringify(claude); claude = c;
     const nw = c || {};
@@ -888,6 +894,15 @@
     }
     return top;
   }
+  /* TASK-028: how full Claude's context is (the status line's context_window), shown while a session is connected */
+  function ctxNow() { const x = U && U.context; return x && typeof x.pct === "number" && claudeOn() ? x.pct : null; }
+  function ctxMeter(idle) {   /* amber "wrap up soon" from 75%, red "wrap up now" from 85%, each with a Wrap up suggestion (data-wrapup: TASK-027 handles the click) */
+    const p = ctxNow(); if (p === null) return "";
+    const lvl = p >= 85 ? "red" : p >= 75 ? "amber" : "", say = lvl === "red" ? "wrap up now" : lvl ? "wrap up soon" : "";
+    const tip = `Claude's context is ${Math.round(p)}% full\nas of ${atTime(+U.at || 0)}\n` + (lvl ? "Wrap up: Claude writes a progress note on everything in flight, then you type /clear" : "Wrap up is suggested from 75%");
+    const why = idle ? "Nothing is running: a good moment to wrap up, then type /clear" : "Running tasks finish first and no new task starts; then Claude wraps up and you type /clear";
+    return `<span class="ctx ${lvl}" title="${esc(tip)}">context ${Math.round(p)}%${say ? " · " + say : ""}</span>` + (lvl ? `<button class="wsug ${lvl}" data-wrapup title="${esc(why)}">Wrap up</button>` : "");
+  }
   const lastStepAt = () => Math.max(0, ...Object.values(ST).flat().map(s => +s.at || 0));
   /* requests waiting in the queue for over 3 minutes and no step reported for 3 minutes */
   const quiet = () => !!(Q.length && QT && Date.now() - QT > 3 * 60e3 && Date.now() - lastStepAt() > 3 * 60e3);
@@ -1462,7 +1477,9 @@
     /* BUG-011: usage at the right: grey, amber with the reset time from 80% */
     const u = usageNow(), uTip = u ? USE_WIN.filter(([k]) => U[k] && typeof U[k].pct === "number").map(([k, n]) => `${n} usage ${Math.round(U[k].pct)}%${+U[k].resets_at ? " · resets " + atTime(U[k].resets_at * 1000) : ""}`).join("\n") + `\nas of ${atTime(+U.at || 0)}` : "";
     const use = u ? `<span class="use ${u.pct >= 80 ? "hi" : ""}" title="${esc(uTip)}">usage ${Math.round(u.pct)}%${u.pct >= 80 && u.reset ? " · resets " + atTime(u.reset) : ""}</span>` : "";
-    const qs = `<span class="sp"></span>${tip.length ? `<span class="qn" title="Queued for Claude:&#10;${esc(tip.join("\n"))}">${tip.length} queued</span>` : "queue empty"}${use}`;
+    /* TASK-028: the context meter after it; "idle" is between tasks, nothing running */
+    const idle = !(c.state === "working" && age < 15 * 60e3) && !Object.values(c.items || {}).some(v => Date.now() - (+v.at || 0) < 15 * 60e3);
+    const qs = `<span class="sp"></span>${tip.length ? `<span class="qn" title="Queued for Claude:&#10;${esc(tip.join("\n"))}">${tip.length} queued</span>` : "queue empty"}${use}${ctxMeter(idle)}`;
     const its = Object.entries(c.items || {}).filter(([, v]) => Date.now() - (+v.at || 0) < 15 * 60e3);
     const w = waitingOn(), hit = limitHit();
     if (w) return waitStrip(w, qs);
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 328d6d1..ea73e07 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -44,6 +44,12 @@
   /* Claude status strip */
   .strip { display: flex; align-items: center; gap: 8px; margin: 10px 0 0; padding: 7px 12px; border-radius: 9px; background: var(--soft);
     border: 1px solid var(--line); font-size: 13.5px; color: var(--muted); }
+  /* TASK-028: the context meter, amber "wrap up soon" from 75%, red "wrap up now" from 85%, and its Wrap up suggestion */
+  .strip .ctx { font-size: 12px; color: var(--muted); white-space: nowrap; cursor: help; margin-left: 10px; }
+  .strip .ctx.amber { color: var(--warn); font-weight: 600; } .strip .ctx.red { color: var(--bad); font-weight: 600; }
+  .strip .wsug { font: inherit; font-size: 12px; font-weight: 600; white-space: nowrap; cursor: pointer; margin-left: 6px; padding: 1px 9px;
+    border-radius: 999px; border: 1px solid var(--warn); background: var(--warn-soft); color: var(--warn); }
+  .strip .wsug.red { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); }
   /* BUG-011: usage % from the status line, and the usage limit */
   .strip .use { font-size: 12px; color: var(--muted); white-space: nowrap; cursor: help; margin-left: 10px; }
   .strip .use.hi { color: var(--warn); font-weight: 600; }
@@ -488,9 +494,9 @@
     const ut = await FS.read("status/usage.json").catch(() => null);
     if (ut !== load.ut) { load.ut = ut; try { U = ut ? JSON.parse(ut) : null; } catch { U = null; } }
     QT = qf.length ? Math.min(...qf.map(f => +f.mtime || Date.now())) : 0;
-    const un = usageNow(), lim = limitHit() ? "limit" : "";
-    if (un || lim || stalled()) c = c || {};
-    if (c) { c.__u = (un ? un.k + ":" + un.pct + ":" + ut : "") + "|" + (stalled() ? QT : ""); c.__lim = lim; }
+    const un = usageNow(), lim = limitHit() ? "limit" : "", cx = !!(U && U.context);   /* TASK-028: the context % only redraws the strip */
+    if (un || lim || stalled() || cx) c = c || {};
+    if (c) { c.__u = (un || cx ? (un ? un.k + ":" + un.pct : "") + ":" + ut : "") + "|" + (stalled() ? QT : ""); c.__lim = lim; }
     const old = claude || {}, wasOn = claudeOn();
     const cChanged = JSON.stringify(c) !== JSON.stringify(claude); claude = c;
     const nw = c || {};
@@ -888,6 +894,15 @@
     }
     return top;
   }
+  /* TASK-028: how full Claude's context is (the status line's context_window), shown while a session is connected */
+  function ctxNow() { const x = U && U.context; return x && typeof x.pct === "number" && claudeOn() ? x.pct : null; }
+  function ctxMeter(idle) {   /* amber "wrap up soon" from 75%, red "wrap up now" from 85%, each with a Wrap up suggestion (data-wrapup: TASK-027 handles the click) */
+    const p = ctxNow(); if (p === null) return "";
+    const lvl = p >= 85 ? "red" : p >= 75 ? "amber" : "", say = lvl === "red" ? "wrap up now" : lvl ? "wrap up soon" : "";
+    const tip = `Claude's context is ${Math.round(p)}% full\nas of ${atTime(+U.at || 0)}\n` + (lvl ? "Wrap up: Claude writes a progress note on everything in flight, then you type /clear" : "Wrap up is suggested from 75%");
+    const why = idle ? "Nothing is running: a good moment to wrap up, then type /clear" : "Running tasks finish first and no new task starts; then Claude wraps up and you type /clear";
+    return `<span class="ctx ${lvl}" title="${esc(tip)}">context ${Math.round(p)}%${say ? " · " + say : ""}</span>` + (lvl ? `<button class="wsug ${lvl}" data-wrapup title="${esc(why)}">Wrap up</button>` : "");
+  }
   const lastStepAt = () => Math.max(0, ...Object.values(ST).flat().map(s => +s.at || 0));
   /* requests waiting in the queue for over 3 minutes and no step reported for 3 minutes */
   const quiet = () => !!(Q.length && QT && Date.now() - QT > 3 * 60e3 && Date.now() - lastStepAt() > 3 * 60e3);
@@ -1462,7 +1477,9 @@
     /* BUG-011: usage at the right: grey, amber with the reset time from 80% */
     const u = usageNow(), uTip = u ? USE_WIN.filter(([k]) => U[k] && typeof U[k].pct === "number").map(([k, n]) => `${n} usage ${Math.round(U[k].pct)}%${+U[k].resets_at ? " · resets " + atTime(U[k].resets_at * 1000) : ""}`).join("\n") + `\nas of ${atTime(+U.at || 0)}` : "";
     const use = u ? `<span class="use ${u.pct >= 80 ? "hi" : ""}" title="${esc(uTip)}">usage ${Math.round(u.pct)}%${u.pct >= 80 && u.reset ? " · resets " + atTime(u.reset) : ""}</span>` : "";
-    const qs = `<span class="sp"></span>${tip.length ? `<span class="qn" title="Queued for Claude:&#10;${esc(tip.join("\n"))}">${tip.length} queued</span>` : "queue empty"}${use}`;
+    /* TASK-028: the context meter after it; "idle" is between tasks, nothing running */
+    const idle = !(c.state === "working" && age < 15 * 60e3) && !Object.values(c.items || {}).some(v => Date.now() - (+v.at || 0) < 15 * 60e3);
+    const qs = `<span class="sp"></span>${tip.length ? `<span class="qn" title="Queued for Claude:&#10;${esc(tip.join("\n"))}">${tip.length} queued</span>` : "queue empty"}${use}${ctxMeter(idle)}`;
     const its = Object.entries(c.items || {}).filter(([, v]) => Date.now() - (+v.at || 0) < 15 * 60e3);
     const w = waitingOn(), hit = limitHit();
     if (w) return waitStrip(w, qs);
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 5bf87ba..81ff54d 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -90,6 +90,13 @@ strip then says when Claude is back, Up next marks queued tasks "waits for the l
 title gets a ⏸. It clears after the reset time or with the next step. Requests waiting over 3
 minutes with no step and no limit show "Claude hasn't picked up your requests since …".
 
+The status line also hands over how full the session's context is (`context_window`:
+`used_percentage`, or 100 minus `remaining_percentage`; both can be missing early in a session).
+`usage` saves it as `context` in the same `usage.json` and adds `context 78%` to its line. While a
+session is connected, the strip shows it after the usage %: grey, amber "wrap up soon" from 75%, red
+"wrap up now" from 85%. From 75% a small **Wrap up** button (`data-wrapup`) sits next to it; its tip
+says it's a good moment when nothing is running, and otherwise that running tasks finish first.
+
 The hook runs `planner.py session-start` when a Claude session starts in the repo, so a new
 session picks up where the last one stopped. It prints the commands to start the server and
 waiter, and any requests queued while no session was connected (when it shows those, start the
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index 904a40e..da18f27 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -9,7 +9,7 @@
                                       hooks that show open permission prompts on it: `attention`)
   py planner.py decide --repo PATH --title "..." [--area A --why W --alternative X --supersedes D-004]
   py planner.py log-round --repo PATH --feedback .planner/feedback/<board>-<time>.md   answers -> decisions
-  py planner.py usage --repo PATH     the status line: saves rate_limits to .planner/status/usage.json
+  py planner.py usage --repo PATH     the status line: saves rate_limits and the context % to .planner/status/usage.json
   py planner.py plan-change --repo PATH --apply PC-001   approved plan change -> milestones, tasks, backlog
 
 Creates (never overwrites existing files):
@@ -567,7 +567,8 @@ def hook(args):
 
 def usage(args):
     """Claude Code status line (BUG-011), its JSON on stdin. Saves `rate_limits` (the 5-hour and weekly
-    usage, only there when Claude Code knows them) to .planner/status/usage.json for the Tracker and
+    usage, only there when Claude Code knows them) and the context % (TASK-028: `context_window`, as
+    `context`) to .planner/status/usage.json for the Tracker and
     prints a short line for the terminal. With --then, runs the user's own status line (base64) on the
     same input and prints its output instead. Never fails: exit 0 whatever the input."""
     raw = b""
@@ -597,6 +598,19 @@ def usage(args):
                 resets = None
             out[key] = {"pct": round(pct, 1), "resets_at": resets}
             parts.append(f"{label} {round(pct)}%")
+        # TASK-028: how full this session's context is (`context_window`, missing early in a session)
+        cw = data.get("context_window") if isinstance(data, dict) else None
+        if isinstance(cw, dict):
+            try:
+                cp = float(cw.get("used_percentage"))
+            except Exception:
+                try:
+                    cp = 100 - float(cw.get("remaining_percentage"))
+                except Exception:
+                    cp = None
+            if cp is not None and 0 <= cp <= 100:
+                out["context"] = {"pct": round(cp, 1)}
+                parts.append(f"context {round(cp)}%")
         line = " · ".join(parts)
         pl = os.path.join(os.path.abspath(args.repo), ".planner")
         if out and os.path.isdir(pl):
```
