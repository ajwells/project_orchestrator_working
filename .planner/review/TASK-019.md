---
id: TASK-019
branch: item/TASK-019-session-start-reads-planner-in
base: main
made: 2026-11-30 19:02
---

## Commits
e2c6fdb TASK-019: session start reads .planner in your order (read_order in project.md, Plan tab card)

## Stat
 examples/msgdef/.planner/planner.html |  51 ++++++++++++++++++++++++
 skill/planner/assets/tracker.html     |  51 ++++++++++++++++++++++++
 skill/planner/references/tracker.md   |  21 ++++++++--
 skill/planner/scripts/planner.py      | 116 +++++++++++++++++++++++++++++++++++++++++++++++-------
 4 files changed, 220 insertions(+), 19 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 99e7e1f..dfb4534 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -122,6 +122,15 @@
   .kv { display: grid; grid-template-columns: 110px 1fr; gap: 4px 12px; font-size: 13.5px; margin: 14px 0; padding: 12px 0; border-block: 1px solid var(--line); }
   .kv span:nth-child(odd) { color: var(--muted); }
   .md h4 { margin: 16px 0 4px; font-size: 14px; } .md p, .md ul { margin: 4px 0; font-size: 14px; }
+  /* TASK-019: what a new Claude session reads first */
+  .rolist { list-style: none; margin: 10px 0 8px; padding: 0; display: grid; gap: 6px; grid-template-columns: minmax(0, 1fr); }
+  .rorow { display: flex; gap: 10px; align-items: center; padding: 7px 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); font-size: 14px; cursor: grab; min-width: 0; }
+  .rorow.dragging { opacity: .45; } .rorow.roover { border-color: var(--accent); box-shadow: 0 -2px 0 var(--accent); }
+  .rorow .rn { font: 600 12px var(--mono); color: var(--muted); min-width: 16px; text-align: right; }
+  .rorow b { font-weight: 600; flex: none; min-width: 120px; }
+  .rorow .rd { color: var(--muted); font-size: 13px; flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
+  .ro .rbar { display: flex; align-items: center; gap: 10px; }
+  @media (max-width: 600px) { .rorow { flex-wrap: wrap; } .rorow .rd { flex-basis: 100%; white-space: normal; padding-left: 26px; } }
   .strip.on { color: var(--ink); } .strip.on .dot { background: var(--good); }
   button.badge { border: 0; cursor: pointer; }
   /* T1 */
@@ -962,12 +971,35 @@
         ${workBox(i)}<h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
         <p class="foot">File: <code>.planner/${esc(i.file)}</code>${R[i.h.id] ? ` · changes: <code>.planner/review/${esc(i.h.id)}.md</code>` : ""}</p></div>`;
   }
+  /* TASK-019: the order a new Claude session reads .planner in (planner.py session-start), kept as read_order: in project.md */
+  const RO_DEF = ["progress", "waiting", "queue", "decisions", "plan"];
+  const RO_TXT = {
+    progress: ["In progress", "tasks being worked on, with their progress note; done tasks not merged yet"],
+    waiting: ["Waiting on you", "what to review, the inbox count, decisions waiting for your OK"],
+    queue: ["Up next", "the queued tasks, in order"],
+    decisions: ["Recent decisions", "the 10 newest accepted decisions, with area and date"],
+    plan: ["The plan", "the milestones with how many items are closed, and the next planned task"]
+  };
+  const readOrder = () => { const o = list(P && P.h.read_order).map(k => k.toLowerCase()).filter(k => RO_DEF.includes(k)); return [...new Set([...o, ...RO_DEF])]; };
+  async function saveReadOrder(order) {
+    const h = { ...((P && P.h) || {}) };
+    if (order) h.read_order = order.join(", "); else delete h.read_order;
+    await FS.write("project.md", writeDoc(h, P ? P.body : ""));
+  }
+  function readOrderCard() {
+    const o = readOrder(), custom = !!(P && P.h.read_order) && o.join() !== RO_DEF.join();
+    return `<div class="card2 ro"><div class="rbar"><h3 style="flex:1">What a new Claude session reads first</h3>
+        <button class="btn" data-roreset ${custom ? "" : "disabled"} title="Back to the default order: ${RO_DEF.map(k => RO_TXT[k][0]).join(", ")}">Reset</button></div>
+        <p class="foot">When a session starts here, it gets the commands, then these, top first. Drag to change the order; it's saved as <code>read_order:</code> in <code>.planner/project.md</code>.</p>
+        <ol class="rolist">${o.map((k, n) => `<li class="rorow" draggable="true" data-rodrag="${k}"><span class="grip">⋮⋮</span><span class="rn">${n + 1}</span><b>${esc(RO_TXT[k][0])}</b><span class="rd">${esc(RO_TXT[k][1])}</span></li>`).join("")}</ol></div>`;
+  }
   function planTab() {
     const link = P && P.h.plan;
     return `<div class="card2"><h3>The plan</h3>
         ${link ? `<p>The full plan page: <a href="${esc(link)}" target="_blank" rel="noopener">${esc(link)} ↗</a>${FS.kind !== "server" && !/^https?:/.test(link) ? ` <small>(needs the server)</small>` : ""}</p>`
           : `<p class="none">No plan page linked yet. Add <code>plan: &lt;address&gt;</code> to <code>.planner/project.md</code>.</p>`}
         <p class="foot">The plan living inside this page, with its change log, arrives with the plan-change work in T5. Below: the plan in brief.</p></div>`
+      + readOrderCard()
       + M.map(m => `<div class="ms"><div class="mh"><span class="mid">${esc(m.h.id)}</span><span class="mname">${esc(m.h.name)}</span></div>
           ${bullets(m.body, "What gets built").length ? `<div class="dw"><b>Builds:</b> ${bullets(m.body, "What gets built").map(esc).join(" · ")}</div>` : ""}
           ${bullets(m.body, "Done when").length ? `<div class="dw"><b>Done when:</b> ${bullets(m.body, "Done when").map(esc).join(" · ")}</div>` : ""}</div>`).join("");
@@ -1272,6 +1304,25 @@
       }
     }, `${moving.h.id} is #${rest.indexOf(moving) + 1} in the queue`);
   });
+  /* TASK-019: Plan tab, "What a new Claude session reads first": drag a section; Reset = the default order */
+  let roDrag = null;
+  app.addEventListener("dragstart", e => { const r = e.target.closest && e.target.closest("[data-rodrag]"); if (!r) return; roDrag = r.dataset.rodrag; e.dataTransfer.effectAllowed = "move"; r.classList.add("dragging"); });
+  app.addEventListener("dragend", () => { roDrag = null; document.querySelectorAll(".rorow.dragging, .rorow.roover").forEach(x => x.classList.remove("dragging", "roover")); });
+  app.addEventListener("dragover", e => { if (!roDrag) return; const r = e.target.closest("[data-rodrag]"); if (!r) return; e.preventDefault();
+    document.querySelectorAll(".rorow.roover").forEach(x => x !== r && x.classList.remove("roover")); r.classList.add("roover"); });
+  app.addEventListener("drop", e => {
+    if (!roDrag) return; const r = e.target.closest("[data-rodrag]"); if (!r) return; e.preventDefault();
+    const moving = roDrag, rest = readOrder().filter(k => k !== moving); roDrag = null;
+    let at = rest.indexOf(r.dataset.rodrag); if (at < 0) at = rest.length;
+    const box = r.getBoundingClientRect(); if (r.dataset.rodrag !== moving && e.clientY > box.top + box.height / 2) at++;
+    rest.splice(at, 0, moving);
+    if (rest.join() === readOrder().join()) return render();
+    run(() => saveReadOrder(rest), `A new session now reads: ${rest.map(k => RO_TXT[k][0]).join(" → ")}`);
+  });
+  app.addEventListener("click", e => {
+    const b = e.target.closest("[data-roreset]"); if (!b) return;
+    run(() => saveReadOrder(null), "Back to the default order");
+  });
   /* board: drag between columns = status; inside planned = order */
   let dragId = null;
   app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 99e7e1f..dfb4534 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -122,6 +122,15 @@
   .kv { display: grid; grid-template-columns: 110px 1fr; gap: 4px 12px; font-size: 13.5px; margin: 14px 0; padding: 12px 0; border-block: 1px solid var(--line); }
   .kv span:nth-child(odd) { color: var(--muted); }
   .md h4 { margin: 16px 0 4px; font-size: 14px; } .md p, .md ul { margin: 4px 0; font-size: 14px; }
+  /* TASK-019: what a new Claude session reads first */
+  .rolist { list-style: none; margin: 10px 0 8px; padding: 0; display: grid; gap: 6px; grid-template-columns: minmax(0, 1fr); }
+  .rorow { display: flex; gap: 10px; align-items: center; padding: 7px 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); font-size: 14px; cursor: grab; min-width: 0; }
+  .rorow.dragging { opacity: .45; } .rorow.roover { border-color: var(--accent); box-shadow: 0 -2px 0 var(--accent); }
+  .rorow .rn { font: 600 12px var(--mono); color: var(--muted); min-width: 16px; text-align: right; }
+  .rorow b { font-weight: 600; flex: none; min-width: 120px; }
+  .rorow .rd { color: var(--muted); font-size: 13px; flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
+  .ro .rbar { display: flex; align-items: center; gap: 10px; }
+  @media (max-width: 600px) { .rorow { flex-wrap: wrap; } .rorow .rd { flex-basis: 100%; white-space: normal; padding-left: 26px; } }
   .strip.on { color: var(--ink); } .strip.on .dot { background: var(--good); }
   button.badge { border: 0; cursor: pointer; }
   /* T1 */
@@ -962,12 +971,35 @@
         ${workBox(i)}<h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
         <p class="foot">File: <code>.planner/${esc(i.file)}</code>${R[i.h.id] ? ` · changes: <code>.planner/review/${esc(i.h.id)}.md</code>` : ""}</p></div>`;
   }
+  /* TASK-019: the order a new Claude session reads .planner in (planner.py session-start), kept as read_order: in project.md */
+  const RO_DEF = ["progress", "waiting", "queue", "decisions", "plan"];
+  const RO_TXT = {
+    progress: ["In progress", "tasks being worked on, with their progress note; done tasks not merged yet"],
+    waiting: ["Waiting on you", "what to review, the inbox count, decisions waiting for your OK"],
+    queue: ["Up next", "the queued tasks, in order"],
+    decisions: ["Recent decisions", "the 10 newest accepted decisions, with area and date"],
+    plan: ["The plan", "the milestones with how many items are closed, and the next planned task"]
+  };
+  const readOrder = () => { const o = list(P && P.h.read_order).map(k => k.toLowerCase()).filter(k => RO_DEF.includes(k)); return [...new Set([...o, ...RO_DEF])]; };
+  async function saveReadOrder(order) {
+    const h = { ...((P && P.h) || {}) };
+    if (order) h.read_order = order.join(", "); else delete h.read_order;
+    await FS.write("project.md", writeDoc(h, P ? P.body : ""));
+  }
+  function readOrderCard() {
+    const o = readOrder(), custom = !!(P && P.h.read_order) && o.join() !== RO_DEF.join();
+    return `<div class="card2 ro"><div class="rbar"><h3 style="flex:1">What a new Claude session reads first</h3>
+        <button class="btn" data-roreset ${custom ? "" : "disabled"} title="Back to the default order: ${RO_DEF.map(k => RO_TXT[k][0]).join(", ")}">Reset</button></div>
+        <p class="foot">When a session starts here, it gets the commands, then these, top first. Drag to change the order; it's saved as <code>read_order:</code> in <code>.planner/project.md</code>.</p>
+        <ol class="rolist">${o.map((k, n) => `<li class="rorow" draggable="true" data-rodrag="${k}"><span class="grip">⋮⋮</span><span class="rn">${n + 1}</span><b>${esc(RO_TXT[k][0])}</b><span class="rd">${esc(RO_TXT[k][1])}</span></li>`).join("")}</ol></div>`;
+  }
   function planTab() {
     const link = P && P.h.plan;
     return `<div class="card2"><h3>The plan</h3>
         ${link ? `<p>The full plan page: <a href="${esc(link)}" target="_blank" rel="noopener">${esc(link)} ↗</a>${FS.kind !== "server" && !/^https?:/.test(link) ? ` <small>(needs the server)</small>` : ""}</p>`
           : `<p class="none">No plan page linked yet. Add <code>plan: &lt;address&gt;</code> to <code>.planner/project.md</code>.</p>`}
         <p class="foot">The plan living inside this page, with its change log, arrives with the plan-change work in T5. Below: the plan in brief.</p></div>`
+      + readOrderCard()
       + M.map(m => `<div class="ms"><div class="mh"><span class="mid">${esc(m.h.id)}</span><span class="mname">${esc(m.h.name)}</span></div>
           ${bullets(m.body, "What gets built").length ? `<div class="dw"><b>Builds:</b> ${bullets(m.body, "What gets built").map(esc).join(" · ")}</div>` : ""}
           ${bullets(m.body, "Done when").length ? `<div class="dw"><b>Done when:</b> ${bullets(m.body, "Done when").map(esc).join(" · ")}</div>` : ""}</div>`).join("");
@@ -1272,6 +1304,25 @@
       }
     }, `${moving.h.id} is #${rest.indexOf(moving) + 1} in the queue`);
   });
+  /* TASK-019: Plan tab, "What a new Claude session reads first": drag a section; Reset = the default order */
+  let roDrag = null;
+  app.addEventListener("dragstart", e => { const r = e.target.closest && e.target.closest("[data-rodrag]"); if (!r) return; roDrag = r.dataset.rodrag; e.dataTransfer.effectAllowed = "move"; r.classList.add("dragging"); });
+  app.addEventListener("dragend", () => { roDrag = null; document.querySelectorAll(".rorow.dragging, .rorow.roover").forEach(x => x.classList.remove("dragging", "roover")); });
+  app.addEventListener("dragover", e => { if (!roDrag) return; const r = e.target.closest("[data-rodrag]"); if (!r) return; e.preventDefault();
+    document.querySelectorAll(".rorow.roover").forEach(x => x !== r && x.classList.remove("roover")); r.classList.add("roover"); });
+  app.addEventListener("drop", e => {
+    if (!roDrag) return; const r = e.target.closest("[data-rodrag]"); if (!r) return; e.preventDefault();
+    const moving = roDrag, rest = readOrder().filter(k => k !== moving); roDrag = null;
+    let at = rest.indexOf(r.dataset.rodrag); if (at < 0) at = rest.length;
+    const box = r.getBoundingClientRect(); if (r.dataset.rodrag !== moving && e.clientY > box.top + box.height / 2) at++;
+    rest.splice(at, 0, moving);
+    if (rest.join() === readOrder().join()) return render();
+    run(() => saveReadOrder(rest), `A new session now reads: ${rest.map(k => RO_TXT[k][0]).join(" → ")}`);
+  });
+  app.addEventListener("click", e => {
+    const b = e.target.closest("[data-roreset]"); if (!b) return;
+    run(() => saveReadOrder(null), "Back to the default order");
+  });
   /* board: drag between columns = status; inside planned = order */
   let dragId = null;
   app.addEventListener("dragstart", e => { const c = e.target.closest("[data-drag]"); if (!c) return; dragId = c.dataset.drag; e.dataTransfer.effectAllowed = "move"; c.classList.add("dragging"); });
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 9c54453..cde63e9 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -78,10 +78,23 @@ py <skill>/scripts/planner.py hook --repo .      # session-start hook (in .claud
 from the approved plan page's milestones. Add `plan: /<plan page>.html` to `project.md`
 (and `pages:` / `feedback:` if the round pages don't live in `.planner/rounds` and `.planner/feedback`).
 
-The hook runs `planner.py session-start` when a Claude session starts in the repo. It tells the
-session the commands to start the server and waiter, what's queued, what's in progress (with
-its progress note) and what waits on the user. When it shows queued requests, start the
-waiter right away: it hands them over first, oldest first.
+The hook runs `planner.py session-start` when a Claude session starts in the repo, so a new
+session picks up where the last one stopped. It prints the commands to start the server and
+waiter, and any requests queued while no session was connected (when it shows those, start the
+waiter right away: it hands them over first, oldest first). Then come five sections, in the
+order `read_order:` in `project.md` gives (a comma list of the keys; default
+`read_order: progress, waiting, queue, decisions, plan`; keys it leaves out follow in that order):
+- `progress`: tasks in doing with their `## Progress` note (Now / Next / Blocked on), tasks
+  stopped part-way, and done tasks not merged yet with their branch;
+- `waiting`: what waits on the user: to review, the inbox count, proposed decisions waiting for an OK;
+- `queue`: Up next, in order (the `queued: after …` chains);
+- `decisions`: the 10 newest accepted decisions from `decisions/*.md`, as `D-xxx title (area, date)`,
+  leaving out superseded ones;
+- `plan`: each milestone with its closed / total count, and the next planned task.
+
+The user sets the order on the Plan tab ("What a new Claude session reads first": drag the
+sections; Reset goes back to the default). Read the sections before answering "where are we":
+the decisions say why things are the way they are.
 Seeding is safe to rerun. After seeding, triage the inbox items (section 5).
 
 ## 4. Running it
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index 429fb48..00a7698 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -239,21 +239,107 @@ def session_start(args):
             iid = e.get("item", "")
             L.append(f"- {e.get('at', '')} {e.get('event', '?')} {iid} {title.get(iid, '')}".rstrip() + (f" (note: {e['note']})" if e.get("note") else ""))
         L.append("")
-    doing = by("doing")
-    if doing:
-        L.append("## In progress (pick up from the progress note)")
-        for h, b in doing:
-            L.append(f"- {h['id']} {h.get('title', '')}" + (f" on branch `{h['branch']}`" if h.get("branch") else ""))
-            L += ["  " + x for x in bullets(b, "Progress")[:3]]
-        L.append("")
-    rev, inbox = by("done"), by("inbox")
-    planned = sorted(by("planned"), key=lambda x: int(x[0].get("rank", 1e9) or 1e9))
-    L.append("## Waiting on the user")
-    L.append(f"- To review: {len(rev)}" + (f" ({', '.join(h['id'] for h, _ in rev)})" if rev else ""))
-    L.append(f"- Inbox to triage: {len(inbox)}")
-    if planned:
-        L.append(f"- Next planned: {planned[0][0]['id']} {planned[0][0].get('title', '')}")
-    print("\n".join(L))
+
+    # TASK-019: the rest comes in sections, in the order `read_order:` in project.md gives
+    # (a comma list of section keys; keys it leaves out follow in the default order).
+    rank = lambda h: int(float(h.get("rank") or 1e9)) if re.match(r"^\d+(\.\d+)?$", str(h.get("rank") or "")) else int(1e9)
+    ids = lambda v: [x.strip() for x in re.sub(r"^after\s+", "", str(v or ""), flags=re.I).split(",") if x.strip()]
+    decs = []
+    dd = os.path.join(root, "decisions")
+    for f in sorted(os.listdir(dd)) if os.path.isdir(dd) else []:
+        if f.endswith(".md"):
+            try:
+                h, _ = read_doc(os.path.join(dd, f))
+            except Exception:
+                h = None
+            if h and h.get("id"):
+                decs.append(h)
+
+    def s_progress():
+        out = []
+        for h, b in by("doing"):
+            out.append(f"- {h['id']} {h.get('title', '')}" + (f" on branch `{h['branch']}`" if h.get("branch") else ""))
+            out += ["  " + x for x in bullets(b, "Progress")[:3]]
+        stopped = [(h, b) for h, b in by("planned") if h.get("branch") and bullets(b, "Progress")]
+        for h, b in stopped:   # stopped part-way: ▶ Start resumes from the note
+            out.append(f"- {h['id']} {h.get('title', '')} (stopped, back in planned) on branch `{h['branch']}`")
+            out += ["  " + x for x in bullets(b, "Progress")[:2]]
+        unmerged = [h for h, _ in by("done") if h.get("branch") and "merged" not in h["branch"]]
+        if unmerged:
+            out.append("- Done, not merged yet (waiting for the user's review):")
+            out += [f"  - {h['id']} {h.get('title', '')} on `{h['branch'].split(' ')[0]}`" for h in unmerged]
+        return "## In progress (pick up from the progress note)", out or ["- nothing in progress"]
+
+    def s_waiting():
+        rev, inbox = by("done"), by("inbox")
+        prop = [d for d in decs if d.get("status") == "proposed"]
+        out = [f"- To review: {len(rev)}" + (f" ({', '.join(h['id'] for h, _ in rev)})" if rev else ""),
+               f"- Inbox to triage: {len(inbox)}"]
+        if prop:
+            out.append(f"- Decisions waiting for their OK: {len(prop)} ({', '.join(d['id'] for d in prop)})")
+        return "## Waiting on the user", out
+
+    def s_queue():
+        queued = [h for h, _ in its if h.get("status") == "planned" and h.get("queued")]
+        order, seen = [], set()
+
+        def walk(iid):
+            for q in sorted((q for q in queued if q["id"] not in seen and iid in ids(q["queued"])), key=rank):
+                seen.add(q["id"]); order.append(q); walk(q["id"])
+        for h, _ in by("doing"):
+            walk(h["id"])
+        for h, _ in its:
+            if h.get("status") not in ("doing", "planned"):
+                walk(h["id"])
+        for q in sorted((q for q in queued if q["id"] not in seen), key=rank):
+            seen.add(q["id"]); order.append(q); walk(q["id"])
+        out = [f"{n}. {q['id']} {q.get('title', '')} ({q['queued']})" for n, q in enumerate(order, 1)]
+        return "## Up next (queued, in order)", out or ["- nothing queued"]
+
+    def s_decisions():
+        ok = [d for d in decs if d.get("status") == "accepted" and not d.get("superseded_by")]
+        ok.sort(key=lambda d: (d.get("made", ""), d["id"]), reverse=True)
+        out = [f"- {d['id']} {d.get('title', '')} ({d.get('area') or 'general'}, {(d.get('made') or '?').split(' ')[0]})" for d in ok[:10]]
+        more = f" (newest first; {len(ok) - 10} older in .planner/decisions/)" if len(ok) > 10 else " (newest first)"
+        return "## Recent decisions" + (more if ok else ""), out or ["- none recorded yet (.planner/decisions/)"]
+
+    def s_plan():
+        ms = []
+        md = os.path.join(root, "milestones")
+        for f in sorted(os.listdir(md)) if os.path.isdir(md) else []:
+            if f.endswith(".md"):
+                h, _ = read_doc(os.path.join(md, f))
+                if h and h.get("id"):
+                    ms.append(h)
+        ms.sort(key=lambda m: int(m.get("order", 0) or 0) if str(m.get("order", "0")).isdigit() else 0)
+        out, cur = [], None
+        for m in ms:
+            mine = [h for h, _ in its if h.get("status") not in ("inbox", "later", "dismissed", "merged")
+                    and m["id"] in [x.strip() for x in h.get("links", "").split(",")]]
+            closed = sum(1 for h in mine if h.get("status") in ("done", "verified"))
+            here_ = cur is None and closed < len(mine)
+            cur = m["id"] if here_ else cur
+            out.append(f"- {m['id']} {m.get('name', '')}: {closed}/{len(mine)} closed" + (" (current)" if here_ else ""))
+        planned = sorted((h for h, _ in by("planned")), key=rank)
+        if planned:
+            out.append(f"- Next planned: {planned[0]['id']} {planned[0].get('title', '')}")
+        if (proj or {}).get("plan"):
+            out.append(f"- Full plan page: {proj['plan']}")
+        return "## The plan (milestones, closed / total)", out or ["- no milestones yet"]
+
+    sections = {"progress": s_progress, "waiting": s_waiting, "queue": s_queue, "decisions": s_decisions, "plan": s_plan}
+    order = []
+    for k in [x.strip().lower() for x in (proj or {}).get("read_order", "").split(",")] + ["progress", "waiting", "queue", "decisions", "plan"]:
+        if k in sections and k not in order:
+            order.append(k)
+    for k in order:
+        head, body = sections[k]()
+        L += [head] + body + [""]
+    text = "\n".join(L).rstrip() + "\n"
+    # utf-8 whatever the console's code page: titles hold → and other non-cp1252 characters
+    sys.stdout.flush()
+    sys.stdout.buffer.write(text.encode("utf-8"))
+    sys.stdout.buffer.flush()
     return 0
 
 
```
