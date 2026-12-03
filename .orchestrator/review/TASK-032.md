---
id: TASK-032
branch: item/TASK-032-planning-commands-use-areas
base: main
made: 2026-12-02 08:32
---

## Commits
88197f2 TASK-032: Planning commands use areas

## Stat
 skill/planner/SKILL.md              |   2 +-
 skill/planner/references/tracker.md |  71 +++++++++++--
 skill/planner/scripts/planner.py    | 303 ++++++++++++++++++++++++++++++++++++++++++++++++++------
 3 files changed, 335 insertions(+), 41 deletions(-)

## Diff
````diff
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index 280b584..aa1bf2a 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -131,7 +131,7 @@ Fixes are only written when the user asks (Propose a fix or the chat).
 
 - `scripts/serve_board.py`: page server (Send, Explain, live status, Tracker files) and the event waiter.
 - `scripts/build_round.py`: ROUND data → page.
-- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page), `failure` (a test failure outside your item → inbox), `worktree` (parallel work) and `plan-change` (an approved plan change → milestones, tasks, backlog).
+- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page), `failure` (a test failure outside your item → inbox), `worktree` (parallel work), `plan-change` (an approved plan change → milestones, tasks, backlog; tasks take the feature's area), `plan-feature` (a one-piece feature → planned in its area, `--area`, optionally an open milestone) and `areas-migrate` (once: T0–T6 → closed M1, an area on every item).
 - `assets/round.html`: the one renderer behind every round, explore and plan page.
 - `assets/tracker.html`: the Tracker.
 - `references/rounds.md`: ROUND fields, question types, sketches, plan pages.
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 6c5a25c..95b9eee 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -14,7 +14,9 @@ Contents
 <repo>/.planner/
   project.md        name, plan (address of the plan page)
   planner.html      copy of the Tracker; works from disk in Chrome / Edge (pick the folder)
-  milestones/       M1.md …   id, name, order; "## Done when", "## What gets built"
+  milestones/       M1.md …   id, name, order; "## Done when", "## What gets built". A goal that closes once
+                    (`status: closed`, `closed: <date>`) and never reopens; it holds only big work. IDs are M1, M2 …
+                    milestones/archive/ keeps folded milestones' files (T0–T6): neither the page nor seed reads it
   areas/            bugs.md …  id (a short word), name, order; "## What's in it". Areas never close: every item has one
   items/            BUG-014.md FEAT-018.md TASK-004.md
   decisions/        D-007.md  (T4)
@@ -39,7 +41,7 @@ type: bug                      # bug · feature · task
 title: CRC mismatch after 0x7D 0x5E
 status: inbox                  # inbox → planned → doing → done → verified (or later, dismissed, merged; split: see below)
 area: bugs                     # the area it belongs to (areas/bugs.md): a short word
-links: R2.2, M1                # requirements and milestones
+links: R2.2, M2                # requirements and milestones (open ones: a closed milestone takes no new work)
 priority: high                 # high · medium · low
 effort: S                      # S · M · L (Claude guesses, the user adjusts)
 rank: 3                        # order in the planned column; the user sets it by dragging
@@ -70,17 +72,59 @@ suggest_why: One or two sentences: why these links and this priority.
 
 Always append to `## History` when you change an item: `- YYYY-MM-DD HH:MM <who> <what>`.
 
+Every item has an `area:` (areas never close). Small work links only to its area; big work (a plan change) is
+also linked to a milestone. A milestone file can carry `area:` too: seed gives the tasks it makes that area.
+A closed milestone looks like this (the first build's T0–T6, folded by `areas-migrate`):
+
+```
+---
+id: M1
+name: First build
+order: 0
+status: closed
+closed: 2026-12-02
+folded: T0, T1, T2, T3, T4, T5, T6
+---
+## Done when
+- The first build's 7 parts, T0–T6, were built and verified (each one's own lines are below)
+
+## What it held
+...
+### T0 Files + the roadmap
+Done when:
+- ...
+What got built:
+- ...
+```
+
 ## 3. Setting up a project
 
 ```
 py <skill>/scripts/planner.py init --repo . --name "Project" [--milestones ms.json]
-py <skill>/scripts/planner.py seed --repo .      # milestones' builds -> planned, TODO/FIXME -> inbox
+py <skill>/scripts/planner.py seed --repo .      # open milestones' builds -> planned, TODO/FIXME -> inbox (each with an area)
 py <skill>/scripts/planner.py hook --repo .      # hooks in .claude/settings.local.json: session start, plus each open permission prompt shown on the page (PermissionRequest adds it by its tool call, only that call's PostToolUse / PermissionDenied removes it, a new session clears them; Notification is the fallback for older Claude Code), plus the usage status line
 ```
 
 `ms.json` is `[{"id": "M1", "name": "…", "done": ["…"], "builds": ["…"]}]`, usually taken
 from the approved plan page's milestones. Add `plan: /<plan page>.html` to `project.md`
 (and `pages:` / `feedback:` if the round pages don't live in `.planner/rounds` and `.planner/feedback`).
+Seed skips closed milestones and gives every item it makes an area: the milestone's `area:`, else `other`.
+
+**Moving an older project to areas and M IDs** (FEAT-016, once): with `areas/*.md` in place, run
+
+```
+py <skill>/scripts/planner.py areas-migrate --repo . --dry-run   # prints what it would do, writes nothing
+py <skill>/scripts/planner.py areas-migrate --repo .
+```
+
+It folds the milestones `T0`, `T1`, … into one closed `M1 First build` (their names, Done when and What gets built
+kept inside it, as above) and moves their files to `milestones/archive/`. On items, `links:` / `suggest_links:`
+`T*` become `M1` (on open work they're dropped instead: the closed milestone would reopen, and its area holds it); on
+open (`proposed`) plan changes `links:` too, with a note when a diff still targets a folded file. Every item without
+`area:` gets one: triage's `suggest_area`; else from the T milestone it linked to (T1 triage, T2 branches, T3 bugs,
+T5 features, T0 / T4 / T6 other), then the one triage suggested; else from its title; a bug with nothing else goes to
+bugs; else other. Each changed item gets a history line. Safe to rerun ("nothing to do: already moved"). Options:
+`--fold <regex>` (default `^T\d+$`), `--into M1`, `--name "First build"`.
 
 The hook also sets the project's `statusLine` to `planner.py usage`. Claude Code hands a status line
 the usage after each reply (`rate_limits`: the 5-hour and weekly `used_percentage` and `resets_at`,
@@ -112,7 +156,8 @@ order `read_order:` in `project.md` gives (a comma list of the keys; default
 - `queue`: Up next, in order (the `queued: after …` chains);
 - `decisions`: the 10 newest accepted decisions from `decisions/*.md`, as `D-xxx title (area, date)`,
   leaving out superseded ones;
-- `plan`: each milestone with its closed / total count, and the next planned task.
+- `plan`: the open milestone(s) with closed / total (the first with open work is `(current)`), the closed ones
+  on one line, then each area with its open items (inbox, planned, doing, in review), and the next planned task.
 
 The user sets the order on the Plan tab ("What a new Claude session reads first": drag the
 sections; Reset goes back to the default). Read the sections before answering "where are we":
@@ -167,8 +212,8 @@ project's shape: built in the first long discovery, and after that it only chang
 - **Propose the plan** gets a short **plan page**: the plan made from all the answers, showing exactly what will be
   written. Its choices are **Approve the plan** (applied at once) and **Change something** (a note, then a revised
   plan page). There's no second stop on the Plan tab: that tab is the record of what changed.
-- **A small feature** (one piece of work) needs **no plan change**: approving its plan plans the feature, linked to
-  (and counted in) an existing milestone, with its build lines as its own checklist. The milestone files aren't touched.
+- **A small feature** (one piece of work) needs **no plan change**: approving its plan plans the feature in its
+  **area** (optionally also counted in an open milestone), with its build lines as its own checklist. The milestone files aren't touched.
 - **A big feature** (it splits into tasks) **or a new milestone** changes the plan: a **plan change**, a diff of the
   milestone files, applied when the plan is approved and kept in the change log on the Plan tab.
 
@@ -193,10 +238,10 @@ project's shape: built in the first long discovery, and after that it only chang
    (`questions: []`), and it carries `thePlan`, which the page shows in the "What next?" card and sends back:
    exactly what you'll write when the user approves it, from all the answers:
    ```js
-   thePlan: { lines: ["FEAT-015 becomes planned in T5 (counted there), as one piece",
+   thePlan: { lines: ["FEAT-015 becomes planned in the features area, as one piece",
                       "Its checklist: ☐ small features skip the plan change ☐ the round shows what accepting does"] }
    // a split or a new milestone also shows the milestone diff:
-   thePlan: { lines: ["FEAT-015 splits into 3 planned tasks in T5: …"], diff: "--- a/milestones/T5.md\n+++ b/milestones/T5.md\n@@ …\n+- …" }
+   thePlan: { lines: ["FEAT-015 splits into 3 planned tasks in M3: …"], diff: "--- a/milestones/M3.md\n+++ b/milestones/M3.md\n@@ …\n+- …" }
    nextOptions: [["approve", "Approve the plan", "Applied at once."], ["change", "Change something", "Say what in the note; I make a revised plan page."]],
    missed: "What would you change?"
    ```
@@ -205,9 +250,11 @@ project's shape: built in the first long discovery, and after that it only chang
    (the sent text repeats it under `## The plan (as shown on the page)`). `CHANGE SOMETHING`, or nothing picked,
    means a revised plan page from the note (or ask in the item's chat if there's no note). On approve:
    - **One piece, an existing milestone** (no split, no new milestone): run
-     `py <skill>/scripts/planner.py plan-feature --repo . --item <ID> --milestone T5 --build "…" [--build "…"] --round <plan page id>`.
-     It plans the feature (status `planned`, a rank, the milestone in `links:`, the build lines as its
-     `## What gets built` checklist, the triage suggestions cleared) and touches no milestone file. Use exactly the
+     `py <skill>/scripts/planner.py plan-feature --repo . --item <ID> --area bugs [--milestone M2] --build "…" [--build "…"] --round <plan page id>`.
+     It plans the feature (status `planned`, a rank, `area:`, the milestone in `links:` if given, the build lines as its
+     `## What gets built` checklist, the triage suggestions cleared) and touches no milestone file. Small work needs
+     only `--area` (an `areas/*.md` id); without it the item keeps its area, or takes triage's `suggest_area`. A closed
+     milestone is refused. Use exactly the
      lines the plan page showed. Ideas for later become
      `later` features (`related: <ID>`) as below. No plan change, nothing on the Plan tab.
    - **A split, or a new milestone:** write the plan change below with `status: approved` (Approve the plan was
@@ -263,6 +310,8 @@ project's shape: built in the first long discovery, and after that it only chang
    - **`split: no`** (one piece, the default): **no task**. The **feature** leaves Triage as the work itself:
      `status: planned` with a rank, the milestone in `links:`, and the build lines the change added copied into it
      as a `## What gets built` checklist. The user starts, reviews and verifies the feature like any other item.
+   - every item it makes gets the feature's `area:` (else the plan change's own `area:` header, else the feature's
+     `suggest_area`); a feature with no area gets it too;
    - **`split: yes`**: one **planned task** per "What gets built" line the change added, linked to that milestone, with
      `part_of: <feature>` and a `## What it is` from the line and `## Why` (same keys as `seed`, so seeding never repeats
      them). The feature gets `tasks:` and **`status: split`**: it's only their heading. The page shows it once, above its
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index d740bb8..2bdcf4b 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -11,6 +11,8 @@
   py planner.py log-round --repo PATH --feedback .planner/feedback/<board>-<time>.md   answers -> decisions
   py planner.py usage --repo PATH     the status line: saves rate_limits and the context % to .planner/status/usage.json
   py planner.py plan-change --repo PATH --apply PC-001   approved plan change -> milestones, tasks, backlog
+  py planner.py plan-feature --repo PATH --item FEAT-020 --area bugs [--milestone M2]   a one-piece feature, planned
+  py planner.py areas-migrate --repo PATH [--dry-run]   one-off: T0..T6 -> closed M1, an area on every item
 
 Creates (never overwrites existing files):
 
@@ -18,7 +20,8 @@ Creates (never overwrites existing files):
     project.md          name of the project
     planner.html        the Tracker page; open it in Chrome / Edge and pick
                         this folder to use it without any server
-    milestones/         one file per milestone (M1.md …), Markdown with a header
+    milestones/         one file per milestone (M1.md …), Markdown with a header; a closed one has status: closed
+    areas/              one file per area (bugs.md …): areas never close, every item names one (area: bugs)
     items/              one file per bug / feature / task (BUG-014.md …)
     decisions/          one file per decision (T4)
     queue/  status/  events/   requests to Claude and Claude's live status
@@ -161,15 +164,18 @@ def seed(args):
     now = datetime.now()
     stamp = now.strftime("%Y-%m-%d %H:%M")
     made = []
+    known = areas_of(root)   # FEAT-016: every item has an area: the milestone's `area:`, else `other`
+    fallback = "other" if "other" in known else ""
 
-    def make(kind, title, status, links, source, key, body=""):
+    def make(kind, title, status, links, source, key, body="", area=""):
         nonlocal planned
         if key in existing:
             return
         pre = PREFIX[kind]
         used[pre] = used.get(pre, 0) + 1
         iid = f"{pre}-{used[pre]:03d}"
-        h = {"id": iid, "type": kind, "title": " ".join(title.split())[:200], "status": status, "links": links,
+        area = area if area and (not known or area in known) else fallback
+        h = {"id": iid, "type": kind, "title": " ".join(title.split())[:200], "status": status, "area": area, "links": links,
              "source": source, "created": now.strftime("%Y-%m-%d"), "seed": key}
         if status == "planned":
             planned += 1
@@ -183,13 +189,13 @@ def seed(args):
         ms_dir = os.path.join(root, "milestones")
         ms = []
         for f in os.listdir(ms_dir):
-            if f.endswith(".md"):
+            if f.endswith(".md") and os.path.isfile(os.path.join(ms_dir, f)):   # not milestones/archive/
                 h, body = read_doc(os.path.join(ms_dir, f))
-                if h and h.get("id"):
+                if h and h.get("id") and not closed_ms(h):   # FEAT-016: a closed milestone takes no new work
                     ms.append((int(h.get("order", 0) or 0), h, body))
         for _, h, body in sorted(ms, key=lambda x: x[0]):
             for b in bullets(body, "What gets built"):
-                make("task", b, "planned", h["id"], "plan", f"plan:{h['id']}:{b}")
+                make("task", b, "planned", h["id"], "plan", f"plan:{h['id']}:{b}", area=h.get("area", ""))
     if not args.no_todos:
         for rel in repo_files(repo):
             if rel.startswith(".planner/") or os.path.splitext(rel)[1].lower() not in CODE_EXT:
@@ -321,24 +327,73 @@ def retype(args):
     return 0
 
 
+def split_list(v):
+    return [x.strip() for x in str(v or "").split(",") if x.strip()]
+
+
+def read_headers(root, sub):
+    """[header] of the .md files directly in .planner/<sub> (not its subfolders), by order then id."""
+    d = os.path.join(root, sub)
+    out = []
+    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
+        p = os.path.join(d, f)
+        if f.endswith(".md") and os.path.isfile(p):
+            h, _ = read_doc(p)
+            if h and h.get("id"):
+                out.append(h)
+    num = lambda v: int(v) if str(v or "").lstrip("-").isdigit() else 0
+    return sorted(out, key=lambda h: (num(h.get("order")), h["id"]))
+
+
+def areas_of(root):
+    """FEAT-016: the area ids (areas/*.md), in order. Empty when the project has no areas yet."""
+    return [h["id"] for h in read_headers(root, "areas")]
+
+
+def closed_ms(h):
+    """FEAT-016: a milestone closes once (`status: closed`) and never reopens."""
+    return (h.get("status") or "").strip().lower() in ("closed", "done")
+
+
+def check_area(root, area):
+    known = areas_of(root)
+    if known and area not in known:
+        sys.exit(f"no area {area} (areas: {', '.join(known)})")
+
+
 def plan_feature(args):
     """BUG-023: a one-piece feature whose plan page you approved (after its discovery rounds): planned straight away, linked to
     (and counted in) its milestone, with the round's build lines as its `## What gets built` checklist. No milestone
-    edit and no plan change: those are for a feature that splits into tasks, or a new milestone. Safe to rerun."""
+    edit and no plan change: those are for a feature that splits into tasks, or a new milestone. Safe to rerun.
+    FEAT-016: small work links to an area (`--area`, written as `area:`) and needs no milestone; a closed milestone
+    takes no new work."""
     repo = os.path.abspath(args.repo)
     root = os.path.join(repo, ".planner")
     fp = os.path.join(root, "items", f"{args.item}.md")
     if not os.path.isfile(fp):
         sys.exit(f"no item {args.item}")
-    if not os.path.isfile(os.path.join(root, "milestones", f"{args.milestone}.md")):
-        sys.exit(f"no milestone {args.milestone}")
+    if not args.milestone and not args.area:
+        sys.exit("give --area (small work) or --milestone (or both)")
+    if args.milestone:
+        mp = os.path.join(root, "milestones", f"{args.milestone}.md")
+        if not os.path.isfile(mp):
+            sys.exit(f"no milestone {args.milestone}")
+        if closed_ms(read_doc(mp)[0] or {}):
+            sys.exit(f"{args.milestone} is closed: link the work to an area (--area) or an open milestone")
+    if args.area:
+        check_area(root, args.area)
     fh, _ = read_doc(fp)
     with open(fp, encoding="utf-8") as f:
         ft = f.read()
     before = ft
     stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
-    links = ", ".join(dict.fromkeys([l.strip() for l in (fh.get("links") or "").split(",") if l.strip()] + [args.milestone]))
-    ft = set_field(ft, "links", links)
+    # the area: the one given, else the one it has, else triage's suggestion (it leaves triage now)
+    area = args.area or fh.get("area") or (fh.get("suggest_area") if fh.get("suggest_area") in (areas_of(root) or [fh.get("suggest_area")]) else "")
+    if area and area != fh.get("area"):
+        ft = set_field(ft, "area", area)
+    links = ", ".join(dict.fromkeys(split_list(fh.get("links")) + ([args.milestone] if args.milestone else [])))
+    if links:
+        ft = set_field(ft, "links", links)
     if fh.get("status") in ("inbox", "later"):
         ft = set_field(ft, "status", "planned")
         if "rank" not in fh:
@@ -358,7 +413,8 @@ def plan_feature(args):
         ft = ft.replace("\n## History", "\n" + block + "## History", 1) if "\n## History" in ft else ft.rstrip("\n") + "\n\n" + block
     if ft != before:
         ft = add_history(ft, f"{stamp} planned through {('round ' + args.round) if args.round else 'its discovery round'} (you approved the plan): "
-                             f"links {links}" + (f", {len(lines)} build line(s) as its checklist" if lines else "") + "; no milestone change")
+                             + ", ".join(filter(None, [f"area {area}" if area else "", f"links {links}" if links else ""]))
+                             + (f", {len(lines)} build line(s) as its checklist" if lines else "") + "; no milestone change")
         with open(fp, "w", encoding="utf-8", newline="\n") as f:
             f.write(ft)
         print(f"  updated  {fp}")
@@ -397,6 +453,10 @@ def plan_change(args):
     stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
     feature = pc_h.get("item", "")
     split = (pc_h.get("split") or "no").strip().lower() in ("yes", "true", "1")
+    # FEAT-016: what it makes goes in the feature's area (else the plan change's `area:`, else triage's suggestion)
+    fh0 = read_doc(os.path.join(root, "items", f"{feature}.md"))[0] if feature and os.path.isfile(os.path.join(root, "items", f"{feature}.md")) else None
+    known = areas_of(root)
+    area = next((a for a in [(fh0 or {}).get("area"), pc_h.get("area"), (fh0 or {}).get("suggest_area")] if a and (not known or a in known)), "")
 
     # 1. the milestone diff, unless it's already in
     if diff.strip():
@@ -453,7 +513,7 @@ def plan_change(args):
         pre = PREFIX[kind]
         used[pre] = used.get(pre, 0) + 1
         iid = f"{pre}-{used[pre]:03d}"
-        h = {"id": iid, "type": kind, "title": " ".join(title.split())[:200], "status": status, "links": links}
+        h = {"id": iid, "type": kind, "title": " ".join(title.split())[:200], "status": status, "area": area, "links": links}
         if status == "planned":
             planned += 1
             h["rank"] = planned
@@ -483,6 +543,8 @@ def plan_change(args):
             mss = sorted({ms for ms, _ in added}) or sorted({re.match(r"milestones/([^.]+)", p).group(1) for p in re.findall(r"^\+\+\+ b/(milestones/\S+)", diff, re.M)})
             links = ", ".join(dict.fromkeys([l.strip() for l in (fh.get("links") or "").split(",") if l.strip()] + mss))
             before = ft
+            if area and not fh.get("area"):
+                ft = set_field(ft, "area", area)
             if links:
                 ft = set_field(ft, "links", links)
             if tasks:
@@ -499,7 +561,7 @@ def plan_change(args):
                 block = f"## What gets built\nFrom {pid}:\n" + "".join(f"- [ ] {line}\n" for _, line in added) + "\n"
                 ft = ft.replace("\n## History", "\n" + block + "## History", 1) if "\n## History" in ft else ft.rstrip("\n") + "\n\n" + block
             if ft != before:
-                ft = add_history(ft, f"{stamp} {'split into tasks' if split and tasks else 'planned'} through {pid} (you approved it): " + ", ".join(filter(None, [f"links {links}" if links else "", f"{len(added)} build line(s) as its checklist" if added and not (split and tasks) else "", f"tasks {', '.join(tasks)}" if tasks else "", f"later {', '.join(later)}" if later else ""])))
+                ft = add_history(ft, f"{stamp} {'split into tasks' if split and tasks else 'planned'} through {pid} (you approved it): " + ", ".join(filter(None, [f"area {area}" if area and not fh.get("area") else "", f"links {links}" if links else "", f"{len(added)} build line(s) as its checklist" if added and not (split and tasks) else "", f"tasks {', '.join(tasks)}" if tasks else "", f"later {', '.join(later)}" if later else ""])))
                 with open(fp, "w", encoding="utf-8", newline="\n") as f:
                     f.write(ft)
                 print(f"  updated  {fp}")
@@ -520,7 +582,169 @@ def plan_change(args):
         log = re.sub(rf"^(- .*· {re.escape(pid)} ·.*)$", lambda mm: mm.group(1) + " → " + ", ".join(tasks + later), log, count=1, flags=re.M)
     with open(cl, "w", encoding="utf-8", newline="\n") as f:
         f.write(log)
-    print(f"\n{pid}: {len(tasks)} task(s) {', '.join(tasks) or '-'}; backlog {', '.join(later) or '-'}; feature {feature or '-'}")
+    print(f"\n{pid}: {len(tasks)} task(s) {', '.join(tasks) or '-'}; backlog {', '.join(later) or '-'}; feature {feature or '-'}; area {area or '-'}")
+
+
+# ---------- areas-migrate: the first build's T0–T6 become one closed milestone M1, every item gets an area ----------
+# FEAT-016 (D-086, D-100): T0–T6 fold into M1 "First build" (closed, their names and lines kept inside it); their files
+# move to milestones/archive/, which neither the page nor seed reads. The area an item gets, first match wins: the
+# one it has; triage's suggest_area; the T milestone in links:, then in suggest_links: (MIGRATE_AREA); its title
+# (AREA_GUESS); a bug -> bugs; else other. Areas the project doesn't have are skipped.
+MIGRATE_AREA = {"T0": "other", "T1": "triage", "T2": "branches", "T3": "bugs", "T4": "other", "T5": "features", "T6": "other"}
+AREA_GUESS = [
+    ("features", r"discover|plan page|plan change|propose the plan|backlog|\bsplit"),
+    ("bugs", r"investigat|propose a fix|evidence|verif|test failure|failing test|dropped log"),
+    ("triage", r"triage|inbox|needs you|quick.add"),
+    ("branches", r"branch|worktree|\bmerge|\bqueue|up next|\bstart|\bstop\b|parallel|cancel"),
+]
+
+
+def migrate_area(h, known):
+    """(area, why) for an item with no area: (see above)."""
+    ok = lambda a: a in known
+    if ok(h.get("suggest_area", "")):
+        return h["suggest_area"], "triage's suggestion"
+    for field in ("links", "suggest_links"):
+        for l in split_list(h.get(field)):
+            if ok(MIGRATE_AREA.get(l, "")):
+                return MIGRATE_AREA[l], f"it was in {l}" if field == "links" else f"triage suggested {l}"
+    title = (h.get("title") or "").lower()
+    for a, rx in AREA_GUESS:
+        if ok(a) and re.search(rx, title):
+            return a, "from its title"
+    if h.get("type") == "bug" and ok("bugs"):
+        return "bugs", "a bug"
+    return ("other" if ok("other") else known[-1]), "nothing more specific"
+
+
+def with_history(text, line):
+    if not re.search(r"^## History\s*$", text, re.M):
+        text = text.rstrip("\n") + "\n\n## History\n"
+    return add_history(text, line)
+
+
+def areas_migrate(args):
+    """FEAT-016: a one-off move to areas and M IDs. Folds the T milestones (ids matching --fold) into one closed
+    milestone (--into M1, --name "First build") that keeps their names and lines, moves their files to
+    milestones/archive/, rewrites links: / suggest_links: T0..T6 -> M1 on items and open plan changes, and gives every
+    item with no area: one (a history line on each item changed). --dry-run prints what it would do. Safe to rerun."""
+    try:
+        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # like log-round: → and – in the lines
+    except Exception:
+        pass
+    repo = os.path.abspath(args.repo)
+    root = os.path.join(repo, ".planner")
+    md, arch =os.path.join(root, "milestones"), os.path.join(root, "milestones", "archive")
+    if not os.path.isdir(md):
+        sys.exit(f"no {md}")
+    known = areas_of(root)
+    if not known:
+        sys.exit("no areas yet (.planner/areas/*.md): add the area files first")
+    dry, into = args.dry_run, args.into
+    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
+    rx = re.compile(args.fold)
+    did = []
+
+    def act(what, path=None, text=None):
+        did.append(what)
+        print(("  would " if dry else "  ") + what)
+        if path and text is not None and not dry:
+            with open(path, "w", encoding="utf-8", newline="\n") as f:
+                f.write(text)
+
+    # 1. the milestones being folded: still in milestones/ (live) or already archived by an earlier run
+    src, live = {}, []
+    for d in (arch, md):
+        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
+            p = os.path.join(d, f)
+            if f.endswith(".md") and os.path.isfile(p):
+                h, body = read_doc(p)
+                if h and h.get("id") and rx.match(h["id"]) and h["id"] != into:
+                    src[h["id"]] = (h, body)
+                    if d == md:
+                        live.append((h["id"], p))
+    target = os.path.join(md, f"{into}.md")
+    th, tbody = read_doc(target) if os.path.isfile(target) else (None, "")
+    if th is not None and not (th or {}).get("folded") and src:
+        sys.exit(f"{into} already exists and isn't a fold of {', '.join(src)}: pick another --into")
+    num = lambda v: int(v) if str(v or "").lstrip("-").isdigit() else 0
+    order = sorted(src, key=lambda i: (num(src[i][0].get("order")), i))
+    fold = set(order) | set(split_list((th or {}).get("folded")))
+    if order:
+        span = order[0] if len(order) == 1 else f"{order[0]}–{order[-1]}"
+        mh = {"id": into, "name": (th or {}).get("name") or args.name,
+              "order": (th or {}).get("order") or str(min(num(src[i][0].get("order")) for i in order)),
+              "status": "closed", "closed": (th or {}).get("closed") or stamp[:10], "folded": ", ".join(order)}
+        body = (f"## Done when\n- The first build's {len(order)} parts, {span}, were built and verified (each one's own lines are below)\n\n"
+                f"## What it held\n{span} folded into this one closed milestone when areas came in (FEAT-016). It never reopens:\n"
+                f"new small work goes to an area, big work to a new milestone. Their files are kept in milestones/archive/.\n")
+        for i in order:
+            h, b = src[i]
+            body += f"\n### {i} {h.get('name', '')}\n"
+            for head, label in (("Done when", "Done when"), ("What gets built", "What got built")):
+                lines = bullets(b, head)
+                if lines:
+                    body += f"{label}:\n" + "".join(f"- {l}\n" for l in lines)
+        text = header(mh, body)
+        if th is None or open(target, encoding="utf-8").read() != text:
+            act(f"{'write' if th is None else 'update'} milestones/{into}.md ({mh['name']}, closed, holding {span})", target, text)
+    for i, p in live:
+        act(f"move milestones/{i}.md -> milestones/archive/{i}.md")
+        if not dry:
+            os.makedirs(arch, exist_ok=True)
+            os.replace(p, os.path.join(arch, f"{i}.md"))
+
+    swap = lambda v: ", ".join(dict.fromkeys(into if l in fold else l for l in split_list(v)))
+
+    # 2. items: links T* -> M1, and an area for each item without one
+    tally = {}
+    for f in sorted(os.listdir(os.path.join(root, "items"))):
+        p = os.path.join(root, "items", f)
+        if not f.endswith(".md") or not os.path.isfile(p):
+            continue
+        h, _ = read_doc(p)
+        if not h or not h.get("id"):
+            continue
+        with open(p, encoding="utf-8") as fh:
+            text = fh.read()
+        changes = []
+        # open work doesn't join the closed milestone (it would reopen it): its area holds it instead
+        still_open = h.get("status") not in ("done", "verified", "dismissed", "merged")
+        for k in ("links", "suggest_links"):
+            if h.get(k) and swap(h[k]) != ", ".join(split_list(h[k])):
+                new = ", ".join(l for l in split_list(h[k]) if l not in fold) if still_open else swap(h[k])
+                text = set_field(text, k, new) if new else drop_field(text, k)
+                changes.append(f"{k} {h[k]} → {new or f'none ({into} is closed; its area holds it)'}")
+        if not h.get("area"):
+            a, why = migrate_area(h, known)
+            text = set_field(text, "area", a)
+            changes.append(f"area → {a} ({why})")
+            tally[a] = tally.get(a, 0) + 1
+        if changes:
+            act(f"{h['id']}: " + "; ".join(changes), p,
+                with_history(text, f"{stamp} Claude moved it to areas and M IDs (areas-migrate): " + "; ".join(changes)))
+
+    # 3. open plan changes: their links; a diff of a folded milestone no longer applies
+    pcd = os.path.join(root, "plan-changes")
+    for f in sorted(os.listdir(pcd)) if os.path.isdir(pcd) else []:
+        p = os.path.join(pcd, f)
+        if not re.match(r"^PC-\d+\.md$", f):
+            continue
+        h, body = read_doc(p)
+        if not h or h.get("status") != "proposed":
+            continue
+        with open(p, encoding="utf-8") as fh:
+            text = fh.read()
+        if h.get("links") and swap(h["links"]) != ", ".join(split_list(h["links"])):
+            act(f"{h.get('id', f)}: links {h['links']} → {swap(h['links'])}", p,
+                with_history(set_field(text, "links", swap(h["links"])), f"{stamp} links {h['links']} → {swap(h['links'])} (areas-migrate)"))
+        stale = sorted({m for m in re.findall(r"milestones/([^/\s]+)\.md", body) if m in fold})
+        if stale:
+            print(f"  note: {h.get('id', f)} (proposed) changes {', '.join('milestones/' + m + '.md' for m in stale)}, now folded into {into}: redo its diff against an open milestone or plan it into an area")
+    if tally:
+        print("  areas given: " + ", ".join(f"{a} {n}" for a, n in sorted(tally.items(), key=lambda x: known.index(x[0]) if x[0] in known else 99)))
+    print(("\ndry run: nothing written; " if dry else "\n") + (f"{len(did)} change(s)" if did else "nothing to do: already moved"))
+    return 0
 
 
 # ---------- session start: what a new Claude session should know ----------
@@ -767,29 +991,42 @@ def session_start(args):
         return "## Recent decisions" + (more if ok else ""), out or ["- none recorded yet (.planner/decisions/)"]
 
     def s_plan():
-        ms = []
-        md = os.path.join(root, "milestones")
-        for f in sorted(os.listdir(md)) if os.path.isdir(md) else []:
-            if f.endswith(".md"):
-                h, _ = read_doc(os.path.join(md, f))
-                if h and h.get("id"):
-                    ms.append(h)
-        ms.sort(key=lambda m: int(m.get("order", 0) or 0) if str(m.get("order", "0")).isdigit() else 0)
+        """FEAT-016: the open milestone(s) with closed / total, closed ones on one line, then the areas (which never
+        close) with their open work."""
+        ms = read_headers(root, "milestones")
         out, cur = [], None
         ids = {h.get("id") for h, _ in its}
-        for m in ms:   # BUG-018: a feature split into tasks is their heading: its tasks count, not the feature
-            mine = [h for h, _ in its if h.get("status") not in ("inbox", "later", "dismissed", "merged", "split")
-                    and not heading(h, ids) and m["id"] in [x.strip() for x in h.get("links", "").split(",")]]
+        work = [h for h, _ in its if not heading(h, ids)]   # BUG-018: a feature split into tasks is their heading: its tasks count
+        for m in [m for m in ms if not closed_ms(m)]:
+            mine = [h for h in work if h.get("status") not in ("inbox", "later", "dismissed", "merged", "split")
+                    and m["id"] in split_list(h.get("links"))]
             closed = sum(1 for h in mine if h.get("status") in ("done", "verified"))
             here_ = cur is None and closed < len(mine)
             cur = m["id"] if here_ else cur
             out.append(f"- {m['id']} {m.get('name', '')}: {closed}/{len(mine)} closed" + (" (current)" if here_ else ""))
+        shut = [m for m in ms if closed_ms(m)]
+        if shut:
+            out.append("- Closed: " + ", ".join(f"{m['id']} {m.get('name', '')}".strip() + (f" ({split_list(m['folded'])[0]}–{split_list(m['folded'])[-1]})" if len(split_list(m.get("folded"))) > 1 else "") for m in shut))
+        if not ms:
+            out.append("- no milestones yet")
+        areas = read_headers(root, "areas")
+        if areas:
+            out.append("- Areas (they never close; open = inbox, planned, doing, in review):")
+            for a in areas:
+                mine = [h for h in work if h.get("area") == a["id"] and h.get("status") in ("inbox", "planned", "doing", "done")]
+                kinds = [f"{sum(1 for h in mine if h.get('status') == s)} {w}" for s, w in
+                         (("doing", "doing"), ("done", "in review"), ("planned", "planned"), ("inbox", "inbox"))
+                         if any(h.get("status") == s for h in mine)]
+                out.append(f"  - {a['id']} {a.get('name', '')}: {len(mine)} open" + (f" ({', '.join(kinds)})" if kinds else ""))
+            none = [h for h in work if not h.get("area") and h.get("status") not in ("dismissed", "merged")]
+            if none:
+                out.append(f"  - no area yet: {len(none)} item(s)" + (" (run `planner.py areas-migrate`)" if len(none) > 3 else f" ({', '.join(h['id'] for h in none)})"))
         planned = sorted((h for h, _ in by("planned")), key=rank)
         if planned:
             out.append(f"- Next planned: {planned[0]['id']} {planned[0].get('title', '')}")
         if (proj or {}).get("plan"):
             out.append(f"- Full plan page: {proj['plan']}")
-        return "## The plan (milestones, closed / total)", out or ["- no milestones yet"]
+        return "## The plan (open milestones closed / total, then the areas)", out
 
     sections = {"progress": s_progress, "waiting": s_waiting, "queue": s_queue, "decisions": s_decisions, "plan": s_plan}
     order = []
@@ -1545,9 +1782,16 @@ def main():
     pf = sub.add_parser("plan-feature", help="a one-piece feature's plan page was approved: plan it now (no milestone edit, no plan change)")
     pf.add_argument("--repo", default=".")
     pf.add_argument("--item", required=True)
-    pf.add_argument("--milestone", required=True, help="the milestone it's linked to and counted in")
+    pf.add_argument("--milestone", help="the milestone it's linked to and counted in (big work; optional with --area)")
+    pf.add_argument("--area", help="the area it belongs to (areas/<area>.md): small work needs no milestone")
     pf.add_argument("--build", action="append", help="a line of its 'What gets built' checklist (repeatable)")
     pf.add_argument("--round", help="the plan page it came from, for the history line")
+    am = sub.add_parser("areas-migrate", help="one-off: T0..T6 -> one closed milestone M1 (files to milestones/archive/), links -> M1, an area on every item")
+    am.add_argument("--repo", default=".")
+    am.add_argument("--dry-run", action="store_true", help="print what it would do, write nothing")
+    am.add_argument("--fold", default=r"^T\d+$", help="regex of the milestone ids to fold (default: T0, T1, …)")
+    am.add_argument("--into", default="M1", help="the closed milestone they become (default M1)")
+    am.add_argument("--name", default="First build", help="its name (default 'First build')")
     lr = sub.add_parser("log-round", help="a sent round's answers -> accepted decisions (safe to rerun)")
     lr.add_argument("--repo", required=True)
     lr.add_argument("--feedback", required=True, nargs="+", help="the round's feedback .md file(s)")
@@ -1558,7 +1802,8 @@ def main():
     if not os.path.isfile(PAGE):
         sys.exit(f"missing {PAGE}")
     return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review, "failure": failure, "worktree": worktree,
-            "attention": attention, "decide": decide, "log-round": log_round_cmd, "usage": usage, "plan-change": plan_change, "plan-feature": plan_feature, "retype": retype}[args.cmd](args)
+            "attention": attention, "decide": decide, "log-round": log_round_cmd, "usage": usage, "plan-change": plan_change, "plan-feature": plan_feature, "retype": retype,
+            "areas-migrate": areas_migrate}[args.cmd](args)
 
 
 if __name__ == "__main__":
````
