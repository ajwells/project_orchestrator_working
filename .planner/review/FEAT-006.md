---
id: FEAT-006
branch: item/FEAT-006-screenshots
base: main
made: 2026-11-30 18:54
---

## Commits
df8f55b FEAT-006: screenshots saved per task (serve_board.py shot), shown live in the panel and inline in Evidence
e08efb4 BUG-006 done in parallel (433aaa0); BUG-007 evidence; BUG-008 and FEAT-007 proposals; FEAT-007 triage
05171c7 BUG-003 merged; BUG-007 triage
5ca39c5 Merge main (BUG-003) into FEAT-006
6fcaad1 BUG-003 done in parallel (4d7ecb8) and verified; FEAT-006 started

## Stat
 .gitignore                            |  3 +++
 examples/msgdef/.planner/planner.html | 32 +++++++++++++++++++++++++++++---
 skill/planner/assets/tracker.html     | 32 +++++++++++++++++++++++++++++---
 skill/planner/references/tracker.md   |  5 +++++
 skill/planner/scripts/serve_board.py  | 44 +++++++++++++++++++++++++++++++++++++++++++-
 5 files changed, 109 insertions(+), 7 deletions(-)

## Diff
```diff
diff --git a/.gitignore b/.gitignore
index 295e402..aab380d 100644
--- a/.gitignore
+++ b/.gitignore
@@ -6,3 +6,6 @@ __pycache__/
 .tmpfb/
 *.tmp
 .claude/settings.local.json
+
+# screenshots Claude saves while checking work (FEAT-006); big, and only needed while reviewing
+.planner/shots/
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 0875311..946ae16 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -158,6 +158,11 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .shots { display: flex; gap: 8px; flex-wrap: wrap; margin: 5px 0 3px; } .shotw { display: inline-flex; flex-direction: column; max-width: 190px; }
+  a.shot { display: inline-block; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: var(--card); line-height: 0; cursor: zoom-in; }
+  a.shot img { max-width: 180px; max-height: 120px; display: block; } .md a.shot img { max-width: min(100%, 640px); max-height: 420px; }
+  a.shot.missing { padding: 8px; line-height: 1.2; font-size: 12px; color: var(--muted); } a.shot.missing::after { content: "screenshot not found"; }
+  .shotcap { font-size: 11.5px; color: var(--muted); margin-top: 2px; line-height: 1.3; } .md .shotcap { display: block; }
   .wp { border: 1px solid var(--accent); background: var(--accent-soft); border-radius: 12px; padding: 10px 14px; margin: 12px 0; font-size: 13.5px; }
   .wph { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; } .wph .sp { flex: 1; } .wph small { color: var(--muted); }
   .wdot { width: 9px; height: 9px; border-radius: 50%; background: var(--good); flex: none; animation: wpulse 1.6s infinite; display: inline-block; }
@@ -313,6 +318,7 @@
     kind: "server",
     async list(dir) { const r = await fetch("/__fs/list?dir=" + encodeURIComponent(dir)); return r.ok ? (await r.json()).files : []; },
     async read(p) { const r = await fetch("/__fs/read?path=" + encodeURIComponent(p)); return r.ok ? (await r.json()).text : null; },
+    async url(p) { return "/__fs/raw?path=" + encodeURIComponent(p); },
     async write(p, text) {
       const r = await fetch("/__fs/write", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ path: p, text }) });
       if (!r.ok) throw new Error("the server refused to write " + p);
@@ -332,6 +338,7 @@
         } catch { return []; }
       },
       async read(p) { try { const [d, n] = split(p); return await (await (await (await dir(d, false)).getFileHandle(n)).getFile()).text(); } catch { return null; } },
+      async url(p) { try { const [d, n] = split(p); return URL.createObjectURL(await (await (await dir(d, false)).getFileHandle(n)).getFile()); } catch { return null; } },
       async write(p, text) { const [d, n] = split(p); const fh = await (await dir(d, true)).getFileHandle(n, { create: true }); const w = await fh.createWritable(); await w.write(text); await w.close(); }
     };
   }
@@ -638,6 +645,23 @@
   const progressNote = i => { const s = sections(i.body).find(s => /^progress$/i.test(s.h)); if (!s) return {};
     const get = k => { const m = new RegExp("^[-*]?\\s*\\**" + k + "\\**:?\\**\\s*(.+)$", "im").exec(s.text); return m ? m[1].replace(/^\*\*\s*/, "").trim() : ""; };
     return { next: get("Next"), blocked: get("Blocked on") }; };
+  /* FEAT-006: screenshots. <img data-shot> gets its src after render (folder mode needs a blob URL) */
+  const SHOTURL = {};
+  const shotHtml = (p, cap) => `<a class="shot" data-shotlink="${esc(p)}" target="_blank" rel="noopener" title="${esc(cap || "screenshot")} (opens full size)"><img data-shot="${esc(p)}" alt="${esc(cap || "screenshot")}"></a>${cap ? `<span class="shotcap">${esc(cap)}</span>` : ""}`;
+  function hydrateShots() {
+    document.querySelectorAll("img[data-shot]").forEach(async img => {
+      const p = img.dataset.shot;
+      if (!(p in SHOTURL)) { SHOTURL[p] = null; SHOTURL[p] = FS && FS.url ? await FS.url(p) : null; }
+      const u = SHOTURL[p] || (await new Promise(r => setTimeout(() => r(SHOTURL[p]), 300)));
+      if (u) { img.src = u; const a = img.closest("[data-shotlink]"); if (a) a.href = u; } else img.closest(".shot").classList.add("missing");
+    });
+  }
+  const shotsFor = (i, run) => {   /* shots taken during each step of the run: [stepIndex] -> [{shot, caption}] */
+    const all = ST[i.h.id] || [], out = run.map(() => []);
+    for (const s of all.filter(s => s.shot)) { let k = -1; run.forEach((r, j) => { if (r.at <= s.at) k = j; }); if (k >= 0) out[k].push(s); }
+    return out;
+  };
+  const shotRow = list => list.length ? `<div class="shots">${list.map(s => `<span class="shotw">${shotHtml(s.shot, s.caption)}</span>`).join("")}</div>` : "";
   function workPanel(i) {
     if (i.h.status !== "doing") return "";
     const run = runOf(i), last = run[run.length - 1], now = Date.now();
@@ -646,7 +670,7 @@
     return `<div class="wp ${stale ? "stale" : ""}"><div class="wph"><span class="wdot"></span><b>${stale ? (last ? `No update for ${mins(now - last.at)}` : "Claude hasn't reported a step yet") : "Claude is working on this"}</b><span class="sp"></span>
         ${run.length ? `<small>started ${hhmm(run[0].at)} · ${mins(now - run[0].at)} · last update ${mins(now - last.at)} ago</small>` : ""}${stopBtn(i, "rbtn sm")}</div>
       ${last ? `<div class="wnow"><span>Now</span>${esc(last.step)}</div>` : ""}
-      ${run.length > 1 ? `<div class="wsteps">${run.map((s, k) => `<div class="ws ${k === run.length - 1 ? "cur" : ""}"><i></i><span>${esc(s.step)}</span><small>${hhmm(s.at)} · ${k === run.length - 1 ? "now" : mins(run[k + 1].at - s.at)}</small></div>`).join("")}</div>` : ""}
+      ${run.length > 1 || shotsFor(i, run).some(l => l.length) ? `<div class="wsteps">${(sh => run.map((s, k) => `<div class="ws ${k === run.length - 1 ? "cur" : ""}"><i></i><span>${esc(s.step)}${shotRow(sh[k])}</span><small>${hhmm(s.at)} · ${k === run.length - 1 ? "now" : mins(run[k + 1].at - s.at)}</small></div>`).join(""))(shotsFor(i, run))}</div>` : ""}
       ${pn.next || pn.blocked ? `<div class="wnb">${pn.next ? `<span><b>Next</b> ${esc(pn.next)}</span>` : ""}${pn.blocked ? `<span class="${blocked ? "bad" : ""}"><b>Blocked on</b> ${esc(pn.blocked)}</span>` : ""}</div>` : ""}</div>`;
   }
   function workLine(i) {
@@ -658,7 +682,8 @@
   function howItWent(i) {   /* on a finished task: the steps it took, folded */
     const run = runOf(i); if (run.length < 2) return "";
     const all = ST[i.h.id] || [], end = (all.filter(s => s.done).pop() || {}).at || run[run.length - 1].at;
-    return `<details class="dhist"><summary>How it went · ${run.length} steps · ${mins(end - run[0].at)}</summary><div class="wsteps">${run.map((s, k) => `<div class="ws"><i></i><span>${esc(s.step)}</span><small>${hhmm(s.at)} · ${mins((k + 1 < run.length ? run[k + 1].at : end) - s.at)}</small></div>`).join("")}</div></details>`;
+    const sh = shotsFor(i, run), n = sh.reduce((a, l) => a + l.length, 0);
+    return `<details class="dhist"><summary>How it went · ${run.length} steps · ${mins(end - run[0].at)}${n ? ` · ${n} screenshot${n > 1 ? "s" : ""}` : ""}</summary><div class="wsteps">${run.map((s, k) => `<div class="ws"><i></i><span>${esc(s.step)}${shotRow(sh[k])}</span><small>${hhmm(s.at)} · ${mins((k + 1 < run.length ? run[k + 1].at : end) - s.at)}</small></div>`).join("")}</div></details>`;
   }
   function stopBtn(i, cls) {
     if (i.h.status !== "doing") return "";
@@ -833,7 +858,7 @@
     const cells = l => l.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
     const tableHtml = rows => { const r = rows.filter(l => !/^\s*\|[\s:|-]+\|\s*$/.test(l)).map(cells), [h, ...b] = r;
       return `<div class="tw"><table class="mdt"><tr>${h.map(c => `<th>${inl(c)}</th>`).join("")}</tr>${b.map(row => `<tr>${row.map(c => `<td>${inl(c)}</td>`).join("")}</tr>`).join("")}</table></div>`; };
-    const inl = s => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>");
+    const inl = s => esc(s).replace(/!\[([^\]]*)\]\((shots\/[^)\s]+\.(?:png|jpe?g))\)/gi, (m, cap, p) => shotHtml(p, cap)).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>");
     let code = null, fence = "";  /* any other fenced block: shown as plain text, escaped */
     for (const raw of String(body).split(/\r?\n/)) {
       if (code) { if (raw.trim() === fence) { out.push(`<pre class="code">${esc(code.join("\n"))}</pre>`); code = null; } else code.push(raw); continue; }
@@ -1037,6 +1062,7 @@
     if (ch) { if (chDraft) { ch.value = chDraft; grow(ch); } if (chFocus) { ch.focus(); ch.setSelectionRange(ch.value.length, ch.value.length); } }
     if (scPage === (UI.item || UI.tab + "/" + UI.view)) for (const [k, n, top] of scOld) { const el = app.getElementsByClassName(k)[n]; if (el) el.scrollTop = top; }
     const msNew = app.querySelector(".msgs"); if (msNew && msAtEnd) msNew.scrollTop = msNew.scrollHeight;
+    hydrateShots();
     const t = document.getElementById("qat");
     if (t) { t.value = draft; document.getElementById("qatype").value = qtype; if (focus) { t.focus(); t.setSelectionRange(t.value.length, t.value.length); } }
   }
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 0875311..946ae16 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -158,6 +158,11 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .shots { display: flex; gap: 8px; flex-wrap: wrap; margin: 5px 0 3px; } .shotw { display: inline-flex; flex-direction: column; max-width: 190px; }
+  a.shot { display: inline-block; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: var(--card); line-height: 0; cursor: zoom-in; }
+  a.shot img { max-width: 180px; max-height: 120px; display: block; } .md a.shot img { max-width: min(100%, 640px); max-height: 420px; }
+  a.shot.missing { padding: 8px; line-height: 1.2; font-size: 12px; color: var(--muted); } a.shot.missing::after { content: "screenshot not found"; }
+  .shotcap { font-size: 11.5px; color: var(--muted); margin-top: 2px; line-height: 1.3; } .md .shotcap { display: block; }
   .wp { border: 1px solid var(--accent); background: var(--accent-soft); border-radius: 12px; padding: 10px 14px; margin: 12px 0; font-size: 13.5px; }
   .wph { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; } .wph .sp { flex: 1; } .wph small { color: var(--muted); }
   .wdot { width: 9px; height: 9px; border-radius: 50%; background: var(--good); flex: none; animation: wpulse 1.6s infinite; display: inline-block; }
@@ -313,6 +318,7 @@
     kind: "server",
     async list(dir) { const r = await fetch("/__fs/list?dir=" + encodeURIComponent(dir)); return r.ok ? (await r.json()).files : []; },
     async read(p) { const r = await fetch("/__fs/read?path=" + encodeURIComponent(p)); return r.ok ? (await r.json()).text : null; },
+    async url(p) { return "/__fs/raw?path=" + encodeURIComponent(p); },
     async write(p, text) {
       const r = await fetch("/__fs/write", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ path: p, text }) });
       if (!r.ok) throw new Error("the server refused to write " + p);
@@ -332,6 +338,7 @@
         } catch { return []; }
       },
       async read(p) { try { const [d, n] = split(p); return await (await (await (await dir(d, false)).getFileHandle(n)).getFile()).text(); } catch { return null; } },
+      async url(p) { try { const [d, n] = split(p); return URL.createObjectURL(await (await (await dir(d, false)).getFileHandle(n)).getFile()); } catch { return null; } },
       async write(p, text) { const [d, n] = split(p); const fh = await (await dir(d, true)).getFileHandle(n, { create: true }); const w = await fh.createWritable(); await w.write(text); await w.close(); }
     };
   }
@@ -638,6 +645,23 @@
   const progressNote = i => { const s = sections(i.body).find(s => /^progress$/i.test(s.h)); if (!s) return {};
     const get = k => { const m = new RegExp("^[-*]?\\s*\\**" + k + "\\**:?\\**\\s*(.+)$", "im").exec(s.text); return m ? m[1].replace(/^\*\*\s*/, "").trim() : ""; };
     return { next: get("Next"), blocked: get("Blocked on") }; };
+  /* FEAT-006: screenshots. <img data-shot> gets its src after render (folder mode needs a blob URL) */
+  const SHOTURL = {};
+  const shotHtml = (p, cap) => `<a class="shot" data-shotlink="${esc(p)}" target="_blank" rel="noopener" title="${esc(cap || "screenshot")} (opens full size)"><img data-shot="${esc(p)}" alt="${esc(cap || "screenshot")}"></a>${cap ? `<span class="shotcap">${esc(cap)}</span>` : ""}`;
+  function hydrateShots() {
+    document.querySelectorAll("img[data-shot]").forEach(async img => {
+      const p = img.dataset.shot;
+      if (!(p in SHOTURL)) { SHOTURL[p] = null; SHOTURL[p] = FS && FS.url ? await FS.url(p) : null; }
+      const u = SHOTURL[p] || (await new Promise(r => setTimeout(() => r(SHOTURL[p]), 300)));
+      if (u) { img.src = u; const a = img.closest("[data-shotlink]"); if (a) a.href = u; } else img.closest(".shot").classList.add("missing");
+    });
+  }
+  const shotsFor = (i, run) => {   /* shots taken during each step of the run: [stepIndex] -> [{shot, caption}] */
+    const all = ST[i.h.id] || [], out = run.map(() => []);
+    for (const s of all.filter(s => s.shot)) { let k = -1; run.forEach((r, j) => { if (r.at <= s.at) k = j; }); if (k >= 0) out[k].push(s); }
+    return out;
+  };
+  const shotRow = list => list.length ? `<div class="shots">${list.map(s => `<span class="shotw">${shotHtml(s.shot, s.caption)}</span>`).join("")}</div>` : "";
   function workPanel(i) {
     if (i.h.status !== "doing") return "";
     const run = runOf(i), last = run[run.length - 1], now = Date.now();
@@ -646,7 +670,7 @@
     return `<div class="wp ${stale ? "stale" : ""}"><div class="wph"><span class="wdot"></span><b>${stale ? (last ? `No update for ${mins(now - last.at)}` : "Claude hasn't reported a step yet") : "Claude is working on this"}</b><span class="sp"></span>
         ${run.length ? `<small>started ${hhmm(run[0].at)} · ${mins(now - run[0].at)} · last update ${mins(now - last.at)} ago</small>` : ""}${stopBtn(i, "rbtn sm")}</div>
       ${last ? `<div class="wnow"><span>Now</span>${esc(last.step)}</div>` : ""}
-      ${run.length > 1 ? `<div class="wsteps">${run.map((s, k) => `<div class="ws ${k === run.length - 1 ? "cur" : ""}"><i></i><span>${esc(s.step)}</span><small>${hhmm(s.at)} · ${k === run.length - 1 ? "now" : mins(run[k + 1].at - s.at)}</small></div>`).join("")}</div>` : ""}
+      ${run.length > 1 || shotsFor(i, run).some(l => l.length) ? `<div class="wsteps">${(sh => run.map((s, k) => `<div class="ws ${k === run.length - 1 ? "cur" : ""}"><i></i><span>${esc(s.step)}${shotRow(sh[k])}</span><small>${hhmm(s.at)} · ${k === run.length - 1 ? "now" : mins(run[k + 1].at - s.at)}</small></div>`).join(""))(shotsFor(i, run))}</div>` : ""}
       ${pn.next || pn.blocked ? `<div class="wnb">${pn.next ? `<span><b>Next</b> ${esc(pn.next)}</span>` : ""}${pn.blocked ? `<span class="${blocked ? "bad" : ""}"><b>Blocked on</b> ${esc(pn.blocked)}</span>` : ""}</div>` : ""}</div>`;
   }
   function workLine(i) {
@@ -658,7 +682,8 @@
   function howItWent(i) {   /* on a finished task: the steps it took, folded */
     const run = runOf(i); if (run.length < 2) return "";
     const all = ST[i.h.id] || [], end = (all.filter(s => s.done).pop() || {}).at || run[run.length - 1].at;
-    return `<details class="dhist"><summary>How it went · ${run.length} steps · ${mins(end - run[0].at)}</summary><div class="wsteps">${run.map((s, k) => `<div class="ws"><i></i><span>${esc(s.step)}</span><small>${hhmm(s.at)} · ${mins((k + 1 < run.length ? run[k + 1].at : end) - s.at)}</small></div>`).join("")}</div></details>`;
+    const sh = shotsFor(i, run), n = sh.reduce((a, l) => a + l.length, 0);
+    return `<details class="dhist"><summary>How it went · ${run.length} steps · ${mins(end - run[0].at)}${n ? ` · ${n} screenshot${n > 1 ? "s" : ""}` : ""}</summary><div class="wsteps">${run.map((s, k) => `<div class="ws"><i></i><span>${esc(s.step)}${shotRow(sh[k])}</span><small>${hhmm(s.at)} · ${mins((k + 1 < run.length ? run[k + 1].at : end) - s.at)}</small></div>`).join("")}</div></details>`;
   }
   function stopBtn(i, cls) {
     if (i.h.status !== "doing") return "";
@@ -833,7 +858,7 @@
     const cells = l => l.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
     const tableHtml = rows => { const r = rows.filter(l => !/^\s*\|[\s:|-]+\|\s*$/.test(l)).map(cells), [h, ...b] = r;
       return `<div class="tw"><table class="mdt"><tr>${h.map(c => `<th>${inl(c)}</th>`).join("")}</tr>${b.map(row => `<tr>${row.map(c => `<td>${inl(c)}</td>`).join("")}</tr>`).join("")}</table></div>`; };
-    const inl = s => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>");
+    const inl = s => esc(s).replace(/!\[([^\]]*)\]\((shots\/[^)\s]+\.(?:png|jpe?g))\)/gi, (m, cap, p) => shotHtml(p, cap)).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>");
     let code = null, fence = "";  /* any other fenced block: shown as plain text, escaped */
     for (const raw of String(body).split(/\r?\n/)) {
       if (code) { if (raw.trim() === fence) { out.push(`<pre class="code">${esc(code.join("\n"))}</pre>`); code = null; } else code.push(raw); continue; }
@@ -1037,6 +1062,7 @@
     if (ch) { if (chDraft) { ch.value = chDraft; grow(ch); } if (chFocus) { ch.focus(); ch.setSelectionRange(ch.value.length, ch.value.length); } }
     if (scPage === (UI.item || UI.tab + "/" + UI.view)) for (const [k, n, top] of scOld) { const el = app.getElementsByClassName(k)[n]; if (el) el.scrollTop = top; }
     const msNew = app.querySelector(".msgs"); if (msNew && msAtEnd) msNew.scrollTop = msNew.scrollHeight;
+    hydrateShots();
     const t = document.getElementById("qat");
     if (t) { t.value = draft; document.getElementById("qatype").value = qtype; if (focus) { t.focus(); t.setSelectionRange(t.value.length, t.value.length); } }
   }
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 9c54453..af6ee05 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -124,6 +124,11 @@ after handling every event**, or the page shows Claude as not connected.
 3. `git switch -c item/<ID>-<short-slug>` from `main`, or from X's branch when stacking. Set `status: doing` and `branch:` in the header (plus `base: <X's branch>` when stacking), and add a history line.
 4. Keep a `## Progress` section on the item as you go: `- **Now:** …`, `- **Next:** …` and `- **Blocked on:** …` (write "nothing" when it isn't blocked), a line each. A new session reads it to pick up where you stopped, and the task's live panel shows Next and Blocked on from it.
 5. Report each step with `serve_board.py progress --item <ID> --step "…"` (below), so the strip shows `Claude · <ID> · <step>`. Every step is also kept in `status/steps/<ID>.json`: the task page's live panel shows them as a timeline with times, the roadmap shows the current one under the task, and a finished task keeps them as "How it went". So report each real step (a few words, the way you'd tell the user), and end with `--done`. After 15 minutes without a step the panel turns grey ("no update").
+   **Screenshots you check** (headless renders of a page, a plot, a UI): save each one into the task with
+   `serve_board.py shot --planner .planner --item <ID> --file x.png --caption "what this shows"`. It's copied to
+   `.planner/shots/<ID>/` (git-ignored) and appears in the live panel under the step you were on, so the user sees
+   the check as it happens. In `## Evidence`, put the picture right in the point it proves, on its own indented
+   line: `  ![caption](shots/<ID>/<file>.png)` (the path `shot` printed). The review then shows it inline.
 6. When it's finished: commit on the branch, set `status: done`, replace `## Progress` with:
    - `## Summary`: 2–4 bullets in plain words: what changed for the user and why. The item page shows it first.
    - `## Evidence`: one `- ` bullet per claim the user can check on its own (a test run and its result, a
diff --git a/skill/planner/scripts/serve_board.py b/skill/planner/scripts/serve_board.py
index 430bce6..a25cae4 100644
--- a/skill/planner/scripts/serve_board.py
+++ b/skill/planner/scripts/serve_board.py
@@ -59,6 +59,7 @@ MAX_BODY = 5 * 1024 * 1024
 SAFE = re.compile(r"[^A-Za-z0-9_.-]")
 PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "tracker.html")
 FS_EXT = (".md", ".json")  # the only files the page may list, read or write inside .planner
+IMG_EXT = (".png", ".jpg", ".jpeg")  # FEAT-006: screenshots in .planner/shots/ (listed and read, never written by the page)
 
 
 def stamp():
@@ -152,8 +153,21 @@ def serve(args):
                 if not d or not os.path.isdir(d):
                     return self._json(200, {"files": []})
                 files = [{"name": n, "mtime": int(os.path.getmtime(os.path.join(d, n)) * 1000)}
-                         for n in sorted(os.listdir(d)) if n.endswith(FS_EXT) and os.path.isfile(os.path.join(d, n))]
+                         for n in sorted(os.listdir(d)) if (n.endswith(FS_EXT) or (n.lower().endswith(IMG_EXT) and os.path.relpath(d, planner).replace("\\", "/").startswith("shots"))) and os.path.isfile(os.path.join(d, n))]
                 return self._json(200, {"files": files})
+            if u.path == "/__fs/raw":   # FEAT-006: screenshots, read-only, only from .planner/shots/
+                rel = (q.get("path") or [""])[0]
+                p = self._fs_path(rel)
+                if not p or not rel.replace("\\", "/").startswith("shots/") or not rel.lower().endswith(IMG_EXT) or not os.path.isfile(p):
+                    return self._json(404, {"ok": False})
+                with open(p, "rb") as f:
+                    body = f.read()
+                self.send_response(200)
+                self.send_header("Content-Type", "image/png" if rel.lower().endswith(".png") else "image/jpeg")
+                self.send_header("Content-Length", str(len(body)))
+                self.send_header("Cache-Control", "max-age=3600")
+                self.end_headers()
+                return self.wfile.write(body)
             if u.path == "/__fs/read":
                 p = self._fs_path((q.get("path") or [""])[0])
                 if not p or not os.path.isfile(p):
@@ -347,12 +361,40 @@ def main():
     t.add_argument("--message", required=True)
     t.add_argument("--state", default="thinking", choices=["sent", "thinking", "ready", "done"])
     t.add_argument("--next", default=None, help="page to open when ready, e.g. track-d3.html")
+    sh = sub.add_parser("shot", help="save a screenshot Claude checked into the task (shown live in its panel)")
+    sh.add_argument("--planner", required=True)
+    sh.add_argument("--item", required=True)
+    sh.add_argument("--file", required=True, help="the .png / .jpg to save")
+    sh.add_argument("--caption", default="", help="what this screenshot shows")
     g = sub.add_parser("progress", help="tell the Tracker what Claude is working on (shown in the strip)")
     g.add_argument("--planner", required=True)
     g.add_argument("--item", help="the item being worked on, e.g. BUG-014")
     g.add_argument("--step", help='e.g. "running tests (3/5)"')
     g.add_argument("--done", action="store_true", help="finished with --item (or with everything): back to listening")
     args = ap.parse_args()
+    if args.cmd == "shot":
+        import shutil
+        pl = os.path.abspath(args.planner)
+        src = os.path.abspath(args.file)
+        if not os.path.isfile(src) or not src.lower().endswith(IMG_EXT):
+            sys.exit(f"not an image: {src}")
+        iid = re.sub(r"[^A-Za-z0-9_-]", "_", args.item)
+        now = int(time.time() * 1000)
+        name = f"{datetime.now():%H%M%S}-" + re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.basename(src))
+        rel = f"shots/{iid}/{name}"
+        os.makedirs(os.path.join(pl, "shots", iid), exist_ok=True)
+        shutil.copyfile(src, os.path.join(pl, "shots", iid, name))
+        sp = os.path.join(pl, "status", "steps", iid + ".json")
+        os.makedirs(os.path.dirname(sp), exist_ok=True)
+        try:
+            with open(sp, encoding="utf-8") as fh:
+                log = json.load(fh)
+        except Exception:
+            log = {"id": args.item, "steps": []}
+        log["steps"].append({"shot": rel, "caption": args.caption, "at": now})
+        write_atomic(sp, json.dumps(log, indent=1, ensure_ascii=False))
+        print(rel)
+        return 0
     if args.cmd == "progress":
         pl = os.path.abspath(args.planner)
         st = {}
```
