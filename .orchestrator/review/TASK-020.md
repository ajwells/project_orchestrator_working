---
id: TASK-020
branch: item/TASK-020-discovery-round-for-a-feature
base: main
made: 2026-11-30 22:48
---

## Commits
5b7c54c TASK-020: discovery round for a feature, plan change diff, change log

## Stat
 examples/msgdef/.planner/planner.html | 61 +++++++++++++++++++++++++++++++++++++++++++++++++++++--
 skill/planner/assets/tracker.html     | 61 +++++++++++++++++++++++++++++++++++++++++++++++++++++--
 skill/planner/references/rounds.md    |  9 ++++++++
 skill/planner/references/tracker.md   | 61 +++++++++++++++++++++++++++++++++++++++++++++++++++++++
 4 files changed, 188 insertions(+), 4 deletions(-)

## Diff
````diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index fd2b4af..d5bb33a 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -140,6 +140,11 @@
   .kv { display: grid; grid-template-columns: 110px 1fr; gap: 4px 12px; font-size: 13.5px; margin: 14px 0; padding: 12px 0; border-block: 1px solid var(--line); }
   .kv span:nth-child(odd) { color: var(--muted); }
   .md h4 { margin: 16px 0 4px; font-size: 14px; } .md p, .md ul { margin: 4px 0; font-size: 14px; }
+  /* TASK-020: plan changes (a feature's discovery round -> a diff of the milestones -> the change log) */
+  .pc { border: 1px solid var(--line); border-radius: 12px; padding: 10px 14px 2px; margin: 10px 0; background: var(--card); }
+  .pch { display: flex; gap: 8px; align-items: baseline; flex-wrap: wrap; font-size: 14px; } .pch .sp { flex: 1; } .pch small { color: var(--muted); }
+  .pc .chg { margin-top: 8px; } .pc .ract { margin: 10px 0; }
+  .pclog { margin: 4px 0 0; padding-left: 18px; font-size: 13.5px; } .pclog li { margin: 2px 0; }
   /* TASK-019: what a new Claude session reads first */
   .rolist { list-style: none; margin: 10px 0 8px; padding: 0; display: grid; gap: 6px; grid-template-columns: minmax(0, 1fr); }
   .rorow { display: flex; gap: 10px; align-items: center; padding: 7px 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); font-size: 14px; cursor: grab; min-width: 0; }
@@ -387,6 +392,7 @@
 
   /* ---------- state ---------- */
   let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let PC = [], CL = "";   /* TASK-020: plan-changes/PC-*.md and plan-changes/CHANGELOG.md */
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -395,7 +401,8 @@
   async function load(force) {
     const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
     const dpf = await FS.list("drops").catch(() => []);
-    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort()]));
+    const pcf = (await FS.list("plan-changes").catch(() => [])).filter(f => f.name.endsWith(".md"));
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort(), pcf.map(f => f.name + ":" + f.mtime).sort()]));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -437,6 +444,8 @@
     for (const f of cf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("chat/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) C[d.h.id] = d; }
     for (const f of xf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("explain/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) X[d.h.id] = d; }
     const pj = await FS.read("project.md"); P = pj && parseDoc(pj);
+    PC = (await readAll("plan-changes", pcf.filter(f => f.name !== "CHANGELOG.md"))).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
+    CL = pcf.some(f => f.name === "CHANGELOG.md") ? (await FS.read("plan-changes/CHANGELOG.md")) || "" : "";
     return true;
   }
   async function refresh(force) {
@@ -669,6 +678,7 @@
       <div class="xask">${waiting
         ? `<span class="xwait">${claudeOn() ? `Claude is ${WORK[a.kind].doing}; it appears in the item by itself` : `Asked to ${WORK[a.kind].label.toLowerCase()}. Claude does it when a session connects to this project`}</span>`
         : kinds.map(k => `<button class="rbtn" data-work="${k}" data-id="${esc(id)}" title="${WORK[k].tip}">${WORK[k].label}</button>`).join("")
+          + (i.h.type === "feature" && ["inbox", "planned"].includes(i.h.status) ? `<button class="rbtn" data-discover="${esc(id)}" title="Claude asks you a short round of questions about this feature, then proposes a change to the plan for you to approve">Run a discovery round</button>` : "")
           + `<span class="foot" style="margin:0">${kinds.length > 1 ? "Not ready for a fix? Claude can look first. Nothing in the code changes." : "Claude checks it again and adds what it finds."}</span>`}</div></div>`;
   }
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
@@ -1075,12 +1085,37 @@
         <p class="foot">When a session starts here, it gets the commands, then these, top first. Drag to change the order; it's saved as <code>read_order:</code> in <code>.planner/project.md</code>.</p>
         <ol class="rolist">${o.map((k, n) => `<li class="rorow" draggable="true" data-rodrag="${k}"><span class="grip">⋮⋮</span><span class="rn">${n + 1}</span><b>${esc(RO_TXT[k][0])}</b><span class="rd">${esc(RO_TXT[k][1])}</span></li>`).join("")}</ol></div>`;
   }
+  /* TASK-020: a feature's discovery round ends in a plan change (plan-changes/PC-NNN.md): a diff of the milestone files
+     for you to approve. Approved ones are applied by Claude and logged in plan-changes/CHANGELOG.md. */
+  function planChangesCard() {
+    const open = PC.filter(p => String(p.h.status || "proposed").toLowerCase() === "proposed");
+    const log = CL.split(/\r?\n/).filter(l => /^\s*[-*]\s+/.test(l)).map(l => l.replace(/^\s*[-*]\s+/, "")).reverse();
+    /* a plain unified diff gets git's "diff --git" line per file, so diffHtml() can split it */
+    const asGit = d => /^diff --git /m.test(d) ? d : d.replace(/^--- (?:a\/)?(\S+).*\n(?=\+\+\+ )/gm, (m, p) => `diff --git a/${p} b/${p}\n` + m);
+    const one = p => {
+      const body = p.body.replace(/\r\n/g, "\n"), ss = sections(body), why = ss.find(s => /^why$/i.test(s.h));
+      const fence = /^(`{3,})diff\n([\s\S]*?)^\1\s*$/m.exec(body), it = I.find(x => x.h.id === p.h.item);
+      return `<div class="pc"><div class="pch"><span class="iid task">${esc(p.h.id)}</span><b>${esc(p.h.title || (it ? it.h.title : ""))}</b>
+          ${p.h.item ? `<span>from <button class="lnk" data-item="${esc(p.h.item)}">${esc(p.h.item)}</button></span>` : ""}<span class="sp"></span><small>proposed ${esc(p.h.made || "")}</small></div>
+        ${why ? `<div class="md">${mdLite(why.text)}</div>` : ""}
+        <div class="chg">${fence && fence[2].trim() ? diffHtml(asGit(fence[2])) : `<p class="none" style="margin:8px 12px">No diff in <code>.planner/${esc(p.file)}</code>.</p>`}</div>
+        <div class="ract"><span>Nothing in the plan changes until you approve. Claude then applies it to the milestones and logs it.</span><span class="sp"></span>
+          <button class="rbtn ok" data-pcok="${esc(p.h.id)}">✓ Approve</button><button class="rbtn" data-pcno="${esc(p.h.id)}" title="Turn it down with a note for Claude">Not this…</button></div>
+        ${UI.pcnoting === p.h.id ? `<form class="rnote" data-pcreject="${esc(p.h.id)}"><input data-rnote placeholder="What's wrong with it? Claude gets this note" maxlength="500" autofocus>
+          <button class="rbtn">Turn down</button><button type="button" class="rbtn" data-pcnocancel>Cancel</button></form>` : ""}</div>`;
+    };
+    return `<div class="card2"><h3>Plan changes</h3>
+        ${open.length ? open.map(one).join("") : `<p class="none">No plan changes waiting. A feature's <b>Run a discovery round</b> ends in one, shown here as a diff of the milestones for you to approve.</p>`}
+        <h4 class="ch4">Change log</h4>
+        ${log.length ? `<ul class="pclog">${log.map(l => `<li>${esc(l)}</li>`).join("")}</ul>` : `<p class="none">Nothing changed in the plan yet. Approved changes are listed here, newest first (<code>.planner/plan-changes/CHANGELOG.md</code>).</p>`}</div>`;
+  }
   function planTab() {
     const link = P && P.h.plan;
     return `<div class="card2"><h3>The plan</h3>
         ${link ? `<p>The full plan page: <a href="${esc(link)}" target="_blank" rel="noopener">${esc(link)} ↗</a>${FS.kind !== "server" && !/^https?:/.test(link) ? ` <small>(needs the server)</small>` : ""}</p>`
           : `<p class="none">No plan page linked yet. Add <code>plan: &lt;address&gt;</code> to <code>.planner/project.md</code>.</p>`}
-        <p class="foot">The plan living inside this page, with its change log, arrives with the plan-change work in T5. Below: the plan in brief.</p></div>`
+        <p class="foot">Below: changes Claude proposes to the plan, the change log, and the plan in brief.</p></div>`
+      + planChangesCard()
       + readOrderCard()
       + M.map(m => `<div class="ms"><div class="mh"><span class="mid">${esc(m.h.id)}</span><span class="mname">${esc(m.h.name)}</span></div>
           ${bullets(m.body, "What gets built").length ? `<div class="dw"><b>Builds:</b> ${bullets(m.body, "What gets built").map(esc).join(" · ")}</div>` : ""}
@@ -1498,6 +1533,28 @@
     const b = e.target.closest("[data-roreset]"); if (!b) return;
     run(() => saveReadOrder(null), "Back to the default order");
   });
+  /* TASK-020: Run a discovery round (feature items); plan changes: ✓ Approve / Not this… */
+  app.addEventListener("click", e => {
+    const b = e.target.closest("button"); if (!b) return;
+    const d = b.dataset, pc = id => PC.find(x => x.h.id === id);
+    if (d.discover) run(() => askClaude("discover", d.discover), claudeOn() ? `Asked Claude for a discovery round on ${d.discover}` : `${d.discover}: the discovery round is queued until a Claude session connects`);
+    else if (d.pcok) { const x = pc(d.pcok); if (x) run(async () => { await saveItem(x, { status: "approved" }, "you approved it"); await askClaude("planchange", x.h.id, "approve"); },
+      `${x.h.id} approved${claudeOn() ? "; Claude applies it to the milestones" : "; Claude applies it when a session connects"}`); }
+    else if (d.pcno) { UI.pcnoting = UI.pcnoting === d.pcno ? null : d.pcno; saveUI(); render();
+      const f = document.querySelector("[data-pcreject] [data-rnote]"); if (f) f.focus(); }
+    else if ("pcnocancel" in d) { UI.pcnoting = null; saveUI(); render(); }
+  });
+  app.addEventListener("submit", e => {
+    const id = e.target.dataset.pcreject; if (!id) return;
+    e.preventDefault();
+    const x = PC.find(y => y.h.id === id); if (!x) return;
+    const note = (e.target.querySelector("[data-rnote]").value || "").trim();
+    UI.pcnoting = null; saveUI();
+    run(async () => {
+      await saveItem(x, { status: "rejected" }, `you turned it down${note ? ": " + note.replace(/\s+/g, " ") : ""}`);
+      await askClaude("planchange", id, note);
+    }, `${id} turned down; the plan stays as it is`);
+  });
   /* board: drag between columns = status; inside planned = order */
   let dragId = null;
   app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index fd2b4af..d5bb33a 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -140,6 +140,11 @@
   .kv { display: grid; grid-template-columns: 110px 1fr; gap: 4px 12px; font-size: 13.5px; margin: 14px 0; padding: 12px 0; border-block: 1px solid var(--line); }
   .kv span:nth-child(odd) { color: var(--muted); }
   .md h4 { margin: 16px 0 4px; font-size: 14px; } .md p, .md ul { margin: 4px 0; font-size: 14px; }
+  /* TASK-020: plan changes (a feature's discovery round -> a diff of the milestones -> the change log) */
+  .pc { border: 1px solid var(--line); border-radius: 12px; padding: 10px 14px 2px; margin: 10px 0; background: var(--card); }
+  .pch { display: flex; gap: 8px; align-items: baseline; flex-wrap: wrap; font-size: 14px; } .pch .sp { flex: 1; } .pch small { color: var(--muted); }
+  .pc .chg { margin-top: 8px; } .pc .ract { margin: 10px 0; }
+  .pclog { margin: 4px 0 0; padding-left: 18px; font-size: 13.5px; } .pclog li { margin: 2px 0; }
   /* TASK-019: what a new Claude session reads first */
   .rolist { list-style: none; margin: 10px 0 8px; padding: 0; display: grid; gap: 6px; grid-template-columns: minmax(0, 1fr); }
   .rorow { display: flex; gap: 10px; align-items: center; padding: 7px 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); font-size: 14px; cursor: grab; min-width: 0; }
@@ -387,6 +392,7 @@
 
   /* ---------- state ---------- */
   let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let PC = [], CL = "";   /* TASK-020: plan-changes/PC-*.md and plan-changes/CHANGELOG.md */
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -395,7 +401,8 @@
   async function load(force) {
     const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
     const dpf = await FS.list("drops").catch(() => []);
-    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort()]));
+    const pcf = (await FS.list("plan-changes").catch(() => [])).filter(f => f.name.endsWith(".md"));
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort(), pcf.map(f => f.name + ":" + f.mtime).sort()]));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -437,6 +444,8 @@
     for (const f of cf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("chat/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) C[d.h.id] = d; }
     for (const f of xf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("explain/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) X[d.h.id] = d; }
     const pj = await FS.read("project.md"); P = pj && parseDoc(pj);
+    PC = (await readAll("plan-changes", pcf.filter(f => f.name !== "CHANGELOG.md"))).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
+    CL = pcf.some(f => f.name === "CHANGELOG.md") ? (await FS.read("plan-changes/CHANGELOG.md")) || "" : "";
     return true;
   }
   async function refresh(force) {
@@ -669,6 +678,7 @@
       <div class="xask">${waiting
         ? `<span class="xwait">${claudeOn() ? `Claude is ${WORK[a.kind].doing}; it appears in the item by itself` : `Asked to ${WORK[a.kind].label.toLowerCase()}. Claude does it when a session connects to this project`}</span>`
         : kinds.map(k => `<button class="rbtn" data-work="${k}" data-id="${esc(id)}" title="${WORK[k].tip}">${WORK[k].label}</button>`).join("")
+          + (i.h.type === "feature" && ["inbox", "planned"].includes(i.h.status) ? `<button class="rbtn" data-discover="${esc(id)}" title="Claude asks you a short round of questions about this feature, then proposes a change to the plan for you to approve">Run a discovery round</button>` : "")
           + `<span class="foot" style="margin:0">${kinds.length > 1 ? "Not ready for a fix? Claude can look first. Nothing in the code changes." : "Claude checks it again and adds what it finds."}</span>`}</div></div>`;
   }
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
@@ -1075,12 +1085,37 @@
         <p class="foot">When a session starts here, it gets the commands, then these, top first. Drag to change the order; it's saved as <code>read_order:</code> in <code>.planner/project.md</code>.</p>
         <ol class="rolist">${o.map((k, n) => `<li class="rorow" draggable="true" data-rodrag="${k}"><span class="grip">⋮⋮</span><span class="rn">${n + 1}</span><b>${esc(RO_TXT[k][0])}</b><span class="rd">${esc(RO_TXT[k][1])}</span></li>`).join("")}</ol></div>`;
   }
+  /* TASK-020: a feature's discovery round ends in a plan change (plan-changes/PC-NNN.md): a diff of the milestone files
+     for you to approve. Approved ones are applied by Claude and logged in plan-changes/CHANGELOG.md. */
+  function planChangesCard() {
+    const open = PC.filter(p => String(p.h.status || "proposed").toLowerCase() === "proposed");
+    const log = CL.split(/\r?\n/).filter(l => /^\s*[-*]\s+/.test(l)).map(l => l.replace(/^\s*[-*]\s+/, "")).reverse();
+    /* a plain unified diff gets git's "diff --git" line per file, so diffHtml() can split it */
+    const asGit = d => /^diff --git /m.test(d) ? d : d.replace(/^--- (?:a\/)?(\S+).*\n(?=\+\+\+ )/gm, (m, p) => `diff --git a/${p} b/${p}\n` + m);
+    const one = p => {
+      const body = p.body.replace(/\r\n/g, "\n"), ss = sections(body), why = ss.find(s => /^why$/i.test(s.h));
+      const fence = /^(`{3,})diff\n([\s\S]*?)^\1\s*$/m.exec(body), it = I.find(x => x.h.id === p.h.item);
+      return `<div class="pc"><div class="pch"><span class="iid task">${esc(p.h.id)}</span><b>${esc(p.h.title || (it ? it.h.title : ""))}</b>
+          ${p.h.item ? `<span>from <button class="lnk" data-item="${esc(p.h.item)}">${esc(p.h.item)}</button></span>` : ""}<span class="sp"></span><small>proposed ${esc(p.h.made || "")}</small></div>
+        ${why ? `<div class="md">${mdLite(why.text)}</div>` : ""}
+        <div class="chg">${fence && fence[2].trim() ? diffHtml(asGit(fence[2])) : `<p class="none" style="margin:8px 12px">No diff in <code>.planner/${esc(p.file)}</code>.</p>`}</div>
+        <div class="ract"><span>Nothing in the plan changes until you approve. Claude then applies it to the milestones and logs it.</span><span class="sp"></span>
+          <button class="rbtn ok" data-pcok="${esc(p.h.id)}">✓ Approve</button><button class="rbtn" data-pcno="${esc(p.h.id)}" title="Turn it down with a note for Claude">Not this…</button></div>
+        ${UI.pcnoting === p.h.id ? `<form class="rnote" data-pcreject="${esc(p.h.id)}"><input data-rnote placeholder="What's wrong with it? Claude gets this note" maxlength="500" autofocus>
+          <button class="rbtn">Turn down</button><button type="button" class="rbtn" data-pcnocancel>Cancel</button></form>` : ""}</div>`;
+    };
+    return `<div class="card2"><h3>Plan changes</h3>
+        ${open.length ? open.map(one).join("") : `<p class="none">No plan changes waiting. A feature's <b>Run a discovery round</b> ends in one, shown here as a diff of the milestones for you to approve.</p>`}
+        <h4 class="ch4">Change log</h4>
+        ${log.length ? `<ul class="pclog">${log.map(l => `<li>${esc(l)}</li>`).join("")}</ul>` : `<p class="none">Nothing changed in the plan yet. Approved changes are listed here, newest first (<code>.planner/plan-changes/CHANGELOG.md</code>).</p>`}</div>`;
+  }
   function planTab() {
     const link = P && P.h.plan;
     return `<div class="card2"><h3>The plan</h3>
         ${link ? `<p>The full plan page: <a href="${esc(link)}" target="_blank" rel="noopener">${esc(link)} ↗</a>${FS.kind !== "server" && !/^https?:/.test(link) ? ` <small>(needs the server)</small>` : ""}</p>`
           : `<p class="none">No plan page linked yet. Add <code>plan: &lt;address&gt;</code> to <code>.planner/project.md</code>.</p>`}
-        <p class="foot">The plan living inside this page, with its change log, arrives with the plan-change work in T5. Below: the plan in brief.</p></div>`
+        <p class="foot">Below: changes Claude proposes to the plan, the change log, and the plan in brief.</p></div>`
+      + planChangesCard()
       + readOrderCard()
       + M.map(m => `<div class="ms"><div class="mh"><span class="mid">${esc(m.h.id)}</span><span class="mname">${esc(m.h.name)}</span></div>
           ${bullets(m.body, "What gets built").length ? `<div class="dw"><b>Builds:</b> ${bullets(m.body, "What gets built").map(esc).join(" · ")}</div>` : ""}
@@ -1498,6 +1533,28 @@
     const b = e.target.closest("[data-roreset]"); if (!b) return;
     run(() => saveReadOrder(null), "Back to the default order");
   });
+  /* TASK-020: Run a discovery round (feature items); plan changes: ✓ Approve / Not this… */
+  app.addEventListener("click", e => {
+    const b = e.target.closest("button"); if (!b) return;
+    const d = b.dataset, pc = id => PC.find(x => x.h.id === id);
+    if (d.discover) run(() => askClaude("discover", d.discover), claudeOn() ? `Asked Claude for a discovery round on ${d.discover}` : `${d.discover}: the discovery round is queued until a Claude session connects`);
+    else if (d.pcok) { const x = pc(d.pcok); if (x) run(async () => { await saveItem(x, { status: "approved" }, "you approved it"); await askClaude("planchange", x.h.id, "approve"); },
+      `${x.h.id} approved${claudeOn() ? "; Claude applies it to the milestones" : "; Claude applies it when a session connects"}`); }
+    else if (d.pcno) { UI.pcnoting = UI.pcnoting === d.pcno ? null : d.pcno; saveUI(); render();
+      const f = document.querySelector("[data-pcreject] [data-rnote]"); if (f) f.focus(); }
+    else if ("pcnocancel" in d) { UI.pcnoting = null; saveUI(); render(); }
+  });
+  app.addEventListener("submit", e => {
+    const id = e.target.dataset.pcreject; if (!id) return;
+    e.preventDefault();
+    const x = PC.find(y => y.h.id === id); if (!x) return;
+    const note = (e.target.querySelector("[data-rnote]").value || "").trim();
+    UI.pcnoting = null; saveUI();
+    run(async () => {
+      await saveItem(x, { status: "rejected" }, `you turned it down${note ? ": " + note.replace(/\s+/g, " ") : ""}`);
+      await askClaude("planchange", id, note);
+    }, `${id} turned down; the plan stays as it is`);
+  });
   /* board: drag between columns = status; inside planned = order */
   let dragId = null;
   app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
diff --git a/skill/planner/references/rounds.md b/skill/planner/references/rounds.md
index a71a7c7..07633f3 100644
--- a/skill/planner/references/rounds.md
+++ b/skill/planner/references/rounds.md
@@ -110,6 +110,15 @@ plan: {
 Tags: `ok` confirmed (cite the round), `dv` follows from scope, `as` assumption, `op` open decision (cite `Qn`).
 Every item gets a ✎ flag the user can use; flagged items arrive in the feedback.
 
+### A feature's discovery round
+
+For one new feature on the Tracker (the user pressed **Run a discovery round** on it): the same
+round page, kept short. `id: "<ID>-discover"`, `label` naming the item, playback of what the item
+says so far, 2–4 questions about the feature only, and `nextOptions` that fit: usually
+`[["plan", "Propose the plan change", "A diff of the milestones for you to approve."], ["ask", "Keep asking", "Another small round."]]`.
+The answers become a plan change, not a plan page: see `references/tracker.md`,
+"A feature's discovery round".
+
 ## 6. Timeline
 
 Every page shows where the project is. List every round so far, including this one:
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 37cbcb8..6383787 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -21,6 +21,7 @@ Contents
   explain/          TASK-011.md: Claude's saved explanations of an item, one section per "Explain more"
   drops/            <DROP>.json: a log or capture the user dropped on the page; <DROP>.md: what Claude drafted from it
   review/           TASK-011.md: the item branch's changes against main (written by `planner.py review`)
+  plan-changes/     PC-001.md: a change to the milestones proposed after a feature's discovery round; CHANGELOG.md
   queue/            requests made while no Claude session was listening; the next `wait` runs them first
   status/           claude.json: Claude's heartbeat and current step   (git-ignored)
   events/           requests from a folder-mode page                    (git-ignored)
@@ -125,12 +126,72 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-investigate-<ID>` | the user wants the cause found before any fix. Read the code, logs and history, reproduce it if you can, and change no code. Add `## Findings · YYYY-MM-DD HH:MM` to the item (above `## History`): what happens, the likely cause with file:line references, how sure you are, and which button would fit next (Propose a fix, Gather evidence, or plan it), without describing a fix. No fix, no code sketch and no "the fix is…" line: that belongs to Propose a fix. Keep earlier Findings sections. |
 | `planner-propose-<ID>` | the user wants a fix proposed, not made. Change no code. Add `## Proposed fix · YYYY-MM-DD HH:MM` to the item: the change in a few bullets (files, approach), why this one, the risks and how you'd test it, and a short diff sketch if it helps. The page shows **Approve & start** and **Not this…** under it. Approval sets `approved: Proposed fix · <time>` and sends `planner-start-<ID>` with `note: approved fix: …`: build that proposal, not a different one. **Not this…** arrives as a chat message: answer it, and write a new `## Proposed fix` section if asked. |
 | `planner-evidence-<ID>` | the user wants proof that something works or doesn't. Run the tests, scripts or replays that bear on it and change no code. Add `## Evidence gathered · YYYY-MM-DD HH:MM`: what you ran (exact commands), what came out, and what it shows. On a done item, this is extra proof for the review. |
+| `planner-discover-<ID>` | the user pressed **Run a discovery round** on a feature item. Build a short round about it; see "A feature's discovery round" below. |
+| `planner-planchange-<PC>` | the user answered plan change `<PC>` on the Plan tab. `note: approve` (file now `status: approved`): apply its diff to the milestone files and log it. Any other note (file now `status: rejected`): change nothing; the note is why. See "A feature's discovery round" below. |
 | `planner-drop-<DROP>` | the user dropped a log or capture on Needs you; `note` is the file name. Read `drops/<DROP>.json`: `name`, `size`, `kind` (`text` with `parts: [{from, text}]`, where `from` is the first line number of each part, and `cut` when the middle of a big file was left out; or `binary` with `base64`). Draft one **inbox** item per distinct problem (group repeats of the same error into one, skip noise), each with `source: drop`, `drop: <DROP>`, `lines: 120-134, 300` (the real line numbers it points at), `suggest_*` triage, and a `## From the log` section: what happens, how often, and why you think it's a problem. For binary captures, point at offsets or frames in the text instead of `lines:`. Check existing items first and use `suggest_dup` rather than drafting a duplicate. Then write `drops/<DROP>.md` (`id: <DROP>`, `name:`, `items: BUG-004, BUG-005`) with a few lines on what you found and what you skipped: the page shows it next to the file. |
 | `planner-cancel-<ID>` | the user pressed **■ Stop** on the item in doing. Stop at a safe point: commit whatever is on the branch as `wip: <ID> stopped (<what was in progress>)` (even if tests fail), switch back to `main` (for a worktree item, leave the worktree), set `status: planned`, keep `branch:` (and `base:`/`worktree:`), update `## Progress` so a later start can resume, add a history line, and `progress --item <ID> --done`. Never merge, reset or delete anything. Then start the next queued item as usual. A later `start` on it: switch to its existing branch and carry on from the Progress note. |
 | `planner-decision-<ID>` | the user turned down a proposed decision (`decisions/<ID>.md` is now `status: rejected`); `note` says why. Read the decision and the note. Answer in the decision's `## History`, or write a new proposed decision that `supersedes: <ID>`, and adapt your work to it (undo or change what the call led to). If the note is empty, ask on a round page what's wrong. |
 | `planner-merge-<ID>` | the user verified an item that has a `branch:`. `git switch main`, `git merge --no-ff <branch>`, delete the branch (after `planner.py worktree --remove` if the item has a `worktree:`), add a history line. On a conflict, stop and explain it in the item's chat. |
 | `planner-reopen-<ID>` | the user sent a done item back (status is now `doing`); `note` says what isn't right. Read the item, fix it, and mark it done again with new `## Evidence`. If the note is empty, ask on a round page what's wrong. |
 
+### A feature's discovery round
+
+A new feature gets its own short round of questions before it changes the plan. The answers become a
+proposed **plan change**: a diff of the milestone files that the user approves or turns down on the
+Plan tab, and approved changes are kept in a change log.
+
+1. **On `planner-discover-<ID>`:** build a short round about that feature, as in SKILL.md ("A round,
+   start to finish"): playback first (what you take the feature to be, from the item, its chat and
+   explanation), then 2–4 questions about what it should do, where it fits the milestones, and what
+   "done" means for it. Use the board name `<ID>-discover` (the round's `id`, so the page is
+   `<ID>-discover.html`), and link it from the item: `round: <ID>-discover.html` in the header, plus a
+   history line. Tell the user in a line or two where the round is.
+2. **When that round is sent** (`feedback-<ID>-discover`): handle it as any sent round (status
+   messages while you work), then write a plan change, `.planner/plan-changes/PC-NNN.md` (the next free
+   number):
+
+   ````
+   ---
+   id: PC-001
+   item: FEAT-012
+   title: Add replay export to M2           # optional, one line
+   status: proposed                         # proposed · approved · rejected
+   made: 2026-11-30 14:05
+   ---
+
+   ## Why
+   - what the round's answers say, citing them ("Q2: export only the failing frames", "playback ✓ 3")
+
+   ## Change
+   ```diff
+   diff --git a/milestones/M2.md b/milestones/M2.md
+   --- a/milestones/M2.md
+   +++ b/milestones/M2.md
+   @@ -6,3 +6,4 @@
+    ## What gets built
+    - replay viewer
+   +- export the failing frames as a .bin capture
+   ```
+
+   ## History
+   - 2026-11-30 14:05 Claude proposed it from round FEAT-012-discover
+   ````
+
+   `## Change` is a unified diff against the current `.planner/milestones/*.md`, paths relative to
+   `.planner`, one `diff --git` header per file (as `git diff --no-index` writes it); a new milestone is
+   a `new file` diff. Change only milestone files, and nothing yet: the diff is a proposal. Finish the
+   round's status with `--state done` and say in the terminal that the change waits on the Plan tab.
+   If the answers don't change the plan, write no plan change: say so on the item (history line) and in the terminal.
+3. **When the user approves** (`planner-planchange-<PC>`, `note: approve`): apply the diff to the
+   milestone files (check it still applies; if a milestone changed since, redo the diff as a new plan
+   change instead of forcing it), add a history line to the plan change, and append one line to
+   `.planner/plan-changes/CHANGELOG.md` (create it with a `# Plan change log` heading):
+   `- YYYY-MM-DD · PC-001 · FEAT-012 · one-line summary`. The Plan tab shows the log newest first.
+   If the item isn't linked to the milestone it now belongs to, suggest it in `suggest_links` (the user links it).
+4. **When the user turns it down** (`note` is their reason, `status: rejected`): change nothing in
+   the milestones and don't log it. Read the note; answer with a history line on the plan change, or a
+   new plan change if the note says what to do instead, or another short round if it's unclear.
+
 ### Starting an item (`planner-start-<ID>`)
 
 1. If `note` says `queue after X` (the page has set `queued: after X` on the item), Claude is still busy with X. Leave it planned, and start it **as soon as X is done** (waiting for review), without waiting for the user's verify. If X is merged by then, branch from `main`; if not, stack it on X (below). When you start it, delete the `queued:` field.
````
