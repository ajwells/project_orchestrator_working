---
id: TASK-030
branch: item/TASK-030-areas
base: main
made: 2026-12-02 08:23
---

## Commits
abacdb2 TASK-030: Areas: area files, area: on items, triage suggests one, cards and edit form show it

## Stat
 skill/planner/assets/tracker.html   | 27 +++++++++++++++++----------
 skill/planner/references/tracker.md |  9 ++++++---
 skill/planner/scripts/planner.py    |  8 +++++---
 3 files changed, 28 insertions(+), 16 deletions(-)

## Diff
```diff
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index d9d630c..353c9ea 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -105,6 +105,7 @@
   .st.verified { background: var(--good-soft); color: var(--good); }
   .st.split { background: var(--soft); color: var(--accent); border: 1px dashed var(--line); }
   .meta { font-size: 12px; color: var(--muted); flex: none; }
+  .meta.area { border: 1px solid var(--line, #3335); border-radius: 9px; padding: 0 7px; font-size: 11px; }   /* TASK-030 */
   .fold { border: 0; background: none; color: var(--muted); font-size: 12.5px; cursor: pointer; padding: 2px 0; text-align: left; }
   .fold:hover { color: var(--ink); }
   .empty { font-size: 13px; color: var(--muted); margin: 8px 0 0 42px; }
@@ -489,7 +490,7 @@
   const idbSet = async (k, v) => { const db = await idb(); return new Promise(res => { const t = db.transaction("h", "readwrite"); t.objectStore("h").put(v, k); t.oncomplete = res; t.onerror = res; }); };
 
   /* ---------- state ---------- */
-  let FS = null, M = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, RQ = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
+  let FS = null, M = [], A = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, RQ = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
   let PC = [], CL = "";   /* TASK-020: plan-changes/PC-*.md and plan-changes/CHANGELOG.md */
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
@@ -499,8 +500,9 @@
   async function load(force) {
     const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
     const dpf = await FS.list("drops").catch(() => []), rqf = await FS.list("requirements").catch(() => []);
+    const af = await FS.list("areas").catch(() => []);   /* TASK-030: areas never close; every item has one */
     const pcf = (await FS.list("plan-changes").catch(() => [])).filter(f => f.name.endsWith(".md"));
-    const s = JSON.stringify([mf, itf, df, xf, cf, rf, rqf].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort(), pcf.map(f => f.name + ":" + f.mtime).sort()]));
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf, rqf, af].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort(), pcf.map(f => f.name + ":" + f.mtime).sort()]));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -541,6 +543,7 @@
       d.file = p; return d;
     }))).filter(Boolean);
     M = (await readAll("milestones", mf)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
+    A = (await readAll("areas", af)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     I = (await readAll("items", itf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     D = (await readAll("decisions", df)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     RQ = (await readAll("requirements", rqf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
@@ -678,7 +681,8 @@
 
 
   /* ---------- changing items (T1): every change is written to the file and its history ---------- */
-  const SUGGEST = ["suggest_links", "suggest_priority", "suggest_type", "suggest_dup", "suggest_why"];
+  const SUGGEST = ["suggest_area", "suggest_links", "suggest_priority", "suggest_type", "suggest_dup", "suggest_why"];
+  const areaName = id => { const a = A.find(x => x.h.id === id); return a ? a.h.name || a.h.id : id; };
   function stampNow() {
     const now = new Date(), p2 = n => String(n).padStart(2, "0");
     return `${now.getFullYear()}-${p2(now.getMonth() + 1)}-${p2(now.getDate())} ${p2(now.getHours())}:${p2(now.getMinutes())}`;
@@ -714,12 +718,13 @@
   /* triage actions */
   async function accept(i) {
     const c = { status: "planned" };
+    if (i.h.suggest_area) c.area = i.h.suggest_area;
     if (i.h.suggest_links) c.links = i.h.suggest_links;
     if (i.h.suggest_priority) c.priority = i.h.suggest_priority;
     if (i.h.suggest_type && i.h.suggest_type in PREFIX) c.type = i.h.suggest_type;
     SUGGEST.forEach(k => c[k] = null);
     const re = retyping(i, c);
-    await change(i.h.id, c, i.h.suggest_links || i.h.suggest_priority ? `you accepted Claude's triage: ${describe({ links: c.links, priority: c.priority })}` : "you planned it");
+    await change(i.h.id, c, i.h.suggest_area || i.h.suggest_links || i.h.suggest_priority ? `you accepted Claude's triage: ${describe({ area: c.area, links: c.links, priority: c.priority })}` : "you planned it");
     if (re) await askClaude("retype", i.h.id);
   }
   /* BUG-024: a new type means a new ID (BUG-023 -> FEAT-015). The page can't move files, so Claude renames it
@@ -766,7 +771,7 @@
   }
   function itemRow(i, drag) {
     return `<button class="it" data-item="${esc(i.h.id)}" title="Open ${esc(i.h.id)}"${drag ? ` draggable="true" data-drag="${esc(i.h.id)}"` : ""}><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><span class="t">${esc(i.h.title)}</span>
-      ${drag && headOf(i) ? `<span class="meta" title="Part of ${esc(headOf(i).h.id)}: ${esc(headOf(i).h.title)}">${esc(headOf(i).h.id)}</span>` : ""}${i.h.priority === "high" ? `<span class="meta">high</span>` : ""}${i.h.effort ? `<span class="meta">${esc(i.h.effort)}</span>` : ""}
+      ${drag && headOf(i) ? `<span class="meta" title="Part of ${esc(headOf(i).h.id)}: ${esc(headOf(i).h.title)}">${esc(headOf(i).h.id)}</span>` : ""}${i.h.area ? `<span class="meta area" title="Area: ${esc(areaName(i.h.area))}">${esc(i.h.area)}</span>` : ""}${i.h.priority === "high" ? `<span class="meta">high</span>` : ""}${i.h.effort ? `<span class="meta">${esc(i.h.effort)}</span>` : ""}
       <span class="st ${esc(i.h.status)}">${esc(i.h.status === "done" ? "review" : i.h.status)}</span></button>`;
   }
   function reopenForm(i) {
@@ -1107,11 +1112,12 @@
   }
   function suggestBox(i) {
     const s = i.h;
-    if (!(s.suggest_links || s.suggest_priority || s.suggest_dup || s.suggest_why))
+    if (!(s.suggest_area || s.suggest_links || s.suggest_priority || s.suggest_dup || s.suggest_why))
       return `<div class="sugg none2">${claudeOn() ? "Claude hasn't looked at this yet. It was asked when the item arrived; suggestions appear here by themselves." : "Claude hasn't looked at this yet. It will when a session connects, or decide yourself below."}
         ${claudeOn() ? `<button class="mini" data-ask="${esc(i.h.id)}">Ask again</button>` : ""}</div>`;
     return `<div class="sugg"><div class="sh">Claude suggests · triage</div><div class="kv sk">
       ${s.suggest_type ? `<span>type</span><span>${esc(s.suggest_type)}</span>` : ""}
+      ${s.suggest_area ? `<span>area</span><span>${esc(areaName(s.suggest_area))} <code>${esc(s.suggest_area)}</code></span>` : ""}
       ${s.suggest_links ? `<span>links</span><span>${esc(s.suggest_links)}</span>` : ""}
       ${s.suggest_priority ? `<span>priority</span><span>${esc(s.suggest_priority)}</span>` : ""}
       ${s.suggest_dup ? `<span>similar</span><span><button class="lnk" data-item="${esc(s.suggest_dup)}">${esc(s.suggest_dup)}</button> ${esc((I.find(x => x.h.id === s.suggest_dup) || { h: {} }).h.title || "")}</span>` : ""}
@@ -1125,7 +1131,8 @@
       <div class="efr"><label>Type${sel("type", ["bug", "feature", "task"], i.h.type)}</label>
         ${compact ? "" : `<label>Status${sel("status", ["inbox", "later", "planned", "doing", "done", "verified", "dismissed", ...(i.h.status === "split" ? ["split"] : [])], i.h.status)}</label>`}
         <label>Priority${sel("priority", ["", "high", "medium", "low"], i.h.priority || i.h.suggest_priority)}</label>
-        <label>Effort${sel("effort", ["", "S", "M", "L"], i.h.effort)}</label></div>
+        <label>Effort${sel("effort", ["", "S", "M", "L"], i.h.effort)}</label>
+        ${A.length || i.h.area ? `<label>Area<select data-f="area">${["", ...new Set([...A.map(a => a.h.id), ...(i.h.area ? [i.h.area] : [])])].map(o => `<option value="${esc(o)}" ${o === (i.h.area || i.h.suggest_area || "") ? "selected" : ""}>${o ? esc(areaName(o)) : "—"}</option>`).join("")}</select></label>` : ""}</div>
       <label>Links <small>milestones ${esc(ms)} · requirements like R2.2</small><input data-f="links" value="${esc(i.h.links || i.h.suggest_links || "")}" placeholder="M1, R2.2"></label>
       <div class="efb"><button class="btn primary">Save</button>${compact ? `<button class="btn" data-plan title="Save, and move it to planned">Save &amp; plan</button>` : ""}<button type="button" class="btn" data-cancel>Cancel</button></div></form>`;
   }
@@ -1164,7 +1171,7 @@
         ${inbox.map(i => `<tr><td><input type="checkbox" data-sel="${esc(i.h.id)}" ${sel[i.h.id] ? "checked" : ""}></td>
           <td><button class="lnk" data-item="${esc(i.h.id)}">${esc(i.h.id)}</button> ${esc(i.h.title)}
             <button class="more" style="padding:2px 8px;margin-left:6px" data-tcard="${inbox.indexOf(i)}" title="Open as a card with Explain more">${levels(i.h.id).length ? "✦ Explained" : "Explain"}</button></td>
-          <td>${[i.h.suggest_links, i.h.suggest_priority, i.h.suggest_dup && "≈ " + i.h.suggest_dup].filter(Boolean).map(esc).join(" · ") || `<span class="none">—</span>`}</td>
+          <td>${[i.h.suggest_area, i.h.suggest_links, i.h.suggest_priority, i.h.suggest_dup && "≈ " + i.h.suggest_dup].filter(Boolean).map(esc).join(" · ") || `<span class="none">—</span>`}</td>
           <td>${esc(i.h.source || "")}</td></tr>`).join("")}</table>
         <div class="bulk"><button class="btn primary" data-bulk="accept">Accept selected</button><button class="btn" data-bulk="later">Later</button><button class="btn" data-bulk="dismiss">Dismiss selected</button>
           <select data-bulkprio><option value="">Set priority…</option><option>high</option><option>medium</option><option>low</option></select>
@@ -1177,7 +1184,7 @@
       <div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2>${renamingBit(i)}</div>
       ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${bodyHtml(i, i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
       ${UI.editing === i.h.id ? editForm(i, true) : dropExcerpt(i) + suggestBox(i) + explainBox(i) + workBox(i) + chatBox(i) + `
-      <div class="tact" style="margin-top:14px"><button class="btn primary" data-tri="accept" data-id="${esc(i.h.id)}">${i.h.suggest_links || i.h.suggest_priority ? "Accept" : "Plan it"}</button>
+      <div class="tact" style="margin-top:14px"><button class="btn primary" data-tri="accept" data-id="${esc(i.h.id)}">${i.h.suggest_area || i.h.suggest_links || i.h.suggest_priority ? "Accept" : "Plan it"}</button>
         <button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>
         ${i.h.suggest_dup ? `<button class="btn" data-tri="merge" data-id="${esc(i.h.id)}">Merge into ${esc(i.h.suggest_dup)}</button>` : ""}
         <button class="btn" data-tri="later" data-id="${esc(i.h.id)}" title="A possible future task: kept, but not planned or worked on now">Later</button>
@@ -2070,7 +2077,7 @@
     const triage = !f.querySelector('[data-f="status"]');           /* the triage card's form */
     const plan = triage && e.submitter && "plan" in e.submitter.dataset;   /* BUG-024: “Save & plan”; plain “Save” keeps it in the inbox */
     if (triage && !plan)                                              /* Claude's suggestion shown in the form isn't your choice until you plan it */
-      for (const k of ["links", "priority"]) if (!i.h[k] && c[k] === (i.h["suggest_" + k] || null)) delete c[k];
+      for (const k of ["area", "links", "priority"]) if (!i.h[k] && c[k] === (i.h["suggest_" + k] || null)) delete c[k];
     if (plan) { c.status = "planned"; SUGGEST.forEach(k => c[k] = null); }
     if (!c.title && v.title === "") delete c.title;                  /* never blank the title */
     const re = retyping(i, c);
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 5a20490..6c5a25c 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -15,6 +15,7 @@ Contents
   project.md        name, plan (address of the plan page)
   planner.html      copy of the Tracker; works from disk in Chrome / Edge (pick the folder)
   milestones/       M1.md …   id, name, order; "## Done when", "## What gets built"
+  areas/            bugs.md …  id (a short word), name, order; "## What's in it". Areas never close: every item has one
   items/            BUG-014.md FEAT-018.md TASK-004.md
   decisions/        D-007.md  (T4)
   chat/             BUG-001.md: a conversation about an item ("## you · time" / "## Claude · time" sections)
@@ -37,6 +38,7 @@ id: BUG-014
 type: bug                      # bug · feature · task
 title: CRC mismatch after 0x7D 0x5E
 status: inbox                  # inbox → planned → doing → done → verified (or later, dismissed, merged; split: see below)
+area: bugs                     # the area it belongs to (areas/bugs.md): a short word
 links: R2.2, M1                # requirements and milestones
 priority: high                 # high · medium · low
 effort: S                      # S · M · L (Claude guesses, the user adjusts)
@@ -44,7 +46,8 @@ rank: 3                        # order in the planned column; the user sets it b
 branch: item/BUG-014-crc-escape  # set by Claude when it starts the item
 source: CI                     # you · Claude · CI · code · plan
 created: 2026-11-29
-suggest_links: R2.2, M1        # Claude's triage suggestion, shown on the inbox card
+suggest_area: bugs             # Claude's triage suggestion, shown on the inbox card
+suggest_links: R2.2, M1
 suggest_priority: high
 suggest_type: bug
 suggest_dup: BUG-009           # possible duplicate
@@ -137,7 +140,7 @@ after handling every event**, or the page shows Claude as not connected.
 |---|---|
 | `feedback-<board>` | a round was sent: see SKILL.md, "Handling a sent round" |
 | `explain-<board>-<qid>` | write the explanation HTML to `answer_file` (visuals welcome) |
-| `planner-triage-<ID>` | read `items/<ID>.md`; write `suggest_links`, `suggest_priority`, optionally `suggest_type`, `suggest_dup`, `suggest_why`. Look at milestones' "Done when", other items (duplicates), and the code. `suggest_why` says why these links and this priority (what it affects, how often, where it fits the plan), not what to build or how to fix it. Keep `status: inbox`: the user decides. |
+| `planner-triage-<ID>` | read `items/<ID>.md`; write `suggest_area` (one of `areas/*.md`, by its id), `suggest_links`, `suggest_priority`, optionally `suggest_type`, `suggest_dup`, `suggest_why`. Look at milestones' "Done when", other items (duplicates), and the code. `suggest_why` says why this area, these links and this priority (what it affects, how often, where it fits the plan), not what to build or how to fix it. Keep `status: inbox`: the user decides. |
 | `planner-retype-<ID>` | the user changed an item's type (an edit, or ✓ Accept with a suggested type), and the item carries `renaming: <prefix>`. Run `py <skill>/scripts/planner.py retype --repo . --item <ID>`: it gives the item the next ID of its new type (BUG-023 → FEAT-015), moves its files (`items/`, `chat/`, `explain/`, `review/`, `status/steps/`, `shots/`), sets `was: <old ID>` and a history line, drops `renaming:`, and points other items' fields and text, open plan changes and `queue/` at the new ID (History lines stay as written). It keeps the ID of an item with a branch or work under way. Commit. If the item is still in the inbox, triage it again under its new ID. A sent round named after the old ID (`<old>-discover`) belongs to the item whose `was:` has that ID. |
 | `planner-explain-<ID>` | the user pressed Explain more on an item; `note` is `level N`. Append a section to `explain/<ID>.md` (create it with a `---` header holding `id: <ID>` and `updated:`): `## Level N · YYYY-MM-DD HH:MM`, then Markdown. Level 1: what it is, why it matters (cite their rounds and decisions), how it'll work, what's still open. For an inbox item (asked from triage), level 1 instead covers what it is, what it would take (rough effort, likely cause for a bug), where it fits the plan, and whether you'd plan, merge or dismiss it, so the user can decide. No fix or code sketch there: that belongs to Propose a fix. Each higher level goes deeper (design details, files, edge cases), never repeating earlier levels. Diagrams go in a fenced `html` block holding an `<svg viewBox=…>` (one `marker-end` path per arrow, text `fill="currentColor"`). Never rewrite earlier sections: they are kept and shown every time. |
 | `planner-chat-<ID>` | the user wrote on an item's chat; `note` is their message, already saved in `chat/<ID>.md`. Read the item, its explanation and the whole thread, then **append** `## Claude · YYYY-MM-DD HH:MM` and your reply in Markdown (short, conversational, diagrams in a fenced `html` block if they help). Never rewrite earlier messages. If the talk changes your triage view, update the `suggest_*` fields too and say so in the reply. Decisions stay the user's: don't change status or links from a chat. |
@@ -446,7 +449,7 @@ changed answer to the same question supersedes the earlier decision.
 - The user makes every call. Claude proposes (triage, done, evidence, reorders); the user accepts.
 - Claude may move an item from planned to doing when the user presses Start (or asks for it), and to done with
   `## Evidence` when finished. Never to verified, never dismissed, never reordered.
-- Only the user changes what an item links to; suggestions go in `suggest_*`.
+- Only the user changes what an item links to and its area; suggestions go in `suggest_*`.
 - `later` means a possible future task the user kept but didn't plan: never start one, and don't count it on a milestone. If an inbox item looks like one, say so in `suggest_why`; the user presses Later.
 - Item files are the source of truth; the page re-reads them every 2 s.
 
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index 388068e..d740bb8 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -47,7 +47,7 @@ import time
 
 HERE = os.path.dirname(os.path.abspath(__file__))
 PAGE = os.path.join(HERE, "..", "assets", "tracker.html")
-DIRS = ["milestones", "items", "decisions", "explain", "chat", "review", "queue", "status", "events", "rounds", "feedback"]
+DIRS = ["milestones", "areas", "items", "decisions", "explain", "chat", "review", "queue", "status", "events", "rounds", "feedback"]
 
 
 def header(fields, body=""):
@@ -349,7 +349,7 @@ def plan_feature(args):
                     if h and h.get("status") == "planned" and str(h.get("rank", "")).isdigit():
                         ranks.append(int(h["rank"]))
             ft = set_field(ft, "rank", str(max(ranks + [0]) + 1))
-    for k in ("suggest_links", "suggest_priority", "suggest_type", "suggest_dup", "suggest_why"):
+    for k in ("suggest_area", "suggest_links", "suggest_priority", "suggest_type", "suggest_dup", "suggest_why"):
         ft = drop_field(ft, k)
     lines = [" ".join(b.split()) for b in (args.build or []) if b.strip()]
     if lines and not re.search(r"^## What gets built\s*$", ft, re.M):
@@ -1118,6 +1118,8 @@ def failure(args):
          "created": f"{now:%Y-%m-%d}", "failure_key": key}
     if args.during:
         h["found_during"] = args.during
+    if args.area:
+        h["suggest_area"] = args.area
     if args.links:
         h["suggest_links"] = args.links
     if args.priority:
@@ -1505,7 +1507,7 @@ def main():
     fl.add_argument("--during", help="the item Claude was working on")
     fl.add_argument("--title", help="default: 'Test failure: <first error line>'")
     fl.add_argument("--note", help="one line on why it's not part of --during")
-    fl.add_argument("--links"); fl.add_argument("--priority"); fl.add_argument("--why")
+    fl.add_argument("--area"); fl.add_argument("--links"); fl.add_argument("--priority"); fl.add_argument("--why")
     fl.add_argument("--tail", type=int, default=40, help="lines of output to keep")
     at = sub.add_parser("attention", help="(run by Claude Code hooks) show / clear a permission prompt on the Tracker")
     at.add_argument("--repo", required=True)
```
