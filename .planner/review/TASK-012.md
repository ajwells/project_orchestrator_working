---
id: TASK-012
branch: item/TASK-012-investigate
base: main
made: 2026-11-30 17:49
---

## Commits
62d42d6 TASK-012: Investigate, Propose a fix, Gather evidence buttons; Approve & start for a proposed fix

## Stat
 examples/msgdef/.planner/planner.html | 50 ++++++++++++++++++++++++++++++++++++++++++++++----
 skill/planner/SKILL.md                |  1 +
 skill/planner/assets/tracker.html     | 50 ++++++++++++++++++++++++++++++++++++++++++++++----
 skill/planner/references/tracker.md   |  3 +++
 4 files changed, 96 insertions(+), 8 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index c3c92e7..898d5d9 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -157,6 +157,7 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .work .xask { flex-wrap: wrap; } .work .ract.prop { background: var(--accent-soft); }
   .rvcard { border: 1px solid var(--good); background: var(--good-soft); border-radius: 12px; padding: 12px 14px 4px; margin: 12px 0; }
   .rvcard .rvt { font: 700 12px var(--ui); text-transform: uppercase; letter-spacing: .05em; color: var(--good); }
   .rvcard .ract { background: var(--card); }
@@ -299,7 +300,7 @@
   /* ---------- state ---------- */
   let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
-  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {};
+  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
   let flashMsg = "", flashErr = false;
 
@@ -469,7 +470,28 @@
     return `<div class="det"><div class="chips2">${chips.map(c => `<span>${esc(c)}</span>`).join("")}</div>
       ${body ? `<div class="md">${mdLite(body)}</div>` : `<p class="none" style="margin:4px 0">No description yet. Explain more asks Claude for one.</p>`}
       ${ms && bullets(ms.body, "Done when").length ? `<p class="foot" style="margin:6px 0 0"><b>${esc(ms.h.id)} is done when:</b> ${bullets(ms.body, "Done when").map(esc).join(" · ")}</p>` : ""}
-      ${explainBox(i)}</div>`;
+      ${explainBox(i)}${workBox(i)}</div>`;
+  }
+  /* Investigate / Propose a fix / Gather evidence: Claude works on an item without changing code.
+     Results land in the item as "## Findings · time", "## Proposed fix · time", "## Evidence gathered · time". */
+  const WORK = {
+    investigate: { label: "Investigate", sec: "Findings", doing: "investigating", tip: "Claude looks for the cause and writes up what it found. No code changes" },
+    propose: { label: "Propose a fix", sec: "Proposed fix", doing: "writing a fix proposal", tip: "Claude proposes a fix for you to approve before any code changes" },
+    evidence: { label: "Gather evidence", sec: "Evidence gathered", doing: "gathering evidence", tip: "Claude runs and checks things to show whether it works or not. No code changes" } };
+  const workSecs = (i, sec) => (i.body.match(new RegExp("^##\\s+" + sec + "\\b.*$", "gmi")) || []);
+  function workBox(i) {
+    if (["doing", "dismissed", "merged"].includes(i.h.status)) return "";
+    const id = i.h.id, a = UI.asking[id];
+    const waiting = a && WORK[a.kind] && workSecs(i, WORK[a.kind].sec).length <= a.n && Date.now() - a.t < 60 * 60e3;
+    const props = workSecs(i, "Proposed fix"), lastProp = props.length ? props[props.length - 1].replace(/^##\s+/, "") : "";
+    const approved = lastProp && (i.h.approved || "") === lastProp;
+    const kinds = ["done", "verified"].includes(i.h.status) ? ["evidence"] : ["investigate", "propose", "evidence"];
+    return `<div class="work">${lastProp && !approved && ["inbox", "planned", "later"].includes(i.h.status) ? `<div class="ract prop"><span><b>Claude proposed a fix</b> (above). Nothing changes until you approve it.</span><span class="sp"></span>
+          <button class="rbtn ok" data-approve="${esc(id)}" title="Claude starts the item and builds this fix">▶ Approve &amp; start</button><button class="rbtn" data-notthis="${esc(id)}" title="Tell Claude what to change in the chat">Not this…</button></div>` : ""}
+      <div class="xask">${waiting
+        ? `<span class="xwait">${claudeOn() ? `Claude is ${WORK[a.kind].doing}; it appears in the item by itself` : `Asked to ${WORK[a.kind].label.toLowerCase()}. Claude does it when a session connects to this project`}</span>`
+        : kinds.map(k => `<button class="rbtn" data-work="${k}" data-id="${esc(id)}" title="${WORK[k].tip}">${WORK[k].label}</button>`).join("")
+          + `<span class="foot" style="margin:0">${kinds.length > 1 ? "Not ready for a fix? Claude can look first. Nothing in the code changes." : "Claude checks it again and adds what it finds."}</span>`}</div></div>`;
   }
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
   function startBtn(i, cls) {
@@ -575,7 +597,7 @@
         <button class="mini" data-tnav="-1" ${k === 0 ? "disabled" : ""}>←</button><button class="mini" data-tnav="1" ${k === inbox.length - 1 ? "disabled" : ""}>→</button></div>
       <div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2></div>
       ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${mdLite(i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
-      ${UI.editing === i.h.id ? editForm(i, true) : suggestBox(i) + explainBox(i) + chatBox(i) + `
+      ${UI.editing === i.h.id ? editForm(i, true) : suggestBox(i) + explainBox(i) + workBox(i) + chatBox(i) + `
       <div class="tact" style="margin-top:14px"><button class="btn primary" data-tri="accept" data-id="${esc(i.h.id)}">${i.h.suggest_links || i.h.suggest_priority ? "Accept" : "Plan it"}</button>
         <button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>
         ${i.h.suggest_dup ? `<button class="btn" data-tri="merge" data-id="${esc(i.h.id)}">Merge into ${esc(i.h.suggest_dup)}</button>` : ""}
@@ -697,7 +719,7 @@
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
         ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
           : `<div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>`}
-        <h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
+        ${workBox(i)}<h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
         <p class="foot">File: <code>.planner/${esc(i.file)}</code>${R[i.h.id] ? ` · changes: <code>.planner/review/${esc(i.h.id)}.md</code>` : ""}</p></div>`;
   }
   function planTab() {
@@ -824,6 +846,26 @@
       UI.pending[id] = { level, t: Date.now() }; saveUI();
       run(() => askClaude("explain", id, `level ${level}`));
     }
+    else if (d.work && WORK[d.work]) {
+      const i = I.find(x => x.h.id === d.id); if (!i) return;
+      UI.asking[i.h.id] = { kind: d.work, t: Date.now(), n: workSecs(i, WORK[d.work].sec).length }; saveUI();
+      run(() => askClaude(d.work, i.h.id), `Asked Claude to ${WORK[d.work].label.toLowerCase()} ${i.h.id}`);
+    }
+    else if (d.approve) {
+      const i = I.find(x => x.h.id === d.approve); if (!i) return;
+      const ps = workSecs(i, "Proposed fix"), which = ps[ps.length - 1].replace(/^##\s+/, "");
+      const busy = I.filter(x => x.h.status === "doing");
+      UI.starting[i.h.id] = Date.now(); saveUI();
+      run(async () => {
+        const c = { approved: which }; if (i.h.status !== "planned") c.status = "planned";
+        if (busy.length) c.queued = "after " + busy.map(x => x.h.id).join(", ");
+        await change(i.h.id, c, `you approved Claude's fix (${which})${busy.length ? " and it's queued after " + busy.map(x => x.h.id).join(", ") : ""}`);
+        await askClaude("start", i.h.id, `approved fix: ${which}${busy.length ? "; queue after " + busy.map(x => x.h.id).join(", ") : ""}`);
+      }, `${i.h.id}: fix approved; Claude starts it${busy.length ? " after " + busy.map(x => x.h.id).join(", ") : ""}`);
+    }
+    else if (d.notthis) {
+      const t = document.querySelector("[data-chatin]"); if (t) { t.value = t.value || "About the proposed fix: "; t.focus(); t.scrollIntoView({ block: "center" }); }
+    }
     else if (d.verify) {
       const i = I.find(x => x.h.id === d.verify); if (!i) return;
       UI.reopening = null;
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index ee20a67..d2afeeb 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -112,6 +112,7 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 - `explain`: append a saved section to `explain/<ID>.md`, going deeper each time.
 - `chat`: a message on an item. Append your reply to `chat/<ID>.md`.
 - `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with a summary and evidence, and save its diff (`planner.py review`).
+- `investigate`, `propose`, `evidence`: look into an item without changing code. Add a `## Findings`, `## Proposed fix` or `## Evidence gathered` section; an approved proposal arrives as `start`.
 - `reopen`: a done item came back with a note. Fix it on the same branch and mark it done again.
 - `merge`: the user verified an item that has a branch. Merge it into `main`.
 
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index c3c92e7..898d5d9 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -157,6 +157,7 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .work .xask { flex-wrap: wrap; } .work .ract.prop { background: var(--accent-soft); }
   .rvcard { border: 1px solid var(--good); background: var(--good-soft); border-radius: 12px; padding: 12px 14px 4px; margin: 12px 0; }
   .rvcard .rvt { font: 700 12px var(--ui); text-transform: uppercase; letter-spacing: .05em; color: var(--good); }
   .rvcard .ract { background: var(--card); }
@@ -299,7 +300,7 @@
   /* ---------- state ---------- */
   let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
-  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {};
+  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
   let flashMsg = "", flashErr = false;
 
@@ -469,7 +470,28 @@
     return `<div class="det"><div class="chips2">${chips.map(c => `<span>${esc(c)}</span>`).join("")}</div>
       ${body ? `<div class="md">${mdLite(body)}</div>` : `<p class="none" style="margin:4px 0">No description yet. Explain more asks Claude for one.</p>`}
       ${ms && bullets(ms.body, "Done when").length ? `<p class="foot" style="margin:6px 0 0"><b>${esc(ms.h.id)} is done when:</b> ${bullets(ms.body, "Done when").map(esc).join(" · ")}</p>` : ""}
-      ${explainBox(i)}</div>`;
+      ${explainBox(i)}${workBox(i)}</div>`;
+  }
+  /* Investigate / Propose a fix / Gather evidence: Claude works on an item without changing code.
+     Results land in the item as "## Findings · time", "## Proposed fix · time", "## Evidence gathered · time". */
+  const WORK = {
+    investigate: { label: "Investigate", sec: "Findings", doing: "investigating", tip: "Claude looks for the cause and writes up what it found. No code changes" },
+    propose: { label: "Propose a fix", sec: "Proposed fix", doing: "writing a fix proposal", tip: "Claude proposes a fix for you to approve before any code changes" },
+    evidence: { label: "Gather evidence", sec: "Evidence gathered", doing: "gathering evidence", tip: "Claude runs and checks things to show whether it works or not. No code changes" } };
+  const workSecs = (i, sec) => (i.body.match(new RegExp("^##\\s+" + sec + "\\b.*$", "gmi")) || []);
+  function workBox(i) {
+    if (["doing", "dismissed", "merged"].includes(i.h.status)) return "";
+    const id = i.h.id, a = UI.asking[id];
+    const waiting = a && WORK[a.kind] && workSecs(i, WORK[a.kind].sec).length <= a.n && Date.now() - a.t < 60 * 60e3;
+    const props = workSecs(i, "Proposed fix"), lastProp = props.length ? props[props.length - 1].replace(/^##\s+/, "") : "";
+    const approved = lastProp && (i.h.approved || "") === lastProp;
+    const kinds = ["done", "verified"].includes(i.h.status) ? ["evidence"] : ["investigate", "propose", "evidence"];
+    return `<div class="work">${lastProp && !approved && ["inbox", "planned", "later"].includes(i.h.status) ? `<div class="ract prop"><span><b>Claude proposed a fix</b> (above). Nothing changes until you approve it.</span><span class="sp"></span>
+          <button class="rbtn ok" data-approve="${esc(id)}" title="Claude starts the item and builds this fix">▶ Approve &amp; start</button><button class="rbtn" data-notthis="${esc(id)}" title="Tell Claude what to change in the chat">Not this…</button></div>` : ""}
+      <div class="xask">${waiting
+        ? `<span class="xwait">${claudeOn() ? `Claude is ${WORK[a.kind].doing}; it appears in the item by itself` : `Asked to ${WORK[a.kind].label.toLowerCase()}. Claude does it when a session connects to this project`}</span>`
+        : kinds.map(k => `<button class="rbtn" data-work="${k}" data-id="${esc(id)}" title="${WORK[k].tip}">${WORK[k].label}</button>`).join("")
+          + `<span class="foot" style="margin:0">${kinds.length > 1 ? "Not ready for a fix? Claude can look first. Nothing in the code changes." : "Claude checks it again and adds what it finds."}</span>`}</div></div>`;
   }
   /* Start button: planned -> Claude takes it (branch, doing, progress note). Pending until the file says doing. */
   function startBtn(i, cls) {
@@ -575,7 +597,7 @@
         <button class="mini" data-tnav="-1" ${k === 0 ? "disabled" : ""}>←</button><button class="mini" data-tnav="1" ${k === inbox.length - 1 ? "disabled" : ""}>→</button></div>
       <div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2></div>
       ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${mdLite(i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
-      ${UI.editing === i.h.id ? editForm(i, true) : suggestBox(i) + explainBox(i) + chatBox(i) + `
+      ${UI.editing === i.h.id ? editForm(i, true) : suggestBox(i) + explainBox(i) + workBox(i) + chatBox(i) + `
       <div class="tact" style="margin-top:14px"><button class="btn primary" data-tri="accept" data-id="${esc(i.h.id)}">${i.h.suggest_links || i.h.suggest_priority ? "Accept" : "Plan it"}</button>
         <button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>
         ${i.h.suggest_dup ? `<button class="btn" data-tri="merge" data-id="${esc(i.h.id)}">Merge into ${esc(i.h.suggest_dup)}</button>` : ""}
@@ -697,7 +719,7 @@
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
         ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
           : `<div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>`}
-        <h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
+        ${workBox(i)}<h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
         <p class="foot">File: <code>.planner/${esc(i.file)}</code>${R[i.h.id] ? ` · changes: <code>.planner/review/${esc(i.h.id)}.md</code>` : ""}</p></div>`;
   }
   function planTab() {
@@ -824,6 +846,26 @@
       UI.pending[id] = { level, t: Date.now() }; saveUI();
       run(() => askClaude("explain", id, `level ${level}`));
     }
+    else if (d.work && WORK[d.work]) {
+      const i = I.find(x => x.h.id === d.id); if (!i) return;
+      UI.asking[i.h.id] = { kind: d.work, t: Date.now(), n: workSecs(i, WORK[d.work].sec).length }; saveUI();
+      run(() => askClaude(d.work, i.h.id), `Asked Claude to ${WORK[d.work].label.toLowerCase()} ${i.h.id}`);
+    }
+    else if (d.approve) {
+      const i = I.find(x => x.h.id === d.approve); if (!i) return;
+      const ps = workSecs(i, "Proposed fix"), which = ps[ps.length - 1].replace(/^##\s+/, "");
+      const busy = I.filter(x => x.h.status === "doing");
+      UI.starting[i.h.id] = Date.now(); saveUI();
+      run(async () => {
+        const c = { approved: which }; if (i.h.status !== "planned") c.status = "planned";
+        if (busy.length) c.queued = "after " + busy.map(x => x.h.id).join(", ");
+        await change(i.h.id, c, `you approved Claude's fix (${which})${busy.length ? " and it's queued after " + busy.map(x => x.h.id).join(", ") : ""}`);
+        await askClaude("start", i.h.id, `approved fix: ${which}${busy.length ? "; queue after " + busy.map(x => x.h.id).join(", ") : ""}`);
+      }, `${i.h.id}: fix approved; Claude starts it${busy.length ? " after " + busy.map(x => x.h.id).join(", ") : ""}`);
+    }
+    else if (d.notthis) {
+      const t = document.querySelector("[data-chatin]"); if (t) { t.value = t.value || "About the proposed fix: "; t.focus(); t.scrollIntoView({ block: "center" }); }
+    }
     else if (d.verify) {
       const i = I.find(x => x.h.id === d.verify); if (!i) return;
       UI.reopening = null;
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 7376a43..f9dbbaa 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -108,6 +108,9 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-explain-<ID>` | the user pressed Explain more on an item; `note` is `level N`. Append a section to `explain/<ID>.md` (create it with a `---` header holding `id: <ID>` and `updated:`): `## Level N · YYYY-MM-DD HH:MM`, then Markdown. Level 1: what it is, why it matters (cite their rounds and decisions), how it'll work, what's still open. For an inbox item (asked from triage), level 1 instead covers what it is, what it would take (rough effort, likely cause for a bug), where it fits the plan, and whether you'd plan, merge or dismiss it, so the user can decide. Each higher level goes deeper (design details, files, edge cases), never repeating earlier levels. Diagrams go in a fenced `html` block holding an `<svg viewBox=…>` (one `marker-end` path per arrow, text `fill="currentColor"`). Never rewrite earlier sections: they are kept and shown every time. |
 | `planner-chat-<ID>` | the user wrote on an item's chat; `note` is their message, already saved in `chat/<ID>.md`. Read the item, its explanation and the whole thread, then **append** `## Claude · YYYY-MM-DD HH:MM` and your reply in Markdown (short, conversational, diagrams in a fenced `html` block if they help). Never rewrite earlier messages. If the talk changes your triage view, update the `suggest_*` fields too and say so in the reply. Decisions stay the user's: don't change status or links from a chat. |
 | `planner-start-<ID>` | the user pressed ▶ Start. See "Starting an item" below. |
+| `planner-investigate-<ID>` | the user wants the cause found before any fix. Read the code, logs and history, reproduce it if you can, and change no code. Add `## Findings · YYYY-MM-DD HH:MM` to the item (above `## History`): what happens, the likely cause with file:line references, how sure you are, and what you'd do next. Keep earlier Findings sections. |
+| `planner-propose-<ID>` | the user wants a fix proposed, not made. Change no code. Add `## Proposed fix · YYYY-MM-DD HH:MM` to the item: the change in a few bullets (files, approach), why this one, the risks and how you'd test it, and a short diff sketch if it helps. The page shows **Approve & start** and **Not this…** under it. Approval sets `approved: Proposed fix · <time>` and sends `planner-start-<ID>` with `note: approved fix: …`: build that proposal, not a different one. **Not this…** arrives as a chat message: answer it, and write a new `## Proposed fix` section if asked. |
+| `planner-evidence-<ID>` | the user wants proof that something works or doesn't. Run the tests, scripts or replays that bear on it and change no code. Add `## Evidence gathered · YYYY-MM-DD HH:MM`: what you ran (exact commands), what came out, and what it shows. On a done item, this is extra proof for the review. |
 | `planner-merge-<ID>` | the user verified an item that has a `branch:`. `git switch main`, `git merge --no-ff <branch>`, delete the branch, add a history line. On a conflict, stop and explain it in the item's chat. |
 | `planner-reopen-<ID>` | the user sent a done item back (status is now `doing`); `note` says what isn't right. Read the item, fix it, and mark it done again with new `## Evidence`. If the note is empty, ask on a round page what's wrong. |
 
```
