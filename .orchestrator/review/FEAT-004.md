---
id: FEAT-004
branch: item/FEAT-004-work-status
base: main
made: 2026-11-30 18:25
---

## Commits
630d1be FEAT-004: live work panel, roadmap step line, How it went; progress keeps a per-task step log
b982e2d Merge main (BUG-002) into FEAT-004
53c62e5 BUG-002 verified; FEAT-004 started

## Stat
 examples/msgdef/.planner/planner.html | 61 +++++++++++++++++++++++++++++++++++++++++++++++++++++--
 skill/planner/assets/tracker.html     | 61 +++++++++++++++++++++++++++++++++++++++++++++++++++++--
 skill/planner/references/tracker.md   |  4 ++--
 skill/planner/scripts/serve_board.py  | 13 ++++++++++++
 4 files changed, 133 insertions(+), 6 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index c0752f2..08a04fb 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -158,6 +158,20 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .wp { border: 1px solid var(--accent); background: var(--accent-soft); border-radius: 12px; padding: 10px 14px; margin: 12px 0; font-size: 13.5px; }
+  .wph { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; } .wph .sp { flex: 1; } .wph small { color: var(--muted); }
+  .wdot { width: 9px; height: 9px; border-radius: 50%; background: var(--good); flex: none; animation: wpulse 1.6s infinite; display: inline-block; }
+  @keyframes wpulse { 50% { opacity: .3; } }
+  .wp.stale, .wline.stale { border-color: var(--line); } .wp.stale { background: var(--soft); } .stale .wdot { background: var(--muted); animation: none; }
+  .wnow { margin: 8px 0; padding: 8px 10px; background: var(--card); border-radius: 8px; } .wnow span { display: block; font: 700 11px var(--ui); color: var(--accent); letter-spacing: .04em; }
+  .wsteps { margin: 6px 0 2px 4px; border-left: 2px solid var(--line); padding-left: 12px; display: grid; gap: 4px; }
+  .ws { position: relative; display: flex; gap: 10px; font-size: 13px; } .ws span { flex: 1; } .ws small { color: var(--muted); white-space: nowrap; }
+  .ws i { position: absolute; left: -18px; top: 5px; width: 10px; height: 10px; border-radius: 50%; background: var(--good); }
+  .ws.cur i { background: var(--card); border: 2px solid var(--accent); } .ws.cur span { color: var(--accent); font-weight: 600; }
+  .wnb { display: flex; gap: 18px; flex-wrap: wrap; margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--line); font-size: 13px; }
+  .wnb b { font: 700 11px var(--ui); color: var(--muted); margin-right: 4px; } .wnb .bad, .wnb .bad b { color: var(--bad); }
+  .wline { display: flex; gap: 8px; align-items: center; margin: 3px 0 2px 12px; padding: 0; border: 0; background: none; color: var(--muted); font: 12.5px var(--ui); cursor: pointer; text-align: left; }
+  .wline:hover { color: var(--ink); }
   .more.ico { min-width: 0; padding-left: 9px; padding-right: 9px; } .more.stop { color: var(--bad); border-color: var(--bad); }
   .upn .mid { color: var(--good); } .upn .sp { flex: 1; }
   .qlist { margin: 10px 0 0 42px; display: grid; gap: 6px; grid-template-columns: minmax(0, 1fr); }
@@ -327,7 +341,7 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -347,6 +361,14 @@
       c = c || {}; c.__q = qsig;   /* make the strip re-render */
     }
     if (c) c.__q = qsig;
+    const spf = (await FS.list("status/steps").catch(() => [])).filter(f => f.name.endsWith(".json"));
+    const ssig = spf.map(f => f.name + ":" + f.mtime).join("|");
+    if (ssig !== load.ssig) {   /* step logs change often: read them apart from the items, and redraw for them */
+      load.ssig = ssig; ST = {};
+      for (const f of spf) { try { const d = JSON.parse(await FS.read("status/steps/" + f.name)); if (d && d.id) ST[d.id] = d.steps || []; } catch { } }
+      c = c || {};
+    }
+    if (c) c.__s = ssig;
     const cChanged = JSON.stringify(c) !== JSON.stringify(claude); claude = c;
     if (s === sig && !force) return cChanged;
     sig = s; bad = [];
@@ -598,6 +620,39 @@
           + `<span class="foot" style="margin:0">${kinds.length > 1 ? "Not ready for a fix? Claude can look first. Nothing in the code changes." : "Claude checks it again and adds what it finds."}</span>`}</div></div>`;
   }
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
+  /* FEAT-004: what Claude is doing on a task, from status/steps/<ID>.json and its ## Progress note */
+  const mins = ms => { const m = Math.max(0, Math.round(ms / 60e3)); return m < 60 ? m + " min" : Math.floor(m / 60) + " h " + (m % 60) + " min"; };
+  const hhmm = t => { const d = new Date(t); return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); };
+  function runOf(i) {   /* the current run: steps since the last "done" (a reopen or restart starts a new run) */
+    const all = ST[i.h.id] || []; let k = all.length; while (k > 0 && !all[k - 1].done) k--;
+    const cur = all.slice(k).filter(s => s.step);
+    return cur.length ? cur : (i.h.status === "doing" ? [] : all.slice(0, Math.max(0, all.length - 1)).filter(s => s.step).slice(-50));
+  }
+  const progressNote = i => { const s = sections(i.body).find(s => /^progress$/i.test(s.h)); if (!s) return {};
+    const get = k => { const m = new RegExp("^[-*]?\\s*\\**" + k + "\\**:?\\**\\s*(.+)$", "im").exec(s.text); return m ? m[1].replace(/^\*\*\s*/, "").trim() : ""; };
+    return { next: get("Next"), blocked: get("Blocked on") }; };
+  function workPanel(i) {
+    if (i.h.status !== "doing") return "";
+    const run = runOf(i), last = run[run.length - 1], now = Date.now();
+    const stale = !last || now - last.at > 15 * 60e3, pn = progressNote(i);
+    const blocked = pn.blocked && !/^(nothing|none|-|—)\.?$/i.test(pn.blocked);
+    return `<div class="wp ${stale ? "stale" : ""}"><div class="wph"><span class="wdot"></span><b>${stale ? (last ? `No update for ${mins(now - last.at)}` : "Claude hasn't reported a step yet") : "Claude is working on this"}</b><span class="sp"></span>
+        ${run.length ? `<small>started ${hhmm(run[0].at)} · ${mins(now - run[0].at)} · last update ${mins(now - last.at)} ago</small>` : ""}${stopBtn(i, "rbtn sm")}</div>
+      ${last ? `<div class="wnow"><span>Now</span>${esc(last.step)}</div>` : ""}
+      ${run.length > 1 ? `<div class="wsteps">${run.map((s, k) => `<div class="ws ${k === run.length - 1 ? "cur" : ""}"><i></i><span>${esc(s.step)}</span><small>${hhmm(s.at)} · ${k === run.length - 1 ? "now" : mins(run[k + 1].at - s.at)}</small></div>`).join("")}</div>` : ""}
+      ${pn.next || pn.blocked ? `<div class="wnb">${pn.next ? `<span><b>Next</b> ${esc(pn.next)}</span>` : ""}${pn.blocked ? `<span class="${blocked ? "bad" : ""}"><b>Blocked on</b> ${esc(pn.blocked)}</span>` : ""}</div>` : ""}</div>`;
+  }
+  function workLine(i) {
+    if (i.h.status !== "doing") return "";
+    const run = runOf(i), last = run[run.length - 1]; if (!last) return "";
+    const stale = Date.now() - last.at > 15 * 60e3;
+    return `<button class="wline ${stale ? "stale" : ""}" data-item="${esc(i.h.id)}" title="Open the task's live panel"><span class="wdot"></span>${esc(last.step)} · step ${run.length} · ${mins(Date.now() - run[0].at)}${stale ? " · no update for " + mins(Date.now() - last.at) : ""}</button>`;
+  }
+  function howItWent(i) {   /* on a finished task: the steps it took, folded */
+    const run = runOf(i); if (run.length < 2) return "";
+    const all = ST[i.h.id] || [], end = (all.filter(s => s.done).pop() || {}).at || run[run.length - 1].at;
+    return `<details class="dhist"><summary>How it went · ${run.length} steps · ${mins(end - run[0].at)}</summary><div class="wsteps">${run.map((s, k) => `<div class="ws"><i></i><span>${esc(s.step)}</span><small>${hhmm(s.at)} · ${mins((k + 1 < run.length ? run[k + 1].at : end) - s.at)}</small></div>`).join("")}</div></details>`;
+  }
   function stopBtn(i, cls) {
     if (i.h.status !== "doing") return "";
     const t = UI.stopping[i.h.id];
@@ -622,7 +677,7 @@
   }
   function roadRow(i) {
     const on = !!UI.more[i.h.id], n = levels(i.h.id).length;
-    return `<div class="rr"><div class="rrr">${itemRow(i)}${startBtn(i, "more")}<button class="more ${on ? "on" : ""}" data-more="${esc(i.h.id)}" title="More about this task">${on ? "▾ Less" : "▸ More"}${n ? " · ✦" : ""}</button></div>${on ? details(i) : ""}</div>`;
+    return `<div class="rr"><div class="rrr">${itemRow(i)}${startBtn(i, "more")}<button class="more ${on ? "on" : ""}" data-more="${esc(i.h.id)}" title="More about this task">${on ? "▾ Less" : "▸ More"}${n ? " · ✦" : ""}</button></div>${workLine(i)}${on ? details(i) : ""}</div>`;
   }
   const coming = (ms, what) => `<div class="soon"><b>Arrives in ${ms}.</b> ${what}</div>`;
 
@@ -879,6 +934,7 @@
       ${i.h.branch ? `<h4 class="ch4">What changed</h4>${changesBox(i)}` : ""}
       ${rest.length ? `<h4 class="ch4">Details</h4><div class="md">${mdLite(joinSecs(rest))}</div>` : ""}
       <details class="dhist"><summary>Fields</summary><div class="kv">${Object.keys(i.h).filter(k => !["id", "title", "seed"].includes(k) && !SUGGEST.includes(k)).map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div></details>
+      ${howItWent(i)}
       ${hist ? `<details class="dhist"><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}`;
   }
   function itemPage(id) {
@@ -889,6 +945,7 @@
       <div class="ipage"><div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2><span class="st ${esc(i.h.status)}">${esc(i.h.status === "done" ? "review" : i.h.status)}</span>
         ${UI.editing === i.h.id ? "" : startBtn(i, "more") + `<button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>`}</div>
         ${UI.editing === i.h.id ? editForm(i, false) : i.h.status === "done" ? "" : `<div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div>`}
+        ${workPanel(i)}
         ${dropExcerpt(i)}
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
         ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index c0752f2..08a04fb 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -158,6 +158,20 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .wp { border: 1px solid var(--accent); background: var(--accent-soft); border-radius: 12px; padding: 10px 14px; margin: 12px 0; font-size: 13.5px; }
+  .wph { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; } .wph .sp { flex: 1; } .wph small { color: var(--muted); }
+  .wdot { width: 9px; height: 9px; border-radius: 50%; background: var(--good); flex: none; animation: wpulse 1.6s infinite; display: inline-block; }
+  @keyframes wpulse { 50% { opacity: .3; } }
+  .wp.stale, .wline.stale { border-color: var(--line); } .wp.stale { background: var(--soft); } .stale .wdot { background: var(--muted); animation: none; }
+  .wnow { margin: 8px 0; padding: 8px 10px; background: var(--card); border-radius: 8px; } .wnow span { display: block; font: 700 11px var(--ui); color: var(--accent); letter-spacing: .04em; }
+  .wsteps { margin: 6px 0 2px 4px; border-left: 2px solid var(--line); padding-left: 12px; display: grid; gap: 4px; }
+  .ws { position: relative; display: flex; gap: 10px; font-size: 13px; } .ws span { flex: 1; } .ws small { color: var(--muted); white-space: nowrap; }
+  .ws i { position: absolute; left: -18px; top: 5px; width: 10px; height: 10px; border-radius: 50%; background: var(--good); }
+  .ws.cur i { background: var(--card); border: 2px solid var(--accent); } .ws.cur span { color: var(--accent); font-weight: 600; }
+  .wnb { display: flex; gap: 18px; flex-wrap: wrap; margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--line); font-size: 13px; }
+  .wnb b { font: 700 11px var(--ui); color: var(--muted); margin-right: 4px; } .wnb .bad, .wnb .bad b { color: var(--bad); }
+  .wline { display: flex; gap: 8px; align-items: center; margin: 3px 0 2px 12px; padding: 0; border: 0; background: none; color: var(--muted); font: 12.5px var(--ui); cursor: pointer; text-align: left; }
+  .wline:hover { color: var(--ink); }
   .more.ico { min-width: 0; padding-left: 9px; padding-right: 9px; } .more.stop { color: var(--bad); border-color: var(--bad); }
   .upn .mid { color: var(--good); } .upn .sp { flex: 1; }
   .qlist { margin: 10px 0 0 42px; display: grid; gap: 6px; grid-template-columns: minmax(0, 1fr); }
@@ -327,7 +341,7 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -347,6 +361,14 @@
       c = c || {}; c.__q = qsig;   /* make the strip re-render */
     }
     if (c) c.__q = qsig;
+    const spf = (await FS.list("status/steps").catch(() => [])).filter(f => f.name.endsWith(".json"));
+    const ssig = spf.map(f => f.name + ":" + f.mtime).join("|");
+    if (ssig !== load.ssig) {   /* step logs change often: read them apart from the items, and redraw for them */
+      load.ssig = ssig; ST = {};
+      for (const f of spf) { try { const d = JSON.parse(await FS.read("status/steps/" + f.name)); if (d && d.id) ST[d.id] = d.steps || []; } catch { } }
+      c = c || {};
+    }
+    if (c) c.__s = ssig;
     const cChanged = JSON.stringify(c) !== JSON.stringify(claude); claude = c;
     if (s === sig && !force) return cChanged;
     sig = s; bad = [];
@@ -598,6 +620,39 @@
           + `<span class="foot" style="margin:0">${kinds.length > 1 ? "Not ready for a fix? Claude can look first. Nothing in the code changes." : "Claude checks it again and adds what it finds."}</span>`}</div></div>`;
   }
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
+  /* FEAT-004: what Claude is doing on a task, from status/steps/<ID>.json and its ## Progress note */
+  const mins = ms => { const m = Math.max(0, Math.round(ms / 60e3)); return m < 60 ? m + " min" : Math.floor(m / 60) + " h " + (m % 60) + " min"; };
+  const hhmm = t => { const d = new Date(t); return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); };
+  function runOf(i) {   /* the current run: steps since the last "done" (a reopen or restart starts a new run) */
+    const all = ST[i.h.id] || []; let k = all.length; while (k > 0 && !all[k - 1].done) k--;
+    const cur = all.slice(k).filter(s => s.step);
+    return cur.length ? cur : (i.h.status === "doing" ? [] : all.slice(0, Math.max(0, all.length - 1)).filter(s => s.step).slice(-50));
+  }
+  const progressNote = i => { const s = sections(i.body).find(s => /^progress$/i.test(s.h)); if (!s) return {};
+    const get = k => { const m = new RegExp("^[-*]?\\s*\\**" + k + "\\**:?\\**\\s*(.+)$", "im").exec(s.text); return m ? m[1].replace(/^\*\*\s*/, "").trim() : ""; };
+    return { next: get("Next"), blocked: get("Blocked on") }; };
+  function workPanel(i) {
+    if (i.h.status !== "doing") return "";
+    const run = runOf(i), last = run[run.length - 1], now = Date.now();
+    const stale = !last || now - last.at > 15 * 60e3, pn = progressNote(i);
+    const blocked = pn.blocked && !/^(nothing|none|-|—)\.?$/i.test(pn.blocked);
+    return `<div class="wp ${stale ? "stale" : ""}"><div class="wph"><span class="wdot"></span><b>${stale ? (last ? `No update for ${mins(now - last.at)}` : "Claude hasn't reported a step yet") : "Claude is working on this"}</b><span class="sp"></span>
+        ${run.length ? `<small>started ${hhmm(run[0].at)} · ${mins(now - run[0].at)} · last update ${mins(now - last.at)} ago</small>` : ""}${stopBtn(i, "rbtn sm")}</div>
+      ${last ? `<div class="wnow"><span>Now</span>${esc(last.step)}</div>` : ""}
+      ${run.length > 1 ? `<div class="wsteps">${run.map((s, k) => `<div class="ws ${k === run.length - 1 ? "cur" : ""}"><i></i><span>${esc(s.step)}</span><small>${hhmm(s.at)} · ${k === run.length - 1 ? "now" : mins(run[k + 1].at - s.at)}</small></div>`).join("")}</div>` : ""}
+      ${pn.next || pn.blocked ? `<div class="wnb">${pn.next ? `<span><b>Next</b> ${esc(pn.next)}</span>` : ""}${pn.blocked ? `<span class="${blocked ? "bad" : ""}"><b>Blocked on</b> ${esc(pn.blocked)}</span>` : ""}</div>` : ""}</div>`;
+  }
+  function workLine(i) {
+    if (i.h.status !== "doing") return "";
+    const run = runOf(i), last = run[run.length - 1]; if (!last) return "";
+    const stale = Date.now() - last.at > 15 * 60e3;
+    return `<button class="wline ${stale ? "stale" : ""}" data-item="${esc(i.h.id)}" title="Open the task's live panel"><span class="wdot"></span>${esc(last.step)} · step ${run.length} · ${mins(Date.now() - run[0].at)}${stale ? " · no update for " + mins(Date.now() - last.at) : ""}</button>`;
+  }
+  function howItWent(i) {   /* on a finished task: the steps it took, folded */
+    const run = runOf(i); if (run.length < 2) return "";
+    const all = ST[i.h.id] || [], end = (all.filter(s => s.done).pop() || {}).at || run[run.length - 1].at;
+    return `<details class="dhist"><summary>How it went · ${run.length} steps · ${mins(end - run[0].at)}</summary><div class="wsteps">${run.map((s, k) => `<div class="ws"><i></i><span>${esc(s.step)}</span><small>${hhmm(s.at)} · ${mins((k + 1 < run.length ? run[k + 1].at : end) - s.at)}</small></div>`).join("")}</div></details>`;
+  }
   function stopBtn(i, cls) {
     if (i.h.status !== "doing") return "";
     const t = UI.stopping[i.h.id];
@@ -622,7 +677,7 @@
   }
   function roadRow(i) {
     const on = !!UI.more[i.h.id], n = levels(i.h.id).length;
-    return `<div class="rr"><div class="rrr">${itemRow(i)}${startBtn(i, "more")}<button class="more ${on ? "on" : ""}" data-more="${esc(i.h.id)}" title="More about this task">${on ? "▾ Less" : "▸ More"}${n ? " · ✦" : ""}</button></div>${on ? details(i) : ""}</div>`;
+    return `<div class="rr"><div class="rrr">${itemRow(i)}${startBtn(i, "more")}<button class="more ${on ? "on" : ""}" data-more="${esc(i.h.id)}" title="More about this task">${on ? "▾ Less" : "▸ More"}${n ? " · ✦" : ""}</button></div>${workLine(i)}${on ? details(i) : ""}</div>`;
   }
   const coming = (ms, what) => `<div class="soon"><b>Arrives in ${ms}.</b> ${what}</div>`;
 
@@ -879,6 +934,7 @@
       ${i.h.branch ? `<h4 class="ch4">What changed</h4>${changesBox(i)}` : ""}
       ${rest.length ? `<h4 class="ch4">Details</h4><div class="md">${mdLite(joinSecs(rest))}</div>` : ""}
       <details class="dhist"><summary>Fields</summary><div class="kv">${Object.keys(i.h).filter(k => !["id", "title", "seed"].includes(k) && !SUGGEST.includes(k)).map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div></details>
+      ${howItWent(i)}
       ${hist ? `<details class="dhist"><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}`;
   }
   function itemPage(id) {
@@ -889,6 +945,7 @@
       <div class="ipage"><div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2><span class="st ${esc(i.h.status)}">${esc(i.h.status === "done" ? "review" : i.h.status)}</span>
         ${UI.editing === i.h.id ? "" : startBtn(i, "more") + `<button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>`}</div>
         ${UI.editing === i.h.id ? editForm(i, false) : i.h.status === "done" ? "" : `<div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div>`}
+        ${workPanel(i)}
         ${dropExcerpt(i)}
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
         ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index ae37505..03af6d0 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -122,8 +122,8 @@ after handling every event**, or the page shows Claude as not connected.
 1. If `note` says `queue after X` (the page has set `queued: after X` on the item), Claude is still busy with X. Leave it planned, and start it **as soon as X is done** (waiting for review), without waiting for the user's verify. If X is merged by then, branch from `main`; if not, stack it on X (below). When you start it, delete the `queued:` field.
 2. Run `git status`. With uncommitted changes, don't branch or stash: ask in the item's chat (`chat/<ID>.md`) what to do with them, and stop.
 3. `git switch -c item/<ID>-<short-slug>` from `main`, or from X's branch when stacking. Set `status: doing` and `branch:` in the header (plus `base: <X's branch>` when stacking), and add a history line.
-4. Keep a `## Progress` section on the item as you go: **Now**, **Next** and **Blocked on**, a line each. A new session reads it to pick up where you stopped.
-5. Report each step with `serve_board.py progress` (below), so the strip shows `Claude · <ID> · <step>`.
+4. Keep a `## Progress` section on the item as you go: `- **Now:** …`, `- **Next:** …` and `- **Blocked on:** …` (write "nothing" when it isn't blocked), a line each. A new session reads it to pick up where you stopped, and the task's live panel shows Next and Blocked on from it.
+5. Report each step with `serve_board.py progress --item <ID> --step "…"` (below), so the strip shows `Claude · <ID> · <step>`. Every step is also kept in `status/steps/<ID>.json`: the task page's live panel shows them as a timeline with times, the roadmap shows the current one under the task, and a finished task keeps them as "How it went". So report each real step (a few words, the way you'd tell the user), and end with `--done`. After 15 minutes without a step the panel turns grey ("no update").
 6. When it's finished: commit on the branch, set `status: done`, replace `## Progress` with:
    - `## Summary`: 2–4 bullets in plain words: what changed for the user and why. The item page shows it first.
    - `## Evidence`: one `- ` bullet per claim the user can check on its own (a test run and its result, a
diff --git a/skill/planner/scripts/serve_board.py b/skill/planner/scripts/serve_board.py
index 7b0ae6b..430bce6 100644
--- a/skill/planner/scripts/serve_board.py
+++ b/skill/planner/scripts/serve_board.py
@@ -363,6 +363,19 @@ def main():
             pass
         now = int(time.time() * 1000)
         its = {k: v for k, v in (st.get("items") or {}).items() if now - int(v.get("at", 0)) < 15 * 60e3}
+        if args.item:  # FEAT-004: keep the steps with the task, for its live panel and afterwards
+            sp = os.path.join(pl, "status", "steps", re.sub(r"[^A-Za-z0-9_-]", "_", args.item) + ".json")
+            os.makedirs(os.path.dirname(sp), exist_ok=True)
+            try:
+                with open(sp, encoding="utf-8") as fh:
+                    log = json.load(fh)
+            except Exception:
+                log = {"id": args.item, "steps": []}
+            if args.done:
+                log["steps"].append({"done": True, "at": now})
+            elif args.step and not (log["steps"] and log["steps"][-1].get("step") == args.step and not log["steps"][-1].get("done")):
+                log["steps"].append({"step": args.step, "at": now})
+            write_atomic(sp, json.dumps(log, indent=1, ensure_ascii=False))
         if args.done:
             its.pop(args.item or st.get("item") or "", None)
             if args.item is None:
```
