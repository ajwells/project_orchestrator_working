---
id: FEAT-022
branch: item/FEAT-022-drop-milestones-work-is-groupe
base: main
made: 2026-12-02 22:24
---

## Commits
1de781f FEAT-022: docs describe areas and parent items only
7842bdd FEAT-022: plan pages show a parent with its tasks; no milestone tags or milestone-file diff
3ac6d5c FEAT-022: the Tracker roadmap shows areas with parent items; milestones and plan changes only under History
28d2df0 FEAT-022: planner.py plans big features as parent items; no milestones, plan-change retired

## Stat
 skill/planner/SKILL.md              |   7 +-
 skill/planner/assets/round.html     |  52 ++++---
 skill/planner/assets/tracker.html   | 101 ++++++++-----
 skill/planner/references/rounds.md  |  17 ++-
 skill/planner/references/tracker.md | 245 ++++++++++++-------------------
 skill/planner/scripts/planner.py    | 444 +++++++++++++++++++++-----------------------------------
 6 files changed, 365 insertions(+), 501 deletions(-)

## Diff
````diff
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index e4cf86e..ed71964 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -91,8 +91,9 @@ Then do what the user chose:
 - **Explore** → options side by side (`options` questions, with drawn `mock` sketches for UI).
 - **Draft the plan** → a plan page (`plan` block); unanswered questions become open
   decisions that use your pick.
-- **Approve** → set up the Tracker from the plan (`references/tracker.md`) and start
-  the first milestone.
+- **Approve** → set up the Tracker from the plan (`references/tracker.md`): each big piece
+  of work becomes a parent item in its area with its tasks under it (`planner.py seed --plan`),
+  then start the first task. There are no milestones: work is grouped by area.
 
 Finish with `--state ready --next <page>.html` (the page opens the next one by itself)
 or `--state done` (your answer is in the terminal).
@@ -131,7 +132,7 @@ Fixes are only written when the user asks (Propose a fix or the chat).
 
 - `scripts/serve_board.py`: page server (Send, Explain, live status, Tracker files) and the event waiter.
 - `scripts/build_round.py`: ROUND data → page.
-- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page), `failure` (a test failure outside your item → inbox), `worktree` (parallel work), `plan-change` (an approved plan change → milestones, tasks, backlog; tasks take the feature's area), `plan-feature` (a one-piece feature → planned in its area, `--area`, optionally an open milestone) and `areas-migrate` (once: T0–T6 → closed M1, an area on every item).
+- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page), `failure` (a test failure outside your item → inbox), `worktree` (parallel work), `plan-feature` (an approved feature plan → planned in its area; `--split`: a big feature becomes a parent item with its tasks as child items) and `areas-migrate` (old projects only). `plan-change` is retired.
 - `assets/round.html`: the one renderer behind every round, explore and plan page.
 - `assets/tracker.html`: the Tracker.
 - `references/rounds.md`: ROUND fields, question types, sketches, plan pages.
diff --git a/skill/planner/assets/round.html b/skill/planner/assets/round.html
index 4e0d0f7..431020b 100644
--- a/skill/planner/assets/round.html
+++ b/skill/planner/assets/round.html
@@ -406,42 +406,46 @@
                                           ["plan", "I'm ready: draft the plan", "Move on to requirements and a plan with what you know."]])]
     .sort((a, b) => nextRank(a[0]) - nextRank(b[0]));
   const save = () => { localStorage.setItem(KEY, JSON.stringify(S)); summary(); };
-  /* BUG-023: a plan page (after a discovery round's Propose the plan) carries ROUND.thePlan = { title?, lines: [...],
-     diff?: "unified diff text" }: exactly what Approve the plan writes. For a one-piece feature, the item planned with
-     its checklist; for a split or a new milestone, the milestone diff too. */
+  /* BUG-023: a plan page (after a discovery round's Propose the plan) carries ROUND.thePlan = { title?, lines: [...] }:
+     exactly what Approve the plan writes. For a one-piece feature, the item planned with its checklist; for a big
+     feature (D-127), a parent item in its area with its tasks under it. No milestones and no file diff (D-125). */
   const IA = ROUND.thePlan || ROUND.ifAccept || null;
   function ifAcceptHtml() {
     if (!IA) return "";
     const pk = (NEXT.find(([k]) => k === "approve" || k === "plan") || [])[1] || "approving it";
-    const diff = IA.diff ? `<pre>${String(IA.diff).split("\n").map(l => `<span class="${/^\+(?!\+\+)/.test(l) ? "add" : /^-(?!--)/.test(l) ? "del" : ""}">${esc(l)}</span>`).join("\n")}</pre>` : "";
     const TK = IA.tickets || [];
-    if (!TK.length) return `<div class="ifacc"><div class="ifh">${esc(IA.title || `The plan · what ${pk} writes`)}</div>${(IA.lines || []).length ? `<ul>${IA.lines.map(l => `<li>${esc(l)}</li>`).join("")}</ul>` : ""}${diff}</div>`;
-    /* FEAT-017: the tickets, as a tree and as a board, then the exact file changes folded */
+    if (!TK.length) return `<div class="ifacc"><div class="ifh">${esc(IA.title || `The plan · what ${pk} writes`)}</div>${(IA.lines || []).length ? `<ul>${IA.lines.map(l => `<li>${esc(l)}</li>`).join("")}</ul>` : ""}</div>`;
+    /* FEAT-017: the tickets, as a tree (a parent with its tasks) and as a board (where they land: their areas) */
     return `<div class="ifacc"><div class="ifh">${esc(IA.title || `The plan · what ${pk} writes`)}</div>
       ${(IA.lines || []).length ? `<ul>${IA.lines.map(l => `<li>${esc(l)}</li>`).join("")}</ul>` : ""}
-      <div class="ptk"><div class="tkh">The tickets</div>${ticketTree(TK)}<div class="tkh">Where they land</div>${ticketBoard(TK)}</div>
-      ${IA.diff ? `<details><summary>Exact file changes</summary>${diff}</details>` : ""}</div>`;
+      <div class="ptk"><div class="tkh">The tickets</div>${ticketTree(TK)}<div class="tkh">Where they land</div>${ticketBoard(TK)}</div></div>`;
   }
   /* FEAT-017: ROUND.thePlan may also carry
        decisions: [{ text, ref }]          the design decisions (ref: "D-107", or where it was said: "chat 08:24")
        example:   { title?, html }         one final example: a drawn sketch (.mk-* classes) or an <svg> flow diagram
-       tickets:   [{ id, title, kind, milestone?, area?, new?, head?, under?, checklist?: [...] }]
-     A head (the feature a split hangs under) has head: true; its tasks have under: <its id>. */
+       tickets:   [{ id, title, kind, area?, new?, head?, under?, checklist?: [...] }]
+     A parent (a big feature, D-127) has head: true; its tasks have under: <its id>. It holds the "Done when" and closes
+     when its last task is verified. */
   const kindOf = t => t.kind || (/^BUG/.test(t.id) ? "bug" : /^FEAT/.test(t.id) ? "feat" : "task");
+  let TKL = [];   /* the tickets being drawn: a parent counts its tasks, a task leaves out its parent's area */
+  const TKN = id => TKL.filter(t => t.under === id).length, TKA = id => (TKL.find(t => t.id === id) || {}).area;
   const tkRow = (t, sub) => `<div class="tkr ${sub ? "sub" : ""}"><span class="tid ${kindOf(t)}">${esc(t.id)}</span><span>${esc(t.title)}</span>
-    ${t.new ? `<span class="new">new</span>` : ""}${t.head ? `<span class="tag">heading only</span>` : `${t.milestone ? `<span class="tag">${esc(t.milestone)}</span>` : ""}${t.area ? `<span class="tag">${esc(t.area)}</span>` : ""}`}</div>
+    ${t.new ? `<span class="new">new</span>` : ""}${t.head ? `<span class="tag">parent · ${TKN(t.id)} task${TKN(t.id) === 1 ? "" : "s"}</span>` : ""}${t.area && !(sub && t.area === TKA(t.under)) ? `<span class="tag">${esc(t.area)}</span>` : ""}</div>
     ${(t.checklist || []).length ? `<ul class="tkc">${t.checklist.map(c => `<li>☐ ${esc(c)}</li>`).join("")}</ul>` : ""}`;
   function ticketTree(TK) {
+    TKL = TK;
     const subs = id => TK.filter(t => t.under === id);
     return TK.filter(t => !t.under || !TK.some(h => h.id === t.under)).map(t => tkRow(t, false) + subs(t.id).map(c => tkRow(c, true)).join("")).join("");
   }
-  function ticketBoard(TK) {
-    const work = TK.filter(t => !t.head), ms = [...new Set(work.map(t => t.milestone).filter(Boolean))], ar = [...new Set(work.map(t => t.area).filter(Boolean))];
+  function ticketBoard(TK) {   /* D-125: each area, with a parent's tasks under it (a task without an area takes its parent's) */
+    TKL = TK;
+    const areaOf = t => t.area || TKA(t.under) || "", top = TK.filter(t => !t.under || !TK.some(h => h.id === t.under));
+    const ar = [...new Set(top.map(areaOf))];
     const chip = t => `<div class="mk-card"><span class="mk-id ${kindOf(t)}">${esc(t.id)}</span> ${esc(t.title)}</div>`;
-    const grp = (cls, h, n, items) => `<div class="grp ${cls} ${items.length ? "hit" : ""}"><div class="gh">${esc(h)}<small>${items.length ? `+${n} here` : ""}</small></div>${items.map(chip).join("")}</div>`;
-    return `<div class="pbd">${ms.map(m => { const it = work.filter(t => t.milestone === m); return grp("ms", "Milestone " + m, it.length, it); }).join("")}
-      ${ar.map(a => { const it = work.filter(t => t.area === a); return grp("", "Area " + a, it.length, it); }).join("")}
-      ${work.some(t => !t.area) ? grp("", "No area", work.filter(t => !t.area).length, work.filter(t => !t.area)) : ""}</div>`;
+    const sub = t => `<div class="mk-card" style="margin-left:12px"><span class="mk-id ${kindOf(t)}">${esc(t.id)}</span> ${esc(t.title)}</div>`;
+    const grp = (h, items) => { const n = items.reduce((k, t) => k + (t.head ? TKN(t.id) : 1), 0);
+      return `<div class="grp hit"><div class="gh">${esc(h)}<small>+${n} here</small></div>${items.map(t => chip(t) + TK.filter(c => c.under === t.id).map(sub).join("")).join("")}</div>`; };
+    return `<div class="pbd">${ar.map(a => grp(a ? "Area " + a : "No area", top.filter(t => areaOf(t) === a))).join("")}</div>`;
   }
   /* FEAT-017: each D-NNN in a ref opens that decision under the line (read through the Tracker's server) */
   const DOPEN = {};
@@ -473,7 +477,7 @@
   function planHtml() {
     const P = ROUND.plan; if (!P) return "";
     const qn = id => ROUND.questions.findIndex(q => q.id === id) + 1;
-    const n = P.milestones.length;
+    const PCS = P.pieces || P.milestones || [], n = PCS.length;   /* D-125: the big pieces (old pages: milestones) */
     return `
       <div class="sech">1 · Vision</div>
       <div class="card"><p class="vision">${esc(P.vision)}</p>
@@ -491,15 +495,15 @@
       <div class="sech">3 · How it fits together</div>
       <div class="card arch">${P.arch}<p class="archnote">${esc(P.archNote)}</p></div>
 
-      <div class="sech">4 · Roadmap</div>
+      <div class="sech">4 · The big pieces of work (each becomes a parent item in its area, with its tasks under it)</div>
       <div class="card">
-        <div class="road" style="--n:${n}"><span class="ln-name">Milestone</span>${P.milestones.map((m, i) => `<div class="mh ${i === 0 ? "first" : ""}">${m.id}<small>${esc(m.proto)}</small></div>`).join("")}
+        <div class="road" style="--n:${n}"><span class="ln-name">Piece</span>${PCS.map((m, i) => `<div class="mh ${i === 0 ? "first" : ""}">${m.id}<small>${esc(m.proto)}</small></div>`).join("")}
           ${P.lanes.map(l => `<span class="ln-name">${esc(l.name)}</span>` + (() => { let cells = "", c = 0;
             l.items.forEach(([f, t, label, cls]) => { if (f > c) cells += `<span style="grid-column:span ${f - c}"></span>`; cells += `<div class="bar2 ${cls}" style="grid-column:span ${t - f + 1}">${esc(label)}</div>`; c = t + 1; });
             if (c < n) cells += `<span style="grid-column:span ${n - c}"></span>`; return cells; })()).join("")}
         </div>
-        <div class="mss">${P.milestones.map((m, i) => `<div class="ms ${i === 0 ? "first" : ""} ${S.flag[m.id] ? "flagged" : ""}"><h3><span class="mid">${m.id}</span>${esc(m.name)}${flagBtn(m.id, m.id + " " + m.name)}</h3>
-          <h4>${esc(P.msLabel || "New in the engine")}</h4><ul>${m.engine.map(x => `<li>${esc(x)}</li>`).join("")}</ul>
+        <div class="mss">${PCS.map((m, i) => `<div class="ms ${i === 0 ? "first" : ""} ${S.flag[m.id] ? "flagged" : ""}"><h3><span class="mid">${m.id}</span>${esc(m.name)}${m.area ? ` <small>· area ${esc(m.area)}</small>` : ""}${flagBtn(m.id, m.id + " " + m.name)}</h3>
+          <h4>${esc(P.msLabel || "Its tasks")}</h4><ul>${(m.tasks || m.engine || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul>
           <h4>Done when</h4><ul class="done">${m.done.map(x => `<li>${esc(x)}</li>`).join("")}</ul>${flagNote(m.id)}</div>`).join("")}</div>
       </div>
 
@@ -642,9 +646,9 @@
     if (T("missed")) L.push(`## You should also ask about`, T("missed"), "");
     if (IA) { L.push("## The plan (as shown on the page)"); (IA.lines || []).forEach(l => L.push(`- ${l}`));
       if ((IA.decisions || []).length) { L.push("", "### Design decisions"); IA.decisions.forEach(d => L.push(`- ${d.text}${d.ref ? ` (${d.ref})` : ""}`)); }
-      if ((IA.tickets || []).length) { L.push("", "### The tickets"); IA.tickets.forEach(t => { L.push(`- ${t.under ? "  " : ""}${t.id} ${t.title}${t.head ? " (heading only)" : ` → ${[t.milestone || "no milestone", t.area || "no area"].join(" · ")}`}${t.new ? " (new)" : ""}`);
+      if ((IA.tickets || []).length) { L.push("", "### The tickets"); IA.tickets.forEach(t => { L.push(`- ${t.under ? "  " : ""}${t.id} ${t.title}${t.head ? " (parent)" : ""} → ${t.area || (IA.tickets.find(h => h.id === t.under) || {}).area || "no area"}${t.new ? " (new)" : ""}`);
         (t.checklist || []).forEach(c => L.push(`${t.under ? "    " : "  "}- [ ] ${c}`)); }); }
-      if (IA.diff) L.push("", "```diff", String(IA.diff).trim(), "```"); L.push(""); }
+      L.push(""); }
     const nx = NEXT.find(([k]) => k === S.next);
     L.push(`## Next step: ${nx ? `${nx[1].toUpperCase()}: ${nx[2]}` : "(not chosen; ask the user before doing anything big)"}`);
     return L.join("\n");
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index c6ad945..1e733b1 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -410,6 +410,12 @@
   .areash span { font-weight: 400; text-transform: none; letter-spacing: 0; margin-left: 8px; }
   .ms.area { padding: 12px 18px; } .ms.area .mid { color: var(--muted); min-width: 64px; } .ms.area.noarea { border-style: dashed; }
   .msdone { margin-top: 22px; } .msin { margin: 10px 0 0; } .msin .ms { margin-bottom: 8px; }
+  /* FEAT-022 (D-131): a parent item in its area, with its progress and its tasks folded under it */
+  .rr.par .it { border-style: solid; background: var(--soft); } .rr.par .pbar { flex: 0 0 90px; max-width: 90px; margin-left: 0; }
+  .rr.par .ptog { border: 0; background: none; color: var(--muted); font-size: 12.5px; cursor: pointer; padding: 0 4px; white-space: nowrap; }
+  .rr.par .ptog:hover { color: var(--ink); }
+  .hist .hrow { display: flex; gap: 10px; align-items: baseline; font-size: 13.5px; padding: 3px 0; }
+  .hist .hrow .mid { min-width: 64px; } .hist .hrow .cnt { margin-left: auto; }
   /* connect */
   .connect { max-width: 560px; margin: 90px auto; background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); padding: 28px 30px; }
   .connect h1 { font-size: 22px; margin: 0 0 8px; letter-spacing: -.01em; }
@@ -506,7 +512,7 @@
   let flashMsg = "", flashErr = false;
 
   async function load(force) {
-    const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones"), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
+    const [mf, itf, df, xf, cf, rf] = await Promise.all([FS.list("milestones").catch(() => []), FS.list("items"), FS.list("decisions"), FS.list("explain").catch(() => []), FS.list("chat").catch(() => []), FS.list("review").catch(() => [])]);
     const dpf = await FS.list("drops").catch(() => []), rqf = await FS.list("requirements").catch(() => []);
     const af = await FS.list("areas").catch(() => []);   /* TASK-030: areas never close; every item has one */
     const pcf = (await FS.list("plan-changes").catch(() => [])).filter(f => f.name.endsWith(".md"));
@@ -550,7 +556,8 @@
       if (!d || !d.h.id) { bad.push(p); return null; }
       d.file = p; return d;
     }))).filter(Boolean);
-    M = (await readAll("milestones", mf)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
+    M = (await readAll("milestones", mf))   /* D-125: milestones are history: shown under History only */
+      .sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     A = (await readAll("areas", af)).sort((a, b) => (+a.h.order || 0) - (+b.h.order || 0) || a.h.id.localeCompare(b.h.id));
     I = (await readAll("items", itf)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
     D = (await readAll("decisions", df)).sort((a, b) => a.h.id.localeCompare(b.h.id, undefined, { numeric: true }));
@@ -757,8 +764,8 @@
   const CLOSED = ["done", "verified"];
   const LIFE = ["inbox", "planned", "doing", "done", "verified"];
   const typeOf = i => (i.h.type in PREFIX ? i.h.type : "task");
-  /* BUG-018: a feature split into tasks (status split, or an older feature whose tasks: exist) is only their heading:
-     no Start, not counted in its milestone, and it closes by itself when you verify its last task */
+  /* BUG-018 / D-127: a parent (a feature split into tasks: status split, or an older feature whose tasks: exist) is only
+     their heading: no Start, its tasks are the work, and it closes by itself when you verify its last task */
   const partOf = (t, f) => t !== f && f.h.type === "feature" && (t.h.part_of === f.h.id || list(f.h.tasks).includes(t.h.id));
   const tasksOf = f => I.filter(t => partOf(t, f) && t.h.status !== "dismissed");
   const isHead = i => i.h.type === "feature" && (i.h.status === "split" || tasksOf(i).length > 0);
@@ -863,12 +870,11 @@
   }
   function details(i) {
     const body = i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim();
-    const ms = M.find(m => list(i.h.links).includes(m.h.id));
     const chips = [i.h.status === "done" ? "waiting for your review" : i.h.status, i.h.priority && i.h.priority + " priority", i.h.effort && "effort " + i.h.effort,
       i.h.rank && i.h.status === "planned" && "#" + i.h.rank + " in line", i.h.links && "links " + i.h.links].filter(Boolean);
     return `<div class="det"><div class="chips2">${chips.map(c => `<span>${esc(c)}</span>`).join("")}</div>
       ${body ? `<div class="md">${mdLite(body)}</div>` : `<p class="none" style="margin:4px 0">No description yet. Explain more asks Claude for one.</p>`}
-      ${ms && bullets(ms.body, "Done when").length ? `<p class="foot" style="margin:6px 0 0"><b>${esc(ms.h.id)} is done when:</b> ${bullets(ms.body, "Done when").map(esc).join(" · ")}</p>` : ""}
+      ${headOf(i) && bullets(headOf(i).body, "Done when").length ? `<p class="foot" style="margin:6px 0 0"><b>${esc(headOf(i).h.id)} is done when:</b> ${bullets(headOf(i).body, "Done when").map(esc).join(" · ")}</p>` : ""}
       ${explainBox(i)}${workBox(i)}</div>`;
   }
   /* Investigate / Propose a fix / Gather evidence: Claude works on an item without changing code.
@@ -1106,11 +1112,11 @@
     }
     return out.join("");
   }
-  function msBox(x, cur) {
+  function msBox(x, cur) {   /* History only (D-125): an old milestone, read-only */
     const pct = x.total ? Math.round(100 * x.closed.length / x.total) : 0;
     const dw = bullets(x.m.body, "Done when");
     const fo = UI.open[x.m.h.id];
-    return `<div class="ms ${x === cur ? "cur" : ""} ${x.total && !x.open.length ? "complete" : ""}">
+    return `<div class="ms ${x.total && !x.open.length ? "complete" : ""}">
         <div class="mh"><span class="mid">${esc(x.m.h.id)}</span><span class="mname">${esc(x.m.h.name)}</span>
           <span class="bar"><i style="width:${pct}%"></i></span><span class="cnt">${x.total ? `${x.closed.length} / ${x.total} closed` : "no items"}</span></div>
         ${dw.length ? `<div class="dw"><b>Done when:</b> ${dw.map(esc).join(" · ")}</div>` : ""}
@@ -1118,39 +1124,59 @@
           ${x.closed.some(i => !x.shown.has(i)) ? `<button class="fold" data-fold="${esc(x.m.h.id)}">${fo ? "▾" : "▸"} ${x.closed.filter(i => !x.shown.has(i)).length} closed</button>${fo ? groupRows(x.closed.filter(i => !x.shown.has(i))) : ""}` : ""}</div>` : ""}
       </div>`;
   }
-  function roadmap() {
-    const placed = new Set();
-    const shows = i => !["inbox", "later", "dismissed", "merged", "split"].includes(i.h.status) && !isHead(i);
-    const ord = i => (i.h.status === "doing" ? 0 : 1e6) + (+i.h.rank || 1e5);
+  /* FEAT-022 (D-131): a parent with its progress; its open tasks folded under it (▸ / ▾), its closed ones behind "N closed" */
+  const headArea = f => f.h.area || (tasksOf(f)[0] || { h: {} }).h.area || "";
+  function parentRow(f, ord) {
+    const s = headState(f), ts = tasksOf(f), pct = s.n ? Math.round(100 * s.k / s.n) : 0;
+    const open = ts.filter(t => !CLOSED.includes(t.h.status) && !T_DONE.includes(t.h.status)).sort((a, b) => ord(a) - ord(b));
+    const shut = ts.filter(t => !open.includes(t));
+    const hid = !!UI.open["__pf:" + f.h.id], fc = UI.open["__pc:" + f.h.id];
+    return `<div class="rr head par"><div class="rrr"><button class="it" data-item="${esc(f.h.id)}" title="Open ${esc(f.h.id)}: its plan, chat and tasks"><span class="iid feature">${esc(f.h.id)}</span><span class="t">${esc(f.h.title)}</span>
+        <span class="bar pbar" title="${s.k} of ${s.n} tasks verified"><i style="width:${pct}%"></i></span><span class="st ${s.st}">${esc(s.label)}</span></button>
+        <button class="ptog" data-fold="__pf:${esc(f.h.id)}" title="${hid ? "Show its tasks" : "Fold its tasks"}">${hid ? `▸ ${s.n} task${s.n === 1 ? "" : "s"}` : "▾ tasks"}</button></div>
+      ${hid ? "" : `<div class="grp">${open.map(roadRow).join("")}${shut.length ? `<button class="fold" data-fold="__pc:${esc(f.h.id)}">${fc ? "▾" : "▸"} ${shut.length} closed</button>${fc ? shut.map(roadRow).join("") : ""}` : ""}</div>`}</div>`;
+  }
+  function historySection() {   /* D-125: old milestones (M1, M2 …) and plan changes (PC-NNN), read-only */
+    if (!M.length && !PC.length) return "";
+    const fo = UI.open.__hist;
     const ms = M.map(m => {
-      const its = I.filter(i => shows(i) && list(i.h.links).includes(m.h.id));
-      its.forEach(i => placed.add(i.h.id));
+      const its = I.filter(i => !["inbox", "later", "dismissed", "merged", "split"].includes(i.h.status) && !isHead(i) && list(i.h.links).includes(m.h.id));
       const closed = its.filter(i => CLOSED.includes(i.h.status));
-      return { m, open: its.filter(i => !CLOSED.includes(i.h.status)).sort((a, b) => ord(a) - ord(b)), closed, total: its.length };
+      return { m, open: its.filter(i => !CLOSED.includes(i.h.status)), closed, total: its.length };
     });
-    const cur = ms.find(x => x.open.length) || ms.find(x => !x.total);
-    const loose = I.filter(i => shows(i) && !placed.has(i.h.id) && !CLOSED.includes(i.h.status));
-    if (!M.length && !A.length) return sinceBox() + `<div class="later">No milestones yet. Add files to <code>.planner/milestones/</code>, or let Claude seed them from the plan.</div>`;
-    if (!A.length) return sinceBox() + upNext() + ms.map(x => msBox(x, cur)).join("")
-      + (loose.length ? `<div class="ms"><div class="mh"><span class="mid">—</span><span class="mname">Not on a milestone</span></div><div class="items">${groupRows(loose)}</div></div>` : "")
-      + laterSection();
-    /* TASK-031 (D-088): open milestones on top, then every area with its open work, closed milestones folded at the bottom.
-       A milestone's open tasks also show under their area ("a big milestone's tasks show in two places") */
-    const live = ms.filter(x => x.open.length || !x.total), done = ms.filter(x => x.total && !x.open.length);
+    const pcRow = p => `<div class="hrow"><span class="mid">${esc(p.h.id)}</span><span>${esc(p.h.title || "")}${p.h.item ? ` · <button class="lnk" data-item="${esc(p.h.item)}">${esc(p.h.item)}</button>` : ""}</span><span class="cnt">${esc(p.h.status || "")}</span></div>`;
+    return `<div class="ms lat msdone hist"><div class="mh"><span class="mid">⟲</span><span class="mname">History</span><span class="cnt">${[M.length && `${M.length} milestone${M.length === 1 ? "" : "s"}`, PC.length && `${PC.length} plan change${PC.length === 1 ? "" : "s"}`].filter(Boolean).join(" · ")}</span></div>
+      <div class="dw">From before areas and parent items. Read-only: new work goes to an area, and a big feature becomes a parent with its tasks.</div>
+      <div class="items"><button class="fold" data-fold="__hist">${fo ? "▾" : "▸"} ${fo ? "hide" : "show"}</button></div>
+      ${fo ? `<div class="msin">${ms.map(x => msBox(x)).join("")}${PC.length ? `<div class="ms"><div class="mh"><span class="mid">PC</span><span class="mname">Plan changes</span></div><div class="items">${PC.map(pcRow).join("")}</div></div>` : ""}</div>` : ""}</div>`;
+  }
+  function roadmap() {
+    /* FEAT-022 (D-125, D-131): every area with its open work; a parent shows once in its area with its progress, its
+       tasks folded under it. Areas never close. Old milestones and plan changes sit under History at the bottom. */
+    const shows = i => !["inbox", "later", "dismissed", "merged", "split"].includes(i.h.status) && !isHead(i);
+    const ord = i => (i.h.status === "doing" ? 0 : 1e6) + (+i.h.rank || 1e5);
     const open = I.filter(i => shows(i) && !CLOSED.includes(i.h.status)).sort((a, b) => ord(a) - ord(b));
+    const heads = I.filter(f => isHead(f) && !["verified", "dismissed", "merged"].includes(f.h.status));
     const known = new Set(A.map(a => a.h.id));
-    const areaBox = (id, name, its, cls = "", tip = "") => `<div class="ms area ${cls}"><div class="mh"><span class="mid">${esc(id)}</span><span class="mname" ${tip ? `title="${esc(tip)}"` : ""}>${esc(name)}</span>
-        <span class="cnt">${its.length ? `${its.length} open` : "nothing open"}</span></div>${its.length ? `<div class="items">${groupRows(its)}</div>` : ""}</div>`;
-    const noArea = open.filter(i => !known.has(i.h.area));
-    const fo = UI.open.__closedms;
-    return sinceBox() + upNext() + live.map(x => msBox(x, cur)).join("")
-      + `<h3 class="areash">Areas <span>never close · open work in each</span></h3>`
-      + A.map(a => areaBox(a.h.id, a.h.name || a.h.id, open.filter(i => i.h.area === a.h.id), "", bullets(a.body, "What's in it").join(" · "))).join("")
-      + (noArea.length ? areaBox("—", "No area yet", noArea, "noarea") : "")
-      + (done.length ? `<div class="ms lat msdone"><div class="mh"><span class="mid">✓</span><span class="mname">Closed milestones</span><span class="cnt">${done.length} closed</span></div>
-        <div class="items"><button class="fold" data-fold="__closedms">${fo ? "▾" : "▸"} ${fo ? "hide" : "show"} ${done.length}</button></div>
-        ${fo ? `<div class="msin">${done.map(x => msBox(x, cur)).join("")}</div>` : ""}</div>` : "")
-      + laterSection();
+    const extra = [...new Set([...open.filter(i => !headOf(i)).map(i => i.h.area), ...heads.map(headArea)].filter(a => a && !known.has(a)))];
+    const areaIds = [...A.map(a => a.h.id), ...extra];
+    const pOrd = f => Math.min(1e7, ...tasksOf(f).filter(t => !CLOSED.includes(t.h.status)).map(ord));
+    const areaBox = (id, name, cls = "", tip = "") => {
+      const loose = open.filter(i => !headOf(i) && (id === "—" ? !areaIds.includes(i.h.area) : i.h.area === id));
+      const ps = heads.filter(f => (id === "—" ? !areaIds.includes(headArea(f)) : headArea(f) === id));
+      const n = loose.length + ps.reduce((k, f) => k + tasksOf(f).filter(t => !CLOSED.includes(t.h.status) && !T_DONE.includes(t.h.status)).length, 0);
+      const rows = [...ps.map(f => [pOrd(f), parentRow(f, ord)]), ...loose.map(i => [ord(i), roadRow(i)])].sort((a, b) => a[0] - b[0]).map(r => r[1]);
+      if (id === "—" && !rows.length) return "";
+      return `<div class="ms area ${cls}"><div class="mh"><span class="mid">${esc(id)}</span><span class="mname" ${tip ? `title="${esc(tip)}"` : ""}>${esc(name)}</span>
+        <span class="cnt">${n ? `${n} open` : "nothing open"}${ps.length ? ` · ${ps.length} parent${ps.length === 1 ? "" : "s"}` : ""}</span></div>${rows.length ? `<div class="items">${rows.join("")}</div>` : ""}</div>`;
+    };
+    if (!areaIds.length && !open.length && !heads.length) return sinceBox() + `<div class="later">Nothing planned yet. Claude seeds the first plan: each big piece of work becomes a parent item in its area, with its tasks under it.</div>` + historySection() + laterSection();
+    return sinceBox() + upNext()
+      + `<h3 class="areash">Areas <span>never close · open work in each; a parent shows its tasks' progress</span></h3>`
+      + A.map(a => areaBox(a.h.id, a.h.name || a.h.id, "", bullets(a.body, "What's in it").join(" · "))).join("")
+      + extra.map(a => areaBox(a, a)).join("")
+      + areaBox("—", "No area yet", "noarea")
+      + laterSection() + historySection();
   }
   function laterSection() {
     const lat = I.filter(i => i.h.status === "later");
@@ -1177,7 +1203,6 @@
   }
   function editForm(i, compact) {
     const sel = (k, opts, v) => `<select data-f="${k}">${opts.map(o => `<option value="${o}" ${o === (v || "") ? "selected" : ""}>${o || "—"}</option>`).join("")}</select>`;
-    const ms = M.map(m => m.h.id).join(", ");
     return `<form class="ef" data-edit="${esc(i.h.id)}">
       <label>Title<input data-f="title" value="${esc(i.h.title)}"></label>
       <div class="efr"><label>Type${sel("type", ["bug", "feature", "task"], i.h.type)}</label>
@@ -1185,7 +1210,7 @@
         <label>Priority${sel("priority", ["", "high", "medium", "low"], i.h.priority || i.h.suggest_priority)}</label>
         <label>Effort${sel("effort", ["", "S", "M", "L"], i.h.effort)}</label>
         ${A.length || i.h.area ? `<label>Area<select data-f="area">${["", ...new Set([...A.map(a => a.h.id), ...(i.h.area ? [i.h.area] : [])])].map(o => `<option value="${esc(o)}" ${o === (i.h.area || i.h.suggest_area || "") ? "selected" : ""}>${o ? esc(areaName(o)) : "—"}</option>`).join("")}</select></label>` : ""}</div>
-      <label>Links <small>milestones ${esc(ms)} · requirements like R2.2</small><input data-f="links" value="${esc(i.h.links || i.h.suggest_links || "")}" placeholder="M1, R2.2"></label>
+      <label>Links <small>requirements like R2.2, other items</small><input data-f="links" value="${esc(i.h.links || i.h.suggest_links || "")}" placeholder="R2.2"></label>
       <div class="efb"><button class="btn primary">Save</button>${compact ? `<button class="btn" data-plan title="Save, and move it to planned">Save &amp; plan</button>` : ""}<button type="button" class="btn" data-cancel>Cancel</button></div></form>`;
   }
   /* Claude's own calls and lessons (TASK-017): proposed decisions wait in Needs you until you OK them */
diff --git a/skill/planner/references/rounds.md b/skill/planner/references/rounds.md
index 5427e16..87f68cd 100644
--- a/skill/planner/references/rounds.md
+++ b/skill/planner/references/rounds.md
@@ -95,19 +95,24 @@ approve / revise / back to Explore.
 ```js
 plan: {
   root: "One line: what the thing is",               // top of the requirement tree
-  msLabel: "What gets built",                        // heading inside milestone cards
+  msLabel: "Its tasks",                              // heading inside each big piece's card
   vision: "One or two sentences.",
-  facts: [["6", "milestones"], ["3", "open decisions"]],
+  facts: [["6", "big pieces"], ["3", "open decisions"]],
   tree: [{ id: "R1", title: "Group", items: [["R1.1", "Requirement", "ok|dv|as|op", "source or Q1"]] }],
   arch: `<svg viewBox="0 0 900 300">…</svg>`,         // classes: box acc ok ln, text.m; marker id "ah"
   archNote: "One line under the diagram.",
-  milestones: [{ id: "T0", name: "…", proto: "short tag", engine: ["builds …"], done: ["done when …"] }],
+  pieces: [{ id: "P1", name: "…", area: "engine", proto: "short tag", tasks: ["builds …"], done: ["done when …"] }],
+                                                      // each big piece becomes a parent item in its area, its tasks under it
   lanes: [{ name: "Lane", items: [[fromIdx, toIdx, "label", "acc|warn|good"]] }],
   defaults: [["D1", "Default you'll use unless they object"]],
   risks: [["K1", "Risk", "Mitigation"]]
 }
 ```
 
+When the plan is approved, write the `pieces` as `seed --plan` JSON (`title` = name, `area`, `done`, `tasks`) and run
+`planner.py seed --repo . --plan <file>`: each piece is a parent item (`status: split`) in its area with its tasks as
+child items (`part_of:`). There are no milestones. An old page with `milestones:` still renders.
+
 Tags: `ok` confirmed (cite the round), `dv` follows from scope, `as` assumption, `op` open decision (cite `Qn`).
 Every item gets a ✎ flag the user can use; flagged items arrive in the feedback.
 
@@ -117,9 +122,9 @@ For one new feature on the Tracker (the user pressed **Run a discovery round** o
 round page, kept short. `id: "<ID>-discover"`, `label` naming the item, playback of what the item
 says so far, 2–4 questions about the feature only, and `nextOptions` that fit: usually
 `[["ask", "Keep asking", "Another small round."], ["plan", "Propose the plan", "A plan page for you to approve."]]`.
-An answer like "look into it later" goes in the plan change's `## Later` (a backlog feature), not into the milestone.
-The answers become a plan change, not a plan page: see `references/tracker.md`,
-"A feature's discovery round".
+An answer like "look into it later" becomes a backlog feature (`status: later`), not part of this one.
+The answers become the feature's plan page (`thePlan`): one piece of work, or a parent item with its tasks.
+See `references/tracker.md`, "A feature's discovery round".
 
 ## 6. Timeline
 
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index fa85d27..36aba26 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -14,22 +14,23 @@ Contents
 <repo>/.planner/
   project.md        name, plan (address of the plan page)
   planner.html      copy of the Tracker; works from disk in Chrome / Edge (pick the folder)
-  milestones/       M1.md …   id, name, order; "## Done when", "## What gets built". A goal that closes once
-                    (`status: closed`, `closed: <date>`) and never reopens; it holds only big work. IDs are M1, M2 …
-                    milestones/archive/ keeps folded milestones' files (T0–T6): neither the page nor seed reads it
   areas/            bugs.md …  id (a short word), name, order; "## What's in it". Areas never close: every item has one
-  items/            BUG-014.md FEAT-018.md TASK-004.md
+  items/            BUG-014.md FEAT-018.md TASK-004.md; a big feature is a parent item (status: split) and its
+                    tasks are child items (part_of: FEAT-018)
   decisions/        D-007.md  (T4)
   chat/             BUG-001.md: a conversation about an item ("## you · time" / "## Claude · time" sections)
   explain/          TASK-011.md: Claude's saved explanations of an item, one section per Explain press: "## On <answer> · Level N · time" for one answer, "## Level N · time" for the whole item
   drops/            <DROP>.json: a log or capture the user dropped on the page; <DROP>.md: what Claude drafted from it
   review/           TASK-011.md: the item branch's changes against main (written by `planner.py review`)
-  plan-changes/     PC-001.md: a change to the milestones proposed after a feature's discovery round; CHANGELOG.md
   queue/            requests made while no Claude session was listening; the next `wait` runs them first
   status/           claude.json: Claude's heartbeat and current step   (git-ignored)
   events/           requests from a folder-mode page                    (git-ignored)
 ```
 
+An older project may also have `milestones/` (M1.md …) and `plan-changes/` (PC-001.md …, CHANGELOG.md). They are
+history (D-125): the Tracker shows them read-only under **History** at the bottom of the roadmap, and nothing plans
+into them or writes them any more.
+
 ## 2. File format
 
 Markdown with a small header. One `key: value` per line; lists are comma-separated.
@@ -41,7 +42,8 @@ type: bug                      # bug · feature · task
 title: CRC mismatch after 0x7D 0x5E
 status: inbox                  # inbox → planned → doing → done → verified (or later, dismissed, merged; split: see below)
 area: bugs                     # the area it belongs to (areas/bugs.md): a short word
-links: R2.2, M2                # requirements and milestones (open ones: a closed milestone takes no new work)
+links: R2.2                     # requirements (optional) and related items
+part_of: FEAT-020              # a task of a parent item (a big feature); the parent has status: split, tasks: …
 priority: high                 # high · medium · low
 effort: S                      # S · M · L (Claude guesses, the user adjusts)
 rank: 3                        # order in the planned column; the user sets it by dragging
@@ -49,7 +51,7 @@ branch: item/BUG-014-crc-escape  # set by Claude when it starts the item
 source: CI                     # you · Claude · CI · code · plan
 created: 2026-11-29
 suggest_area: bugs             # Claude's triage suggestion, shown on the inbox card
-suggest_links: R2.2, M1
+suggest_links: R2.2
 suggest_priority: high
 suggest_type: bug
 suggest_dup: BUG-009           # possible duplicate
@@ -67,64 +69,61 @@ suggest_why: One or two sentences: why these links and this priority.
 
 ## History
 - 2026-11-29 20:10 created by CI
-- 2026-11-29 20:31 you accepted Claude's triage: links → R2.2, M1, priority → high
+- 2026-11-29 20:31 you accepted Claude's triage: area → bugs, priority → high
 ```
 
 Always append to `## History` when you change an item: `- YYYY-MM-DD HH:MM <who> <what>`.
 
-Every item has an `area:` (areas never close). Small work links only to its area; big work (a plan change) is
-also linked to a milestone. A milestone file can carry `area:` too: seed gives the tasks it makes that area.
-A closed milestone looks like this (the first build's T0–T6, folded by `areas-migrate`):
+Every item has an `area:` (areas never close): work is grouped by area only. There are no milestones (D-125).
+A **big feature** is a **parent item** (D-127): `status: split`, its tasks named in `tasks:`, holding the feature's
+`## Done when`. Each task is a child item in the same area with `part_of: <the parent>`. The parent is never started
+itself: its tasks are the work, and the page sets it to `verified` when the user verifies its last task. The
+roadmap lists every area with its open work; a parent shows once in its area with its progress and its tasks folded
+under it (D-131).
 
 ```
 ---
-id: M1
-name: First build
-order: 0
-status: closed
-closed: 2026-12-02
-folded: T0, T1, T2, T3, T4, T5, T6
+id: FEAT-020
+type: feature
+title: Export to CSV
+status: split
+area: ui
+tasks: TASK-040, TASK-041
 ---
 ## Done when
-- The first build's 7 parts, T0–T6, were built and verified (each one's own lines are below)
-
-## What it held
-...
-### T0 Files + the roadmap
-Done when:
-- ...
-What got built:
-- ...
+- a CSV opens in Excel
+
+## Tasks
+- TASK-040: Writer: rows to CSV
+- TASK-041: Button: export from the viewer
 ```
 
 ## 3. Setting up a project
 
 ```
-py <skill>/scripts/planner.py init --repo . --name "Project" [--milestones ms.json]
-py <skill>/scripts/planner.py seed --repo .      # open milestones' builds -> planned, TODO/FIXME -> inbox (each with an area)
+py <skill>/scripts/planner.py init --repo . --name "Project"
+py <skill>/scripts/planner.py seed --repo . --plan plan.json   # the first plan's big pieces -> parent items with their tasks, TODO/FIXME -> inbox
 py <skill>/scripts/planner.py hook --repo .      # hooks in .claude/settings.local.json: session start, plus each open permission prompt shown on the page (PermissionRequest adds it by its tool call, only that call's PostToolUse / PermissionDenied removes it, a new session clears them; Notification is the fallback for older Claude Code), plus the usage status line
 ```
 
-`ms.json` is `[{"id": "M1", "name": "…", "done": ["…"], "builds": ["…"]}]`, usually taken
-from the approved plan page's milestones. Add `plan: /<plan page>.html` to `project.md`
-(and `pages:` / `feedback:` if the round pages don't live in `.planner/rounds` and `.planner/feedback`).
-Seed skips closed milestones and gives every item it makes an area: the milestone's `area:`, else `other`.
+`plan.json` holds the approved first plan's big pieces of work (the plan page's `pieces`):
 
-**Moving an older project to areas and M IDs** (FEAT-016, once): with `areas/*.md` in place, run
-
-```
-py <skill>/scripts/planner.py areas-migrate --repo . --dry-run   # prints what it would do, writes nothing
-py <skill>/scripts/planner.py areas-migrate --repo .
+```json
+{"areas": [{"id": "engine", "name": "Engine", "what": ["the parser and the core"]}, {"id": "other", "name": "Everything else"}],
+ "pieces": [{"title": "Message parser", "area": "engine", "what": "One or two sentences.", "done": ["parses every sample"],
+             "tasks": ["Lexer: tokens from text", "Parser: a tree from the tokens"]}]}
 ```
 
-It folds the milestones `T0`, `T1`, … into one closed `M1 First build` (their names, Done when and What gets built
-kept inside it, as above) and moves their files to `milestones/archive/`. On items, `links:` / `suggest_links:`
-`T*` become `M1` (on open work they're dropped instead: the closed milestone would reopen, and its area holds it); on
-open (`proposed`) plan changes `links:` too, with a note when a diff still targets a folded file. Every item without
-`area:` gets one: triage's `suggest_area`; else from the T milestone it linked to (T1 triage, T2 branches, T3 bugs,
-T5 features, T0 / T4 / T6 other), then the one triage suggested; else from its title; a bug with nothing else goes to
-bugs; else other. Each changed item gets a history line. Safe to rerun ("nothing to do: already moved"). Options:
-`--fold <regex>` (default `^T\d+$`), `--into M1`, `--name "First build"`.
+(a bare list of pieces works too). Seed writes the areas it names (`areas/<id>.md`, kept if they exist), then each
+piece as a **parent item** (`status: split`, `tasks:`, its `## Done when`) in its area, and each task line as a
+planned **child task** (`part_of:` the parent, the same area, a rank). A piece with no tasks is one piece of work: a
+planned feature. An area seed doesn't know becomes `other` (when `areas/other.md` exists). No milestone is written.
+Add `plan: /<plan page>.html` to `project.md` (and `pages:` / `feedback:` if the round pages don't live in
+`.planner/rounds` and `.planner/feedback`).
+
+**An older project** made before areas (with milestones `T0`, `T1`, …) can run
+`py <skill>/scripts/planner.py areas-migrate --repo . [--dry-run]` once: it gives every item an area and folds the
+T milestones into one closed `M1` kept as history (files in `milestones/archive/`). New projects never need it.
 
 The hook also sets the project's `statusLine` to `planner.py usage`. Claude Code hands a status line
 the usage after each reply (`rate_limits`: the 5-hour and weekly `used_percentage` and `resets_at`,
@@ -156,8 +155,9 @@ order `read_order:` in `project.md` gives (a comma list of the keys; default
 - `queue`: Up next, in order (the `queued: after …` chains);
 - `decisions`: the 10 newest accepted decisions from `decisions/*.md`, as `D-xxx title (area, date)`,
   leaving out superseded ones;
-- `plan`: the open milestone(s) with closed / total (the first with open work is `(current)`), the closed ones
-  on one line, then each area with its open items (inbox, planned, doing, in review), and the next planned task.
+- `plan`: each area with its open items (inbox, planned, doing, in review), each open parent item under its area
+  with its tasks' progress (`2/5 tasks verified`), the next planned task, and one line naming old milestones and plan
+  changes as history (never plan into them).
 
 The user sets the order on the Plan tab ("What a new Claude session reads first": drag the
 sections; Reset goes back to the default). Read the sections before answering "where are we":
@@ -185,11 +185,11 @@ after handling every event**, or the page shows Claude as not connected.
 |---|---|
 | `feedback-<board>` | a round was sent: see SKILL.md, "Handling a sent round" |
 | `explain-<board>-<qid>` | write the explanation HTML to `answer_file` (visuals welcome) |
-| `planner-triage-<ID>` | read `items/<ID>.md`; write `suggest_area` (one of `areas/*.md`, by its id), `suggest_links`, `suggest_priority`, optionally `suggest_type`, `suggest_dup`, `suggest_why`. Look at milestones' "Done when", other items (duplicates), and the code. `suggest_why` says why this area, these links and this priority (what it affects, how often, where it fits the plan), not what to build or how to fix it. Keep `status: inbox`: the user decides. |
-| `planner-retype-<ID>` | the user changed an item's type (an edit, or ✓ Accept with a suggested type), and the item carries `renaming: <prefix>`. Run `py <skill>/scripts/planner.py retype --repo . --item <ID>`: it gives the item the next ID of its new type (BUG-023 → FEAT-015), moves its files (`items/`, `chat/`, `explain/`, `review/`, `status/steps/`, `shots/`), sets `was: <old ID>` and a history line, drops `renaming:`, and points other items' fields and text, open plan changes and `queue/` at the new ID (History lines stay as written). It keeps the ID of an item with a branch or work under way. Commit. If the item is still in the inbox, triage it again under its new ID. A sent round named after the old ID (`<old>-discover`) belongs to the item whose `was:` has that ID. |
+| `planner-triage-<ID>` | read `items/<ID>.md`; write `suggest_area` (one of `areas/*.md`, by its id), `suggest_links`, `suggest_priority`, optionally `suggest_type`, `suggest_dup`, `suggest_why`. Look at the areas, open parent items (a task may belong under one: say so in `suggest_why`), other items (duplicates), and the code. `suggest_why` says why this area, these links and this priority (what it affects, how often, where it fits the plan), not what to build or how to fix it. Keep `status: inbox`: the user decides. |
+| `planner-retype-<ID>` | the user changed an item's type (an edit, or ✓ Accept with a suggested type), and the item carries `renaming: <prefix>`. Run `py <skill>/scripts/planner.py retype --repo . --item <ID>`: it gives the item the next ID of its new type (BUG-023 → FEAT-015), moves its files (`items/`, `chat/`, `explain/`, `review/`, `status/steps/`, `shots/`), sets `was: <old ID>` and a history line, drops `renaming:`, and points other items' fields and text (and any old open plan change) and `queue/` at the new ID (History lines stay as written). It keeps the ID of an item with a branch or work under way. Commit. If the item is still in the inbox, triage it again under its new ID. A sent round named after the old ID (`<old>-discover`) belongs to the item whose `was:` has that ID. |
 | `planner-explain-<ID>` | the user pressed an Explain button. Append a section to `explain/<ID>.md` (create it with a `---` header holding `id: <ID>` and `updated:`; bump `updated:`). Never rewrite earlier sections: they are kept and shown every time. Diagrams go in a fenced `html` block holding an `<svg viewBox=…>` (one `marker-end` path per arrow, text `fill="currentColor"`). Two kinds:<br>**One answer** (FEAT-014), `note` is `answer: <answer>; level N`. `<answer>` names which of your answers it is about: the heading of a `## Findings · <time>`, `## Proposed fix · <time>` or `## Evidence gathered · <time>` section of the item (e.g. `Proposed fix · 2026-12-01 20:28`), `Claude · <time>` for one of your replies in `chat/<ID>.md`, `suggest` for your triage (the `suggest_*` fields: Claude suggests), or `Summary` for a done item's `## Summary` + `## Evidence`. Write `## On <answer> · Level N · YYYY-MM-DD HH:MM` with `<answer>` copied exactly from the note, then Markdown that explains *that answer*, not the whole item: level 1 says in plain words what it means, why you said it and what it rests on (files, runs, decisions); each higher level goes one step deeper on the same answer (the details, the files and code paths, edge cases, what you're unsure of), never repeating earlier levels of that answer (read them first). The page shows it inside that answer's box (or under that chat reply), under the answer.<br>**The whole item**, `note` is `level N` (Explain more, on planned and later items only, until they start. Not on inbox items: there, Claude suggests has its own Explain, BUG-030). Write `## Level N · YYYY-MM-DD HH:MM`, then Markdown. Level 1: what it is, why it matters (cite their rounds and decisions), how it'll work, what's still open. No fix or code sketch there: that belongs to Propose a fix. (An inbox item is explained through its Claude suggests box instead: `answer: suggest`, which covers what it would take, where it fits the plan, and whether you'd plan, merge or dismiss it.) Each higher level goes deeper (design details, files, edge cases), never repeating earlier levels. Once the item starts, these whole-item sections show folded under "Earlier explanation". |
 | `planner-chat-<ID>` | the user wrote on an item's chat; `note` is their message, already saved in `chat/<ID>.md`. Read the item, its explanation and the whole thread, then **append** `## Claude · YYYY-MM-DD HH:MM` and your reply in Markdown (short, conversational, diagrams in a fenced `html` block if they help). Never rewrite earlier messages. If the talk changes your triage view, update the `suggest_*` fields too and say so in the reply. Decisions stay the user's: don't change status or links from a chat. |
-| `planner-chat-project` | the user wrote in the **Ask Claude** tab: one running conversation about the project as a whole, saved in `chat/project.md` (same format as an item chat; `project` is never an item ID). Answer from the whole plan: `project.md` and the plan page, the milestones (roadmap), what's in progress (`doing`, `status/`) and queued (`planned` by rank, `queue/`), the decisions and recent activity (the items' History). Then **append** `## Claude · YYYY-MM-DD HH:MM` and a short Markdown reply. Write item and decision IDs plainly (`TASK-016`, `D-007`): the page turns them into links. Never create or change items or decisions, and never touch code from this chat. If the user asks for a change, answer and suggest making it an item: each of their messages has a **Make it an item** button that puts the text in the quick-add box, so it goes through triage. |
+| `planner-chat-project` | the user wrote in the **Ask Claude** tab: one running conversation about the project as a whole, saved in `chat/project.md` (same format as an item chat; `project` is never an item ID). Answer from the whole plan: `project.md` and the plan page, the areas and parent items (roadmap), what's in progress (`doing`, `status/`) and queued (`planned` by rank, `queue/`), the decisions and recent activity (the items' History). Then **append** `## Claude · YYYY-MM-DD HH:MM` and a short Markdown reply. Write item and decision IDs plainly (`TASK-016`, `D-007`): the page turns them into links. Never create or change items or decisions, and never touch code from this chat. If the user asks for a change, answer and suggest making it an item: each of their messages has a **Make it an item** button that puts the text in the quick-add box, so it goes through triage. |
 | `planner-wrapup-project` | the user pressed **Wrap up** (from the strip, or the context meter's suggestion) to get ready for `/clear`. `note: cancel` means carry on instead: `serve_board.py wrapup --state off`, and start anything that was queued `after wrap-up`. Otherwise follow "Wrapping up" below. |
 | `planner-start-<ID>` | the user pressed ▶ Start. See "Starting an item" below. |
 | `planner-investigate-<ID>` | the user wants the cause found before any fix. Read the code, logs and history, reproduce it if you can, and change no code. Add `## Findings · YYYY-MM-DD HH:MM` to the item (above `## History`): what happens, the likely cause with file:line references, how sure you are, and which button would fit next (Propose a fix, Gather evidence, or plan it), without describing a fix. No fix, no code sketch and no "the fix is…" line: that belongs to Propose a fix. Keep earlier Findings sections. |
@@ -197,7 +197,7 @@ after handling every event**, or the page shows Claude as not connected.
 | `planner-plan-<ID>` | (features, BUG-032) the user pressed **Propose a plan**: skip the questions and build the plan page `<ID>-plan.html` straight away, as at the end of "A feature's discovery round" (decisions from what the item and its chats say, the result, the ticket); anything unsure is an open decision with your pick, in `gaps`. Set `round:` on the item and a history line. Keep it short. |
 | `planner-evidence-<ID>` | the user wants proof that something works or doesn't. Run the tests, scripts or replays that bear on it and change no code. Add `## Evidence gathered · YYYY-MM-DD HH:MM`: what you ran (exact commands), what came out, and what it shows. On a done item, this is extra proof for the review. |
 | `planner-discover-<ID>` | the user pressed **Run a discovery round** on a feature item. Build a short round about it; see "A feature's discovery round" below. On a `later` feature the page has already moved it to the inbox (with a history line), so handle it like any inbox feature. |
-| `planner-planchange-<PC>` | the user answered plan change `<PC>` on the Plan tab. `note: approve` (file now `status: approved`): apply its diff to the milestone files and log it. Any other note (file now `status: rejected`): change nothing; the note is why. See "A feature's discovery round" below. |
+| `planner-planchange-<PC>` | (retired, D-125) an old plan change was answered on a page from before. Change nothing in `milestones/`; if the note asks for work, plan it as a feature (`plan-feature`, below) and say so in the item's chat. |
 | `planner-drop-<DROP>` | the user dropped a log or capture on Needs you; `note` is the file name. Read `drops/<DROP>.json`: `name`, `size`, `kind` (`text` with `parts: [{from, text}]`, where `from` is the first line number of each part, and `cut` when the middle of a big file was left out; or `binary` with `base64`). Draft one **inbox** item per distinct problem (group repeats of the same error into one, skip noise), each with `source: drop`, `drop: <DROP>`, `lines: 120-134, 300` (the real line numbers it points at), `suggest_*` triage, and a `## From the log` section: what happens, how often, and why you think it's a problem. For binary captures, point at offsets or frames in the text instead of `lines:`. Check existing items first and use `suggest_dup` rather than drafting a duplicate. Then write `drops/<DROP>.md` (`id: <DROP>`, `name:`, `items: BUG-004, BUG-005`) with a few lines on what you found and what you skipped: the page shows it next to the file. |
 | `planner-cancel-<ID>` | the user pressed **■ Stop** on the item in doing. Stop at a safe point: commit whatever is on the branch as `wip: <ID> stopped (<what was in progress>)` (even if tests fail), switch back to `main` (for a worktree item, leave the worktree), set `status: planned`, keep `branch:` (and `base:`/`worktree:`), update `## Progress` so a later start can resume, add a history line, and `progress --item <ID> --done`. Never merge, reset or delete anything. Then start the next queued item as usual. A later `start` on it: switch to its existing branch and carry on from the Progress note. |
 | `planner-decision-<ID>` | the user turned down a proposed decision (`decisions/<ID>.md` is now `status: rejected`); `note` says why. Read the decision and the note. Answer in the decision's `## History`, or write a new proposed decision that `supersedes: <ID>`, and adapt your work to it (undo or change what the call led to). If the note is empty, ask on a round page what's wrong. |
@@ -206,21 +206,20 @@ after handling every event**, or the page shows Claude as not connected.
 
 ### A feature's discovery round
 
-A new feature gets its own short round of questions before it's planned. The plan (the milestones) is the
-project's shape: built in the first long discovery, and after that it only changes for big things. So (BUG-023):
+A new feature gets its own short round of questions before it's planned (BUG-023):
 
 - **Discovery rounds only ask.** Their choices are **Keep asking** (the default) and **Propose the plan**.
 - **Propose the plan** gets a short **plan page**: the plan made from all the answers, showing exactly what will be
   written. Its choices are **Approve the plan** (applied at once) and **Change something** (a note, then a revised
-  plan page). There's no second stop on the Plan tab: that tab is the record of what changed.
-- **A small feature** (one piece of work) needs **no plan change**: approving its plan plans the feature in its
-  **area** (optionally also counted in an open milestone), with its build lines as its own checklist. The milestone files aren't touched.
-- **A big feature** (it splits into tasks) **or a new milestone** changes the plan: a **plan change**, a diff of the
-  milestone files, applied when the plan is approved and kept in the change log on the Plan tab.
+  plan page).
+- **A small feature** (one piece of work): approving its plan plans the feature in its **area**, with its build lines
+  as its own checklist.
+- **A big feature** (it splits into tasks, D-127): approving its plan makes it a **parent item** in its area, with
+  each build line a **child task** under it. There are no milestones and no plan changes (D-125).
 
 1. **On `planner-discover-<ID>`:** build a short round about that feature, as in SKILL.md ("A round,
    start to finish"): playback first (what you take the feature to be, from the item, its chat and
-   explanation), then 2–4 questions about what it should do, where it fits the milestones, and what
+   explanation), then 2–4 questions about what it should do, which area it belongs to, and what
    "done" means for it. **Decide whether it's one piece of work or several** and say so in the playback:
    most features are one piece ("one change to the strip"), and then the feature itself is what gets built.
    Only when it really splits (parts that could ship and be reviewed on their own), name the parts in a
@@ -246,111 +245,47 @@ project's shape: built in the first long discovery, and after that it only chang
      that decision under its line.
    - **`example`**: one final example of the result. A drawn sketch for screen work (the `.mk-*` sketch classes, as on
      round pages), and an `<svg>` flow diagram for the rest (a command, a rule, a flow). Not a screenshot, and only one.
-   - **`tickets`**: how the work splits and where each piece goes. The page draws them twice for now: a **tree** (the
-     feature, with its tickets under it, each tagged with its milestone and area, and checklists under each) and a
-     **board** ("Where they land": each milestone and area, with the new tickets highlighted in it). One piece of work
-     is one ticket. A split's head is `head: true` (it's only a heading), and its tasks have `under: <its id>`.
-   - **`lines`**: anything else Approve writes, in a line or two (a new milestone, the plan change's ID).
-   - **`diff`**: the milestone diff, only for a split or a new milestone. It's folded under the tickets as "Exact file
-     changes": it's no longer the thing being approved.
+   - **`tickets`**: how the work splits and where it lands. The page draws them twice: a **tree** (the feature, with
+     its tasks under it, each tagged with its area when it differs, and checklists under each) and a **board**
+     ("Where they land": each area, with a parent's tasks under it). One piece of work is one ticket. A big feature
+     is the parent: `head: true` (the page tags it "parent · N tasks"), and its tasks have `under: <its id>`.
+   - **`lines`**: what Approve writes, in a line or two ("FEAT-015 becomes a parent in the features area, with 3 tasks").
    ```js
    thePlan: {
-     decisions: [{ text: "It goes in the features area, with no milestone", ref: "D-110" },
+     decisions: [{ text: "It goes in the features area", ref: "D-110" },
                  { text: "Show both the tree and the board, for now", ref: "D-108, D-111" }],
      example: { title: "The result: the plan page", html: `<div class="mk-card">…</div>` },   // or html: `<svg …>…</svg>`
      lines: ["FEAT-015 becomes planned in the features area, as one piece"],
-     tickets: [{ id: "FEAT-015", title: "…", area: "features", checklist: ["small features skip the plan change", "…"] }] }
-   // a split, or a new milestone:
-   thePlan: { decisions: […], example: {…}, lines: ["New milestone M3 (plan change PC-007)"],
-     tickets: [{ id: "FEAT-015", title: "…", head: true },
-               { id: "TASK-040", title: "…", under: "FEAT-015", milestone: "M3", area: "features", new: true, checklist: ["…"] }, …],
-     diff: "--- a/milestones/M3.md\n+++ b/milestones/M3.md\n@@ …\n+- …" }
+     tickets: [{ id: "FEAT-015", title: "…", area: "features", checklist: ["…", "…"] }] }
+   // a big feature: a parent with its tasks
+   thePlan: { decisions: […], example: {…}, lines: ["FEAT-015 becomes a parent in the features area, with 2 tasks"],
+     tickets: [{ id: "FEAT-015", title: "…", head: true, area: "features" },
+               { id: "TASK-040", title: "…", under: "FEAT-015", new: true, checklist: ["…"] }, …] }
    nextOptions: [["approve", "Approve the plan", "Applied at once."], ["change", "Change something", "Say what in the note; I make a revised plan page."]],
    missed: "What would you change?"
    ```
-   Neither choice starts selected on a plan page: approving is always a pick.
+   Neither choice starts selected on a plan page: approving is always a pick. The task IDs shown are a guess: the
+   command gives the next free numbers, so say "new" rather than promising an ID.
 3. **When the plan page is sent** (`feedback-<ID>-plan…`): only `APPROVE THE PLAN` applies it, as it was shown
-   (the sent text repeats it under `## The plan (as shown on the page)`, with its decisions and tickets). The tickets'
-   checklists are the `--build` lines, word for word. `CHANGE SOMETHING`, or nothing picked,
-   means a revised plan page from the note (or ask in the item's chat if there's no note). On approve:
-   - **One piece, an existing milestone** (no split, no new milestone): run
-     `py <skill>/scripts/planner.py plan-feature --repo . --item <ID> --area bugs [--milestone M2] --build "…" [--build "…"] --round <plan page id>`.
-     It plans the feature (status `planned`, a rank, `area:`, the milestone in `links:` if given, the build lines as its
-     `## What gets built` checklist, the triage suggestions cleared) and touches no milestone file. Small work needs
-     only `--area` (an `areas/*.md` id); without it the item keeps its area, or takes triage's `suggest_area`. A closed
-     milestone is refused. Use exactly the
-     lines the plan page showed. Ideas for later become
-     `later` features (`related: <ID>`) as below. No plan change, nothing on the Plan tab.
-   - **A split, or a new milestone:** write the plan change below with `status: approved` (Approve the plan was
-     the approval; add `approved_in: <plan page id>`, and the same diff the page showed) and apply it straight away
-     with `plan-change --apply` (step 4). It
-     shows in the Plan tab's change log.
+   (the sent text repeats it under `## The plan (as shown on the page)`, with its decisions and tickets).
+   `CHANGE SOMETHING`, or nothing picked, means a revised plan page from the note (or ask in the item's chat if
+   there's no note). On approve, run `plan-feature` with the lines the page showed, word for word:
+   - **One piece:**
+     `py <skill>/scripts/planner.py plan-feature --repo . --item <ID> --area <area> --build "…" [--build "…"] --round <plan page id>`.
+     It plans the feature (status `planned`, a rank, `area:`, the build lines as its `## What gets built` checklist,
+     the triage suggestions cleared).
+   - **A big feature (a parent with its tasks):** the same command with **`--split`**, one `--build` line per task
+     (the task's title is the part before `": "`). The feature becomes the parent: `status: split`, `tasks:`, a
+     `## Tasks` list; each line becomes a planned child task (`part_of:` the feature, the same area, a rank, a
+     `## What it is` from the line). Then improve each task's `## What it is` from the rounds' answers if the line
+     alone is thin. Never start or finish a parent yourself: work on its tasks. The Tracker shows the parent once in
+     its area with its progress and its tasks folded under it, with no ▶ Start; when the user verifies the last
+     task, the page sets the parent to `verified` itself ("all its tasks verified"). (An older feature with `tasks:`
+     but another status is shown the same way.)
+   Both are safe to rerun: nothing is made twice. `--area` is an `areas/*.md` id; without it the item keeps its
+   area, or takes triage's `suggest_area`. Ideas for later become `later` features (`related: <ID>`).
    Finish the round's status with `--state done` and say in the terminal what was planned.
 
-   A plan change is `.planner/plan-changes/PC-NNN.md` (the next free number):
-
-   ````
-   ---
-   id: PC-001
-   item: FEAT-012
-   title: Add replay export to M2           # optional, one line
-   status: proposed                         # proposed · approved · rejected
-   split: no                                # yes only when the round confirmed several pieces
-   made: 2026-11-30 14:05
-   ---
-
-   ## Why
-   - what the round's answers say, citing them ("Q2: export only the failing frames", "playback ✓ 3")
-
-   ## Change
-   ```diff
-   diff --git a/milestones/M2.md b/milestones/M2.md
-   --- a/milestones/M2.md
-   +++ b/milestones/M2.md
-   @@ -6,3 +6,4 @@
-    ## What gets built
-    - replay viewer
-   +- export the failing frames as a .bin capture
-   ```
-
-   ## Later
-   - Export as video: raised in Q3 as something to look into later
-
-   ## History
-   - 2026-11-30 14:05 Claude proposed it from round FEAT-012-discover
-   ````
-
-   `## Change` is a unified diff against the current `.planner/milestones/*.md`, paths relative to
-   `.planner`, one `diff --git` header per file (as `git diff --no-index` writes it); a new milestone is
-   a `new file` diff. Ideas the user wants to look into later go in `## Later`, one bullet each, never in the
-   milestone's "What gets built" (those lines become the feature's checklist, or its tasks with `split: yes`). Change only milestone files.
-   A plan change written outside a round (`status: proposed`, e.g. the user asked in a chat) still waits on the
-   Plan tab for ✓ Approve / Not this…, as below.
-4. **Applying it** (straight after Approve the plan, or on `planner-planchange-<PC>` with `note: approve`), run
-   `py <skill>/scripts/planner.py plan-change --repo . --apply PC-001`. The approval is the user's planning decision,
-   so it turns the plan into work in one go, and is safe to rerun:
-   - applies the diff from the repo root into `.planner` (stops if a milestone changed since: then redo the diff as a
-     new plan change instead of forcing it);
-   - **`split: no`** (one piece, the default): **no task**. The **feature** leaves Triage as the work itself:
-     `status: planned` with a rank, the milestone in `links:`, and the build lines the change added copied into it
-     as a `## What gets built` checklist. The user starts, reviews and verifies the feature like any other item.
-   - every item it makes gets the feature's `area:` (else the plan change's own `area:` header, else the feature's
-     `suggest_area`); a feature with no area gets it too;
-   - **`split: yes`**: one **planned task** per "What gets built" line the change added, linked to that milestone, with
-     `part_of: <feature>` and a `## What it is` from the line and `## Why` (same keys as `seed`, so seeding never repeats
-     them). The feature gets `tasks:` and **`status: split`**: it's only their heading. The page shows it once, above its
-     tasks, with no ▶ Start; milestones count its tasks, not the feature; and when the user verifies the last task, the
-     page sets the feature to `verified` itself ("all its tasks verified"). Never start or finish a `split` feature
-     yourself: work on its tasks. (An older feature with `tasks:` but another status is shown the same way.)
-   - each `## Later` bullet becomes a **backlog feature** (`status: later`, `related: <feature>`);
-   - a history line on the plan change, and one line in `.planner/plan-changes/CHANGELOG.md`:
-     `- YYYY-MM-DD · PC-001 · FEAT-012 · one-line summary → TASK-024, TASK-025, FEAT-013`. The Plan tab shows the log
-     newest first, with the items as links.
-   Then read the tasks it made and improve each `## What it is` from the rounds' answers if the line alone is thin.
-5. **When the user turns it down** (`note` is their reason, `status: rejected`): change nothing in
-   the milestones and don't log it. Read the note; answer with a history line on the plan change, or a
-   new plan change if the note says what to do instead, or another short round if it's unclear.
-
 ### Wrapping up (`planner-wrapup-project`)
 
 The user wants a clean context: you get the session to a point where nothing is lost, then they type `/clear`.
@@ -462,7 +397,7 @@ don't drop it. File it:
 
 ```
 py <skill>/scripts/planner.py failure --repo . --during <ID> --command "<command as run>" --exit <code> --output run.log \
-   --note "fails on main too" --links <milestone> --priority <p> --why "<one sentence>"
+   --note "fails on main too" --area <area> --priority <p> --why "<one sentence>"
 ```
 
 That drafts an inbox bug (`source: claude-test`, `found_during: <ID>`) holding the command, the
@@ -523,7 +458,7 @@ changed answer to the same question supersedes the earlier decision.
 - Claude may move an item from planned to doing when the user presses Start (or asks for it), and to done with
   `## Evidence` when finished. Never to verified, never dismissed, never reordered.
 - Only the user changes what an item links to and its area; suggestions go in `suggest_*`.
-- `later` means a possible future task the user kept but didn't plan: never start one, and don't count it on a milestone. If an inbox item looks like one, say so in `suggest_why`; the user presses Later.
+- `later` means a possible future task the user kept but didn't plan: never start one, and don't count it in its area's open work. If an inbox item looks like one, say so in `suggest_why`; the user presses Later.
 - Item files are the source of truth; the page re-reads them every 2 s.
 
 When you make a call on your own or learn a lesson, write a proposed decision. Whenever you choose something the user didn't (a library, a default, a file layout, a trade-off), write a decision file with `status: proposed` and `source: claude`, leaving `kind:` out. When you learn a lesson worth keeping (a gotcha, a rule that would have saved time), write one with `kind: lesson`. Use `planner.py decide ... --status proposed` (see Decisions above), or write the file in the decision format by hand. Then carry on with your work: don't wait. The decision waits in the page's Needs you under **Decisions to OK**, and only counts once the user OKs it (`status: accepted`). If they turn it down, you get `planner-decision-<ID>`.
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index 2bdcf4b..69f731a 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -1,8 +1,9 @@
 #!/usr/bin/env python3
 """Set up and inspect a repo's .planner folder (standard library only).
 
-  py planner.py init --repo PATH --name "Project name" [--milestones FILE]
-  py planner.py seed --repo PATH      milestones -> planned tasks, TODO / FIXME -> inbox (safe to rerun)
+  py planner.py init --repo PATH --name "Project name"
+  py planner.py seed --repo PATH [--plan FILE]   the first plan's big pieces -> parent items with their tasks,
+                                      TODO / FIXME -> inbox (safe to rerun)
   py planner.py session-start --repo PATH   what a new Claude session should know (used by the hook)
   py planner.py hook --repo PATH      install that as a SessionStart hook in <repo>/.claude/settings.local.json
                                       (plus a status line that saves the usage % for the page, and the
@@ -10,8 +11,8 @@
   py planner.py decide --repo PATH --title "..." [--area A --why W --alternative X --supersedes D-004]
   py planner.py log-round --repo PATH --feedback .planner/feedback/<board>-<time>.md   answers -> decisions
   py planner.py usage --repo PATH     the status line: saves rate_limits and the context % to .planner/status/usage.json
-  py planner.py plan-change --repo PATH --apply PC-001   approved plan change -> milestones, tasks, backlog
-  py planner.py plan-feature --repo PATH --item FEAT-020 --area bugs [--milestone M2]   a one-piece feature, planned
+  py planner.py plan-feature --repo PATH --item FEAT-020 --area bugs --build "..." [--split]   an approved plan:
+                                      one piece -> the feature planned; --split -> a parent with its tasks
   py planner.py areas-migrate --repo PATH [--dry-run]   one-off: T0..T6 -> closed M1, an area on every item
 
 Creates (never overwrites existing files):
@@ -20,22 +21,23 @@ Creates (never overwrites existing files):
     project.md          name of the project
     planner.html        the Tracker page; open it in Chrome / Edge and pick
                         this folder to use it without any server
-    milestones/         one file per milestone (M1.md …), Markdown with a header; a closed one has status: closed
     areas/              one file per area (bugs.md …): areas never close, every item names one (area: bugs)
-    items/              one file per bug / feature / task (BUG-014.md …)
+    items/              one file per bug / feature / task (BUG-014.md …); a big feature is a parent
+                        (status: split) and its tasks name it (part_of: FEAT-020)
     decisions/          one file per decision (T4)
     queue/  status/  events/   requests to Claude and Claude's live status
     rounds/  feedback/  round pages and the answers sent from them
 
---milestones takes a JSON list of {"id", "name", "done": [...]} and writes
-one milestone file each, in order.
+seed --plan takes the first plan's big pieces of work as JSON (see seed below) and writes
+each as a parent item in its area, with its tasks as child items. There are no milestones
+(D-125): an old project's milestones/ and plan-changes/ are read-only history.
 
 Every file is Markdown with a small header:
 
     ---
     id: BUG-014
     status: inbox
-    links: R2.2, M1
+    area: bugs
     ---
     ## Repro
     ...
@@ -50,7 +52,7 @@ import time
 
 HERE = os.path.dirname(os.path.abspath(__file__))
 PAGE = os.path.join(HERE, "..", "assets", "tracker.html")
-DIRS = ["milestones", "areas", "items", "decisions", "explain", "chat", "review", "queue", "status", "events", "rounds", "feedback"]
+DIRS = ["areas", "items", "decisions", "explain", "chat", "review", "queue", "status", "events", "rounds", "feedback"]
 
 
 def header(fields, body=""):
@@ -78,20 +80,11 @@ def init(args):
     print(f"  updated  {os.path.join(root, 'planner.html')}")
     gi = os.path.join(root, ".gitignore")
     write_new(gi, "# live state, not history\nstatus/\nevents/\nworktrees/\nfeedback/events/\nfeedback/status/\n")
-    if args.milestones:
-        with open(args.milestones, encoding="utf-8") as f:
-            ms = json.load(f)
-        for i, m in enumerate(ms):
-            body = "## Done when\n" + "".join(f"- {d}\n" for d in m.get("done", []))
-            if m.get("builds"):
-                body += "\n## What gets built\n" + "".join(f"- {d}\n" for d in m["builds"])
-            write_new(os.path.join(root, "milestones", f"{m['id']}.md"),
-                      header({"id": m["id"], "name": m["name"], "order": i}, body))
     print(f"\nOpen the Tracker:\n  with the server: py serve_board.py serve --dir <pages> --out <feedback> --planner \"{root}\"  then /planner"
           f"\n  without a server: open {os.path.join(root, 'planner.html')} in Chrome or Edge and pick the .planner folder")
 
 
-# ---------- seed: milestones -> planned tasks, TODO / FIXME comments -> inbox ----------
+# ---------- seed: the first plan's big pieces -> parent items with tasks, TODO / FIXME comments -> inbox ----------
 import re
 import subprocess
 from datetime import datetime
@@ -121,13 +114,6 @@ def bullets(body, heading):
     return [re.sub(r"^\s*[-*]\s+", "", l) for l in (m.group(1).splitlines() if m else []) if re.match(r"^\s*[-*]\s+", l)]
 
 
-def built_keys(h, body):
-    """BUG-018: the seed keys of the build lines a one-piece feature carries as its `## What gets built` checklist,
-    so neither seed nor a rerun of plan-change makes a task for a line the feature itself covers."""
-    lines = [re.sub(r"^\[[ xX]\]\s*", "", b) for b in bullets(body, "What gets built")]
-    return {f"plan:{ms.strip()}:{l}" for ms in (h.get("links") or "").split(",") if ms.strip() for l in lines}
-
-
 def repo_files(repo):
     try:
         out = subprocess.run(["git", "-C", repo, "ls-files"], capture_output=True, text=True, check=True).stdout
@@ -149,13 +135,13 @@ def seed(args):
     items_dir = os.path.join(root, "items")
     if not os.path.isdir(items_dir):
         sys.exit("no .planner/items here: run init first")
-    existing, used, planned = set(), {}, 0
+    existing, used, planned, by_key = set(), {}, 0, {}
     for f in os.listdir(items_dir):
         if f.endswith(".md"):
             h, b = read_doc(os.path.join(items_dir, f))
             if h:
                 existing.add(h.get("seed", ""))
-                existing |= built_keys(h, b)
+                by_key[h.get("seed", "")] = h.get("id")
                 pre, _, n = h.get("id", "").partition("-")
                 if n.isdigit():
                     used[pre] = max(used.get(pre, 0), int(n))
@@ -164,38 +150,61 @@ def seed(args):
     now = datetime.now()
     stamp = now.strftime("%Y-%m-%d %H:%M")
     made = []
-    known = areas_of(root)   # FEAT-016: every item has an area: the milestone's `area:`, else `other`
+    plan = {}
+    if args.plan:
+        with open(args.plan, encoding="utf-8") as f:
+            plan = json.load(f)
+        plan = {"pieces": plan} if isinstance(plan, list) else plan
+        for i, a in enumerate(plan.get("areas") or []):   # the areas the plan names (areas never close)
+            os.makedirs(os.path.join(root, "areas"), exist_ok=True)
+            what = "".join(f"- {w}\n" for w in (a.get("what") or []))
+            write_new(os.path.join(root, "areas", f"{a['id']}.md"),
+                      header({"id": a["id"], "name": a.get("name") or a["id"], "order": i}, "## What's in it\n" + what if what else ""))
+    known = areas_of(root)   # FEAT-016: every item has an area: the piece's `area`, else `other`
     fallback = "other" if "other" in known else ""
 
-    def make(kind, title, status, links, source, key, body="", area=""):
+    def make(kind, title, status, source, key, body="", area="", extra=None):
         nonlocal planned
         if key in existing:
-            return
+            return by_key.get(key)
         pre = PREFIX[kind]
         used[pre] = used.get(pre, 0) + 1
         iid = f"{pre}-{used[pre]:03d}"
         area = area if area and (not known or area in known) else fallback
-        h = {"id": iid, "type": kind, "title": " ".join(title.split())[:200], "status": status, "area": area, "links": links,
-             "source": source, "created": now.strftime("%Y-%m-%d"), "seed": key}
+        h = {"id": iid, "type": kind, "title": " ".join(title.split())[:200], "status": status, "area": area,
+             "source": source, "created": now.strftime("%Y-%m-%d"), "seed": key, **(extra or {})}
         if status == "planned":
             planned += 1
             h["rank"] = planned
         hist = f"\n## History\n- {stamp} created by seeding ({source})\n"
         write_new(os.path.join(items_dir, f"{iid}.md"), header(h, body + hist))
         existing.add(key)
+        by_key[key] = iid
         made.append((iid, status))
+        return iid
 
-    if not args.no_milestones:
-        ms_dir = os.path.join(root, "milestones")
-        ms = []
-        for f in os.listdir(ms_dir):
-            if f.endswith(".md") and os.path.isfile(os.path.join(ms_dir, f)):   # not milestones/archive/
-                h, body = read_doc(os.path.join(ms_dir, f))
-                if h and h.get("id") and not closed_ms(h):   # FEAT-016: a closed milestone takes no new work
-                    ms.append((int(h.get("order", 0) or 0), h, body))
-        for _, h, body in sorted(ms, key=lambda x: x[0]):
-            for b in bullets(body, "What gets built"):
-                make("task", b, "planned", h["id"], "plan", f"plan:{h['id']}:{b}", area=h.get("area", ""))
+    # D-125 / D-127: each big piece of the first plan is a parent item in its area (status: split, holding its
+    # "Done when"), and its build lines are its tasks (part_of: the parent). A piece with no tasks is one piece of
+    # work: a planned feature. No milestone is written.
+    for p in plan.get("pieces") or []:
+        title, tasks = p.get("title") or p.get("name") or "", [t for t in (p.get("tasks") or p.get("builds") or []) if str(t).strip()]
+        if not title:
+            continue
+        body = (f"## What it is\n{p['what']}\n\n" if p.get("what") else "") + \
+               ("## Done when\n" + "".join(f"- {d}\n" for d in p.get("done") or []) + "\n" if p.get("done") else "")
+        fid = make("feature", title, "split" if tasks else "planned", "plan", f"piece:{title}", body, p.get("area", ""))
+        kids = []
+        for t in tasks:
+            short = re.sub(r"\s*\([A-Z]+-\d+\)\s*$", "", t.split(": ", 1)[0]) if ": " in t else t
+            kids.append(make("task", short, "planned", "plan", f"piece:{title}:{t}", f"## What it is\n{t}\n",
+                             p.get("area", ""), {"part_of": fid} if fid else {}))
+        kids = [k for k in kids if k]
+        if fid and kids and (fid, "split") in made:   # a new parent names its tasks
+            fp = os.path.join(items_dir, f"{fid}.md")
+            with open(fp, encoding="utf-8") as f:
+                ft = f.read()
+            with open(fp, "w", encoding="utf-8", newline="\n") as f:
+                f.write(set_field(ft, "tasks", ", ".join(kids)))
     if not args.no_todos:
         for rel in repo_files(repo):
             if rel.startswith(".planner/") or os.path.splitext(rel)[1].lower() not in CODE_EXT:
@@ -209,12 +218,13 @@ def seed(args):
                 m = TODO_RE.search(line)
                 if m:
                     text = m.group(2) or f"{m.group(1)} in {rel}"
-                    make("bug" if m.group(1) == "FIXME" else "task", text, "inbox", "", "code",
+                    make("bug" if m.group(1) == "FIXME" else "task", text, "inbox", "code",
                          f"code:{rel}:{text}", f"\n## Where\n- {rel}:{n}\n")
-    print(f"\nseeded {sum(1 for m in made if m[1] == 'planned')} planned, {sum(1 for m in made if m[1] == 'inbox')} inbox items")
+    print(f"\nseeded {sum(1 for m in made if m[1] == 'split')} parent(s), {sum(1 for m in made if m[1] == 'planned')} planned, "
+          f"{sum(1 for m in made if m[1] == 'inbox')} inbox items")
 
 
-# ---------- plan-change: an approved plan change becomes work (BUG-015) ----------
+# ---------- editing item files ----------
 def set_field(text, key, value):
     """Set (or add) one header field in an item file's text."""
     m = re.match(r"^(---\r?\n)(.*?)(\r?\n---)", text, re.S)
@@ -351,7 +361,7 @@ def areas_of(root):
 
 
 def closed_ms(h):
-    """FEAT-016: a milestone closes once (`status: closed`) and never reopens."""
+    """FEAT-016: a milestone closes once (`status: closed`). Milestones are history now (D-125): read, never written."""
     return (h.get("status") or "").strip().lower() in ("closed", "done")
 
 
@@ -362,59 +372,90 @@ def check_area(root, area):
 
 
 def plan_feature(args):
-    """BUG-023: a one-piece feature whose plan page you approved (after its discovery rounds): planned straight away, linked to
-    (and counted in) its milestone, with the round's build lines as its `## What gets built` checklist. No milestone
-    edit and no plan change: those are for a feature that splits into tasks, or a new milestone. Safe to rerun.
-    FEAT-016: small work links to an area (`--area`, written as `area:`) and needs no milestone; a closed milestone
-    takes no new work."""
+    """BUG-023 / D-127: a feature whose plan page you approved, planned straight away in its area. Safe to rerun.
+    - one piece (the default): the feature itself is planned (a rank), with the round's build lines as its
+      `## What gets built` checklist;
+    - `--split` (a big feature): the feature becomes a parent (`status: split`, `tasks:`), holding its "Done when", and
+      each build line becomes a planned child task in the same area (`part_of:` the feature). The parent is never started:
+      it closes when its last task is verified.
+    No milestone and no plan change (D-125): those are retired."""
     repo = os.path.abspath(args.repo)
     root = os.path.join(repo, ".planner")
-    fp = os.path.join(root, "items", f"{args.item}.md")
+    items_dir = os.path.join(root, "items")
+    fp = os.path.join(items_dir, f"{args.item}.md")
     if not os.path.isfile(fp):
         sys.exit(f"no item {args.item}")
-    if not args.milestone and not args.area:
-        sys.exit("give --area (small work) or --milestone (or both)")
-    if args.milestone:
-        mp = os.path.join(root, "milestones", f"{args.milestone}.md")
-        if not os.path.isfile(mp):
-            sys.exit(f"no milestone {args.milestone}")
-        if closed_ms(read_doc(mp)[0] or {}):
-            sys.exit(f"{args.milestone} is closed: link the work to an area (--area) or an open milestone")
+    fh, _ = read_doc(fp)
     if args.area:
         check_area(root, args.area)
-    fh, _ = read_doc(fp)
     with open(fp, encoding="utf-8") as f:
         ft = f.read()
     before = ft
     stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
     # the area: the one given, else the one it has, else triage's suggestion (it leaves triage now)
     area = args.area or fh.get("area") or (fh.get("suggest_area") if fh.get("suggest_area") in (areas_of(root) or [fh.get("suggest_area")]) else "")
-    if area and area != fh.get("area"):
+    if not area:
+        sys.exit("give --area: every item belongs to an area")
+    if area != fh.get("area"):
         ft = set_field(ft, "area", area)
-    links = ", ".join(dict.fromkeys(split_list(fh.get("links")) + ([args.milestone] if args.milestone else [])))
-    if links:
-        ft = set_field(ft, "links", links)
-    if fh.get("status") in ("inbox", "later"):
+    lines = [" ".join(b.split()) for b in (args.build or []) if b.strip()]
+    if args.split and not lines:
+        sys.exit("--split needs the tasks: one --build line each")
+    # every item file once: ranks, the seed keys already made (a rerun makes nothing twice), the highest TASK number
+    ranks, keys, top = [], {}, 0
+    for fn in os.listdir(items_dir):
+        if fn.endswith(".md"):
+            h, _ = read_doc(os.path.join(items_dir, fn))
+            if not h:
+                continue
+            if h.get("status") == "planned" and str(h.get("rank", "")).isdigit():
+                ranks.append(int(h["rank"]))
+            if h.get("seed"):
+                keys[h["seed"]] = h.get("id")
+            m = re.match(r"^TASK-(\d+)$", h.get("id", ""))
+            top = max(top, int(m.group(1))) if m else top
+    rank = max(ranks + [0])
+    tasks = []
+    if args.split:
+        old = split_list(fh.get("tasks"))
+        for l in lines:
+            key = f"plan:{args.item}:{l}"
+            if key in keys:
+                tasks.append(keys[key])
+                continue
+            top += 1
+            rank += 1
+            tid = f"TASK-{top:03d}"
+            short = re.sub(r"\s*\([A-Z]+-\d+\)\s*$", "", l.split(": ", 1)[0]) if ": " in l else l   # the title: the part before ": "
+            th = {"id": tid, "type": "task", "title": " ".join(short.split())[:200], "status": "planned", "area": area,
+                  "part_of": args.item, "rank": rank, "source": f"plan:{args.item}", "created": stamp.split(" ")[0], "seed": key}
+            body = f"## What it is\n{l}\n\n## Why\nPart of {args.item} ({fh.get('title', '')}).\n"
+            write_new(os.path.join(items_dir, f"{tid}.md"), header(th, body + f"\n## History\n- {stamp} made from {args.item}'s plan"
+                                                                     f"{(' (round ' + args.round + ')') if args.round else ''}, which you approved\n"))
+            tasks.append(tid)
+        all_tasks = list(dict.fromkeys(old + tasks))
+        if all_tasks != old:
+            ft = set_field(ft, "tasks", ", ".join(all_tasks))
+        if fh.get("status") in ("inbox", "later", "planned"):
+            ft = set_field(ft, "status", "split")
+            ft = drop_field(ft, "rank")
+            ft = drop_field(ft, "queued")
+    elif fh.get("status") in ("inbox", "later"):
         ft = set_field(ft, "status", "planned")
         if "rank" not in fh:
-            ranks = []
-            for fn in os.listdir(os.path.join(root, "items")):
-                if fn.endswith(".md"):
-                    h, _ = read_doc(os.path.join(root, "items", fn))
-                    if h and h.get("status") == "planned" and str(h.get("rank", "")).isdigit():
-                        ranks.append(int(h["rank"]))
-            ft = set_field(ft, "rank", str(max(ranks + [0]) + 1))
+            ft = set_field(ft, "rank", str(rank + 1))
     for k in ("suggest_area", "suggest_links", "suggest_priority", "suggest_type", "suggest_dup", "suggest_why"):
         ft = drop_field(ft, k)
-    lines = [" ".join(b.split()) for b in (args.build or []) if b.strip()]
-    if lines and not re.search(r"^## What gets built\s*$", ft, re.M):
-        block = f"## What gets built\nFrom round {args.round}:\n" if args.round else "## What gets built\n"
-        block += "".join(f"- [ ] {l}\n" for l in lines) + "\n"
+    if lines and not re.search(r"^## (What gets built|Tasks)\s*$", ft, re.M):
+        src_ = f"From round {args.round}:\n" if args.round else ""
+        block = (f"## Tasks\n{src_}" + "".join(f"- {t}: {l}\n" for t, l in zip(tasks, lines)) if args.split
+                 else f"## What gets built\n{src_}" + "".join(f"- [ ] {l}\n" for l in lines)) + "\n"
         ft = ft.replace("\n## History", "\n" + block + "## History", 1) if "\n## History" in ft else ft.rstrip("\n") + "\n\n" + block
     if ft != before:
+        what = (f"a parent with {len(tasks)} task(s) ({', '.join(tasks)})" if args.split
+                else f"{len(lines)} build line(s) as its checklist" if lines else "one piece")
         ft = add_history(ft, f"{stamp} planned through {('round ' + args.round) if args.round else 'its discovery round'} (you approved the plan): "
-                             + ", ".join(filter(None, [f"area {area}" if area else "", f"links {links}" if links else ""]))
-                             + (f", {len(lines)} build line(s) as its checklist" if lines else "") + "; no milestone change")
+                             f"area {area}, {what}")
         with open(fp, "w", encoding="utf-8", newline="\n") as f:
             f.write(ft)
         print(f"  updated  {fp}")
@@ -424,168 +465,22 @@ def plan_feature(args):
 
 
 def heading(h, ids):
-    """BUG-018: a feature split into tasks (status split, or an older feature whose `tasks:` exist) is only their
-    heading: never started, not counted in a milestone; it closes with its last task."""
+    """BUG-018 / D-127: a parent (a feature split into tasks: status split, or an older feature whose `tasks:` exist)
+    is only their heading: never started, its tasks are the work; it closes with its last task."""
     if h.get("type") != "feature":
         return False
     return h.get("status") == "split" or any(t.strip() in ids for t in (h.get("tasks") or "").split(",") if t.strip())
 
 
 def plan_change(args):
-    """Apply an approved plan change: the milestone diff (from the repo root, into .planner), its "## Later" ideas as
-    backlog features (status: later), and the feature itself under the milestone. BUG-018: discovery decides whether
-    the feature is one piece of work or several (`split:` in the plan change's header, `no` by default):
-    - split: no  -> no task: the feature itself is planned, with the build lines as its `## What gets built` checklist;
-    - split: yes -> one planned task per "What gets built" line it added (`part_of:` the feature), and the feature
-                    becomes `status: split`: the heading of its tasks, never started itself, closed with its last task.
-    A plan change without a feature (`item:`) still makes one task per line. Safe to rerun: nothing is made twice."""
-    repo = os.path.abspath(args.repo)
-    root = os.path.join(repo, ".planner")
-    pid = args.apply
-    pc_path = os.path.join(root, "plan-changes", f"{pid}.md")
-    if not os.path.isfile(pc_path):
-        sys.exit(f"no {pc_path}")
-    pc_h, pc_body = read_doc(pc_path)
-    if pc_h.get("status") != "approved" and not args.force:
-        sys.exit(f"{pid} is '{pc_h.get('status')}', not approved (use --force to apply anyway)")
-    m = re.search(r"```diff\r?\n(.*?)\r?\n```", pc_body, re.S)
-    diff = (m.group(1) + "\n") if m else ""
-    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
-    feature = pc_h.get("item", "")
-    split = (pc_h.get("split") or "no").strip().lower() in ("yes", "true", "1")
-    # FEAT-016: what it makes goes in the feature's area (else the plan change's `area:`, else triage's suggestion)
-    fh0 = read_doc(os.path.join(root, "items", f"{feature}.md"))[0] if feature and os.path.isfile(os.path.join(root, "items", f"{feature}.md")) else None
-    known = areas_of(root)
-    area = next((a for a in [(fh0 or {}).get("area"), pc_h.get("area"), (fh0 or {}).get("suggest_area")] if a and (not known or a in known)), "")
-
-    # 1. the milestone diff, unless it's already in
-    if diff.strip():
-        tmp = os.path.join(root, "plan-changes", f".{pid}.diff")
-        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
-            f.write(diff)
-        try:
-            run = lambda *a: subprocess.run(["git", "apply", "--directory=.planner", *a, tmp], cwd=repo, capture_output=True, text=True)
-            if run("--check").returncode == 0:
-                r = run()
-                if r.returncode:
-                    sys.exit(f"git apply failed: {r.stderr.strip()}")
-                print(f"  applied  {pid}'s diff to .planner/milestones")
-            elif run("--check", "--reverse").returncode == 0:
-                print(f"  kept     {pid}'s diff is already in the milestones")
-            else:
-                sys.exit(f"{pid}'s diff no longer applies: a milestone changed since. Redo it as a new plan change.")
-        finally:
-            os.remove(tmp)
+    """Retired (D-125): plan changes (PC-NNN, a diff of the milestone files) are gone with the milestones. A big
+    feature's approved plan is `plan-feature --split`: a parent item with its tasks. Old plan changes stay as history."""
+    sys.exit("plan-change is retired: milestones are gone (D-125). Plan a big feature with "
+             "`planner.py plan-feature --item <ID> --area <area> --split --build \"...\"` (a parent with its tasks).")
 
-    # 2. the lines it added under "What gets built", per milestone
-    added = []   # (milestone id, line)
-    for fm in re.finditer(r"^diff --git a/(\S+) b/(\S+)\n(.*?)(?=^diff --git |\Z)", diff, re.M | re.S):
-        mpath = os.path.join(root, fm.group(2))
-        if not fm.group(2).startswith("milestones/") or not os.path.isfile(mpath):
-            continue
-        mh, mbody = read_doc(mpath)
-        builds = bullets(mbody, "What gets built")
-        plus = [re.sub(r"^\+\s*[-*]\s+", "", l) for l in fm.group(3).splitlines() if re.match(r"^\+\s*[-*]\s+", l)]
-        added += [(mh["id"], b) for b in builds if b in plus]
 
-    # 3. make the items (same keys as seed, so seed never makes them twice)
-    items_dir = os.path.join(root, "items")
-    existing, used, planned = {}, {}, 0
-    for fn in os.listdir(items_dir):
-        if fn.endswith(".md"):
-            h, b = read_doc(os.path.join(items_dir, fn))
-            if h:
-                if h.get("seed"):
-                    existing[h["seed"]] = h.get("id", "")
-                for k in built_keys(h, b):
-                    existing.setdefault(k, h.get("id", ""))
-                pre, _, n = h.get("id", "").partition("-")
-                if n.isdigit():
-                    used[pre] = max(used.get(pre, 0), int(n))
-                if h.get("status") == "planned":
-                    planned += 1
-    made, tasks, later = [], [], []
-
-    def make(kind, title, status, links, key, body, extra):
-        nonlocal planned
-        if key in existing:
-            return existing[key]
-        pre = PREFIX[kind]
-        used[pre] = used.get(pre, 0) + 1
-        iid = f"{pre}-{used[pre]:03d}"
-        h = {"id": iid, "type": kind, "title": " ".join(title.split())[:200], "status": status, "area": area, "links": links}
-        if status == "planned":
-            planned += 1
-            h["rank"] = planned
-        h.update(extra)
-        h.update({"source": pid, "created": stamp[:10], "seed": key})
-        write_new(os.path.join(items_dir, f"{iid}.md"), header(h, body + f"\n## History\n- {stamp} created from plan change {pid} (you approved it)\n"))
-        existing[key] = iid
-        made.append(iid)
-        return iid
-
-    why = bullets(pc_body, "Why")
-    for ms, line in (added if split or not feature else []):
-        body = f"\n## What it is\n{line}.\n" + (f"\nFrom {pid}'s rounds" + (f" (feature {feature})" if feature else "") + ":\n" + "".join(f"- {w}\n" for w in why[:4]) if why else "")
-        short = re.sub(r"\s*\([A-Z]+-\d+\)\s*$", "", line.split(": ", 1)[0]) if ": " in line else line   # the title: the part before ": "; the full line is in What it is
-        tasks.append(make("task", short, "planned", ms, f"plan:{ms}:{line}", body, {"part_of": feature} if feature else {}))
-    for i, idea in enumerate(bullets(pc_body, "Later"), 1):
-        body = f"\n## What it is\n{idea}\n\nRaised in {pid}'s rounds" + (f" for {feature}" if feature else "") + " as something to look into later. Kept in the backlog: not planned, never started until you plan it.\n"
-        later.append(make("feature", re.sub(r"[.:]\s.*$", "", idea) or idea, "later", "", f"pc:{pid}:later:{i}", body, {"related": feature} if feature else {}))
-
-    # 4. the feature leaves triage: planned under the milestone(s), with its tasks
-    if feature:
-        fp = os.path.join(items_dir, f"{feature}.md")
-        if os.path.isfile(fp):
-            with open(fp, encoding="utf-8") as f:
-                ft = f.read()
-            fh, _ = read_doc(fp)
-            mss = sorted({ms for ms, _ in added}) or sorted({re.match(r"milestones/([^.]+)", p).group(1) for p in re.findall(r"^\+\+\+ b/(milestones/\S+)", diff, re.M)})
-            links = ", ".join(dict.fromkeys([l.strip() for l in (fh.get("links") or "").split(",") if l.strip()] + mss))
-            before = ft
-            if area and not fh.get("area"):
-                ft = set_field(ft, "area", area)
-            if links:
-                ft = set_field(ft, "links", links)
-            if tasks:
-                ft = set_field(ft, "tasks", ", ".join(dict.fromkeys([x.strip() for x in (fh.get("tasks") or "").split(",") if x.strip()] + tasks)))
-            if split and tasks:
-                if fh.get("status") in ("inbox", "planned", "later"):   # the heading of its tasks: never started itself
-                    ft = set_field(ft, "status", "split")
-            elif fh.get("status") in ("inbox", "later"):
-                ft = set_field(ft, "status", "planned")
-                if "rank" not in fh:
-                    planned += 1
-                    ft = set_field(ft, "rank", str(planned))
-            if feature and not split and added and not re.search(r"^## What gets built\s*$", ft, re.M):   # its checklist
-                block = f"## What gets built\nFrom {pid}:\n" + "".join(f"- [ ] {line}\n" for _, line in added) + "\n"
-                ft = ft.replace("\n## History", "\n" + block + "## History", 1) if "\n## History" in ft else ft.rstrip("\n") + "\n\n" + block
-            if ft != before:
-                ft = add_history(ft, f"{stamp} {'split into tasks' if split and tasks else 'planned'} through {pid} (you approved it): " + ", ".join(filter(None, [f"area {area}" if area and not fh.get("area") else "", f"links {links}" if links else "", f"{len(added)} build line(s) as its checklist" if added and not (split and tasks) else "", f"tasks {', '.join(tasks)}" if tasks else "", f"later {', '.join(later)}" if later else ""])))
-                with open(fp, "w", encoding="utf-8", newline="\n") as f:
-                    f.write(ft)
-                print(f"  updated  {fp}")
-
-    # 5. the plan change's history and the change log name what it made (once)
-    if made:
-        with open(pc_path, encoding="utf-8") as f:
-            pt = f.read()
-        pt = add_history(pt, f"{stamp} applied: " + ", ".join(filter(None, [f"tasks {', '.join(tasks)}" if tasks else "", f"backlog {', '.join(later)}" if later else ""])))
-        with open(pc_path, "w", encoding="utf-8", newline="\n") as f:
-            f.write(pt)
-    cl = os.path.join(root, "plan-changes", "CHANGELOG.md")
-    log = open(cl, encoding="utf-8").read() if os.path.isfile(cl) else "# Plan change log\n"
-    if not re.search(rf"· {re.escape(pid)} ·", log):
-        title = pc_h.get("title") or "plan change"
-        log = log.rstrip("\n") + f"\n- {stamp[:10]} · {pid} · {feature or '-'} · {title}\n"
-    if (tasks or later) and not re.search(rf"· {re.escape(pid)} ·.*→", log):
-        log = re.sub(rf"^(- .*· {re.escape(pid)} ·.*)$", lambda mm: mm.group(1) + " → " + ", ".join(tasks + later), log, count=1, flags=re.M)
-    with open(cl, "w", encoding="utf-8", newline="\n") as f:
-        f.write(log)
-    print(f"\n{pid}: {len(tasks)} task(s) {', '.join(tasks) or '-'}; backlog {', '.join(later) or '-'}; feature {feature or '-'}; area {area or '-'}")
-
-
-# ---------- areas-migrate: the first build's T0–T6 become one closed milestone M1, every item gets an area ----------
+# ---------- areas-migrate (old projects only): the first build's T0–T6 become one closed milestone M1, every item gets an area ----------
+# History, kept for a project made before areas (FEAT-016). New projects have no milestones (D-125).
 # FEAT-016 (D-086, D-100): T0–T6 fold into M1 "First build" (closed, their names and lines kept inside it); their files
 # move to milestones/archive/, which neither the page nor seed reads. The area an item gets, first match wins: the
 # one it has; triage's suggest_area; the T milestone in links:, then in suggest_links: (MIGRATE_AREA); its title
@@ -991,42 +886,42 @@ def session_start(args):
         return "## Recent decisions" + (more if ok else ""), out or ["- none recorded yet (.planner/decisions/)"]
 
     def s_plan():
-        """FEAT-016: the open milestone(s) with closed / total, closed ones on one line, then the areas (which never
-        close) with their open work."""
-        ms = read_headers(root, "milestones")
-        out, cur = [], None
+        """D-125 / D-131: the areas (they never close) with their open work, and each open parent with its progress.
+        Milestones and plan changes are history: named once, never planned into."""
+        out = []
         ids = {h.get("id") for h, _ in its}
-        work = [h for h, _ in its if not heading(h, ids)]   # BUG-018: a feature split into tasks is their heading: its tasks count
-        for m in [m for m in ms if not closed_ms(m)]:
-            mine = [h for h in work if h.get("status") not in ("inbox", "later", "dismissed", "merged", "split")
-                    and m["id"] in split_list(h.get("links"))]
-            closed = sum(1 for h in mine if h.get("status") in ("done", "verified"))
-            here_ = cur is None and closed < len(mine)
-            cur = m["id"] if here_ else cur
-            out.append(f"- {m['id']} {m.get('name', '')}: {closed}/{len(mine)} closed" + (" (current)" if here_ else ""))
-        shut = [m for m in ms if closed_ms(m)]
-        if shut:
-            out.append("- Closed: " + ", ".join(f"{m['id']} {m.get('name', '')}".strip() + (f" ({split_list(m['folded'])[0]}–{split_list(m['folded'])[-1]})" if len(split_list(m.get("folded"))) > 1 else "") for m in shut))
-        if not ms:
-            out.append("- no milestones yet")
+        work = [h for h, _ in its if not heading(h, ids)]   # BUG-018: a parent is its tasks' heading: its tasks count
+        kids = lambda f: [h for h in work if h.get("part_of") == f["id"] or h.get("id") in split_list(f.get("tasks"))]
+        parents = [h for h, _ in its if heading(h, ids) and h.get("status") not in ("verified", "dismissed", "merged")]
         areas = read_headers(root, "areas")
-        if areas:
+        named = [a["id"] for a in areas] + sorted({h.get("area") for h in work if h.get("area")} - {a["id"] for a in areas})
+        name = {a["id"]: a.get("name", "") for a in areas}
+        if named:
             out.append("- Areas (they never close; open = inbox, planned, doing, in review):")
-            for a in areas:
-                mine = [h for h in work if h.get("area") == a["id"] and h.get("status") in ("inbox", "planned", "doing", "done")]
-                kinds = [f"{sum(1 for h in mine if h.get('status') == s)} {w}" for s, w in
-                         (("doing", "doing"), ("done", "in review"), ("planned", "planned"), ("inbox", "inbox"))
-                         if any(h.get("status") == s for h in mine)]
-                out.append(f"  - {a['id']} {a.get('name', '')}: {len(mine)} open" + (f" ({', '.join(kinds)})" if kinds else ""))
-            none = [h for h in work if not h.get("area") and h.get("status") not in ("dismissed", "merged")]
-            if none:
-                out.append(f"  - no area yet: {len(none)} item(s)" + (" (run `planner.py areas-migrate`)" if len(none) > 3 else f" ({', '.join(h['id'] for h in none)})"))
+        for a in named:
+            mine = [h for h in work if h.get("area") == a and h.get("status") in ("inbox", "planned", "doing", "done")]
+            kinds = [f"{sum(1 for h in mine if h.get('status') == s)} {w}" for s, w in
+                     (("doing", "doing"), ("done", "in review"), ("planned", "planned"), ("inbox", "inbox"))
+                     if any(h.get("status") == s for h in mine)]
+            out.append(f"  - {a} {name.get(a, '')}".rstrip() + f": {len(mine)} open" + (f" ({', '.join(kinds)})" if kinds else ""))
+            for f in [f for f in parents if (f.get("area") or (kids(f)[:1] or [{}])[0].get("area")) == a]:
+                ts = kids(f)
+                k = sum(1 for t in ts if t.get("status") in ("verified", "merged"))
+                out.append(f"    - parent {f['id']} {f.get('title', '')}: {k}/{len(ts)} tasks verified")
+        none = [h for h in work if not h.get("area") and h.get("status") in ("inbox", "planned", "doing", "done")]
+        if none:
+            out.append(f"- no area yet: {len(none)} item(s)" + (f" ({', '.join(h['id'] for h in none)})" if len(none) <= 3 else ""))
+        if not named and not none:
+            out.append("- no work planned yet")
         planned = sorted((h for h, _ in by("planned")), key=rank)
         if planned:
             out.append(f"- Next planned: {planned[0]['id']} {planned[0].get('title', '')}")
+        old = [h["id"] for h in read_headers(root, "milestones")] + [h["id"] for h in read_headers(root, "plan-changes")]
+        if old:
+            out.append(f"- History only (read, never plan into): {', '.join(old)}")
         if (proj or {}).get("plan"):
             out.append(f"- Full plan page: {proj['plan']}")
-        return "## The plan (open milestones closed / total, then the areas)", out
+        return "## The plan (areas with their open work; parents with their tasks' progress)", out
 
     sections = {"progress": s_progress, "waiting": s_waiting, "queue": s_queue, "decisions": s_decisions, "plan": s_plan}
     order = []
@@ -1727,10 +1622,9 @@ def main():
     i = sub.add_parser("init")
     i.add_argument("--repo", required=True)
     i.add_argument("--name", required=True)
-    i.add_argument("--milestones")
-    sd = sub.add_parser("seed", help="milestones' 'What gets built' -> planned tasks; TODO / FIXME comments -> inbox")
+    sd = sub.add_parser("seed", help="the first plan's big pieces -> parent items with their tasks; TODO / FIXME comments -> inbox")
     sd.add_argument("--repo", required=True)
-    sd.add_argument("--no-milestones", action="store_true")
+    sd.add_argument("--plan", help='JSON: [{"title", "area", "what", "done": [...], "tasks": [...]}] or {"areas": [{"id", "name", "what": [...]}], "pieces": [...]}')
     sd.add_argument("--no-todos", action="store_true")
     ss = sub.add_parser("session-start", help="print what a new Claude session should know (the hook runs this)")
     ss.add_argument("--repo", required=True)
@@ -1772,21 +1666,21 @@ def main():
     dc.add_argument("--alternative", action="append", help="an option not chosen (repeatable)")
     dc.add_argument("--supersedes", help="D-xxx this replaces: it becomes superseded and links here")
     dc.add_argument("--kind", help="lesson, for Claude's lessons (otherwise it's a choice)")
-    pcx = sub.add_parser("plan-change", help="apply an approved plan change: the diff, its tasks, its backlog ideas, the feature planned")
+    pcx = sub.add_parser("plan-change", help="retired (D-125): use plan-feature --split")
     pcx.add_argument("--repo", default=".")
-    pcx.add_argument("--apply", required=True, metavar="PC-NNN")
-    pcx.add_argument("--force", action="store_true", help="apply even if its status is not approved")
+    pcx.add_argument("--apply", metavar="PC-NNN")
+    pcx.add_argument("--force", action="store_true")
     rt = sub.add_parser("retype", help="an item whose type changed gets the next ID of its new type (moves its files, keeps was:)")
     rt.add_argument("--repo", default=".")
     rt.add_argument("--item", required=True)
-    pf = sub.add_parser("plan-feature", help="a one-piece feature's plan page was approved: plan it now (no milestone edit, no plan change)")
+    pf = sub.add_parser("plan-feature", help="a feature's plan page was approved: plan it in its area (one piece, or --split: a parent with its tasks)")
     pf.add_argument("--repo", default=".")
     pf.add_argument("--item", required=True)
-    pf.add_argument("--milestone", help="the milestone it's linked to and counted in (big work; optional with --area)")
-    pf.add_argument("--area", help="the area it belongs to (areas/<area>.md): small work needs no milestone")
-    pf.add_argument("--build", action="append", help="a line of its 'What gets built' checklist (repeatable)")
+    pf.add_argument("--area", help="the area it belongs to (areas/<area>.md); default: the one it has, else triage's suggestion")
+    pf.add_argument("--build", action="append", help="a build line (repeatable): its checklist, or with --split one task each")
+    pf.add_argument("--split", action="store_true", help="a big feature: it becomes a parent, each --build line a child task")
     pf.add_argument("--round", help="the plan page it came from, for the history line")
-    am = sub.add_parser("areas-migrate", help="one-off: T0..T6 -> one closed milestone M1 (files to milestones/archive/), links -> M1, an area on every item")
+    am = sub.add_parser("areas-migrate", help="old projects only, one-off: T0..T6 -> one closed milestone M1 (files to milestones/archive/), links -> M1, an area on every item")
     am.add_argument("--repo", default=".")
     am.add_argument("--dry-run", action="store_true", help="print what it would do, write nothing")
     am.add_argument("--fold", default=r"^T\d+$", help="regex of the milestone ids to fold (default: T0, T1, …)")
````
