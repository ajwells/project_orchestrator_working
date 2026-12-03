---
id: FEAT-019
branch: item/FEAT-019-living-plan
base: main
made: 2026-12-02 22:24
---

## Commits
3867fc6 FEAT-019: docs: save-plan on every plan approval
5ff7f5d FEAT-019: the Plan tab shows one living plan (project plan, approved feature plans by area, History)
6067039 FEAT-019: planner.py save-plan saves an approved plan page to plans/<ID>.json (or the project plan)
eebcef3 Answer chats: BUG-034 connections, the Tracker's look
a9426e8 BUG-034: findings
80ef6f0 TASK-033: proposed fix
5f18a10 Triage BUG-034, TASK-033; answer the requirements question
9f8bc94 FEAT-021, FEAT-022 started in parallel worktrees
c44668e FEAT-022: plan approved
e7469cd FEAT-019 started; FEAT-021 queued after it

## Stat
 feedback/FEAT-022-plan-20261202-210244.json |  13 +++++
 feedback/FEAT-022-plan-20261202-210244.md   |  31 ++++++++++++
 skill/planner/SKILL.md                      |   2 +-
 skill/planner/assets/tracker.html           | 110 +++++++++++++++++++++++++++++++++++-----
 skill/planner/references/tracker.md         |   6 +++
 skill/planner/scripts/planner.py            | 130 +++++++++++++++++++++++++++++++++++++++++++++++-
 6 files changed, 278 insertions(+), 14 deletions(-)

## Diff
```diff
diff --git a/feedback/FEAT-022-plan-20261202-210244.json b/feedback/FEAT-022-plan-20261202-210244.json
new file mode 100644
index 0000000..594965c
--- /dev/null
+++ b/feedback/FEAT-022-plan-20261202-210244.json
@@ -0,0 +1,13 @@
+{
+  "pb": {},
+  "pbfix": {},
+  "a": {},
+  "chips": {},
+  "next": "approve",
+  "flag": {},
+  "fnote": {},
+  "rank": {},
+  "pairs": {},
+  "explain": {},
+  "xpending": {}
+}
\ No newline at end of file
diff --git a/feedback/FEAT-022-plan-20261202-210244.md b/feedback/FEAT-022-plan-20261202-210244.md
new file mode 100644
index 0000000..399ea31
--- /dev/null
+++ b/feedback/FEAT-022-plan-20261202-210244.md
@@ -0,0 +1,31 @@
+Planner · FEAT-022: The plan · FEAT-022: drop milestones (proposed without questions)
+
+## Playback check
+- not checked: Drop milestones: work is grouped by area only; a big feature becomes a parent item with its tasks (D-125, D-127), decided in FEAT-019's rounds 2–3.
+- not checked: Parents show with their progress and their tasks folded under them (D-131). M1, M2 and T0–T6 stay as read-only history.
+- not checked: Parent items already exist in the Tracker (a feature split into tasks closes by itself when its last task is verified, BUG-018), so this reuses them rather than inventing a new kind.
+
+## Answers
+## The plan (as shown on the page)
+- FEAT-022 becomes planned in the features area, first in line, with the checklist below.
+- Build order to know: FEAT-022, then FEAT-019 (the Plan tab), then FEAT-021 (the rename touches the same files).
+
+### Design decisions
+- Drop milestones; group work by area only (D-125)
+- A separate item from the Plan tab (FEAT-019 builds on this) (D-126)
+- A big feature's plan approves into a parent item with child tasks (D-127)
+- Parents show with progress, tasks folded under them (D-131)
+- Done when: the five lines you picked (D-128)
+- Requirements stay optional (only shown when a project has them) (D-130)
+- Open decision, my pick: plan changes are retired; the old ones go under History (Claude's pick)
+
+### The tickets
+- FEAT-022 Drop milestones: work is grouped by area, big features become parent items → no milestone · features
+  - [ ] planner.py: plan-feature writes a big feature as a parent (status: split) with its tasks as child items (part_of:), in its area; no command asks for or writes a milestone (seed, plan-feature, the session summary); plan-change is retired
+  - [ ] A new project's first plan (seed) writes parent items per big piece of work instead of milestones T0…
+  - [ ] The Tracker: the roadmap shows areas, each parent with its progress and its tasks folded under it (D-131); milestones M1/M2 and old plan changes only under History; the item's Links field no longer offers milestones
+  - [ ] The plan page (round.html): tickets show a parent with its tasks; the milestone-file diff is gone
+  - [ ] The docs (SKILL.md, tracker.md, rounds.md) describe areas and parent items only
+  - [ ] Done when: no planning command asks for or writes a milestone; the Tracker shows areas with M1/M2 only under History; the docs describe areas and parent items only; a big feature's plan approves into a parent with tasks; a new project's first build works without milestones
+
+## Next step: APPROVE THE PLAN: Applied at once.
\ No newline at end of file
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index e4cf86e..df5a232 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -131,7 +131,7 @@ Fixes are only written when the user asks (Propose a fix or the chat).
 
 - `scripts/serve_board.py`: page server (Send, Explain, live status, Tracker files) and the event waiter.
 - `scripts/build_round.py`: ROUND data → page.
-- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page), `failure` (a test failure outside your item → inbox), `worktree` (parallel work), `plan-change` (an approved plan change → milestones, tasks, backlog; tasks take the feature's area), `plan-feature` (a one-piece feature → planned in its area, `--area`, optionally an open milestone) and `areas-migrate` (once: T0–T6 → closed M1, an area on every item).
+- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page), `failure` (a test failure outside your item → inbox), `worktree` (parallel work), `plan-change` (an approved plan change → milestones, tasks, backlog; tasks take the feature's area), `plan-feature` (a one-piece feature → planned in its area, `--area`, optionally an open milestone), `areas-migrate` (once: T0–T6 → closed M1, an area on every item) and `save-plan` (an approved plan page → `plans/<ID>.json`, or `--project` → `plans/project.json`, for the Plan tab's living plan).
 - `assets/round.html`: the one renderer behind every round, explore and plan page.
 - `assets/tracker.html`: the Tracker.
 - `references/rounds.md`: ROUND fields, question types, sketches, plan pages.
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index c6ad945..0b65d6b 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -106,6 +106,25 @@
   .st.split { background: var(--soft); color: var(--accent); border: 1px dashed var(--line); }
   .meta { font-size: 12px; color: var(--muted); flex: none; }
   .meta.area { border: 1px solid var(--line, #3335); border-radius: 9px; padding: 0 7px; font-size: 11px; }   /* TASK-030 */
+  /* FEAT-019: the living plan */
+  .plvision { font-size: 16px; line-height: 1.5; font-weight: 500; margin: 10px 0 12px; }
+  .pltwo { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-bottom: 8px; }
+  .plsec { font: 600 11px var(--ui); letter-spacing: .06em; text-transform: uppercase; color: var(--muted); margin: 12px 0 4px; }
+  ul.pll { margin: 4px 0; padding-left: 18px; font-size: 13px; } ul.pll li { margin: 2px 0; }
+  .plk { font: 600 11px var(--mono); color: var(--accent); margin-right: 6px; } .plmit { color: var(--muted); }
+  .plah { display: flex; align-items: baseline; gap: 10px; margin-bottom: 6px; } .plah h3 { margin: 0; } .plcnt { font-size: 12px; color: var(--muted); }
+  .plarea { border-left: 3px solid var(--accent); }
+  .plbox { border: 1px solid var(--line); border-radius: 10px; margin: 8px 0; background: var(--card); }
+  .plbox.open { border-color: color-mix(in srgb, var(--good) 45%, var(--line)); background: color-mix(in srgb, var(--good) 4%, var(--card)); }
+  .plhead { display: flex; gap: 8px; align-items: baseline; width: 100%; border: 0; background: none; padding: 10px 14px; cursor: pointer; text-align: left; font: inherit; color: var(--ink); }
+  .plarr { color: var(--muted); width: 12px; } .plid { font: 600 12px var(--mono); color: var(--good); } .plst { margin-left: auto; font-size: 12px; color: var(--muted); white-space: nowrap; }
+  .plbuilt { color: var(--good); font-weight: 600; }
+  .plbody { padding: 0 16px 10px 34px; }
+  .pldec { display: flex; justify-content: space-between; gap: 12px; font-size: 13px; padding: 5px 0; border-bottom: 1px solid var(--line); } .pldec:last-child { border-bottom: 0; }
+  .plref { font: 12px var(--mono); color: var(--muted); white-space: nowrap; }
+  .plex { border: 1px dashed var(--line); border-radius: 10px; padding: 12px; overflow: auto; } .plex img { max-width: 100%; }
+  .pltk { border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; font-size: 13px; margin: 4px 0; } .pltk ul { list-style: none; padding-left: 6px; margin: 4px 0 0; } .pltk li { color: var(--muted); font-size: 12.5px; margin: 2px 0; }
+  .plhist .ms { margin-top: 10px; }
   .fold { border: 0; background: none; color: var(--muted); font-size: 12.5px; cursor: pointer; padding: 2px 0; text-align: left; }
   .fold:hover { color: var(--ink); }
   .empty { font-size: 13px; color: var(--muted); margin: 8px 0 0 42px; }
@@ -499,7 +518,7 @@
 
   /* ---------- state ---------- */
   let FS = null, M = [], A = [], I = [], D = [], X = {}, C = {}, R = {}, Q = [], DR = {}, DROPS = [], DCACHE = {}, ST = {}, RQ = [], P = null, bad = [], claude = null, sig = "", busy = false, offline = false;
-  let PC = [], CL = "";   /* TASK-020: plan-changes/PC-*.md and plan-changes/CHANGELOG.md */
+  let PC = [], CL = "", PLANS = {};   /* FEAT-019: plans/<ID>.json and plans/project.json */   /* TASK-020: plan-changes/PC-*.md and plan-changes/CHANGELOG.md */
   const UI = JSON.parse(localStorage.getItem("planner-ui") || "{}");
   UI.view = UI.view || "roadmap"; UI.tab = UI.tab || "tracker"; UI.open = UI.open || {}; UI.more = UI.more || {}; UI.pending = UI.pending || {}; UI.xpend = UI.xpend || {}; UI.starting = UI.starting || {}; UI.asking = UI.asking || {}; UI.stopping = UI.stopping || {};
   const saveUI = () => localStorage.setItem("planner-ui", JSON.stringify(UI));
@@ -510,7 +529,8 @@
     const dpf = await FS.list("drops").catch(() => []), rqf = await FS.list("requirements").catch(() => []);
     const af = await FS.list("areas").catch(() => []);   /* TASK-030: areas never close; every item has one */
     const pcf = (await FS.list("plan-changes").catch(() => [])).filter(f => f.name.endsWith(".md"));
-    const s = JSON.stringify([mf, itf, df, xf, cf, rf, rqf, af].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort(), pcf.map(f => f.name + ":" + f.mtime).sort()]));
+    const plf = (await FS.list("plans").catch(() => [])).filter(f => f.name.endsWith(".json"));   /* FEAT-019 */
+    const s = JSON.stringify([mf, itf, df, xf, cf, rf, rqf, af].map(a => a.filter(f => f.name.endsWith(".md")).map(f => f.name + ":" + f.mtime).sort()).concat([dpf.map(f => f.name + ":" + f.mtime).sort(), pcf.map(f => f.name + ":" + f.mtime).sort(), plf.map(f => f.name + ":" + f.mtime).sort()]));
     const st = await FS.read("status/claude.json");
     let c = null; try { c = st ? JSON.parse(st) : null; } catch { c = null; }
     const qf = (await FS.list("queue").catch(() => [])).filter(f => f.name.endsWith(".json")).sort((a, b) => a.name.localeCompare(b.name));
@@ -563,6 +583,9 @@
     for (const f of xf.filter(f => f.name.endsWith(".md"))) { const t = await FS.read("explain/" + f.name), d = t != null && parseDoc(t); if (d && d.h.id) X[d.h.id] = d; }
     const pj = await FS.read("project.md"); P = pj && parseDoc(pj);
     PC = (await readAll("plan-changes", pcf.filter(f => f.name !== "CHANGELOG.md"))).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
+    const pl = {};
+    for (const f of plf) { const t = await FS.read("plans/" + f.name); if (t == null) continue; try { const d = JSON.parse(t); pl[d.kind === "project" ? "project" : d.id || f.name.replace(/\.json$/, "")] = d; } catch { } }
+    PLANS = pl;
     CL = pcf.some(f => f.name === "CHANGELOG.md") ? (await FS.read("plan-changes/CHANGELOG.md")) || "" : "";
     sig = s;   /* BUG-019: only now: if a read above failed (a server blip), the next poll reads everything again */
     return true;
@@ -1562,17 +1585,80 @@
         <h4 class="ch4">Change log</h4>
         ${log.length ? `<ul class="pclog">${log.map(l => `<li>${idLinks(esc(l))}</li>`).join("")}</ul>` : `<p class="none">Nothing changed in the plan yet. Approved changes are listed here, newest first (<code>.planner/plan-changes/CHANGELOG.md</code>).</p>`}</div>`;
   }
-  function planTab() {
-    const link = P && P.h.plan;
-    return `<div class="card2"><h3>The plan</h3>
-        ${link ? `<p>The full plan page: <a href="${esc(link)}" target="_blank" rel="noopener">${esc(link)} ↗</a>${FS.kind !== "server" && !/^https?:/.test(link) ? ` <small>(needs the server)</small>` : ""}</p>`
-          : `<p class="none">No plan page linked yet. Add <code>plan: &lt;address&gt;</code> to <code>.planner/project.md</code>.</p>`}
-        <p class="foot">Below: changes Claude proposes to the plan, the change log, and the plan in brief.</p></div>`
-      + planChangesCard()
-      + readOrderCard()
-      + M.map(m => `<div class="ms"><div class="mh"><span class="mid">${esc(m.h.id)}</span><span class="mname">${esc(m.h.name)}</span></div>
+  /* FEAT-019: the Plan tab is one living plan: the project's own plan on top (plans/project.json), then every approved
+     feature plan under its area (plans/<ID>.json, saved by planner.py save-plan when you approve a plan page), shown
+     the way its plan page shows it. Built features stay, marked built. The old plan page, milestones and plan
+     changes are under History. */
+  const plDate = s => { const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(String(s || "")); return m ? `${+m[3]} ${["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][+m[2] - 1]}` : ""; };
+  const plRefs = r => idLinks(esc(r || ""));
+  function plFold(key, dflt) { if (!(key in UI.open)) UI.open[key] = dflt; return !!UI.open[key]; }
+  function projectCard() {
+    const p = PLANS.project;
+    if (!p) return `<div class="card2"><h3>The plan</h3><p class="none">No project plan saved yet. When you approve the project's plan page, Claude saves it here (<code>planner.py save-plan --project</code>).</p></div>`;
+    const list = (rows, key, label, fmt) => {
+      if (!rows.length) return "";
+      const all = plFold("pl:" + key, false), shown = all ? rows : rows.slice(0, 3);
+      return `<div><div class="plsec">${label}</div><ul class="pll">${shown.map(fmt).join("")}</ul>
+        ${rows.length > 3 ? `<button class="fold" data-fold="pl:${key}">${all ? "▾ fewer" : `▸ ${rows.length - 3} more`}</button>` : ""}</div>`;
+    };
+    const reqs = p.requirements || [], rn = reqs.reduce((n, g) => n + (g.items || []).length, 0), ro = plFold("pl:reqs", false);
+    return `<div class="card2 plproj"><h3>The plan</h3>
+        <p class="foot" style="margin-top:2px">One living plan: the project's own plan, then every approved feature plan under its area. Approving a plan page adds it here.</p>
+        <p class="plvision">${esc(p.vision || "")}</p>
+        <div class="pltwo">
+          ${list(p.defaults || [], "defaults", "Defaults", ([id, t]) => `<li><span class="plk">${esc(id)}</span>${esc(t)}</li>`)}
+          ${list(p.risks || [], "risks", "Risks", ([id, t, m]) => `<li><span class="plk">${esc(id)}</span>${esc(t)}${m ? ` <span class="plmit">→ ${esc(m)}</span>` : ""}</li>`)}
+        </div>
+        ${rn ? `<button class="fold" data-fold="pl:reqs">${ro ? "▾" : "▸"} Requirements · ${rn} in ${reqs.length} groups</button>
+          ${ro ? reqs.map(g => `<div class="plsec">${esc(g.id)} · ${esc(g.title || "")}</div><ul class="pll">${(g.items || []).map(([id, t]) => `<li><span class="plk">${esc(id)}</span>${esc(t)}</li>`).join("")}</ul>`).join("") : ""}` : ""}
+        <p class="foot">Approved ${esc(plDate(p.approved))}${p.page ? ` · <a href="${esc(p.page)}" target="_blank" rel="noopener">the plan page ↗</a>` : ""}</p></div>`;
+  }
+  function planBox(pl, open) {
+    const i = I.find(x => x.h.id === pl.id), st = i ? i.h.status : "";
+    const built = ["done", "verified", "merged"].includes(st);
+    const state = built ? `<span class="plbuilt">built ✓</span>` : st === "doing" ? "being built" : st === "dismissed" ? "dropped" : "planned";
+    const head = `<button class="plhead" data-fold="plan:${esc(pl.id)}"><span class="plarr">${open ? "▾" : "▸"}</span><span class="plid">${esc(pl.id)}</span><b>${esc((i && i.h.title) || pl.title || "")}</b><span class="plst">approved ${esc(plDate(pl.approved))} · ${state}</span></button>`;
+    if (!open) return `<div class="plbox">${head}</div>`;
+    const dec = pl.decisions || [], tk = pl.tickets || [], ex = pl.example, lines = pl.lines || [];
+    const built0 = i ? bullets(i.body, "What gets built").map(l => l.replace(/^\[[ xX]\]\s*/, "")) : [];
+    const old = !dec.length && !tk.length;   /* plan pages from before thePlan had decisions and tickets */
+    return `<div class="plbox open">${head}<div class="plbody">
+        ${old && (pl.heard || []).length ? `<div class="plsec">What it settled</div><ul class="pll">${pl.heard.map(h => `<li>${plRefs(h)}</li>`).join("")}</ul>` : ""}
+        ${dec.length ? `<div class="plsec">Design decisions</div>${dec.map(d => `<div class="pldec"><span>${esc(d.text || "")}</span><span class="plref">${plRefs(d.ref)}</span></div>`).join("")}` : ""}
+        ${ex && ex.html ? `<div class="plsec">${esc(ex.title || "The result")}</div><div class="plex">${ex.html}</div>` : ""}
+        ${lines.length ? `<div class="plsec">What approving wrote</div><ul class="pll">${lines.map(l => `<li>${plRefs(l)}</li>`).join("")}</ul>` : ""}
+        ${tk.length ? `<div class="plsec">The ticket${tk.length > 1 ? "s" : ""}</div>${tk.map(t => `<div class="pltk"><span class="plid">${esc(t.id || "")}</span> ${esc(t.title || "")}${(t.checklist || []).length ? `<ul>${t.checklist.map(c => `<li>☐ ${esc(c)}</li>`).join("")}</ul>` : ""}</div>`).join("")}`
+          : built0.length ? `<div class="plsec">What gets built</div><ul class="pll">${built0.map(l => `<li>${esc(l)}</li>`).join("")}</ul>` : ""}
+        <p class="foot">${pl.page ? `<a href="${esc(pl.page)}" target="_blank" rel="noopener">The plan page ↗</a> · ` : ""}${i ? `<button class="lnk" data-item="${esc(pl.id)}">Open ${esc(pl.id)}</button>` : ""}</p>
+      </div></div>`;
+  }
+  function areaPlans() {
+    const fs = Object.values(PLANS).filter(p => p && p.kind === "feature" && p.id);
+    const newest = fs.reduce((a, p) => !a || String(p.approved) > String(a.approved) ? p : a, null);
+    const areaOf = p => { const i = I.find(x => x.h.id === p.id); return (i && i.h.area) || p.area || ""; };
+    const groups = A.map(a => [a.h.id, a.h.name || a.h.id]);
+    const known = new Set(groups.map(g => g[0]));
+    if (fs.some(p => !known.has(areaOf(p)))) groups.push(["", "No area yet"]);
+    return groups.map(([id, name]) => {
+      const ps = fs.filter(p => id ? areaOf(p) === id : !known.has(areaOf(p))).sort((a, b) => String(b.approved).localeCompare(String(a.approved)));
+      return `<div class="card2 plarea"><div class="plah"><h3>${esc(name)}</h3><span class="plcnt">${ps.length} approved plan${ps.length === 1 ? "" : "s"}</span></div>
+        ${ps.length ? ps.map(p => planBox(p, plFold("plan:" + p.id, p === newest))).join("") : `<p class="none">No plans here yet.</p>`}</div>`;
+    }).join("");
+  }
+  function historyCard() {
+    const link = P && P.h.plan, o = plFold("pl:history", false);
+    const n = M.length, pcn = PC.length;
+    const what = [link ? "the first plan page" : "", n ? `${n} milestone${n > 1 ? "s" : ""}` : "", pcn ? `${pcn} plan change${pcn > 1 ? "s" : ""}` : ""].filter(Boolean);
+    if (!what.length) return "";
+    return `<div class="card2 plhist"><button class="fold" data-fold="pl:history">${o ? "▾" : "▸"} History: ${esc(what.join(", "))}</button>
+      ${o ? `${link ? `<p>The first project plan page: <a href="${esc(link)}" target="_blank" rel="noopener">${esc(link)} ↗</a></p>` : ""}
+        ${M.map(m => `<div class="ms"><div class="mh"><span class="mid">${esc(m.h.id)}</span><span class="mname">${esc(m.h.name)}</span></div>
           ${bullets(m.body, "What gets built").length ? `<div class="dw"><b>Builds:</b> ${bullets(m.body, "What gets built").map(esc).join(" · ")}</div>` : ""}
-          ${bullets(m.body, "Done when").length ? `<div class="dw"><b>Done when:</b> ${bullets(m.body, "Done when").map(esc).join(" · ")}</div>` : ""}</div>`).join("");
+          ${bullets(m.body, "Done when").length ? `<div class="dw"><b>Done when:</b> ${bullets(m.body, "Done when").map(esc).join(" · ")}</div>` : ""}</div>`).join("")}
+        ${planChangesCard()}` : ""}</div>`;
+  }
+  function planTab() {
+    return projectCard() + areaPlans() + historyCard() + readOrderCard();
   }
   /* ---------- Decisions tab (T4): grouped by area, filters, superseded links, a page per decision ---------- */
   const DSTAT = { accepted: "accepted", proposed: "waiting for OK", rejected: "rejected", superseded: "superseded" };
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index fa85d27..55c394d 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -273,6 +273,12 @@ project's shape: built in the first long discovery, and after that it only chang
    (the sent text repeats it under `## The plan (as shown on the page)`, with its decisions and tickets). The tickets'
    checklists are the `--build` lines, word for word. `CHANGE SOMETHING`, or nothing picked,
    means a revised plan page from the note (or ask in the item's chat if there's no note). On approve:
+   - **Always (FEAT-019), whatever the shape:** save what the approved page showed for the Plan tab:
+     `py <skill>/scripts/planner.py save-plan --repo . --item <ID> --page <pages>/<plan page>.html`. It writes
+     `plans/<ID>.json` (decisions, the result, the lines, the tickets); the Plan tab shows it under the item's area,
+     newest open, and keeps it after the item is built. A revised and approved page saves again over it.
+     The project's own plan page, once approved, is saved the same way with `--project` instead of `--item`
+     (vision, defaults, risks, requirements → `plans/project.json`, the top of the Plan tab).
    - **One piece, an existing milestone** (no split, no new milestone): run
      `py <skill>/scripts/planner.py plan-feature --repo . --item <ID> --area bugs [--milestone M2] --build "…" [--build "…"] --round <plan page id>`.
      It plans the feature (status `planned`, a rank, `area:`, the milestone in `links:` if given, the build lines as its
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index 2bdcf4b..7a2ebeb 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -423,6 +423,128 @@ def plan_feature(args):
     return 0
 
 
+def js_literal(text):
+    """FEAT-019: a round page's ROUND data is a JS object literal (often written as JSON, sometimes by hand):
+    unquoted keys, 'single' or `backtick` strings (no ${}), trailing commas and comments. Turn it into Python."""
+    out, i, n = [], 0, len(text)
+    while i < n:
+        c = text[i]
+        if c in "\"'`":
+            q, j, buf = c, i + 1, []
+            while j < n and text[j] != q:
+                if text[j] == "\\" and j + 1 < n:
+                    nxt = text[j + 1]
+                    if q != '"' and nxt in "'`":
+                        buf.append(nxt)
+                    else:
+                        buf.append(text[j:j + 2])
+                    j += 2
+                    continue
+                ch = text[j]
+                if ch == '"':
+                    buf.append('\\"')
+                elif ch == "\n":
+                    buf.append("\\n")
+                elif ch == "\r":
+                    pass
+                elif ch == "\t":
+                    buf.append("\\t")
+                else:
+                    buf.append(ch)
+                j += 1
+            out.append('"' + "".join(buf) + '"')
+            i = j + 1
+        elif text.startswith("//", i):
+            j = text.find("\n", i)
+            i = n if j < 0 else j
+        elif text.startswith("/*", i):
+            j = text.find("*/", i + 2)
+            i = n if j < 0 else j + 2
+        elif c.isalpha() or c in "_$":
+            j = i
+            while j < n and (text[j].isalnum() or text[j] in "_$"):
+                j += 1
+            word = text[i:j]
+            k = j
+            while k < n and text[k] in " \t\r\n":
+                k += 1
+            if k < n and text[k] == ":" and word not in ("true", "false", "null"):
+                out.append('"' + word + '"')
+            else:
+                out.append({"undefined": "null"}.get(word, word))
+            i = j
+        elif c in "]}":
+            k = len(out) - 1
+            while k >= 0 and out[k].strip() == "":
+                k -= 1
+            if k >= 0 and out[k] == ",":
+                del out[k]
+            out.append(c)
+            i += 1
+        else:
+            out.append(c)
+            i += 1
+    return json.loads("".join(out))
+
+
+def round_data(page):
+    """The ROUND object of a round or plan page (the part between the ROUND DATA marker and the renderer)."""
+    with open(page, encoding="utf-8") as f:
+        s = f.read()
+    a, b = s.find("/* ---- ROUND DATA"), s.find("/* ---- generic round renderer")
+    if a < 0 or b < 0:
+        sys.exit(f"{page} has no ROUND DATA block")
+    d = s[a:b]
+    i = d.find("const ROUND")
+    if i < 0:
+        sys.exit(f"{page}: no `const ROUND =` in its data")
+    t = d[d.index("=", i) + 1:]
+    t = t[t.index("{"):t.rindex("}") + 1]
+    try:
+        return js_literal(t)
+    except ValueError as e:
+        sys.exit(f"{page}: couldn't read its ROUND data ({e})")
+
+
+def save_plan(args):
+    """FEAT-019: the Plan tab is one living plan. Approving a plan page saves what it showed to plans/<ID>.json
+    (decisions, the result, the lines, the tickets); --project saves the project's own plan (vision, defaults,
+    risks, requirements) to plans/project.json. Safe to rerun: the newest approved page wins."""
+    repo = os.path.abspath(args.repo)
+    root = os.path.join(repo, ".planner")
+    R = round_data(args.page)
+    os.makedirs(os.path.join(root, "plans"), exist_ok=True)
+    stamp = args.approved or datetime.now().strftime("%Y-%m-%d %H:%M")
+    page = os.path.basename(args.page)
+    if args.project:
+        P = R.get("plan") or {}
+        if not P.get("vision"):
+            sys.exit(f"{args.page} has no plan.vision: is it the project's plan page?")
+        doc = {"kind": "project", "approved": stamp, "page": page, "title": P.get("root") or R.get("project") or "",
+               "vision": P.get("vision", ""), "defaults": P.get("defaults") or [], "risks": P.get("risks") or [],
+               "requirements": P.get("tree") or []}
+        out = os.path.join(root, "plans", "project.json")
+    else:
+        fp = os.path.join(root, "items", f"{args.item}.md")
+        if not os.path.isfile(fp):
+            sys.exit(f"no item {args.item}")
+        h, _ = read_doc(fp)
+        T = R.get("thePlan") or {}
+        if not T:
+            sys.exit(f"{args.page} has no thePlan: is it a plan page?")
+        doc = {"kind": "feature", "id": args.item, "title": (h or {}).get("title", ""), "area": (h or {}).get("area", ""),
+               "approved": stamp, "page": page, "label": R.get("label", ""),
+               "heard": ((R.get("playback") or {}).get("items") or []),
+               "decisions": T.get("decisions") or [], "example": T.get("example") or None,
+               "lines": T.get("lines") or [], "tickets": T.get("tickets") or []}
+        out = os.path.join(root, "plans", f"{args.item}.json")
+    with open(out, "w", encoding="utf-8", newline="\n") as f:
+        json.dump(doc, f, ensure_ascii=False, indent=1)
+        f.write("\n")
+    print(f"  saved    {out}")
+    return 0
+
+
 def heading(h, ids):
     """BUG-018: a feature split into tasks (status split, or an older feature whose `tasks:` exist) is only their
     heading: never started, not counted in a milestone; it closes with its last task."""
@@ -1786,6 +1908,12 @@ def main():
     pf.add_argument("--area", help="the area it belongs to (areas/<area>.md): small work needs no milestone")
     pf.add_argument("--build", action="append", help="a line of its 'What gets built' checklist (repeatable)")
     pf.add_argument("--round", help="the plan page it came from, for the history line")
+    sp = sub.add_parser("save-plan", help="FEAT-019: an approved plan page -> plans/<ID>.json (or --project: plans/project.json) for the Plan tab")
+    sp.add_argument("--repo", default=".")
+    sp.add_argument("--item", help="the item whose plan page was approved")
+    sp.add_argument("--project", action="store_true", help="the page is the project's own plan (vision, defaults, risks)")
+    sp.add_argument("--page", required=True, help="the approved plan page (its .html file)")
+    sp.add_argument("--approved", help="when it was approved (YYYY-MM-DD HH:MM); default now")
     am = sub.add_parser("areas-migrate", help="one-off: T0..T6 -> one closed milestone M1 (files to milestones/archive/), links -> M1, an area on every item")
     am.add_argument("--repo", default=".")
     am.add_argument("--dry-run", action="store_true", help="print what it would do, write nothing")
@@ -1803,7 +1931,7 @@ def main():
         sys.exit(f"missing {PAGE}")
     return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review, "failure": failure, "worktree": worktree,
             "attention": attention, "decide": decide, "log-round": log_round_cmd, "usage": usage, "plan-change": plan_change, "plan-feature": plan_feature, "retype": retype,
-            "areas-migrate": areas_migrate}[args.cmd](args)
+            "areas-migrate": areas_migrate, "save-plan": save_plan}[args.cmd](args)
 
 
 if __name__ == "__main__":
```
