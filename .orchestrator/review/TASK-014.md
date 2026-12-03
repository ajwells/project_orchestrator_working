---
id: TASK-014
branch: item/TASK-014-drop-log
base: main
made: 2026-11-30 18:01
---

## Commits
d9f9275 TASK-014: drop a log or capture on Needs you; Claude drafts inbox items pointing at the lines
2f44cdc FEAT-003 approved, queued after FEAT-002
0a62b3a FEAT-002 approved, queued after TASK-022

## Stat
 examples/msgdef/.planner/planner.html | 93 ++++++++++++++++++++++++++++++++++++++++++++++++++++---
 skill/planner/SKILL.md                |  1 +
 skill/planner/assets/tracker.html     | 93 ++++++++++++++++++++++++++++++++++++++++++++++++++++---
 skill/planner/references/tracker.md   |  2 ++
 4 files changed, 181 insertions(+), 8 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 889a824..6752566 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -157,6 +157,14 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .dropz { border: 1.5px dashed var(--line); border-radius: 12px; padding: 12px 14px; margin: 4px 0 18px; font-size: 13.5px; color: var(--muted); transition: background .15s, border-color .15s; }
+  .dropz b { color: var(--ink); } .dropz.over { border-color: var(--accent); background: var(--accent-soft); }
+  .drl { margin-top: 8px; display: flex; flex-direction: column; gap: 4px; } .dri { display: flex; gap: 8px; align-items: center; font-size: 13px; } .dri .sp { flex: 1; }
+  .drn { color: var(--ink); } .drnote { background: var(--soft); border-radius: 8px; padding: 6px 12px; font-size: 13px; }
+  .dx { border: 1px solid var(--line); border-radius: 10px; overflow: hidden; margin: 12px 0; background: var(--card); }
+  .dxh { display: flex; gap: 6px; align-items: baseline; padding: 7px 12px; background: var(--soft); font-size: 13px; } .dxh .sp { flex: 1; } .dxh small { color: var(--muted); }
+  .dln.hl { background: var(--accent-soft); } .dln.gap { color: var(--muted); }
+  .lno { display: inline-block; min-width: 4.5em; color: var(--muted); user-select: none; }
   .evh { display: flex; gap: 8px; align-items: center; margin: 12px 0 6px; font-size: 14px; } .evh .sp { flex: 1; } .evh small { color: var(--muted); }
   .rbtn.sm { padding: 3px 9px; font-size: 12px; font-weight: 500; }
   .evl { display: flex; flex-direction: column; gap: 6px; }
@@ -307,7 +315,7 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -315,7 +323,8 @@
 
   async function load(force) {
     const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
-    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()));
+    const dpf = await FS.list("drops").catch(() => []);
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort()]));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -337,7 +346,9 @@
     M = (await readAll("milestones", mf)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     I = (await readAll("items", itf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     D = (await readAll("decisions", df)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
-    X = {}; C = {}; R = {};
+    X = {}; C = {}; R = {}; DR = {};
+    DROPS = dpf.filter(f => f.name.endsWith(".json")).map(f => ({ id: f.name.slice(0, -5), mtime: f.mtime })).sort((a, b) => b.id.localeCompare(a.id));
+    for (const f of dpf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("drops/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) DR[d.h.id] = d; }
     for (const f of rf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("review/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) R[d.h.id] = d; }
     for (const f of cf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("chat/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) C[d.h.id] = d; }
     for (const f of xf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("explain/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) X[d.h.id] = d; }
@@ -357,6 +368,67 @@
 
   /* ---------- quick add ---------- */
   const PREFIX = { bug: "BUG", feature: "FEAT", task: "TASK" };
+  /* ---------- dropped logs / captures (T3): saved to drops/<id>.json, Claude drafts inbox items from them ---------- */
+  const DROP_MAX = 3 * 1024 * 1024, HEAD = 512 * 1024;
+  const kb = n => n >= 1048576 ? (n / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";
+  async function dropFiles(files) {
+    for (const file of [...files]) {
+      const buf = new Uint8Array(await file.arrayBuffer()), now = new Date(), p2 = n => String(n).padStart(2, "0");
+      const id = `${now.getFullYear()}${p2(now.getMonth() + 1)}${p2(now.getDate())}-${p2(now.getHours())}${p2(now.getMinutes())}${p2(now.getSeconds())}-${Math.random().toString(36).slice(2, 5)}`;
+      let text = null;
+      if (!buf.slice(0, 8192).includes(0)) { try { text = new TextDecoder("utf-8", { fatal: true }).decode(buf); } catch { text = null; } }
+      const rec = { id, name: file.name, size: file.size, dropped: stampNow() };
+      if (text != null) {
+        const lines = text.split(/\r?\n/);
+        rec.kind = "text"; rec.lines = lines.length;
+        if (text.length <= DROP_MAX) rec.parts = [{ from: 1, text }];
+        else {  /* keep the start and the end, with their real line numbers */
+          let n = 0, k = 0; while (k < lines.length && n + lines[k].length < HEAD) n += lines[k++].length + 1;
+          let m = 0, j = lines.length; while (j > k && m + lines[j - 1].length < DROP_MAX - HEAD) m += lines[--j].length + 1;
+          rec.parts = [{ from: 1, text: lines.slice(0, k).join("\n") }, { from: j + 1, text: lines.slice(j).join("\n") }];
+          rec.cut = `lines ${k + 1}–${j} left out (file is ${kb(file.size)})`;
+        }
+      } else {
+        if (file.size > DROP_MAX) { flash(`${file.name} is ${kb(file.size)}: captures up to ${kb(DROP_MAX)} can be dropped here. Put bigger ones in the repo and tell Claude in a chat.`, true); continue; }
+        let bin = ""; for (let k = 0; k < buf.length; k += 32768) bin += String.fromCharCode.apply(null, buf.subarray(k, k + 32768));
+        rec.kind = "binary"; rec.base64 = btoa(bin);
+      }
+      await FS.write(`drops/${id}.json`, JSON.stringify(rec));
+      await askClaude("drop", id, file.name);
+      flash(`Dropped ${file.name}. ${claudeOn() ? "Claude is reading it" : "Claude reads it when a session connects"}; drafted items appear in Triage.`);
+    }
+    refresh(true);
+  }
+  function dropZone() {
+    const recent = DROPS.slice(0, 4).map(d => {
+      const note = DR[d.id], its = note ? list(note.h.items) : [];
+      if (!note && DCACHE[d.id] === undefined) { DCACHE[d.id] = null; FS.read(`drops/${d.id}.json`).then(t => { try { DCACHE[d.id] = JSON.parse(t); } catch { DCACHE[d.id] = false; } render(); }); }
+      const name = (note && note.h.name) || (DCACHE[d.id] && DCACHE[d.id].name) || d.id;
+      return `<div class="dri"><span class="drn">📄 ${esc(name)}</span><span class="sp"></span>${note
+        ? (its.length ? `Claude drafted ${its.map(x => `<button class="lnk" data-item="${esc(x)}">${esc(x)}</button>`).join(", ")}` : `<span class="foot" style="margin:0">nothing worth an item</span>`)
+          + (note.body.trim() ? ` <button class="lnk" data-dropnote="${esc(d.id)}">${UI.dropnote === d.id ? "hide" : "what Claude found"}</button>` : "")
+        : `<span class="xwait">${claudeOn() ? "Claude is reading it…" : "waiting for a Claude session"}</span>`}</div>
+        ${UI.dropnote === d.id && note ? `<div class="md drnote">${mdLite(note.body)}</div>` : ""}`;
+    }).join("");
+    return `<div class="dropz" data-dropzone><div><b>Drop a log or capture here</b>, or <label class="lnk">choose a file<input type="file" data-dropfile multiple hidden></label>.
+      Claude reads it and drafts inbox items, each pointing at the lines it came from.</div>${recent ? `<div class="drl">${recent}</div>` : ""}</div>`;
+  }
+  /* on an item drafted from a drop: the lines it points at, with a little context */
+  function dropExcerpt(i) {
+    const id = i.h.drop; if (!id) return "";
+    const d = DCACHE[id];
+    if (d === undefined) { DCACHE[id] = null; FS.read(`drops/${id}.json`).then(t => { try { DCACHE[id] = JSON.parse(t); } catch { DCACHE[id] = false; } render(); }); return ""; }
+    if (!d) return d === false ? `<p class="none">The dropped file (<code>drops/${esc(id)}.json</code>) is missing.</p>` : "";
+    const ranges = list(i.h.lines).map(r => r.split(/[-–]/).map(Number)).filter(r => r[0] > 0).map(r => [r[0], r[1] || r[0]]);
+    const head = `<div class="dxh">From <b>${esc(d.name)}</b>${ranges.length ? " · lines " + esc(i.h.lines) : ""}<span class="sp"></span><small>dropped ${esc(d.dropped || "")} · ${kb(d.size)}</small></div>`;
+    if (d.kind !== "text" || !ranges.length) return `<div class="dx">${head}${d.kind !== "text" ? `<p class="foot" style="margin:6px 12px">A binary capture; Claude's notes above say where in it.</p>` : ""}</div>`;
+    const at = n => { for (const pt of d.parts) { const ls = pt.text.split("\n"); if (n >= pt.from && n < pt.from + ls.length) return ls[n - pt.from]; } return null; };
+    const blocks = ranges.slice(0, 6).map(([a, b]) => {
+      const out = []; for (let n = Math.max(1, a - 3); n <= Math.min(b + 3, a + 80); n++) { const l = at(n); if (l == null) continue; out.push(`<div class="dln ${n >= a && n <= b ? "hl" : ""}"><span class="lno">${n}</span>${esc(l) || " "}</div>`); }
+      return out.join("") || `<div class="dln">(line ${a} isn't in the saved part of the file)</div>`;
+    });
+    return `<div class="dx">${head}<div class="dbody">${blocks.join('<div class="dln gap">⋯</div>')}</div></div>`;
+  }
   async function quickAdd(type, title) {
     const pre = PREFIX[type];
     const used = I.map(i => i.h.id).filter(id => id.startsWith(pre + "-")).map(id => parseInt(id.split("-")[1], 10) || 0);
@@ -586,6 +658,7 @@
     if (review.length) out += `<div class="rhead"><h3 class="sub">To review <small>${review.length}</small></h3>${review.length > 1 ? `<button class="rbtn" data-verifyall>✓ Verify all ${review.length}</button>` : ""}</div>
       <p class="foot" style="margin-top:0">Claude marked these done. Open one to read Claude's summary and the changes, then <b>✓ Merge &amp; done</b> (or <b>✓ Verify</b> when there's no branch), or <b>Reopen</b> it with a note for Claude.</p>
       <div class="rv">${review.map(reviewRow).join("")}</div>`;
+    out += dropZone();
     out += `<div class="trh"><h3 class="sub">Triage <small>${inbox.length}</small></h3><span class="sp"></span>${inbox.length > 1 ? `<div class="seg"><button class="${UI.table ? "" : "on"}" data-table="0">One at a time</button><button class="${UI.table ? "on" : ""}" data-table="1">Table</button></div>` : ""}</div>`;
     if (!inbox.length) return out + `<p class="none">The inbox is empty. Nice.</p>`;
     if (UI.table) {
@@ -606,7 +679,7 @@
         <button class="mini" data-tnav="-1" ${k === 0 ? "disabled" : ""}>←</button><button class="mini" data-tnav="1" ${k === inbox.length - 1 ? "disabled" : ""}>→</button></div>
       <div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2></div>
       ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${mdLite(i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
-      ${UI.editing === i.h.id ? editForm(i, true) : suggestBox(i) + explainBox(i) + workBox(i) + chatBox(i) + `
+      ${UI.editing === i.h.id ? editForm(i, true) : dropExcerpt(i) + suggestBox(i) + explainBox(i) + workBox(i) + chatBox(i) + `
       <div class="tact" style="margin-top:14px"><button class="btn primary" data-tri="accept" data-id="${esc(i.h.id)}">${i.h.suggest_links || i.h.suggest_priority ? "Accept" : "Plan it"}</button>
         <button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>
         ${i.h.suggest_dup ? `<button class="btn" data-tri="merge" data-id="${esc(i.h.id)}">Merge into ${esc(i.h.suggest_dup)}</button>` : ""}
@@ -754,6 +827,7 @@
       <div class="ipage"><div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2><span class="st ${esc(i.h.status)}">${esc(i.h.status === "done" ? "review" : i.h.status)}</span>
         ${UI.editing === i.h.id ? "" : startBtn(i, "more") + `<button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>`}</div>
         ${UI.editing === i.h.id ? editForm(i, false) : i.h.status === "done" ? "" : `<div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div>`}
+        ${dropExcerpt(i)}
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
         ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
           : `<div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>`}
@@ -845,6 +919,7 @@
     saveUI(); render();
   });
   /* ---------- T1 interactions ---------- */
+  const flash = (msg, err) => { flashMsg = msg; flashErr = !!err; render(); setTimeout(() => { if (flashMsg === msg) { flashMsg = ""; render(); } }, 6000); };
   const run = async (fn, ok) => {
     try { await fn(); if (ok) { flashMsg = ok; flashErr = false; } }
     catch (err) { flashMsg = "Couldn't save: " + err.message; flashErr = true; }
@@ -921,6 +996,7 @@
       const s = (pt ? pt.text : "").split("\n")[0].replace(/[*`]/g, ""), q = s.length > 90 ? s.slice(0, 90).replace(/\s+\S*$/, "") + "…" : s;
       if (f) { f.value = `Not convinced by "${q}": `; f.focus(); f.setSelectionRange(f.value.length, f.value.length); }
     }
+    else if (d.dropnote) { UI.dropnote = UI.dropnote === d.dropnote ? null : d.dropnote; saveUI(); render(); }
     else if (d.verify) {
       const i = I.find(x => x.h.id === d.verify); if (!i) return;
       UI.reopening = null;
@@ -1001,6 +1077,15 @@
     run(() => change(i.h.id, c), `${i.h.id} saved`);
   });
 
+  /* files dragged in from the desktop: onto the drop zone (anywhere on Needs you); never let the browser open them */
+  const hasFiles = e => e.dataTransfer && [...(e.dataTransfer.types || [])].includes("Files");
+  document.addEventListener("dragover", e => { if (!hasFiles(e)) return; e.preventDefault();
+    const z = document.querySelector("[data-dropzone]"); e.dataTransfer.dropEffect = z ? "copy" : "none"; if (z) z.classList.add("over"); });
+  document.addEventListener("dragleave", e => { if (!e.relatedTarget) document.querySelectorAll(".dropz.over").forEach(z => z.classList.remove("over")); });
+  document.addEventListener("drop", e => { if (!hasFiles(e)) return; e.preventDefault();
+    document.querySelectorAll(".dropz.over").forEach(z => z.classList.remove("over"));
+    if (document.querySelector("[data-dropzone]") && e.dataTransfer.files.length) dropFiles(e.dataTransfer.files).catch(err => flash("Couldn't save the file: " + err.message, true)); });
+  app.addEventListener("change", e => { const t = e.target.closest("[data-dropfile]"); if (t && t.files.length) dropFiles(t.files).catch(err => flash("Couldn't save the file: " + err.message, true)); });
   /* board: drag between columns = status; inside planned = order */
   let dragId = null;
   app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index d2afeeb..7d41ada 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -113,6 +113,7 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 - `chat`: a message on an item. Append your reply to `chat/<ID>.md`.
 - `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with a summary and evidence, and save its diff (`planner.py review`).
 - `investigate`, `propose`, `evidence`: look into an item without changing code. Add a `## Findings`, `## Proposed fix` or `## Evidence gathered` section; an approved proposal arrives as `start`.
+- `drop`: the user dropped a log or capture. Draft inbox items from `drops/<id>.json`, each pointing at its lines, then a `drops/<id>.md` note.
 - `reopen`: a done item came back with a note. Fix it on the same branch and mark it done again.
 - `merge`: the user verified an item that has a branch. Merge it into `main`.
 
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 889a824..6752566 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -157,6 +157,14 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .dropz { border: 1.5px dashed var(--line); border-radius: 12px; padding: 12px 14px; margin: 4px 0 18px; font-size: 13.5px; color: var(--muted); transition: background .15s, border-color .15s; }
+  .dropz b { color: var(--ink); } .dropz.over { border-color: var(--accent); background: var(--accent-soft); }
+  .drl { margin-top: 8px; display: flex; flex-direction: column; gap: 4px; } .dri { display: flex; gap: 8px; align-items: center; font-size: 13px; } .dri .sp { flex: 1; }
+  .drn { color: var(--ink); } .drnote { background: var(--soft); border-radius: 8px; padding: 6px 12px; font-size: 13px; }
+  .dx { border: 1px solid var(--line); border-radius: 10px; overflow: hidden; margin: 12px 0; background: var(--card); }
+  .dxh { display: flex; gap: 6px; align-items: baseline; padding: 7px 12px; background: var(--soft); font-size: 13px; } .dxh .sp { flex: 1; } .dxh small { color: var(--muted); }
+  .dln.hl { background: var(--accent-soft); } .dln.gap { color: var(--muted); }
+  .lno { display: inline-block; min-width: 4.5em; color: var(--muted); user-select: none; }
   .evh { display: flex; gap: 8px; align-items: center; margin: 12px 0 6px; font-size: 14px; } .evh .sp { flex: 1; } .evh small { color: var(--muted); }
   .rbtn.sm { padding: 3px 9px; font-size: 12px; font-weight: 500; }
   .evl { display: flex; flex-direction: column; gap: 6px; }
@@ -307,7 +315,7 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -315,7 +323,8 @@
 
   async function load(force) {
     const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
-    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()));
+    const dpf = await FS.list("drops").catch(() => []);
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort()]));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -337,7 +346,9 @@
     M = (await readAll("milestones", mf)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     I = (await readAll("items", itf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     D = (await readAll("decisions", df)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
-    X = {}; C = {}; R = {};
+    X = {}; C = {}; R = {}; DR = {};
+    DROPS = dpf.filter(f => f.name.endsWith(".json")).map(f => ({ id: f.name.slice(0, -5), mtime: f.mtime })).sort((a, b) => b.id.localeCompare(a.id));
+    for (const f of dpf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("drops/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) DR[d.h.id] = d; }
     for (const f of rf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("review/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) R[d.h.id] = d; }
     for (const f of cf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("chat/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) C[d.h.id] = d; }
     for (const f of xf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("explain/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) X[d.h.id] = d; }
@@ -357,6 +368,67 @@
 
   /* ---------- quick add ---------- */
   const PREFIX = { bug: "BUG", feature: "FEAT", task: "TASK" };
+  /* ---------- dropped logs / captures (T3): saved to drops/<id>.json, Claude drafts inbox items from them ---------- */
+  const DROP_MAX = 3 * 1024 * 1024, HEAD = 512 * 1024;
+  const kb = n => n >= 1048576 ? (n / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";
+  async function dropFiles(files) {
+    for (const file of [...files]) {
+      const buf = new Uint8Array(await file.arrayBuffer()), now = new Date(), p2 = n => String(n).padStart(2, "0");
+      const id = `${now.getFullYear()}${p2(now.getMonth() + 1)}${p2(now.getDate())}-${p2(now.getHours())}${p2(now.getMinutes())}${p2(now.getSeconds())}-${Math.random().toString(36).slice(2, 5)}`;
+      let text = null;
+      if (!buf.slice(0, 8192).includes(0)) { try { text = new TextDecoder("utf-8", { fatal: true }).decode(buf); } catch { text = null; } }
+      const rec = { id, name: file.name, size: file.size, dropped: stampNow() };
+      if (text != null) {
+        const lines = text.split(/\r?\n/);
+        rec.kind = "text"; rec.lines = lines.length;
+        if (text.length <= DROP_MAX) rec.parts = [{ from: 1, text }];
+        else {  /* keep the start and the end, with their real line numbers */
+          let n = 0, k = 0; while (k < lines.length && n + lines[k].length < HEAD) n += lines[k++].length + 1;
+          let m = 0, j = lines.length; while (j > k && m + lines[j - 1].length < DROP_MAX - HEAD) m += lines[--j].length + 1;
+          rec.parts = [{ from: 1, text: lines.slice(0, k).join("\n") }, { from: j + 1, text: lines.slice(j).join("\n") }];
+          rec.cut = `lines ${k + 1}–${j} left out (file is ${kb(file.size)})`;
+        }
+      } else {
+        if (file.size > DROP_MAX) { flash(`${file.name} is ${kb(file.size)}: captures up to ${kb(DROP_MAX)} can be dropped here. Put bigger ones in the repo and tell Claude in a chat.`, true); continue; }
+        let bin = ""; for (let k = 0; k < buf.length; k += 32768) bin += String.fromCharCode.apply(null, buf.subarray(k, k + 32768));
+        rec.kind = "binary"; rec.base64 = btoa(bin);
+      }
+      await FS.write(`drops/${id}.json`, JSON.stringify(rec));
+      await askClaude("drop", id, file.name);
+      flash(`Dropped ${file.name}. ${claudeOn() ? "Claude is reading it" : "Claude reads it when a session connects"}; drafted items appear in Triage.`);
+    }
+    refresh(true);
+  }
+  function dropZone() {
+    const recent = DROPS.slice(0, 4).map(d => {
+      const note = DR[d.id], its = note ? list(note.h.items) : [];
+      if (!note && DCACHE[d.id] === undefined) { DCACHE[d.id] = null; FS.read(`drops/${d.id}.json`).then(t => { try { DCACHE[d.id] = JSON.parse(t); } catch { DCACHE[d.id] = false; } render(); }); }
+      const name = (note && note.h.name) || (DCACHE[d.id] && DCACHE[d.id].name) || d.id;
+      return `<div class="dri"><span class="drn">📄 ${esc(name)}</span><span class="sp"></span>${note
+        ? (its.length ? `Claude drafted ${its.map(x => `<button class="lnk" data-item="${esc(x)}">${esc(x)}</button>`).join(", ")}` : `<span class="foot" style="margin:0">nothing worth an item</span>`)
+          + (note.body.trim() ? ` <button class="lnk" data-dropnote="${esc(d.id)}">${UI.dropnote === d.id ? "hide" : "what Claude found"}</button>` : "")
+        : `<span class="xwait">${claudeOn() ? "Claude is reading it…" : "waiting for a Claude session"}</span>`}</div>
+        ${UI.dropnote === d.id && note ? `<div class="md drnote">${mdLite(note.body)}</div>` : ""}`;
+    }).join("");
+    return `<div class="dropz" data-dropzone><div><b>Drop a log or capture here</b>, or <label class="lnk">choose a file<input type="file" data-dropfile multiple hidden></label>.
+      Claude reads it and drafts inbox items, each pointing at the lines it came from.</div>${recent ? `<div class="drl">${recent}</div>` : ""}</div>`;
+  }
+  /* on an item drafted from a drop: the lines it points at, with a little context */
+  function dropExcerpt(i) {
+    const id = i.h.drop; if (!id) return "";
+    const d = DCACHE[id];
+    if (d === undefined) { DCACHE[id] = null; FS.read(`drops/${id}.json`).then(t => { try { DCACHE[id] = JSON.parse(t); } catch { DCACHE[id] = false; } render(); }); return ""; }
+    if (!d) return d === false ? `<p class="none">The dropped file (<code>drops/${esc(id)}.json</code>) is missing.</p>` : "";
+    const ranges = list(i.h.lines).map(r => r.split(/[-–]/).map(Number)).filter(r => r[0] > 0).map(r => [r[0], r[1] || r[0]]);
+    const head = `<div class="dxh">From <b>${esc(d.name)}</b>${ranges.length ? " · lines " + esc(i.h.lines) : ""}<span class="sp"></span><small>dropped ${esc(d.dropped || "")} · ${kb(d.size)}</small></div>`;
+    if (d.kind !== "text" || !ranges.length) return `<div class="dx">${head}${d.kind !== "text" ? `<p class="foot" style="margin:6px 12px">A binary capture; Claude's notes above say where in it.</p>` : ""}</div>`;
+    const at = n => { for (const pt of d.parts) { const ls = pt.text.split("\n"); if (n >= pt.from && n < pt.from + ls.length) return ls[n - pt.from]; } return null; };
+    const blocks = ranges.slice(0, 6).map(([a, b]) => {
+      const out = []; for (let n = Math.max(1, a - 3); n <= Math.min(b + 3, a + 80); n++) { const l = at(n); if (l == null) continue; out.push(`<div class="dln ${n >= a && n <= b ? "hl" : ""}"><span class="lno">${n}</span>${esc(l) || " "}</div>`); }
+      return out.join("") || `<div class="dln">(line ${a} isn't in the saved part of the file)</div>`;
+    });
+    return `<div class="dx">${head}<div class="dbody">${blocks.join('<div class="dln gap">⋯</div>')}</div></div>`;
+  }
   async function quickAdd(type, title) {
     const pre = PREFIX[type];
     const used = I.map(i => i.h.id).filter(id => id.startsWith(pre + "-")).map(id => parseInt(id.split("-")[1], 10) || 0);
@@ -586,6 +658,7 @@
     if (review.length) out += `<div class="rhead"><h3 class="sub">To review <small>${review.length}</small></h3>${review.length > 1 ? `<button class="rbtn" data-verifyall>✓ Verify all ${review.length}</button>` : ""}</div>
       <p class="foot" style="margin-top:0">Claude marked these done. Open one to read Claude's summary and the changes, then <b>✓ Merge &amp; done</b> (or <b>✓ Verify</b> when there's no branch), or <b>Reopen</b> it with a note for Claude.</p>
       <div class="rv">${review.map(reviewRow).join("")}</div>`;
+    out += dropZone();
     out += `<div class="trh"><h3 class="sub">Triage <small>${inbox.length}</small></h3><span class="sp"></span>${inbox.length > 1 ? `<div class="seg"><button class="${UI.table ? "" : "on"}" data-table="0">One at a time</button><button class="${UI.table ? "on" : ""}" data-table="1">Table</button></div>` : ""}</div>`;
     if (!inbox.length) return out + `<p class="none">The inbox is empty. Nice.</p>`;
     if (UI.table) {
@@ -606,7 +679,7 @@
         <button class="mini" data-tnav="-1" ${k === 0 ? "disabled" : ""}>←</button><button class="mini" data-tnav="1" ${k === inbox.length - 1 ? "disabled" : ""}>→</button></div>
       <div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2></div>
       ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${mdLite(i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
-      ${UI.editing === i.h.id ? editForm(i, true) : suggestBox(i) + explainBox(i) + workBox(i) + chatBox(i) + `
+      ${UI.editing === i.h.id ? editForm(i, true) : dropExcerpt(i) + suggestBox(i) + explainBox(i) + workBox(i) + chatBox(i) + `
       <div class="tact" style="margin-top:14px"><button class="btn primary" data-tri="accept" data-id="${esc(i.h.id)}">${i.h.suggest_links || i.h.suggest_priority ? "Accept" : "Plan it"}</button>
         <button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>
         ${i.h.suggest_dup ? `<button class="btn" data-tri="merge" data-id="${esc(i.h.id)}">Merge into ${esc(i.h.suggest_dup)}</button>` : ""}
@@ -754,6 +827,7 @@
       <div class="ipage"><div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2><span class="st ${esc(i.h.status)}">${esc(i.h.status === "done" ? "review" : i.h.status)}</span>
         ${UI.editing === i.h.id ? "" : startBtn(i, "more") + `<button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>`}</div>
         ${UI.editing === i.h.id ? editForm(i, false) : i.h.status === "done" ? "" : `<div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div>`}
+        ${dropExcerpt(i)}
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
         ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
           : `<div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>`}
@@ -845,6 +919,7 @@
     saveUI(); render();
   });
   /* ---------- T1 interactions ---------- */
+  const flash = (msg, err) => { flashMsg = msg; flashErr = !!err; render(); setTimeout(() => { if (flashMsg === msg) { flashMsg = ""; render(); } }, 6000); };
   const run = async (fn, ok) => {
     try { await fn(); if (ok) { flashMsg = ok; flashErr = false; } }
     catch (err) { flashMsg = "Couldn't save: " + err.message; flashErr = true; }
@@ -921,6 +996,7 @@
       const s = (pt ? pt.text : "").split("\n")[0].replace(/[*`]/g, ""), q = s.length > 90 ? s.slice(0, 90).replace(/\s+\S*$/, "") + "…" : s;
       if (f) { f.value = `Not convinced by "${q}": `; f.focus(); f.setSelectionRange(f.value.length, f.value.length); }
     }
+    else if (d.dropnote) { UI.dropnote = UI.dropnote === d.dropnote ? null : d.dropnote; saveUI(); render(); }
     else if (d.verify) {
       const i = I.find(x => x.h.id === d.verify); if (!i) return;
       UI.reopening = null;
@@ -1001,6 +1077,15 @@
     run(() => change(i.h.id, c), `${i.h.id} saved`);
   });
 
+  /* files dragged in from the desktop: onto the drop zone (anywhere on Needs you); never let the browser open them */
+  const hasFiles = e => e.dataTransfer && [...(e.dataTransfer.types || [])].includes("Files");
+  document.addEventListener("dragover", e => { if (!hasFiles(e)) return; e.preventDefault();
+    const z = document.querySelector("[data-dropzone]"); e.dataTransfer.dropEffect = z ? "copy" : "none"; if (z) z.classList.add("over"); });
+  document.addEventListener("dragleave", e => { if (!e.relatedTarget) document.querySelectorAll(".dropz.over").forEach(z => z.classList.remove("over")); });
+  document.addEventListener("drop", e => { if (!hasFiles(e)) return; e.preventDefault();
+    document.querySelectorAll(".dropz.over").forEach(z => z.classList.remove("over"));
+    if (document.querySelector("[data-dropzone]") && e.dataTransfer.files.length) dropFiles(e.dataTransfer.files).catch(err => flash("Couldn't save the file: " + err.message, true)); });
+  app.addEventListener("change", e => { const t = e.target.closest("[data-dropfile]"); if (t && t.files.length) dropFiles(t.files).catch(err => flash("Couldn't save the file: " + err.message, true)); });
   /* board: drag between columns = status; inside planned = order */
   let dragId = null;
   app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 008f610..ee7176f 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -19,6 +19,7 @@ Contents
   decisions/        D-007.md  (T4)
   chat/             BUG-001.md: a conversation about an item ("## you · time" / "## Claude · time" sections)
   explain/          TASK-011.md: Claude's saved explanations of an item, one section per "Explain more"
+  drops/            <DROP>.json: a log or capture the user dropped on the page; <DROP>.md: what Claude drafted from it
   review/           TASK-011.md: the item branch's changes against main (written by `planner.py review`)
   queue/            requests made while no Claude session was listening; the next `wait` runs them first
   status/           claude.json: Claude's heartbeat and current step   (git-ignored)
@@ -111,6 +112,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-investigate-<ID>` | the user wants the cause found before any fix. Read the code, logs and history, reproduce it if you can, and change no code. Add `## Findings · YYYY-MM-DD HH:MM` to the item (above `## History`): what happens, the likely cause with file:line references, how sure you are, and what you'd do next. Keep earlier Findings sections. |
 | `planner-propose-<ID>` | the user wants a fix proposed, not made. Change no code. Add `## Proposed fix · YYYY-MM-DD HH:MM` to the item: the change in a few bullets (files, approach), why this one, the risks and how you'd test it, and a short diff sketch if it helps. The page shows **Approve & start** and **Not this…** under it. Approval sets `approved: Proposed fix · <time>` and sends `planner-start-<ID>` with `note: approved fix: …`: build that proposal, not a different one. **Not this…** arrives as a chat message: answer it, and write a new `## Proposed fix` section if asked. |
 | `planner-evidence-<ID>` | the user wants proof that something works or doesn't. Run the tests, scripts or replays that bear on it and change no code. Add `## Evidence gathered · YYYY-MM-DD HH:MM`: what you ran (exact commands), what came out, and what it shows. On a done item, this is extra proof for the review. |
+| `planner-drop-<DROP>` | the user dropped a log or capture on Needs you; `note` is the file name. Read `drops/<DROP>.json`: `name`, `size`, `kind` (`text` with `parts: [{from, text}]`, where `from` is the first line number of each part, and `cut` when the middle of a big file was left out; or `binary` with `base64`). Draft one **inbox** item per distinct problem (group repeats of the same error into one, skip noise), each with `source: drop`, `drop: <DROP>`, `lines: 120-134, 300` (the real line numbers it points at), `suggest_*` triage, and a `## From the log` section: what happens, how often, and why you think it's a problem. For binary captures, point at offsets or frames in the text instead of `lines:`. Check existing items first and use `suggest_dup` rather than drafting a duplicate. Then write `drops/<DROP>.md` (`id: <DROP>`, `name:`, `items: BUG-004, BUG-005`) with a few lines on what you found and what you skipped: the page shows it next to the file. |
 | `planner-merge-<ID>` | the user verified an item that has a `branch:`. `git switch main`, `git merge --no-ff <branch>`, delete the branch, add a history line. On a conflict, stop and explain it in the item's chat. |
 | `planner-reopen-<ID>` | the user sent a done item back (status is now `doing`); `note` says what isn't right. Read the item, fix it, and mark it done again with new `## Evidence`. If the note is empty, ask on a round page what's wrong. |
 
```
