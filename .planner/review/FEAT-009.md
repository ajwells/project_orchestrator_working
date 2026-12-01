---
id: FEAT-009
branch: item/FEAT-009-add-a-location-to-talk-to-clau
base: main
made: 2026-12-01 07:41
---

## Commits
9e46e40 FEAT-009: an Ask Claude tab with a project-wide chat

## Stat
 examples/msgdef/.planner/planner.html | 41 +++++++++++++++++++++++++++++++++++------
 skill/planner/SKILL.md                |  2 +-
 skill/planner/assets/tracker.html     | 41 +++++++++++++++++++++++++++++++++++------
 skill/planner/references/tracker.md   |  1 +
 4 files changed, 72 insertions(+), 13 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index fd2b4af..f67ee48 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -290,6 +290,10 @@
   .mdt th { font-size: 12px; color: var(--muted); font-weight: 600; }
   /* chat about an item: .planner/chat/<ID>.md */
   .chat { border: 1px solid var(--line); border-radius: 10px; margin: 14px 0 4px; background: var(--soft); }
+  .chat.proj .msgs { max-height: 62vh; }
+  .chat .askmore { margin: 8px 14px 0; }
+  .msg .mkitem { display: block; margin: 5px 0 1px auto; font: 600 11px var(--ui); color: #fff; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.45); border-radius: 6px; padding: 2px 8px; cursor: pointer; }
+  .msg .mkitem:hover { background: rgba(255,255,255,.28); }
   .chat .ch { font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); padding: 9px 14px 0; }
   .msgs { display: grid; gap: 8px; padding: 8px 14px 4px; max-height: 420px; overflow-y: auto; }
   .msg { max-width: 86%; border-radius: 12px; padding: 7px 12px; font-size: 13.5px; }
@@ -622,14 +626,20 @@
     return c.body.split(/^(?=##\s)/m).map(s => s.match(/^##\s+(you|claude)\b\s*[·-]?\s*(.*)\r?\n([\s\S]*)$/i)).filter(Boolean)
       .map(m => ({ who: m[1].toLowerCase(), when: m[2].trim(), body: m[3].trim() }));
   }
+  /* an item's chat, or (id "project", FEAT-009) the Ask Claude tab's project-wide chat */
+  const idLinks = html => html.replace(/(<svg[\s\S]*?<\/svg>|<pre[\s\S]*?<\/pre>|<[^>]*>)|\b([A-Z]+-\d+)\b/g, (m, tag, id) => tag ? m
+    : I.some(x => x.h.id === id) ? `<button class="lnk" data-item="${id}">${id}</button>`
+    : D.some(x => x.h.id === id) ? `<button class="lnk" data-dec="${id}">${id}</button>` : m);
   function chatBox(i) {
-    const ms = messages(i.h.id), last = ms[ms.length - 1];
+    const id = i.h.id, proj = id === "project", all = messages(id), last = all[all.length - 1];
     const waiting = last && last.who === "you";
-    return `<div class="chat"><div class="ch">Talk it through with Claude</div>
-      ${ms.length ? `<div class="msgs">${ms.map(m => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/\n/g, "<br>")}</div>` : `<div class="md">${mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
+    const hid = proj && !UI.askAll && all.length > 30 ? all.length - 30 : 0, ms = all.slice(hid);
+    return `<div class="chat${proj ? " proj" : ""}"><div class="ch">${proj ? "Your conversation with Claude" : "Talk it through with Claude"}</div>
+      ${hid ? `<button class="more askmore" data-askall>Show ${hid} earlier</button>` : ""}
+      ${ms.length ? `<div class="msgs">${ms.map((m, k) => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/\n/g, "<br>")}</div>${proj ? `<button class="mkitem" data-mkitem="${hid + k}" title="Put this message in the Tracker's quick-add box">Make it an item</button>` : ""}` : `<div class="md">${proj ? idLinks(mdLite(m.body)) : mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
       ${waiting ? `<span class="xwait">${claudeOn() ? "Claude is replying…" : "Sent. Claude replies when a session connects to this project"}</span>` : ""}
-      <form class="chatf" data-chat="${esc(i.h.id)}"><textarea data-chatin rows="1" maxlength="4000" placeholder="${ms.length ? "Reply…" : "Ask about this, add detail, or push back on Claude's suggestion…"}"></textarea><button class="btn primary">Send</button></form>
-      <div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · saved with the item</div></div>`;
+      <form class="chatf" data-chat="${esc(id)}"><textarea data-chatin rows="1" maxlength="4000" placeholder="${ms.length ? "Reply…" : proj ? "Ask about the plan, what's next, why something is the way it is…" : "Ask about this, add detail, or push back on Claude's suggestion…"}"></textarea><button class="btn primary">Send</button></form>
+      <div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · ${proj ? "saved in .planner/chat/project.md" : "saved with the item"}</div></div>`;
   }
   function explainBox(i) {
     const lv = levels(i.h.id), pend = UI.pending[i.h.id];
@@ -1145,6 +1155,12 @@
         ${hist ? `<details class="dhist" open><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}
         <p class="foot">File: <code>.planner/${esc(d.file)}</code></p></div>`;
   }
+  /* Ask Claude tab (FEAT-009): one running conversation about the whole project, in chat/project.md */
+  function askTab() {
+    return `<h2 class="sub">Ask Claude</h2>
+      <p class="foot" style="margin:0 0 4px">Questions about the project as a whole: what's next, why the plan is shaped this way, what a decision means. Claude answers from the roadmap, the work in progress and queued, the decisions and recent activity. It doesn't create items or change code from here: <b>Make it an item</b> under one of your messages puts it in the quick-add box.</p>
+      ${chatBox({ h: { id: "project" } })}`;
+  }
   function strip() {
     const c = claude || {}, age = Date.now() - (+c.heartbeat || 0);
     const what = e => `${e.event} ${e.item}`;
@@ -1183,11 +1199,12 @@
     else if (UI.decision && UI.tab === "decisions") body = decisionPage(UI.decision);
     else if (UI.tab === "plan") body = planTab();
     else if (UI.tab === "decisions") body = decisionsTab();
+    else if (UI.tab === "ask") body = askTab();
     else body = ({ roadmap, needs, board, reqs, activity }[UI.view] || roadmap)();
     app.innerHTML = `
       <div class="top"><div class="topin">
         <div class="row1"><span class="proj">${esc(name)}</span>
-          <div class="tabs">${[["plan", "Plan"], ["tracker", "Tracker"], ["decisions", "Decisions"]].map(([k, t]) => `<button class="tab ${UI.tab === k ? "on" : ""}" data-tab="${k}">${t}</button>`).join("")}</div>
+          <div class="tabs">${[["plan", "Plan"], ["tracker", "Tracker"], ["decisions", "Decisions"], ["ask", "Ask Claude"]].map(([k, t]) => `<button class="tab ${UI.tab === k ? "on" : ""}" data-tab="${k}">${t}</button>`).join("")}</div>
           <span class="sp"></span>${inbox + review ? `<button class="badge" data-view="needs" title="Waiting on you">needs you ${inbox + review}</button>` : ""}
           ${offline ? `<span class="pill off" title="Retrying every 2 seconds">${FS.kind === "server" ? "server offline · retrying" : "folder unavailable · retrying"}</span>`
             : `<button class="pill pbtn" data-changefolder title="${FS.kind === "server" ? "Files go through the local server. Click to open a project folder instead" : "Files are read straight from the folder you picked. Click to open another project's folder"}">${FS.kind === "server" ? "files: server" : "📁 " + esc(FS.name)} <span class="pch">change</span></button>`}</div>
@@ -1424,6 +1441,18 @@
     if (!Object.keys(c).length) return render();
     run(() => change(i.h.id, c), `${i.h.id} saved`);
   });
+  /* Ask Claude tab (FEAT-009): older messages, and "Make it an item" → the Tracker's quick-add box */
+  app.addEventListener("click", e => {
+    const b = e.target.closest("button"); if (!b) return;
+    const d = b.dataset;
+    if ("askall" in d) { UI.askAll = true; saveUI(); render(); }
+    else if (d.mkitem !== undefined) {
+      const m = messages("project")[+d.mkitem]; if (!m) return;
+      UI.tab = "tracker"; UI.view = "roadmap"; UI.item = null; saveUI(); render(); scrollTo(0, 0);
+      const t = document.getElementById("qat"); if (!t) return;
+      t.value = m.body.replace(/\s+/g, " ").trim().slice(0, 200); t.focus(); t.setSelectionRange(t.value.length, t.value.length);
+    }
+  });
 
   /* decisions to OK (TASK-017) */
   app.addEventListener("click", e => {
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index e82ec21..9b7d4bd 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -111,7 +111,7 @@ verified, links, order.
 The page's buttons arrive as `planner-<event>-<ID>` events (details in the reference):
 - `triage`: the user quick-added an item. Fill in your `suggest_*` fields.
 - `explain`: append a saved section to `explain/<ID>.md`, going deeper each time.
-- `chat`: a message on an item. Append your reply to `chat/<ID>.md`.
+- `chat`: a message on an item. Append your reply to `chat/<ID>.md`. Item `project` is the Ask Claude tab (`chat/project.md`): answer from the whole plan, and never create items or change code from it.
 - `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with a summary and evidence, and save its diff (`planner.py review`). `note: parallel with X` means its own worktree (`planner.py worktree`) and a background helper; see the reference.
 - `investigate`, `propose`, `evidence`: look into an item without changing code. Add a `## Findings`, `## Proposed fix` or `## Evidence gathered` section; an approved proposal arrives as `start`.
 - `drop`: the user dropped a log or capture. Draft inbox items from `drops/<id>.json`, each pointing at its lines, then a `drops/<id>.md` note.
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index fd2b4af..f67ee48 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -290,6 +290,10 @@
   .mdt th { font-size: 12px; color: var(--muted); font-weight: 600; }
   /* chat about an item: .planner/chat/<ID>.md */
   .chat { border: 1px solid var(--line); border-radius: 10px; margin: 14px 0 4px; background: var(--soft); }
+  .chat.proj .msgs { max-height: 62vh; }
+  .chat .askmore { margin: 8px 14px 0; }
+  .msg .mkitem { display: block; margin: 5px 0 1px auto; font: 600 11px var(--ui); color: #fff; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.45); border-radius: 6px; padding: 2px 8px; cursor: pointer; }
+  .msg .mkitem:hover { background: rgba(255,255,255,.28); }
   .chat .ch { font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); padding: 9px 14px 0; }
   .msgs { display: grid; gap: 8px; padding: 8px 14px 4px; max-height: 420px; overflow-y: auto; }
   .msg { max-width: 86%; border-radius: 12px; padding: 7px 12px; font-size: 13.5px; }
@@ -622,14 +626,20 @@
     return c.body.split(/^(?=##\s)/m).map(s => s.match(/^##\s+(you|claude)\b\s*[·-]?\s*(.*)\r?\n([\s\S]*)$/i)).filter(Boolean)
       .map(m => ({ who: m[1].toLowerCase(), when: m[2].trim(), body: m[3].trim() }));
   }
+  /* an item's chat, or (id "project", FEAT-009) the Ask Claude tab's project-wide chat */
+  const idLinks = html => html.replace(/(<svg[\s\S]*?<\/svg>|<pre[\s\S]*?<\/pre>|<[^>]*>)|\b([A-Z]+-\d+)\b/g, (m, tag, id) => tag ? m
+    : I.some(x => x.h.id === id) ? `<button class="lnk" data-item="${id}">${id}</button>`
+    : D.some(x => x.h.id === id) ? `<button class="lnk" data-dec="${id}">${id}</button>` : m);
   function chatBox(i) {
-    const ms = messages(i.h.id), last = ms[ms.length - 1];
+    const id = i.h.id, proj = id === "project", all = messages(id), last = all[all.length - 1];
     const waiting = last && last.who === "you";
-    return `<div class="chat"><div class="ch">Talk it through with Claude</div>
-      ${ms.length ? `<div class="msgs">${ms.map(m => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/\n/g, "<br>")}</div>` : `<div class="md">${mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
+    const hid = proj && !UI.askAll && all.length > 30 ? all.length - 30 : 0, ms = all.slice(hid);
+    return `<div class="chat${proj ? " proj" : ""}"><div class="ch">${proj ? "Your conversation with Claude" : "Talk it through with Claude"}</div>
+      ${hid ? `<button class="more askmore" data-askall>Show ${hid} earlier</button>` : ""}
+      ${ms.length ? `<div class="msgs">${ms.map((m, k) => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/\n/g, "<br>")}</div>${proj ? `<button class="mkitem" data-mkitem="${hid + k}" title="Put this message in the Tracker's quick-add box">Make it an item</button>` : ""}` : `<div class="md">${proj ? idLinks(mdLite(m.body)) : mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
       ${waiting ? `<span class="xwait">${claudeOn() ? "Claude is replying…" : "Sent. Claude replies when a session connects to this project"}</span>` : ""}
-      <form class="chatf" data-chat="${esc(i.h.id)}"><textarea data-chatin rows="1" maxlength="4000" placeholder="${ms.length ? "Reply…" : "Ask about this, add detail, or push back on Claude's suggestion…"}"></textarea><button class="btn primary">Send</button></form>
-      <div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · saved with the item</div></div>`;
+      <form class="chatf" data-chat="${esc(id)}"><textarea data-chatin rows="1" maxlength="4000" placeholder="${ms.length ? "Reply…" : proj ? "Ask about the plan, what's next, why something is the way it is…" : "Ask about this, add detail, or push back on Claude's suggestion…"}"></textarea><button class="btn primary">Send</button></form>
+      <div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · ${proj ? "saved in .planner/chat/project.md" : "saved with the item"}</div></div>`;
   }
   function explainBox(i) {
     const lv = levels(i.h.id), pend = UI.pending[i.h.id];
@@ -1145,6 +1155,12 @@
         ${hist ? `<details class="dhist" open><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}
         <p class="foot">File: <code>.planner/${esc(d.file)}</code></p></div>`;
   }
+  /* Ask Claude tab (FEAT-009): one running conversation about the whole project, in chat/project.md */
+  function askTab() {
+    return `<h2 class="sub">Ask Claude</h2>
+      <p class="foot" style="margin:0 0 4px">Questions about the project as a whole: what's next, why the plan is shaped this way, what a decision means. Claude answers from the roadmap, the work in progress and queued, the decisions and recent activity. It doesn't create items or change code from here: <b>Make it an item</b> under one of your messages puts it in the quick-add box.</p>
+      ${chatBox({ h: { id: "project" } })}`;
+  }
   function strip() {
     const c = claude || {}, age = Date.now() - (+c.heartbeat || 0);
     const what = e => `${e.event} ${e.item}`;
@@ -1183,11 +1199,12 @@
     else if (UI.decision && UI.tab === "decisions") body = decisionPage(UI.decision);
     else if (UI.tab === "plan") body = planTab();
     else if (UI.tab === "decisions") body = decisionsTab();
+    else if (UI.tab === "ask") body = askTab();
     else body = ({ roadmap, needs, board, reqs, activity }[UI.view] || roadmap)();
     app.innerHTML = `
       <div class="top"><div class="topin">
         <div class="row1"><span class="proj">${esc(name)}</span>
-          <div class="tabs">${[["plan", "Plan"], ["tracker", "Tracker"], ["decisions", "Decisions"]].map(([k, t]) => `<button class="tab ${UI.tab === k ? "on" : ""}" data-tab="${k}">${t}</button>`).join("")}</div>
+          <div class="tabs">${[["plan", "Plan"], ["tracker", "Tracker"], ["decisions", "Decisions"], ["ask", "Ask Claude"]].map(([k, t]) => `<button class="tab ${UI.tab === k ? "on" : ""}" data-tab="${k}">${t}</button>`).join("")}</div>
           <span class="sp"></span>${inbox + review ? `<button class="badge" data-view="needs" title="Waiting on you">needs you ${inbox + review}</button>` : ""}
           ${offline ? `<span class="pill off" title="Retrying every 2 seconds">${FS.kind === "server" ? "server offline · retrying" : "folder unavailable · retrying"}</span>`
             : `<button class="pill pbtn" data-changefolder title="${FS.kind === "server" ? "Files go through the local server. Click to open a project folder instead" : "Files are read straight from the folder you picked. Click to open another project's folder"}">${FS.kind === "server" ? "files: server" : "📁 " + esc(FS.name)} <span class="pch">change</span></button>`}</div>
@@ -1424,6 +1441,18 @@
     if (!Object.keys(c).length) return render();
     run(() => change(i.h.id, c), `${i.h.id} saved`);
   });
+  /* Ask Claude tab (FEAT-009): older messages, and "Make it an item" → the Tracker's quick-add box */
+  app.addEventListener("click", e => {
+    const b = e.target.closest("button"); if (!b) return;
+    const d = b.dataset;
+    if ("askall" in d) { UI.askAll = true; saveUI(); render(); }
+    else if (d.mkitem !== undefined) {
+      const m = messages("project")[+d.mkitem]; if (!m) return;
+      UI.tab = "tracker"; UI.view = "roadmap"; UI.item = null; saveUI(); render(); scrollTo(0, 0);
+      const t = document.getElementById("qat"); if (!t) return;
+      t.value = m.body.replace(/\s+/g, " ").trim().slice(0, 200); t.focus(); t.setSelectionRange(t.value.length, t.value.length);
+    }
+  });
 
   /* decisions to OK (TASK-017) */
   app.addEventListener("click", e => {
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 37cbcb8..f5626d7 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -121,6 +121,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-triage-<ID>` | read `items/<ID>.md`; write `suggest_links`, `suggest_priority`, optionally `suggest_type`, `suggest_dup`, `suggest_why`. Look at milestones' "Done when", other items (duplicates), and the code. `suggest_why` says why these links and this priority (what it affects, how often, where it fits the plan), not what to build or how to fix it. Keep `status: inbox`: the user decides. |
 | `planner-explain-<ID>` | the user pressed Explain more on an item; `note` is `level N`. Append a section to `explain/<ID>.md` (create it with a `---` header holding `id: <ID>` and `updated:`): `## Level N · YYYY-MM-DD HH:MM`, then Markdown. Level 1: what it is, why it matters (cite their rounds and decisions), how it'll work, what's still open. For an inbox item (asked from triage), level 1 instead covers what it is, what it would take (rough effort, likely cause for a bug), where it fits the plan, and whether you'd plan, merge or dismiss it, so the user can decide. No fix or code sketch there: that belongs to Propose a fix. Each higher level goes deeper (design details, files, edge cases), never repeating earlier levels. Diagrams go in a fenced `html` block holding an `<svg viewBox=…>` (one `marker-end` path per arrow, text `fill="currentColor"`). Never rewrite earlier sections: they are kept and shown every time. |
 | `planner-chat-<ID>` | the user wrote on an item's chat; `note` is their message, already saved in `chat/<ID>.md`. Read the item, its explanation and the whole thread, then **append** `## Claude · YYYY-MM-DD HH:MM` and your reply in Markdown (short, conversational, diagrams in a fenced `html` block if they help). Never rewrite earlier messages. If the talk changes your triage view, update the `suggest_*` fields too and say so in the reply. Decisions stay the user's: don't change status or links from a chat. |
+| `planner-chat-project` | the user wrote in the **Ask Claude** tab: one running conversation about the project as a whole, saved in `chat/project.md` (same format as an item chat; `project` is never an item ID). Answer from the whole plan: `project.md` and the plan page, the milestones (roadmap), what's in progress (`doing`, `status/`) and queued (`planned` by rank, `queue/`), the decisions and recent activity (the items' History). Then **append** `## Claude · YYYY-MM-DD HH:MM` and a short Markdown reply. Write item and decision IDs plainly (`TASK-016`, `D-007`): the page turns them into links. Never create or change items or decisions, and never touch code from this chat. If the user asks for a change, answer and suggest making it an item: each of their messages has a **Make it an item** button that puts the text in the quick-add box, so it goes through triage. |
 | `planner-start-<ID>` | the user pressed ▶ Start. See "Starting an item" below. |
 | `planner-investigate-<ID>` | the user wants the cause found before any fix. Read the code, logs and history, reproduce it if you can, and change no code. Add `## Findings · YYYY-MM-DD HH:MM` to the item (above `## History`): what happens, the likely cause with file:line references, how sure you are, and which button would fit next (Propose a fix, Gather evidence, or plan it), without describing a fix. No fix, no code sketch and no "the fix is…" line: that belongs to Propose a fix. Keep earlier Findings sections. |
 | `planner-propose-<ID>` | the user wants a fix proposed, not made. Change no code. Add `## Proposed fix · YYYY-MM-DD HH:MM` to the item: the change in a few bullets (files, approach), why this one, the risks and how you'd test it, and a short diff sketch if it helps. The page shows **Approve & start** and **Not this…** under it. Approval sets `approved: Proposed fix · <time>` and sends `planner-start-<ID>` with `note: approved fix: …`: build that proposal, not a different one. **Not this…** arrives as a chat message: answer it, and write a new `## Proposed fix` section if asked. |
```
