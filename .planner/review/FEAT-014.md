---
id: FEAT-014
branch: item/FEAT-014-rework-explain-so-it-explains
base: main
made: 2026-12-02 08:31
---

## Commits
807e46b FEAT-014: Explain on each answer (Findings, Proposed fix, Evidence gathered, Claude suggests, Summary, chat replies); whole-item Explain more only until the item starts

## Stat
 skill/planner/SKILL.md              |  2 +-
 skill/planner/assets/tracker.html   | 49 ++++++++++++++++++++++++++++++++++++++++---------
 skill/planner/references/tracker.md |  4 ++--
 3 files changed, 43 insertions(+), 12 deletions(-)

## Diff
```diff
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index 280b584..6517756 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -114,7 +114,7 @@ verified, links, order.
 
 The page's buttons arrive as `planner-<event>-<ID>` events (details in the reference):
 - `triage`: the user quick-added an item. Fill in your `suggest_*` fields.
-- `explain`: append a saved section to `explain/<ID>.md`, going deeper each time.
+- `explain`: append a saved section to `explain/<ID>.md`, going deeper each time. `note: answer: <answer>; level N` is about one of your answers (a Findings / Proposed fix / Evidence gathered section, a chat reply, your triage, a done item's Summary): explain that answer only, as `## On <answer> · Level N · time`.
 - `chat`: a message on an item. Append your reply to `chat/<ID>.md`. Item `project` is the Ask Claude tab (`chat/project.md`): answer from the whole plan, and never create items or change code from it.
 - `start`: ▶ Start on a planned item. Make a branch, move it to doing, keep a progress note, then mark it done with a summary and evidence, and save its diff (`planner.py review`). `note: parallel with X` means its own worktree (`planner.py worktree`) and a background helper; see the reference.
 - `investigate`, `propose`, `evidence`: look into an item without changing code. Add a `## Findings`, `## Proposed fix` or `## Evidence gathered` section; an approved proposal arrives as `start`.
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index d9d630c..7863245 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -361,6 +361,9 @@
   .xp .xh small { font-weight: 500; text-transform: none; letter-spacing: 0; color: var(--muted); }
   .xp svg { width: 100%; max-width: 620px; height: auto; display: block; margin: 10px 0; }
   .xp table { border-collapse: collapse; font-size: 13px; margin: 6px 0; } .xp td, .xp th { border: 1px solid var(--line); padding: 4px 8px; text-align: left; }
+  .axp { margin: 4px 0 0; } .ans > .axp { padding: 0 14px 10px; } .msg .axp .xask { margin-top: 4px; } .msg .axp .xp { margin: 6px 0 4px; }
+  .sugg .axp .xp, .ans .axp .xp { border-left-color: var(--c); background: color-mix(in srgb, var(--c) 9%, transparent); } .sugg .axp .xh, .ans .axp .xh { color: var(--c); }
+  .xold { margin: 6px 0; } .xold > summary { cursor: pointer; font-size: 13px; color: var(--muted); font-weight: 600; } .xold > summary small { font-weight: 400; margin-left: 6px; }
   .xask { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-top: 8px; }
   .xwait { color: var(--muted); font-size: 13px; display: inline-flex; gap: 8px; align-items: center; }
   .xwait::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent); animation: pz 1.2s infinite; }
@@ -492,7 +495,7 @@
   let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, RQ = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   let PC = [], CL = "";   /* TASK-020: plan-changes/PC-*.md and plan-changes/CHANGELOG.md */
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
-  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
+  UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.xpend = UI.xpend || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
   let flashMsg = "", flashErr = false;
 
@@ -791,11 +794,21 @@
       <button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back to doing">Reopen</button></div>
       ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>`;
   }
-  /* saved explanations: .planner/explain/<ID>.md, one "## Level N · time" section per ask */
-  function levels(id) {
+  /* saved explanations: .planner/explain/<ID>.md, one section per ask.
+     "## Level N · time": the whole item (Explain more, on inbox / planned items; once it starts they fold under "Earlier explanation").
+     FEAT-014: "## On <answer> · Level N · time": one of Claude's answers, shown inside that answer. <answer> is the answer's own heading
+     ("Proposed fix · 2026-12-01 20:28", "Findings · …", "Evidence gathered · …"), "Claude · <time>" for a chat reply,
+     "suggest" for the Claude suggests (triage) box, "Summary" for a done item's Summary + Evidence. */
+  function xsecs(id) {
     const x = X[id]; if (!x) return [];
     return x.body.split(/^(?=##\s)/m).map(s => s.match(/^##\s+(.*)\r?\n([\s\S]*)$/)).filter(Boolean).map(m => ({ head: m[1].trim(), body: m[2] }));
   }
+  function levels(id) { return xsecs(id).filter(s => !/^On\s/i.test(s.head)); }   /* the whole-item ones */
+  function akey(k) { return String(k).replace(/\s*·\s*/g, " · ").replace(/\s+/g, " ").trim().toLowerCase(); }
+  function answerLevels(id, key) {
+    return xsecs(id).map(s => ({ ...s, m: /^On\s+(.+?)\s*[·-]\s*Level\s*(\d+)\s*(?:[·-]\s*(.*))?$/i.exec(s.head) })).filter(s => s.m && akey(s.m[1]) === akey(key));
+  }
+  const NOTSTARTED = ["inbox", "planned", "later"];   /* D-097: the whole-item Explain more stays until the item starts */
   function messages(id) {
     const c = C[id]; if (!c) return [];
     return c.body.split(/^(?=##\s)/m).map(s => s.match(/^##\s+(you|claude)\b\s*[·-]?\s*(.*)\r?\n([\s\S]*)$/i)).filter(Boolean)
@@ -811,7 +824,7 @@
     const hid = proj && !UI.askAll && all.length > 30 ? all.length - 30 : 0, ms = all.slice(hid);
     return `<div class="chat${proj ? " proj" : ""}"><div class="ch">${proj ? "Your conversation with Claude" : "Talk it through with Claude"}</div>
       ${hid ? `<button class="more askmore" data-askall>Show ${hid} earlier</button>` : ""}
-      ${ms.length ? `<div class="msgs">${ms.map((m, k) => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/!\[([^\]]*)\]\((shots\/[^)\s]+\.(?:png|jpe?g))\)/gi, (x, cap, p) => shotHtml(p)).replace(/\n/g, "<br>")}</div>${proj ? `<button class="mkitem" data-mkitem="${hid + k}" title="Put this message in the Tracker's quick-add box">Make it an item</button>` : ""}` : `<div class="md">${proj ? idLinks(mdLite(m.body)) : mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
+      ${ms.length ? `<div class="msgs">${ms.map((m, k) => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/!\[([^\]]*)\]\((shots\/[^)\s]+\.(?:png|jpe?g))\)/gi, (x, cap, p) => shotHtml(p)).replace(/\n/g, "<br>")}</div>${proj ? `<button class="mkitem" data-mkitem="${hid + k}" title="Put this message in the Tracker's quick-add box">Make it an item</button>` : ""}` : `<div class="md">${proj ? idLinks(mdLite(m.body)) : mdLite(m.body)}</div>${proj ? "" : answerExplain(i, "Claude · " + m.when)}`}</div>`).join("")}</div>` : ""}
       ${waiting ? `<span class="xwait">${claudeOn() ? "Claude is replying…" : "Sent. Claude replies when a session connects to this project"}</span>` : ""}
       <form class="chatf" data-chat="${esc(id)}"><textarea data-chatin rows="1" maxlength="4000" placeholder="${ms.length ? "Reply…" : proj ? "Ask about the plan, what's next, why something is the way it is…" : "Ask about this, add detail, or push back on Claude's suggestion…"}"></textarea><button class="btn primary">Send</button></form>
       ${attsHtml(id, "sent with your message")}<div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · paste or drop a picture to attach it · ${proj ? "saved in .planner/chat/project.md" : "saved with the item"}</div></div>`;
@@ -821,10 +834,23 @@
     const waiting = pend && lv.length < pend.level && Date.now() - pend.t < 30 * 60e3;
     const shown = lv.map((l, k) => { const m = l.head.match(/^(?:Level\s*)?(\d+)\s*[·-]?\s*(.*)$/i);
       return `<div class="xp"><div class="xh">${k === 0 ? "Explanation" : "Deeper · " + (k + 1)}<small>${esc(m ? m[2] : l.head)}</small></div><div class="md">${mdLite(l.body)}</div></div>`; }).join("");
+    /* FEAT-014: once the item has started, its answers each have their own Explain; the old whole-item levels fold away */
+    if (!NOTSTARTED.includes(i.h.status) && !(isHead(i) && i.h.status === "split"))
+      return lv.length ? `<details class="xold"><summary>Earlier explanation <small>about the whole item, from before it started · ${lv.length} level${lv.length > 1 ? "s" : ""}</small></summary>${shown}</details>` : "";
     return shown + `<div class="xask">${waiting
         ? `<span class="xwait">${claudeOn() ? "Claude is writing it; it appears here by itself" : "Asked. Claude answers when a session connects to this project"}</span>`
         : `<button class="rbtn" data-explain="${esc(i.h.id)}">${lv.length ? "Explain more ↓ (go deeper)" : "Explain more"}</button>${lv.length ? "" : `<span class="foot" style="margin:0">${i.h.status === "inbox" ? "Claude explains what this is, what it would take and where it fits the plan, to help you decide" : "Claude explains what this is, why it matters and how it'll work"}; the answer is saved with the item.</span>`}`}</div>`;
   }
+  /* FEAT-014: Explain on one answer (a Findings / Proposed fix / Evidence gathered box, Claude suggests, a done item's Summary + Evidence,
+     one of Claude's chat replies): its explanations show under the answer, one level deeper per press */
+  function answerExplain(i, key) {
+    const id = i.h.id, lv = answerLevels(id, key), p = UI.xpend[id + "|" + akey(key)];
+    const waiting = p && lv.length < p.level && Date.now() - p.t < 30 * 60e3;
+    return `<div class="axp">${lv.map((l, k) => `<div class="xp"><div class="xh">${k === 0 ? "Explanation" : "Deeper · " + (k + 1)}<small>${esc(l.m[3] || "")}</small></div><div class="md">${mdLite(l.body)}</div></div>`).join("")}
+      <div class="xask">${waiting
+        ? `<span class="xwait">${claudeOn() ? "Claude is writing it; it appears here by itself" : "Asked. Claude answers when a session connects to this project"}</span>`
+        : `<button class="rbtn sm" data-xans="${esc(key)}" data-id="${esc(id)}" title="${lv.length ? "Claude goes one step deeper on this answer, under it" : "Claude explains this answer, under it; press again to go deeper"}">${lv.length ? "Explain further ↓" : "Explain"}</button>`}</div></div>`;
+  }
   function details(i) {
     const body = i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim();
     const ms = M.find(m => list(i.h.links).includes(m.h.id));
@@ -1115,7 +1141,7 @@
       ${s.suggest_links ? `<span>links</span><span>${esc(s.suggest_links)}</span>` : ""}
       ${s.suggest_priority ? `<span>priority</span><span>${esc(s.suggest_priority)}</span>` : ""}
       ${s.suggest_dup ? `<span>similar</span><span><button class="lnk" data-item="${esc(s.suggest_dup)}">${esc(s.suggest_dup)}</button> ${esc((I.find(x => x.h.id === s.suggest_dup) || { h: {} }).h.title || "")}</span>` : ""}
-      </div>${s.suggest_why ? `<p class="swhy">${esc(s.suggest_why)}</p>` : ""}</div>`;
+      </div>${s.suggest_why ? `<p class="swhy">${esc(s.suggest_why)}</p>` : ""}${answerExplain(i, "suggest")}</div>`;
   }
   function editForm(i, compact) {
     const sel = (k, opts, v) => `<select data-f="${k}">${opts.map(o => `<option value="${o}" ${o === (v || "") ? "selected" : ""}>${o || "—"}</option>`).join("")}</select>`;
@@ -1354,7 +1380,7 @@
       out.push(`<details class="ans ${k[1]}" data-ans="${esc(i.h.id + " " + s.h)}"${newest ? " open" : ""}><summary><span class="al">${esc(s.h)}</span>`
         + (approved ? `<span class="abadge">approved${when ? " " + esc(when) : ""}</span>` : "")
         + (newest ? "" : `<span class="arep">replaced by ${esc(ss[last[k[0]]].h)}</span>`)
-        + `<span class="a1">${esc(first.length > 160 ? first.slice(0, 160) + "…" : first)}</span></summary><div class="md">${mdLite(s.text)}</div></details>`);
+        + `<span class="a1">${esc(first.length > 160 ? first.slice(0, 160) + "…" : first)}</span></summary><div class="md">${mdLite(s.text)}</div>${answerExplain(i, s.h)}</details>`);
     });
     flush();
     return out.join("");
@@ -1425,7 +1451,7 @@
     return `<div class="rvcard"><div class="rvt">Ready for your review</div>
         <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the evidence and the changes below.</p>`}</div>
         ${below(i).length ? `<p class="stk">Builds on ${below(i).map(x => `<button class="lnk" data-item="${esc(x.h.id)}">${esc(x.h.id)}</button>`).join(", ")}, not merged yet. The changes below are only ${esc(i.h.id)}'s; <b>Merge &amp; done</b> merges ${below(i).length > 1 ? "those" : "it"} first.</p>` : ""}
-        ${evidenceBox(i, ev)}
+        ${evidenceBox(i, ev)}${top || ev.pts.length ? answerExplain(i, "Summary") : ""}
         <div class="ract"><span>${all ? "You accepted the evidence. " : ""}${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
           ${verifyBtn(i)}<button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back with a note">Reopen</button></div>
         ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>
@@ -1453,7 +1479,7 @@
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
         ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
           : `<div class="md">${bodyHtml(i, i.body) || `<p class="none">No details yet.</p>`}</div>`}
-        ${workBox(i)}<h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
+        ${workBox(i)}${(x => x ? `<h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${x}` : "")(explainBox(i))}${chatBox(i)}
         <p class="foot">File: <code>.planner/${esc(i.file)}</code>${R[i.h.id] ? ` · changes: <code>.planner/review/${esc(i.h.id)}.md</code>` : ""}</p></div>`;
   }
   /* TASK-019: the order a new Claude session reads .planner in (planner.py session-start), kept as read_order: in project.md */
@@ -1923,6 +1949,11 @@
       UI.pending[id] = { level, t: Date.now() }; saveUI();
       run(() => askClaude("explain", id, `level ${level}`));
     }
+    else if (d.xans) {   /* FEAT-014: Explain on one answer; the note names the answer and the level */
+      const id = d.id, key = d.xans, level = answerLevels(id, key).length + 1;
+      UI.xpend[id + "|" + akey(key)] = { level, t: Date.now() }; saveUI();
+      run(() => askClaude("explain", id, `answer: ${key}; level ${level}`));
+    }
     else if (d.work && WORK[d.work]) {
       const i = I.find(x => x.h.id === d.id); if (!i) return;
       UI.asking[i.h.id] = { kind: d.work, t: Date.now(), n: workSecs(i, WORK[d.work].sec).length }; saveUI();
@@ -2308,7 +2339,7 @@
   /* switch to another project: forget what was shown, then load the new folder */
   function openProject(fs) {
     FS = fs; M = []; I = []; D = []; X = {}; C = {}; P = null; claude = null;
-    UI.item = null; UI.editing = null; UI.reopening = null; UI.starting = {}; UI.pending = {}; saveUI();
+    UI.item = null; UI.editing = null; UI.reopening = null; UI.starting = {}; UI.pending = {}; UI.xpend = {}; saveUI();
     start();
   }
   async function start() {
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 5a20490..6b13c0e 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -18,7 +18,7 @@ Contents
   items/            BUG-014.md FEAT-018.md TASK-004.md
   decisions/        D-007.md  (T4)
   chat/             BUG-001.md: a conversation about an item ("## you · time" / "## Claude · time" sections)
-  explain/          TASK-011.md: Claude's saved explanations of an item, one section per "Explain more"
+  explain/          TASK-011.md: Claude's saved explanations of an item, one section per Explain press: "## On <answer> · Level N · time" for one answer, "## Level N · time" for the whole item
   drops/            <DROP>.json: a log or capture the user dropped on the page; <DROP>.md: what Claude drafted from it
   review/           TASK-011.md: the item branch's changes against main (written by `planner.py review`)
   plan-changes/     PC-001.md: a change to the milestones proposed after a feature's discovery round; CHANGELOG.md
@@ -139,7 +139,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `explain-<board>-<qid>` | write the explanation HTML to `answer_file` (visuals welcome) |
 | `planner-triage-<ID>` | read `items/<ID>.md`; write `suggest_links`, `suggest_priority`, optionally `suggest_type`, `suggest_dup`, `suggest_why`. Look at milestones' "Done when", other items (duplicates), and the code. `suggest_why` says why these links and this priority (what it affects, how often, where it fits the plan), not what to build or how to fix it. Keep `status: inbox`: the user decides. |
 | `planner-retype-<ID>` | the user changed an item's type (an edit, or ✓ Accept with a suggested type), and the item carries `renaming: <prefix>`. Run `py <skill>/scripts/planner.py retype --repo . --item <ID>`: it gives the item the next ID of its new type (BUG-023 → FEAT-015), moves its files (`items/`, `chat/`, `explain/`, `review/`, `status/steps/`, `shots/`), sets `was: <old ID>` and a history line, drops `renaming:`, and points other items' fields and text, open plan changes and `queue/` at the new ID (History lines stay as written). It keeps the ID of an item with a branch or work under way. Commit. If the item is still in the inbox, triage it again under its new ID. A sent round named after the old ID (`<old>-discover`) belongs to the item whose `was:` has that ID. |
-| `planner-explain-<ID>` | the user pressed Explain more on an item; `note` is `level N`. Append a section to `explain/<ID>.md` (create it with a `---` header holding `id: <ID>` and `updated:`): `## Level N · YYYY-MM-DD HH:MM`, then Markdown. Level 1: what it is, why it matters (cite their rounds and decisions), how it'll work, what's still open. For an inbox item (asked from triage), level 1 instead covers what it is, what it would take (rough effort, likely cause for a bug), where it fits the plan, and whether you'd plan, merge or dismiss it, so the user can decide. No fix or code sketch there: that belongs to Propose a fix. Each higher level goes deeper (design details, files, edge cases), never repeating earlier levels. Diagrams go in a fenced `html` block holding an `<svg viewBox=…>` (one `marker-end` path per arrow, text `fill="currentColor"`). Never rewrite earlier sections: they are kept and shown every time. |
+| `planner-explain-<ID>` | the user pressed an Explain button. Append a section to `explain/<ID>.md` (create it with a `---` header holding `id: <ID>` and `updated:`; bump `updated:`). Never rewrite earlier sections: they are kept and shown every time. Diagrams go in a fenced `html` block holding an `<svg viewBox=…>` (one `marker-end` path per arrow, text `fill="currentColor"`). Two kinds:<br>**One answer** (FEAT-014), `note` is `answer: <answer>; level N`. `<answer>` names which of your answers it is about: the heading of a `## Findings · <time>`, `## Proposed fix · <time>` or `## Evidence gathered · <time>` section of the item (e.g. `Proposed fix · 2026-12-01 20:28`), `Claude · <time>` for one of your replies in `chat/<ID>.md`, `suggest` for your triage (the `suggest_*` fields: Claude suggests), or `Summary` for a done item's `## Summary` + `## Evidence`. Write `## On <answer> · Level N · YYYY-MM-DD HH:MM` with `<answer>` copied exactly from the note, then Markdown that explains *that answer*, not the whole item: level 1 says in plain words what it means, why you said it and what it rests on (files, runs, decisions); each higher level goes one step deeper on the same answer (the details, the files and code paths, edge cases, what you're unsure of), never repeating earlier levels of that answer (read them first). The page shows it inside that answer's box (or under that chat reply), under the answer.<br>**The whole item**, `note` is `level N` (Explain more, on inbox, planned and later items only). Write `## Level N · YYYY-MM-DD HH:MM`, then Markdown. Level 1: what it is, why it matters (cite their rounds and decisions), how it'll work, what's still open. For an inbox item (asked from triage), level 1 instead covers what it is, what it would take (rough effort, likely cause for a bug), where it fits the plan, and whether you'd plan, merge or dismiss it, so the user can decide. No fix or code sketch there: that belongs to Propose a fix. Each higher level goes deeper (design details, files, edge cases), never repeating earlier levels. Once the item starts, these whole-item sections show folded under "Earlier explanation". |
 | `planner-chat-<ID>` | the user wrote on an item's chat; `note` is their message, already saved in `chat/<ID>.md`. Read the item, its explanation and the whole thread, then **append** `## Claude · YYYY-MM-DD HH:MM` and your reply in Markdown (short, conversational, diagrams in a fenced `html` block if they help). Never rewrite earlier messages. If the talk changes your triage view, update the `suggest_*` fields too and say so in the reply. Decisions stay the user's: don't change status or links from a chat. |
 | `planner-chat-project` | the user wrote in the **Ask Claude** tab: one running conversation about the project as a whole, saved in `chat/project.md` (same format as an item chat; `project` is never an item ID). Answer from the whole plan: `project.md` and the plan page, the milestones (roadmap), what's in progress (`doing`, `status/`) and queued (`planned` by rank, `queue/`), the decisions and recent activity (the items' History). Then **append** `## Claude · YYYY-MM-DD HH:MM` and a short Markdown reply. Write item and decision IDs plainly (`TASK-016`, `D-007`): the page turns them into links. Never create or change items or decisions, and never touch code from this chat. If the user asks for a change, answer and suggest making it an item: each of their messages has a **Make it an item** button that puts the text in the quick-add box, so it goes through triage. |
 | `planner-wrapup-project` | the user pressed **Wrap up** (from the strip, or the context meter's suggestion) to get ready for `/clear`. `note: cancel` means carry on instead: `serve_board.py wrapup --state off`, and start anything that was queued `after wrap-up`. Otherwise follow "Wrapping up" below. |
```
