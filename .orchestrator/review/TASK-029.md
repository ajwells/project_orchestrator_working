---
id: TASK-029
branch: item/TASK-029-usage-context-bars
base: main
made: 2026-12-01 17:30
---

## Commits
f3d8d48 TASK-029: usage and context as three bars in the strip; Wrap up always next to the ctx bar

## Stat
 skill/planner/assets/tracker.html | 51 +++++++++++++++++++++++++++++++++------------------
 1 file changed, 33 insertions(+), 18 deletions(-)

## Diff
```diff
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 8efe69f..ccca51b 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -44,15 +44,18 @@
   /* Claude status strip */
   .strip { display: flex; align-items: center; gap: 8px; margin: 10px 0 0; padding: 7px 12px; border-radius: 9px; background: var(--soft);
     border: 1px solid var(--line); font-size: 13.5px; color: var(--muted); }
-  /* TASK-028: the context meter, amber "wrap up soon" from 75%, red "wrap up now" from 85%, and its Wrap up suggestion */
-  .strip .ctx { font-size: 12px; color: var(--muted); white-space: nowrap; cursor: help; margin-left: 10px; }
-  .strip .ctx.amber { color: var(--warn); font-weight: 600; } .strip .ctx.red { color: var(--bad); font-weight: 600; }
+  /* TASK-028: the Wrap up suggestion next to the ctx bar, amber from 75%, red from 85% */
   .strip .wsug { font: inherit; font-size: 12px; font-weight: 600; white-space: nowrap; cursor: pointer; margin-left: 6px; padding: 1px 9px;
     border-radius: 999px; border: 1px solid var(--warn); background: var(--warn-soft); color: var(--warn); }
   .strip .wsug.red { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); }
-  /* BUG-011: usage % from the status line, and the usage limit */
-  .strip .use { font-size: 12px; color: var(--muted); white-space: nowrap; cursor: help; margin-left: 10px; }
-  .strip .use.hi { color: var(--warn); font-weight: 600; }
+  /* TASK-029: 5h, wk and ctx as tiny bars; a bar shows its number only once it's amber (the tooltip has it always) */
+  .strip .ubar { display: inline-flex; align-items: center; gap: 4px; font-size: 12px; color: var(--muted); white-space: nowrap; cursor: help; margin-left: 10px; }
+  .strip .ubar .bar { display: inline-block; width: 28px; height: 5px; border-radius: 3px; background: var(--line); overflow: hidden; }
+  .strip .ubar .bar > i { display: block; height: 100%; border-radius: 3px; background: var(--muted); }
+  .strip .ubar.amber { color: var(--warn); font-weight: 600; } .strip .ubar.amber .bar > i { background: var(--warn); }
+  .strip .ubar.red { color: var(--bad); font-weight: 600; } .strip .ubar.red .bar > i { background: var(--bad); }
+  .strip .ubar + .wbtn, .strip .ubar + .wsug { margin-left: 6px; }
+  /* BUG-011: the usage limit */
   .strip.lim { background: var(--warn-soft); border-color: var(--warn); color: var(--ink); } .strip.lim b { color: var(--warn); } .strip.lim .dot { background: var(--warn); }
   .qlim { font-size: 12px; color: var(--warn); font-weight: 600; white-space: nowrap; margin-left: 8px; }
   .strip.live { background: var(--accent-soft); border-color: color-mix(in srgb, var(--accent) 35%, transparent); color: var(--ink); }
@@ -898,12 +901,25 @@
   }
   /* TASK-028: how full Claude's context is (the status line's context_window), shown while a session is connected */
   function ctxNow() { const x = U && U.context; return x && typeof x.pct === "number" && claudeOn() ? x.pct : null; }
-  function ctxMeter(idle) {   /* amber "wrap up soon" from 75%, red "wrap up now" from 85%, each with a Wrap up suggestion (data-wrapup: TASK-027 handles the click) */
-    const p = ctxNow(); if (p === null) return "";
-    const lvl = p >= 85 ? "red" : p >= 75 ? "amber" : "", say = lvl === "red" ? "wrap up now" : lvl ? "wrap up soon" : "";
-    const tip = `Claude's context is ${Math.round(p)}% full\nas of ${atTime(+U.at || 0)}\n` + (lvl ? "Wrap up: Claude writes a progress note on everything in flight, then you type /clear" : "Wrap up is suggested from 75%");
-    const why = idle ? "Nothing is running: a good moment to wrap up, then type /clear" : "Running tasks finish first and no new task starts; then Claude wraps up and you type /clear";
-    return `<span class="ctx ${lvl}" title="${esc(tip)}">context ${Math.round(p)}%${say ? " · " + say : ""}</span>` + (lvl ? `<button class="wsug ${lvl}" data-wrapup title="${esc(why)}">Wrap up</button>` : "");
+  /* TASK-029: a tiny bar; its number (and what it means) shows only once it's amber or red */
+  const ubar = (label, p, lvl, say, tip) => `<span class="ubar ${lvl}" title="${esc(tip)}">${label} <i class="bar"><i style="width:${Math.max(0, Math.min(100, p))}%"></i></i>${lvl ? " " + Math.round(p) + "%" + (say ? " · " + esc(say) : "") : ""}</span>`;
+  function usageBars() {   /* 5h and wk, each amber on its own from 80% with its reset time; a window whose reset has passed is left out */
+    const asOf = `\nas of ${atTime(+U.at || 0)}`;
+    return USE_WIN.map(([k, name]) => {
+      const w = U && U[k]; if (!w || typeof w.pct !== "number") return "";
+      const reset = +w.resets_at ? w.resets_at * 1000 : 0; if (reset && reset <= Date.now()) return "";
+      return ubar(k === "five_hour" ? "5h" : "wk", w.pct, w.pct >= 80 ? "amber" : "", reset ? "resets " + atTime(reset) : "",
+        `${name} usage ${Math.round(w.pct)}%${reset ? " · resets " + atTime(reset) : ""}${asOf}\nturns amber from 80%`);
+    }).join("");
+  }
+  function ctxMeter(idle, wrapping) {   /* the ctx bar: amber "wrap up soon" from 75%, red "wrap up now" from 85%; Wrap up always sits next to it while a session is connected (TASK-027 handles the click) */
+    if (!claudeOn()) return "";
+    const p = ctxNow(), lvl = p === null ? "" : p >= 85 ? "red" : p >= 75 ? "amber" : "", say = lvl === "red" ? "wrap up now" : lvl ? "wrap up soon" : "";
+    const tip = p === null ? "" : `Claude's context is ${Math.round(p)}% full\nas of ${atTime(+U.at || 0)}\n` + (lvl ? "Wrap up: Claude writes a progress note on everything in flight, then you type /clear" : "Wrap up is suggested from 75%");
+    const why = !lvl ? "Get ready to clear Claude's context: running tasks finish, Claude writes notes, then you type /clear"
+      : idle ? "Nothing is running: a good moment to wrap up, then type /clear" : "Running tasks finish first and no new task starts; then Claude wraps up and you type /clear";
+    return (p === null ? "" : ubar("ctx", p, lvl, say, tip))
+      + (wrapping ? "" : `<button class="${lvl ? "wsug " + lvl : "wbtn"}" data-wrapup title="${esc(why)}">Wrap up</button>`);
   }
   const lastStepAt = () => Math.max(0, ...Object.values(ST).flat().map(s => +s.at || 0));
   /* requests waiting in the queue for over 3 minutes and no step reported for 3 minutes */
@@ -1484,7 +1500,7 @@
   }
   /* TASK-027: Wrap up, then /clear. Claude reports the stages with serve_board.py wrapup (claude.json's wrapup);
      "asked" is the page's own note until Claude picks the request up. */
-  const wrapBtn = qs => claudeOn() && !/data-wrapup/.test(qs) ? `<button class="wbtn" data-wrapup title="Get ready to clear Claude's context: running tasks finish, Claude writes notes, then you type /clear">Wrap up</button>` : "";
+  const wrapBtn = () => "";   /* TASK-029: Wrap up lives next to the ctx bar now (ctxMeter), so it no longer moves */
   function wrapStrip(c, qs) {
     const w = c.wrapup, cancel = `<button class="wbtn" data-wrapcancel title="Carry on in this session instead">Cancel</button>`;
     /* BUG-017: "asked" only covers the gap until Claude answers. Forget the press once Claude reports a stage,
@@ -1505,12 +1521,11 @@
     const what = e => `${e.event} ${e.item}`;
     const lined = I.filter(i => i.h.queued && i.h.status === "planned");
     const tip = [...Q.map(e => what(e) + " (waiting for a Claude session)"), ...lined.map(i => `start ${i.h.id} (${i.h.queued})`)];
-    /* BUG-011: usage at the right: grey, amber with the reset time from 80% */
-    const u = usageNow(), uTip = u ? USE_WIN.filter(([k]) => U[k] && typeof U[k].pct === "number").map(([k, n]) => `${n} usage ${Math.round(U[k].pct)}%${+U[k].resets_at ? " · resets " + atTime(U[k].resets_at * 1000) : ""}`).join("\n") + `\nas of ${atTime(+U.at || 0)}` : "";
-    const use = u ? `<span class="use ${u.pct >= 80 ? "hi" : ""}" title="${esc(uTip)}">usage ${Math.round(u.pct)}%${u.pct >= 80 && u.reset ? " · resets " + atTime(u.reset) : ""}</span>` : "";
-    /* TASK-028: the context meter after it; "idle" is between tasks, nothing running */
+    /* TASK-029: 5h, wk and ctx bars at the right (BUG-011's usage, TASK-028's context meter); "idle" is between tasks, nothing running.
+       No Wrap up button while a wrap-up is asked or under way: the strip has Cancel then */
     const idle = !(c.state === "working" && age < 15 * 60e3) && !Object.values(c.items || {}).some(v => Date.now() - (+v.at || 0) < 15 * 60e3);
-    const qs = `<span class="sp"></span>${tip.length ? `<span class="qn" title="Queued for Claude:&#10;${esc(tip.join("\n"))}">${tip.length} queued</span>` : "queue empty"}${use}${ctxMeter(idle)}`;
+    const wrapping = !!(c.wrapup && c.wrapup.state) || !!(UI.wrapAsked && Date.now() - UI.wrapAsked < 10 * 60e3 && !(+c.wrapped_at >= UI.wrapAsked));
+    const qs = `<span class="sp"></span>${tip.length ? `<span class="qn" title="Queued for Claude:&#10;${esc(tip.join("\n"))}">${tip.length} queued</span>` : "queue empty"}${usageBars()}${ctxMeter(idle, wrapping)}`;
     const its = Object.entries(c.items || {}).filter(([, v]) => Date.now() - (+v.at || 0) < 15 * 60e3);
     const w = waitingOn(), hit = limitHit();
     if (w) return waitStrip(w, qs);
```
