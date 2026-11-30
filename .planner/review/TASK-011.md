---
id: TASK-011
branch: item/TASK-011-item-page
base: main
made: 2026-11-30 17:47
---

## Commits
06ab493 TASK-011: summary before the fields, no false 'diff cut' note, Needs you hint says Merge & done
8fc169b TASK-011: item page shows Claude's summary first, then the branch diff, with Merge & done; planner.py review saves the diff

## Stat
 examples/msgdef/.planner/planner.html | 98 ++++++++++++++++++++++++++++++++++++++++++++++++-------
 skill/planner/SKILL.md                |  4 +--
 skill/planner/assets/tracker.html     | 98 ++++++++++++++++++++++++++++++++++++++++++++++++-------
 skill/planner/references/tracker.md   | 13 +++++++-
 skill/planner/scripts/planner.py      | 49 ++++++++++++++++++++++++++--
 5 files changed, 233 insertions(+), 29 deletions(-)

## Diff
````diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 06f4338..c3c92e7 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -157,6 +157,23 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .rvcard { border: 1px solid var(--good); background: var(--good-soft); border-radius: 12px; padding: 12px 14px 4px; margin: 12px 0; }
+  .rvcard .rvt { font: 700 12px var(--ui); text-transform: uppercase; letter-spacing: .05em; color: var(--good); }
+  .rvcard .ract { background: var(--card); }
+  .ch4 { margin: 18px 0 6px; font-size: 14px; }
+  .chg { border: 1px solid var(--line); border-radius: 10px; background: var(--card); overflow: hidden; }
+  .chgh { display: flex; gap: 8px; align-items: baseline; padding: 8px 12px; background: var(--soft); font-size: 13px; font-weight: 600; flex-wrap: wrap; }
+  .chgh small { font-weight: 400; color: var(--muted); } .chgh .sp, .dfile summary .sp { flex: 1; }
+  .dcommits { padding: 4px 12px; font-size: 13px; border-top: 1px solid var(--line); } .dcommits ul { margin: 4px 0; padding-left: 18px; }
+  .dcommits summary, .dhist summary { cursor: pointer; color: var(--muted); }
+  .dfile { border-top: 1px solid var(--line); }
+  .dfile summary { display: flex; gap: 8px; align-items: center; padding: 7px 12px; cursor: pointer; font-size: 13px; }
+  .dtag { font-size: 11px; color: var(--muted); border: 1px solid var(--line); border-radius: 6px; padding: 0 5px; }
+  .dad { color: var(--good); font: 600 12px var(--mono, monospace); } .ddl { color: var(--bad); font: 600 12px var(--mono, monospace); }
+  .dbody { overflow-x: auto; max-height: 520px; overflow-y: auto; border-top: 1px solid var(--line); font: 12px/1.45 ui-monospace, Consolas, monospace; }
+  .dln { white-space: pre; padding: 0 12px; min-width: max-content; }
+  .dln.ad { background: var(--good-soft); } .dln.dl { background: var(--bad-soft); } .dln.hk { color: var(--accent); background: var(--accent-soft); }
+  .dhist { margin: 14px 0 4px; font-size: 13px; }
   /* roadmap: more info + saved explanations */
   .rr { display: grid; gap: 0; }
   .rrr { display: flex; gap: 6px; align-items: center; } .rrr .it { flex: 1; min-width: 0; }
@@ -280,15 +297,15 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, Q = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
   let flashMsg = "", flashErr = false;
 
   async function load(force) {
-    const [mf, itf, df, xf, cf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => [])]);
-    const s = JSON.stringify([mf, itf, df, xf, cf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()));
+    const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -310,7 +327,8 @@
     M = (await readAll("milestones", mf)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     I = (await readAll("items", itf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     D = (await readAll("decisions", df)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
-    X = {}; C = {};
+    X = {}; C = {}; R = {};
+    for (const f of rf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("review/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) R[d.h.id] = d; }
     for (const f of cf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("chat/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) C[d.h.id] = d; }
     for (const f of xf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("explain/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) X[d.h.id] = d; }
     const pj = await FS.read("project.md"); P = pj && parseDoc(pj);
@@ -408,8 +426,10 @@
     return `<form class="rnote" data-reopen="${esc(i.h.id)}"><input data-rnote placeholder="What isn't right? Claude gets this note (optional)" maxlength="500" autofocus>
       <button class="rbtn">Reopen</button><button type="button" class="rbtn" data-cancel>Cancel</button></form>`;
   }
+  const verifyLabel = i => i.h.branch && !/merged/.test(i.h.branch) ? "✓ Merge & done" : "✓ Verify";
+  const verifyBtn = i => `<button class="rbtn ok" data-verify="${esc(i.h.id)}" title="${i.h.branch && !/merged/.test(i.h.branch) ? `Confirm it's done; Claude merges ${esc(i.h.branch)} into main` : "Confirm it's done"}">${verifyLabel(i)}</button>`;
   function reviewRow(i) {
-    return `<div><div class="rvr">${itemRow(i)}<button class="rbtn ok" data-verify="${esc(i.h.id)}" title="Confirm it's done">✓ Verify</button>
+    return `<div><div class="rvr">${itemRow(i)}${verifyBtn(i)}
       <button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back to doing">Reopen</button></div>
       ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>`;
   }
@@ -533,7 +553,7 @@
     const inbox = I.filter(i => i.h.status === "inbox"), review = I.filter(i => i.h.status === "done");
     let out = "";
     if (review.length) out += `<div class="rhead"><h3 class="sub">To review <small>${review.length}</small></h3>${review.length > 1 ? `<button class="rbtn" data-verifyall>✓ Verify all ${review.length}</button>` : ""}</div>
-      <p class="foot" style="margin-top:0">Claude marked these done. Open one to see its evidence, then <b>✓ Verify</b> it, or <b>Reopen</b> it with a note for Claude.</p>
+      <p class="foot" style="margin-top:0">Claude marked these done. Open one to read Claude's summary and the changes, then <b>✓ Merge &amp; done</b> (or <b>✓ Verify</b> when there's no branch), or <b>Reopen</b> it with a note for Claude.</p>
       <div class="rv">${review.map(reviewRow).join("")}</div>`;
     out += `<div class="trh"><h3 class="sub">Triage <small>${inbox.length}</small></h3><span class="sp"></span>${inbox.length > 1 ? `<div class="seg"><button class="${UI.table ? "" : "on"}" data-table="0">One at a time</button><button class="${UI.table ? "on" : ""}" data-table="1">Table</button></div>` : ""}</div>`;
     if (!inbox.length) return out + `<p class="none">The inbox is empty. Nice.</p>`;
@@ -610,6 +630,62 @@
     if (ul) out.push("</ul>");
     return out.join("");
   }
+  /* "## Heading" sections of a body, in order */
+  function sections(body) {
+    const out = []; let cur = { h: "", lines: [] };
+    for (const line of (body || "").split("\n")) {
+      const m = /^## (.+)/.exec(line);
+      if (m) { out.push(cur); cur = { h: m[1].trim(), lines: [] }; } else cur.lines.push(line);
+    }
+    out.push(cur);
+    return out.filter(s => s.h || s.lines.join("").trim()).map(s => ({ h: s.h, text: s.lines.join("\n").trim() }));
+  }
+  const joinSecs = ss => ss.map(s => (s.h ? `## ${s.h}\n` : "") + s.text).join("\n\n");
+  /* a git diff as one collapsible block per file, lines coloured */
+  function diffHtml(diff) {
+    const files = diff.split(/^(?=diff --git )/m).filter(s => s.startsWith("diff --git"));
+    if (!files.length) return `<p class="none">No changes outside <code>.planner</code>.</p>`;
+    const many = files.length > 4;
+    return files.map(f => {
+      const lines = f.replace(/\n$/, "").split("\n");
+      const name = ((/^\+\+\+ b\/(.+)$/m.exec(f) || /^--- a\/(.+)$/m.exec(f) || /^diff --git a\/(\S+)/.exec(f)) || [, "?"])[1];
+      const add = lines.filter(l => l.startsWith("+") && !l.startsWith("+++")).length, del = lines.filter(l => l.startsWith("-") && !l.startsWith("---")).length;
+      const tag = /^new file/m.test(f) ? "new" : /^deleted file/m.test(f) ? "deleted" : /^rename from/m.test(f) ? "renamed" : "";
+      const body = lines.filter(l => !/^(diff --git|index |--- |\+\+\+ |new file mode|deleted file mode|similarity index)/.test(l)).map(l => {
+        const c = l.startsWith("@@") ? "hk" : l.startsWith("+") ? "ad" : l.startsWith("-") ? "dl" : /^Binary files/.test(l) ? "hk" : "";
+        return `<div class="dln ${c}">${esc(l) || " "}</div>`;
+      }).join("");
+      return `<details class="dfile"${many ? "" : " open"}><summary><code>${esc(name)}</code>${tag ? `<span class="dtag">${tag}</span>` : ""}<span class="sp"></span><span class="dad">+${add}</span><span class="ddl">−${del}</span></summary><div class="dbody">${body}</div></details>`;
+    }).join("");
+  }
+  function changesBox(i) {
+    const r = R[i.h.id];
+    if (!r) return `<p class="none">${i.h.branch ? `Claude hasn't saved the changes for <code>${esc(i.h.branch)}</code> yet. To see them yourself: <code>git diff main...${esc(i.h.branch.split(" ")[0])}</code>` : "This item has no branch, so there's no diff to show."}</p>`;
+    const ss = sections(r.body), get = h => (ss.find(s => s.h === h) || {}).text || "";
+    const fence = /^(`{3,})diff\n([\s\S]*?)^\1\s*$/m.exec(r.body), diff = fence ? fence[2] : "";
+    const commits = get("Commits").split("\n").filter(l => l.trim() && l !== "(none)");
+    const stat = get("Stat").split("\n").filter(Boolean), total = stat.length ? stat[stat.length - 1].trim() : "";
+    const cut = fence && /The diff is cut at/.test(r.body.slice(fence.index + fence[0].length));
+    return `<div class="chg"><div class="chgh"><span>${esc(total || "No changes")}</span><span class="sp"></span><small>${commits.length} commit${commits.length === 1 ? "" : "s"} on <code>${esc(r.h.branch || "")}</code> · saved ${esc(r.h.made || "")}</small></div>
+      ${commits.length ? `<details class="dcommits"><summary>Commits</summary><ul>${commits.map(c => `<li><code>${esc(c.slice(0, c.indexOf(" ")))}</code> ${esc(c.slice(c.indexOf(" ") + 1))}</li>`).join("")}</ul></details>` : ""}
+      ${diffHtml(diff)}${cut ? `<p class="none">The diff is cut short here; the rest is in git (<code>git diff ${esc(r.h.base || "main")}...${esc(r.h.branch || "")}</code>).</p>` : ""}</div>`;
+  }
+  /* done item: what Claude says changed (Summary, else Evidence), the decision, the diff, the rest */
+  function reviewPanel(i) {
+    const ss = sections(i.body);
+    const top = ss.find(s => /^summary$/i.test(s.h)) || ss.find(s => /^evidence$/i.test(s.h));
+    const rest = ss.filter(s => s !== top && !/^history$/i.test(s.h)), hist = ss.find(s => /^history$/i.test(s.h));
+    const merges = i.h.branch && !/merged/.test(i.h.branch);
+    return `<div class="rvcard"><div class="rvt">Ready for your review</div>
+        <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the changes below.</p>`}</div>
+        <div class="ract"><span>${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
+          ${verifyBtn(i)}<button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back with a note">Reopen</button></div>
+        ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>
+      ${i.h.branch ? `<h4 class="ch4">What changed</h4>${changesBox(i)}` : ""}
+      ${rest.length ? `<h4 class="ch4">Details</h4><div class="md">${mdLite(joinSecs(rest))}</div>` : ""}
+      <details class="dhist"><summary>Fields</summary><div class="kv">${Object.keys(i.h).filter(k => !["id", "title", "seed"].includes(k) && !SUGGEST.includes(k)).map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div></details>
+      ${hist ? `<details class="dhist"><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}`;
+  }
   function itemPage(id) {
     const i = I.find(x => x.h.id === id);
     if (!i) return `<button class="back" data-back>← Back</button><p class="none">No item ${esc(id)}.</p>`;
@@ -617,14 +693,12 @@
     return `<button class="back" data-back>← Back</button>
       <div class="ipage"><div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2><span class="st ${esc(i.h.status)}">${esc(i.h.status === "done" ? "review" : i.h.status)}</span>
         ${UI.editing === i.h.id ? "" : startBtn(i, "more") + `<button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>`}</div>
-        ${UI.editing === i.h.id ? editForm(i, false) : `<div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div>`}
+        ${UI.editing === i.h.id ? editForm(i, false) : i.h.status === "done" ? "" : `<div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div>`}
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
-        ${i.h.status === "done" && UI.editing !== i.h.id ? `<div class="ract"><span>Claude marked this done. Check the evidence below, then:</span><span class="sp"></span>
-          <button class="rbtn ok" data-verify="${esc(i.h.id)}">✓ Verify</button><button class="rbtn" data-reopenask="${esc(i.h.id)}">Reopen</button></div>
-          ${UI.reopening === i.h.id ? reopenForm(i) : ""}` : ""}
-        <div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>
+        ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
+          : `<div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>`}
         <h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
-        <p class="foot">Claude's buttons (start, investigate, propose a fix …) and the review arrive in T2. File: <code>.planner/${esc(i.file)}</code></p></div>`;
+        <p class="foot">File: <code>.planner/${esc(i.file)}</code>${R[i.h.id] ? ` · changes: <code>.planner/review/${esc(i.h.id)}.md</code>` : ""}</p></div>`;
   }
   function planTab() {
     const link = P && P.h.plan;
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index 8890fb0..ee20a67 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -111,7 +111,7 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 - `triage`: the user quick-added an item. Fill in your `suggest_*` fields.
 - `explain`: append a saved section to `explain/<ID>.md`, going deeper each time.
 - `chat`: a message on an item. Append your reply to `chat/<ID>.md`.
-- `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with evidence.
+- `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with a summary and evidence, and save its diff (`planner.py review`).
 - `reopen`: a done item came back with a note. Fix it on the same branch and mark it done again.
 - `merge`: the user verified an item that has a branch. Merge it into `main`.
 
@@ -119,7 +119,7 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 
 - `scripts/serve_board.py`: page server (Send, Explain, live status, Tracker files) and the event waiter.
 - `scripts/build_round.py`: ROUND data → page.
-- `scripts/planner.py`: `init` and `seed` for `.planner/`.
+- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook` and `review` (an item branch's diff for its page).
 - `assets/round.html`: the one renderer behind every round, explore and plan page.
 - `assets/tracker.html`: the Tracker.
 - `references/rounds.md`: ROUND fields, question types, sketches, plan pages.
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 06f4338..c3c92e7 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -157,6 +157,23 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .rvcard { border: 1px solid var(--good); background: var(--good-soft); border-radius: 12px; padding: 12px 14px 4px; margin: 12px 0; }
+  .rvcard .rvt { font: 700 12px var(--ui); text-transform: uppercase; letter-spacing: .05em; color: var(--good); }
+  .rvcard .ract { background: var(--card); }
+  .ch4 { margin: 18px 0 6px; font-size: 14px; }
+  .chg { border: 1px solid var(--line); border-radius: 10px; background: var(--card); overflow: hidden; }
+  .chgh { display: flex; gap: 8px; align-items: baseline; padding: 8px 12px; background: var(--soft); font-size: 13px; font-weight: 600; flex-wrap: wrap; }
+  .chgh small { font-weight: 400; color: var(--muted); } .chgh .sp, .dfile summary .sp { flex: 1; }
+  .dcommits { padding: 4px 12px; font-size: 13px; border-top: 1px solid var(--line); } .dcommits ul { margin: 4px 0; padding-left: 18px; }
+  .dcommits summary, .dhist summary { cursor: pointer; color: var(--muted); }
+  .dfile { border-top: 1px solid var(--line); }
+  .dfile summary { display: flex; gap: 8px; align-items: center; padding: 7px 12px; cursor: pointer; font-size: 13px; }
+  .dtag { font-size: 11px; color: var(--muted); border: 1px solid var(--line); border-radius: 6px; padding: 0 5px; }
+  .dad { color: var(--good); font: 600 12px var(--mono, monospace); } .ddl { color: var(--bad); font: 600 12px var(--mono, monospace); }
+  .dbody { overflow-x: auto; max-height: 520px; overflow-y: auto; border-top: 1px solid var(--line); font: 12px/1.45 ui-monospace, Consolas, monospace; }
+  .dln { white-space: pre; padding: 0 12px; min-width: max-content; }
+  .dln.ad { background: var(--good-soft); } .dln.dl { background: var(--bad-soft); } .dln.hk { color: var(--accent); background: var(--accent-soft); }
+  .dhist { margin: 14px 0 4px; font-size: 13px; }
   /* roadmap: more info + saved explanations */
   .rr { display: grid; gap: 0; }
   .rrr { display: flex; gap: 6px; align-items: center; } .rrr .it { flex: 1; min-width: 0; }
@@ -280,15 +297,15 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, Q = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
   let flashMsg = "", flashErr = false;
 
   async function load(force) {
-    const [mf, itf, df, xf, cf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => [])]);
-    const s = JSON.stringify([mf, itf, df, xf, cf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()));
+    const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -310,7 +327,8 @@
     M = (await readAll("milestones", mf)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     I = (await readAll("items", itf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     D = (await readAll("decisions", df)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
-    X = {}; C = {};
+    X = {}; C = {}; R = {};
+    for (const f of rf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("review/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) R[d.h.id] = d; }
     for (const f of cf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("chat/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) C[d.h.id] = d; }
     for (const f of xf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("explain/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) X[d.h.id] = d; }
     const pj = await FS.read("project.md"); P = pj && parseDoc(pj);
@@ -408,8 +426,10 @@
     return `<form class="rnote" data-reopen="${esc(i.h.id)}"><input data-rnote placeholder="What isn't right? Claude gets this note (optional)" maxlength="500" autofocus>
       <button class="rbtn">Reopen</button><button type="button" class="rbtn" data-cancel>Cancel</button></form>`;
   }
+  const verifyLabel = i => i.h.branch && !/merged/.test(i.h.branch) ? "✓ Merge & done" : "✓ Verify";
+  const verifyBtn = i => `<button class="rbtn ok" data-verify="${esc(i.h.id)}" title="${i.h.branch && !/merged/.test(i.h.branch) ? `Confirm it's done; Claude merges ${esc(i.h.branch)} into main` : "Confirm it's done"}">${verifyLabel(i)}</button>`;
   function reviewRow(i) {
-    return `<div><div class="rvr">${itemRow(i)}<button class="rbtn ok" data-verify="${esc(i.h.id)}" title="Confirm it's done">✓ Verify</button>
+    return `<div><div class="rvr">${itemRow(i)}${verifyBtn(i)}
       <button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back to doing">Reopen</button></div>
       ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>`;
   }
@@ -533,7 +553,7 @@
     const inbox = I.filter(i => i.h.status === "inbox"), review = I.filter(i => i.h.status === "done");
     let out = "";
     if (review.length) out += `<div class="rhead"><h3 class="sub">To review <small>${review.length}</small></h3>${review.length > 1 ? `<button class="rbtn" data-verifyall>✓ Verify all ${review.length}</button>` : ""}</div>
-      <p class="foot" style="margin-top:0">Claude marked these done. Open one to see its evidence, then <b>✓ Verify</b> it, or <b>Reopen</b> it with a note for Claude.</p>
+      <p class="foot" style="margin-top:0">Claude marked these done. Open one to read Claude's summary and the changes, then <b>✓ Merge &amp; done</b> (or <b>✓ Verify</b> when there's no branch), or <b>Reopen</b> it with a note for Claude.</p>
       <div class="rv">${review.map(reviewRow).join("")}</div>`;
     out += `<div class="trh"><h3 class="sub">Triage <small>${inbox.length}</small></h3><span class="sp"></span>${inbox.length > 1 ? `<div class="seg"><button class="${UI.table ? "" : "on"}" data-table="0">One at a time</button><button class="${UI.table ? "on" : ""}" data-table="1">Table</button></div>` : ""}</div>`;
     if (!inbox.length) return out + `<p class="none">The inbox is empty. Nice.</p>`;
@@ -610,6 +630,62 @@
     if (ul) out.push("</ul>");
     return out.join("");
   }
+  /* "## Heading" sections of a body, in order */
+  function sections(body) {
+    const out = []; let cur = { h: "", lines: [] };
+    for (const line of (body || "").split("\n")) {
+      const m = /^## (.+)/.exec(line);
+      if (m) { out.push(cur); cur = { h: m[1].trim(), lines: [] }; } else cur.lines.push(line);
+    }
+    out.push(cur);
+    return out.filter(s => s.h || s.lines.join("").trim()).map(s => ({ h: s.h, text: s.lines.join("\n").trim() }));
+  }
+  const joinSecs = ss => ss.map(s => (s.h ? `## ${s.h}\n` : "") + s.text).join("\n\n");
+  /* a git diff as one collapsible block per file, lines coloured */
+  function diffHtml(diff) {
+    const files = diff.split(/^(?=diff --git )/m).filter(s => s.startsWith("diff --git"));
+    if (!files.length) return `<p class="none">No changes outside <code>.planner</code>.</p>`;
+    const many = files.length > 4;
+    return files.map(f => {
+      const lines = f.replace(/\n$/, "").split("\n");
+      const name = ((/^\+\+\+ b\/(.+)$/m.exec(f) || /^--- a\/(.+)$/m.exec(f) || /^diff --git a\/(\S+)/.exec(f)) || [, "?"])[1];
+      const add = lines.filter(l => l.startsWith("+") && !l.startsWith("+++")).length, del = lines.filter(l => l.startsWith("-") && !l.startsWith("---")).length;
+      const tag = /^new file/m.test(f) ? "new" : /^deleted file/m.test(f) ? "deleted" : /^rename from/m.test(f) ? "renamed" : "";
+      const body = lines.filter(l => !/^(diff --git|index |--- |\+\+\+ |new file mode|deleted file mode|similarity index)/.test(l)).map(l => {
+        const c = l.startsWith("@@") ? "hk" : l.startsWith("+") ? "ad" : l.startsWith("-") ? "dl" : /^Binary files/.test(l) ? "hk" : "";
+        return `<div class="dln ${c}">${esc(l) || " "}</div>`;
+      }).join("");
+      return `<details class="dfile"${many ? "" : " open"}><summary><code>${esc(name)}</code>${tag ? `<span class="dtag">${tag}</span>` : ""}<span class="sp"></span><span class="dad">+${add}</span><span class="ddl">−${del}</span></summary><div class="dbody">${body}</div></details>`;
+    }).join("");
+  }
+  function changesBox(i) {
+    const r = R[i.h.id];
+    if (!r) return `<p class="none">${i.h.branch ? `Claude hasn't saved the changes for <code>${esc(i.h.branch)}</code> yet. To see them yourself: <code>git diff main...${esc(i.h.branch.split(" ")[0])}</code>` : "This item has no branch, so there's no diff to show."}</p>`;
+    const ss = sections(r.body), get = h => (ss.find(s => s.h === h) || {}).text || "";
+    const fence = /^(`{3,})diff\n([\s\S]*?)^\1\s*$/m.exec(r.body), diff = fence ? fence[2] : "";
+    const commits = get("Commits").split("\n").filter(l => l.trim() && l !== "(none)");
+    const stat = get("Stat").split("\n").filter(Boolean), total = stat.length ? stat[stat.length - 1].trim() : "";
+    const cut = fence && /The diff is cut at/.test(r.body.slice(fence.index + fence[0].length));
+    return `<div class="chg"><div class="chgh"><span>${esc(total || "No changes")}</span><span class="sp"></span><small>${commits.length} commit${commits.length === 1 ? "" : "s"} on <code>${esc(r.h.branch || "")}</code> · saved ${esc(r.h.made || "")}</small></div>
+      ${commits.length ? `<details class="dcommits"><summary>Commits</summary><ul>${commits.map(c => `<li><code>${esc(c.slice(0, c.indexOf(" ")))}</code> ${esc(c.slice(c.indexOf(" ") + 1))}</li>`).join("")}</ul></details>` : ""}
+      ${diffHtml(diff)}${cut ? `<p class="none">The diff is cut short here; the rest is in git (<code>git diff ${esc(r.h.base || "main")}...${esc(r.h.branch || "")}</code>).</p>` : ""}</div>`;
+  }
+  /* done item: what Claude says changed (Summary, else Evidence), the decision, the diff, the rest */
+  function reviewPanel(i) {
+    const ss = sections(i.body);
+    const top = ss.find(s => /^summary$/i.test(s.h)) || ss.find(s => /^evidence$/i.test(s.h));
+    const rest = ss.filter(s => s !== top && !/^history$/i.test(s.h)), hist = ss.find(s => /^history$/i.test(s.h));
+    const merges = i.h.branch && !/merged/.test(i.h.branch);
+    return `<div class="rvcard"><div class="rvt">Ready for your review</div>
+        <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the changes below.</p>`}</div>
+        <div class="ract"><span>${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
+          ${verifyBtn(i)}<button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back with a note">Reopen</button></div>
+        ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>
+      ${i.h.branch ? `<h4 class="ch4">What changed</h4>${changesBox(i)}` : ""}
+      ${rest.length ? `<h4 class="ch4">Details</h4><div class="md">${mdLite(joinSecs(rest))}</div>` : ""}
+      <details class="dhist"><summary>Fields</summary><div class="kv">${Object.keys(i.h).filter(k => !["id", "title", "seed"].includes(k) && !SUGGEST.includes(k)).map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div></details>
+      ${hist ? `<details class="dhist"><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}`;
+  }
   function itemPage(id) {
     const i = I.find(x => x.h.id === id);
     if (!i) return `<button class="back" data-back>← Back</button><p class="none">No item ${esc(id)}.</p>`;
@@ -617,14 +693,12 @@
     return `<button class="back" data-back>← Back</button>
       <div class="ipage"><div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2><span class="st ${esc(i.h.status)}">${esc(i.h.status === "done" ? "review" : i.h.status)}</span>
         ${UI.editing === i.h.id ? "" : startBtn(i, "more") + `<button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>`}</div>
-        ${UI.editing === i.h.id ? editForm(i, false) : `<div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div>`}
+        ${UI.editing === i.h.id ? editForm(i, false) : i.h.status === "done" ? "" : `<div class="kv">${keys.map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div>`}
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
-        ${i.h.status === "done" && UI.editing !== i.h.id ? `<div class="ract"><span>Claude marked this done. Check the evidence below, then:</span><span class="sp"></span>
-          <button class="rbtn ok" data-verify="${esc(i.h.id)}">✓ Verify</button><button class="rbtn" data-reopenask="${esc(i.h.id)}">Reopen</button></div>
-          ${UI.reopening === i.h.id ? reopenForm(i) : ""}` : ""}
-        <div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>
+        ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
+          : `<div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>`}
         <h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
-        <p class="foot">Claude's buttons (start, investigate, propose a fix …) and the review arrive in T2. File: <code>.planner/${esc(i.file)}</code></p></div>`;
+        <p class="foot">File: <code>.planner/${esc(i.file)}</code>${R[i.h.id] ? ` · changes: <code>.planner/review/${esc(i.h.id)}.md</code>` : ""}</p></div>`;
   }
   function planTab() {
     const link = P && P.h.plan;
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 01c6c4c..7376a43 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -19,6 +19,7 @@ Contents
   decisions/        D-007.md  (T4)
   chat/             BUG-001.md: a conversation about an item ("## you · time" / "## Claude · time" sections)
   explain/          TASK-011.md: Claude's saved explanations of an item, one section per "Explain more"
+  review/           TASK-011.md: the item branch's changes against main (written by `planner.py review`)
   queue/            requests made while no Claude session was listening; the next `wait` runs them first
   status/           claude.json: Claude's heartbeat and current step   (git-ignored)
   events/           requests from a folder-mode page                    (git-ignored)
@@ -51,6 +52,9 @@ suggest_why: One or two sentences: why these links and this priority.
 ## Repro
 - replay capture-0412.bin, frame 37 fails CRC
 
+## Summary
+- what changed and why, in plain words: the first thing the user reads when reviewing
+
 ## Evidence
 - what shows it works (Claude proposes; the user accepts by setting verified)
 
@@ -114,7 +118,14 @@ after handling every event**, or the page shows Claude as not connected.
 3. `git switch -c item/<ID>-<short-slug>` from `main`. Set `status: doing` and `branch:` in the header, and add a history line.
 4. Keep a `## Progress` section on the item as you go: **Now**, **Next** and **Blocked on**, a line each. A new session reads it to pick up where you stopped.
 5. Report each step with `serve_board.py progress` (below), so the strip shows `Claude · <ID> · <step>`.
-6. When it's finished: commit on the branch, set `status: done` and write `## Evidence` (tests run, what you checked). It waits in To review. Verify sends `planner-merge-<ID>`, and Reopen sends `planner-reopen-<ID>`: continue on the same branch.
+6. When it's finished: commit on the branch, set `status: done`, replace `## Progress` with:
+   - `## Summary`: 2–4 bullets in plain words: what changed for the user and why. The item page shows it first.
+   - `## Evidence`: tests run, what you checked, and how the user can check it.
+
+   Then save the diff for the page: `py <skill>/scripts/planner.py review --repo . --item <ID>` (writes
+   `review/<ID>.md`; run it again after any later commit on the branch). It waits in To review, where
+   the button reads **Merge & done**. That sends `planner-merge-<ID>`, and Reopen sends
+   `planner-reopen-<ID>`: continue on the same branch.
 
 One item at a time: never start a second item while one is in doing, unless the user asked for parallel work.
 
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index 017b349..b7648c8 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -39,7 +39,7 @@ import sys
 
 HERE = os.path.dirname(os.path.abspath(__file__))
 PAGE = os.path.join(HERE, "..", "assets", "tracker.html")
-DIRS = ["milestones", "items", "decisions", "explain", "chat", "queue", "status", "events", "rounds", "feedback"]
+DIRS = ["milestones", "items", "decisions", "explain", "chat", "review", "queue", "status", "events", "rounds", "feedback"]
 
 
 def header(fields, body=""):
@@ -285,6 +285,46 @@ def hook(args):
     return 0
 
 
+def git(repo, *a):
+    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
+    if r.returncode:
+        sys.exit("git " + " ".join(a) + ": " + r.stderr.strip())
+    return r.stdout
+
+
+def review(args):
+    """Write .planner/review/<ID>.md: the item branch's changes against main (stat + diff,
+    leaving out .planner itself), which the item page shows under Claude's summary."""
+    repo = os.path.abspath(args.repo)
+    root = os.path.join(repo, ".planner")
+    it = next((h for h, _ in items(root) if h.get("id") == args.item), None)
+    if not it:
+        sys.exit(f"no item {args.item}")
+    branch = (it.get("branch") or "").split(" ")[0]
+    if not branch:
+        sys.exit(f"{args.item} has no branch: field")
+    base = args.base or "main"
+    rng = f"{base}...{branch}"
+    excl = ["--", ".", ":(exclude).planner"]
+    stat = git(repo, "diff", "--stat=100", rng, *excl).rstrip()
+    log = git(repo, "log", "--format=%h %s", f"{base}..{branch}").rstrip()
+    diff = git(repo, "diff", "--no-color", rng, *excl)
+    cut = ""
+    if len(diff) > args.max:
+        diff = diff[:args.max]
+        diff = diff[:diff.rfind("\n") + 1]
+        cut = f"\nThe diff is cut at {args.max // 1000} KB. The full one: `git diff {rng}`\n"
+    os.makedirs(os.path.join(root, "review"), exist_ok=True)
+    out = os.path.join(root, "review", args.item + ".md")
+    fence = "````" if "```" in diff else "```"
+    text = (f"---\nid: {args.item}\nbranch: {branch}\nbase: {base}\nmade: {datetime.now():%Y-%m-%d %H:%M}\n---\n\n"
+            f"## Commits\n{log or '(none)'}\n\n## Stat\n{stat or '(no changes outside .planner)'}\n\n"
+            f"## Diff\n{fence}diff\n{diff}{fence}\n{cut}")
+    with open(out, "w", encoding="utf-8", newline="\n") as fh:
+        fh.write(text)
+    print(out)
+
+
 def main():
     ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
     sub = ap.add_subparsers(dest="cmd", required=True)
@@ -300,10 +340,15 @@ def main():
     ss.add_argument("--repo", required=True)
     hk = sub.add_parser("hook", help="install the session-start hook in <repo>/.claude/settings.local.json")
     hk.add_argument("--repo", required=True)
+    rv = sub.add_parser("review", help="write .planner/review/<ID>.md (the item branch's diff) for the item page")
+    rv.add_argument("--repo", required=True)
+    rv.add_argument("--item", required=True)
+    rv.add_argument("--base", help="branch to compare with (default main)")
+    rv.add_argument("--max", type=int, default=400000, help="cut the diff at this many characters")
     args = ap.parse_args()
     if not os.path.isfile(PAGE):
         sys.exit(f"missing {PAGE}")
-    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook}[args.cmd](args)
+    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review}[args.cmd](args)
 
 
 if __name__ == "__main__":
````
