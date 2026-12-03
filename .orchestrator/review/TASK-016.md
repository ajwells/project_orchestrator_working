---
id: TASK-016
branch: item/TASK-016-decision-files-round-answers-l
base: main
made: 2026-11-30 22:46
---

## Commits
ee10cb1 TASK-016: decision files (decide), round answers logged as decisions (log-round, on send)
24c01a5 Merge main into TASK-016 (keep attention + decide/log-round)
ee0c057 TASK-016: work in progress (decide, log-round, auto logging on send) before the session limit

## Stat
 skill/planner/SKILL.md               |   2 +
 skill/planner/references/tracker.md  |  33 ++++++
 skill/planner/scripts/planner.py     | 335 ++++++++++++++++++++++++++++++++++++++++++++++++++++++-
 skill/planner/scripts/serve_board.py |  26 ++++-
 4 files changed, 393 insertions(+), 3 deletions(-)

## Diff
````diff
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index e82ec21..545e880 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -81,6 +81,8 @@ thinking" panel; report what you're doing so it isn't a black box:
 py <skill>/scripts/serve_board.py status --out .planner/feedback --board <board> --message "Read your answers: …"
 ```
 
+With `--planner`, the server has already logged each answer as a decision in `.planner/decisions/` (the event's `decisions` list; otherwise run `planner.py log-round`, see `references/tracker.md`).
+
 Then do what the user chose:
 - **Keep asking** → next round: playback of this round's answers, the questions that
   matter most now, plus anything skipped or unconfirmed.
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 37cbcb8..845cf0e 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -238,6 +238,39 @@ report again at least that often during long work.
 
 Each item should also have a short `## What it is` section (two or three sentences in the user's terms); add one when you create or seed an item. The roadmap's ▸ More shows it.
 
+### Decisions
+
+One file per decision in `decisions/D-NNN.md` (three-digit IDs, next free number): a header with
+`id`, `title` (one line: what was decided), `area` (short: protocol, ui, build, planning, tracker,
+testing …), `status` (`accepted` | `proposed` | `rejected` | `superseded`), `source`
+(`round:<board>#<n>` | `claude` | `you`), `made`, and optionally `supersedes`, `superseded_by` and
+`kind: lesson`; then `## Decision`, `## Why`, `## Alternatives` and `## History`. The user's
+decisions are `accepted` right away; your own calls and lessons start as `proposed`, `source: claude`.
+
+Write one with:
+
+```
+py <skill>/scripts/planner.py decide --repo . --title "<one line>" --area <area> --why "<reason>" \
+   --decision "<a sentence or two>" --alternative "<not chosen>" --alternative "<…>" \
+   [--status proposed --source claude] [--kind lesson] [--supersedes D-004]
+```
+
+It prints the new ID. With `--supersedes D-004`, the old file gets `superseded_by`,
+`status: superseded` and a History line. Never edit an old decision's text to change it: supersede it.
+
+**Round answers are logged for you.** When a round is sent to a server started with `--planner`, each
+answered question becomes an accepted decision (`source: round:<board>#<n>`; the card's other
+choices are its alternatives, the answer and note are quoted under Why), and the event lists the new
+IDs under `decisions`. Skipped questions and playback checks aren't logged, except a playback item
+marked WRONG with an "actually:" correction. Without the server (or for older rounds), run it yourself:
+
+```
+py <skill>/scripts/planner.py log-round --repo . --feedback .planner/feedback/<board>-<time>.md [...]
+```
+
+It's safe to rerun: a round file already logged, or the same answer sent again, adds nothing. A
+changed answer to the same question supersedes the earlier decision.
+
 ## 6. Rules
 
 - The user makes every call. Claude proposes (triage, done, evidence, reorders); the user accepts.
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index dff9dc5..b8f8e63 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -5,6 +5,8 @@
   py planner.py seed --repo PATH      milestones -> planned tasks, TODO / FIXME -> inbox (safe to rerun)
   py planner.py session-start --repo PATH   what a new Claude session should know (used by the hook)
   py planner.py hook --repo PATH      install that as a SessionStart hook in <repo>/.claude/settings.local.json
+  py planner.py decide --repo PATH --title "..." [--area A --why W --alternative X --supersedes D-004]
+  py planner.py log-round --repo PATH --feedback .planner/feedback/<board>-<time>.md   answers -> decisions
 
 Creates (never overwrites existing files):
 
@@ -555,6 +557,319 @@ def worktree(args):
     print(path)
 
 
+# ---------- decisions (T4): one file per decision in .planner/decisions/D-NNN.md ----------
+DEC_KEYS = ["id", "title", "area", "status", "source", "made", "supersedes", "superseded_by", "kind"]
+
+
+def decisions(root):
+    """[(header, body, path)] for every decision file, in ID order."""
+    d = os.path.join(root, "decisions")
+    out = []
+    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
+        if re.match(r"^D-\d+\.md$", f):
+            h, body = read_doc(os.path.join(d, f))
+            if h:
+                out.append((h, body, os.path.join(d, f)))
+    return out
+
+
+def one_line(s, n=140):
+    s = " ".join(str(s).split())
+    return s if len(s) <= n else s[:n - 1].rstrip(" ,;:") + "…"
+
+
+def write_decision(root, title, decision, why="", alternatives=(), area="planning", status="accepted",
+                   source="you", made=None, supersedes=None, kind=None, history=None):
+    """Write the next free D-NNN.md and return its ID. The number is claimed with O_EXCL, so two
+    writers (the server and a command) never get the same one."""
+    d = os.path.join(root, "decisions")
+    os.makedirs(d, exist_ok=True)
+    made = made or datetime.now().strftime("%Y-%m-%d %H:%M")
+    n = max([int(f[2:-3]) for f in os.listdir(d) if re.match(r"^D-\d+\.md$", f)], default=0) + 1
+    while True:
+        iid = f"D-{n:03d}"
+        path = os.path.join(d, iid + ".md")
+        try:
+            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
+            break
+        except FileExistsError:
+            n += 1
+    h = {"id": iid, "title": one_line(title, 160), "area": one_line(area or "planning", 40), "status": status,
+         "source": source, "made": made, "supersedes": supersedes, "kind": kind}
+    alts = [a for a in alternatives if str(a).strip()]
+    body = (f"\n## Decision\n{decision.strip()}\n\n## Why\n{(why or '(not given)').strip()}\n\n## Alternatives\n"
+            + ("".join(f"- {one_line(a, 300)}\n" for a in alts) if alts else "- none recorded\n")
+            + f"\n## History\n- {history or made + (' proposed' if status == 'proposed' else ' decided') + ' (' + source + ')'}"
+            + (f"; replaces {supersedes}" if supersedes and not history else "") + "\n")
+    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
+        fh.write(header({k: h.get(k) for k in DEC_KEYS}, body))
+    if supersedes:
+        mark_superseded(root, supersedes, iid, made)
+    return iid
+
+
+def mark_superseded(root, old, new, when):
+    """The old decision gets superseded_by: <new>, status: superseded and a History line."""
+    p = os.path.join(root, "decisions", old + ".md")
+    text = open(p, encoding="utf-8").read().replace("\r\n", "\n")
+    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
+    if not m:
+        return
+    head, body = m.group(1), m.group(2)
+    for k, v in (("status", "superseded"), ("superseded_by", new)):
+        if re.search(rf"^{k}:", head, re.M):
+            head = re.sub(rf"^{k}:.*$", f"{k}: {v}", head, flags=re.M)
+        else:
+            head += f"\n{k}: {v}"
+    line = f"- {when} superseded by {new}"
+    if re.search(r"^## History\s*$", body, re.M):
+        body = body.rstrip("\n") + "\n" + line + "\n"
+    else:
+        body = body.rstrip("\n") + "\n\n## History\n" + line + "\n"
+    with open(p, "w", encoding="utf-8", newline="\n") as fh:
+        fh.write(f"---\n{head}\n---\n{body}")
+
+
+def decide(args):
+    root = os.path.join(os.path.abspath(args.repo), ".planner")
+    if args.supersedes and not os.path.isfile(os.path.join(root, "decisions", args.supersedes + ".md")):
+        sys.exit(f"no decision {args.supersedes}")
+    iid = write_decision(root, args.title, args.decision or args.title, args.why or "", args.alternative or [],
+                         area=args.area, status=args.status, source=args.source, supersedes=args.supersedes,
+                         kind=args.kind)
+    print(iid)
+
+
+# Round answers -> decisions. The feedback .md (written by the round page) is the input; the round
+# page itself (for the other choices on each card) and the .json state next to it are optional.
+AREA_WORDS = [  # first match wins; checked against the question (and answer)
+    ("protocol", r"gdl|nmea|mavlink|ads-b|\bicd|frame|crc|checksum|message|protocol|field|binary|yaml"),
+    ("build", r"language|generator|compiler|generated code|c \+\+|c\+\+|misra|depend|code run|platform"),
+    ("testing", r"\btest|prove|proof|\bci\b|works\?"),
+    ("git", r"branch|worktree|commit|merge|lands in the code"),
+    ("sessions", r"session|catch up|hook"),
+    ("decisions", r"decision"),
+    ("tracker", r"\bitems?\b|issue|bug|triage|inbox|tracker|queue|review|evidence"),
+    ("ui", r"page|view|tab\b|layout|look|card|drawer|screen|button|drag"),
+]
+FB_STAMP = re.compile(r"^(.*)-(\d{8})-(\d{6})$")
+
+
+def guess_area(*texts):
+    t = " ".join(texts).lower()
+    return next((a for a, rx in AREA_WORDS if re.search(rx, t)), "planning")
+
+
+def parse_feedback(text):
+    """{'playback': [(i, verdict, text, actually)], 'questions': [(n, title, [lines])]}"""
+    sec, pb, qs, fence = "", [], [], False
+    for line in text.replace("\r\n", "\n").split("\n"):
+        if not fence and line.startswith("## "):
+            sec = line[3:].strip().lower()
+            continue
+        if sec.startswith("playback"):
+            m = re.match(r"^- (RIGHT|WRONG|not checked): (.*)$", line)
+            if m:
+                pb.append([len(pb) + 1, m.group(1), m.group(2).strip(), ""])
+            elif pb and line.strip().startswith("actually:"):
+                pb[-1][3] = line.strip()[len("actually:"):].strip()
+        elif sec in ("answers", "open decisions"):
+            m = None if fence else re.match(r"^(\d+)\. (.+)$", line)
+            if m:
+                qs.append((int(m.group(1)), m.group(2).strip(), []))
+            elif qs:
+                qs[-1][2].append(line)
+            if line.strip().startswith("```"):
+                fence = not fence
+    return {"playback": pb, "questions": qs}
+
+
+def read_answer(lines):
+    """-> (kind, answer text, note, chosen option key or None). Empty answer and note = skipped."""
+    note, main = "", []
+    for l in lines:
+        s = l.strip()
+        if s.startswith("note:"):
+            note = s[5:].strip()
+        elif s:
+            main.append(l.rstrip()[3:] if l.startswith("   ") else l.rstrip())
+    if any("(not reordered" in l for l in main):
+        return "rank", "", note, None  # nothing touched: Claude's order stands, not your decision
+    if main and re.match(r"^\d+\. ", main[0]):
+        return "rank", "\n".join(main), note, None
+    if main and main[0].startswith("- "):
+        kept = [l for l in main if not l.startswith("- (no answer)")]
+        return "pairs", "\n".join(kept), note, None
+    ans = "\n".join(main).strip()
+    if ans.startswith(("(no choice)", "(no answer)")):
+        ans = ""
+    m = re.match(r"^([^\s·][^·\n]{0,23}?) · (.*?)( \(Claude's pick\))?$", ans)  # "B · A branch per item"
+    if m:
+        return "options", m.group(2), note, m.group(1)
+    return "text", ans, note, None
+
+
+def find_page(pages, board):
+    """The round page whose ROUND.id is <board> (usually <board>.html), or None."""
+    if not pages or not os.path.isdir(pages):
+        return None
+    rx = re.compile(r"ROUND\s*=\s*\{\s*id:\s*\"" + re.escape(board) + "\"")
+    cands = [board + ".html"] + sorted(f for f in os.listdir(pages) if f.endswith(".html") and f != board + ".html")
+    for f in cands:
+        p = os.path.join(pages, f)
+        if os.path.isfile(p):
+            try:
+                t = open(p, encoding="utf-8").read()
+            except (OSError, UnicodeDecodeError):
+                continue
+            if rx.search(t):
+                return t
+    return None
+
+
+def page_questions(page):
+    """[{id, type, area, options: [(key or None, title, rec)]}] in page order (regex, not a JS parser)."""
+    if not page:
+        return [], ""
+    js_str = r'"((?:[^"\\]|\\.)*)"'
+    unq = lambda s: re.sub(r'\\(.)', r'\1', s)
+    r0 = max(page.find("const ROUND"), 0)
+    start = page.find("questions:", r0)
+    ma = re.search(r"\n  area:\s*" + js_str, page[r0:start if start > 0 else len(page)])  # ROUND.area (optional)
+    if start < 0:
+        return [], unq(ma.group(1)) if ma else ""
+    ends = [i for i in (page.find("nextOptions:", start), page.find("\n  missed:", start)) if i > 0]
+    seg = page[start:min(ends) if ends else len(page)]
+    heads = list(re.finditer(r"\{\s*id:\s*\"([^\"]+)\",\s*type:\s*\"(\w+)\"", seg))
+    out = []
+    for k, h in enumerate(heads):
+        part = seg[h.start():heads[k + 1].start() if k + 1 < len(heads) else len(seg)]
+        q = {"id": h.group(1), "type": h.group(2), "options": []}
+        a = re.search(r"\barea:\s*" + js_str, part)
+        q["area"] = unq(a.group(1)) if a else ""
+        if q["type"] == "options":
+            for o in re.finditer(r"\{\s*key:\s*" + js_str + r",\s*title:\s*" + js_str + r"(.*?)(?=\{\s*key:|\Z)", part, re.S):
+                q["options"].append((unq(o.group(1)), unq(o.group(2)), bool(re.search(r"\brec:\s*true", o.group(3)))))
+        elif q["type"] in ("chips", "rank"):
+            o = re.search(r"\boptions:\s*\[(.*?)\]", part, re.S)
+            if o:
+                q["options"] = [(None, unq(s), False) for s in re.findall(js_str, o.group(1))]
+        out.append(q)
+    return out, unq(ma.group(1)) if ma else ""
+
+
+def log_round(root, feedback, pages=None, area=None, quiet=False):
+    """Log a sent round's answers as accepted decisions; return the new IDs. Safe to rerun: a round
+    file already logged is skipped, and the same answer sent again isn't logged twice. A changed
+    answer to the same question (the round sent again) supersedes the earlier decision."""
+    root = os.path.abspath(root)
+    fname = os.path.basename(feedback)
+    m = FB_STAMP.match(os.path.splitext(fname)[0])
+    board = m.group(1) if m else os.path.splitext(fname)[0]
+    made = (f"{m.group(2)[:4]}-{m.group(2)[4:6]}-{m.group(2)[6:]} {m.group(3)[:2]}:{m.group(3)[2:4]}" if m
+            else datetime.now().strftime("%Y-%m-%d %H:%M"))
+    with open(feedback, encoding="utf-8") as fh:
+        fb = parse_feedback(fh.read())
+    state = {}
+    js = os.path.splitext(feedback)[0] + ".json"
+    if os.path.isfile(js):
+        try:
+            with open(js, encoding="utf-8") as fh:
+                state = json.load(fh) or {}
+        except Exception:
+            state = {}
+    if pages is None:
+        proj = os.path.join(root, "project.md")
+        ph = read_doc(proj)[0] if os.path.isfile(proj) else None
+        pages = os.path.join(os.path.dirname(root), (ph or {}).get("pages") or ".planner/rounds")
+    pqs, round_area = page_questions(find_page(pages, board))
+    existing = decisions(root)
+    made_ids = []
+
+    def log(n, title, decision, why, alts, ar, what="your answer"):
+        src = f"round:{board}#{n}"
+        same = [(h, b) for h, b, _ in existing if h.get("source") == src]
+        if any(fname in b for h, b in same):
+            return  # this round file is logged already
+        live = [h for h, _ in same if h.get("status") != "superseded"]
+        if any(h.get("title") == one_line(title, 160) for h in live):
+            return  # the same answer, sent again
+        old = live[-1]["id"] if live else None
+        iid = write_decision(root, title, decision, why, alts, area=ar, status="accepted", source=src, made=made,
+                             supersedes=old, history=f"{made} logged from round {board} ({what}; {fname})")
+        made_ids.append(iid)
+        if not quiet:
+            print(f"{iid}  {src}  {one_line(title, 80)}")
+
+    for n, title, lines in fb["questions"]:
+        kind, ans, note, key = read_answer(lines)
+        if not ans and not note:
+            continue  # skipped: not a decision
+        pq = pqs[n - 1] if 0 < n <= len(pqs) else {"id": "", "type": "", "area": "", "options": []}
+        picked = None
+        if pq["type"] == "chips" and isinstance((state.get("chips") or {}).get(pq["id"]), list):
+            # the .json keeps the ticked chips apart from the typed note (the .md joins them with commas)
+            picked = state["chips"][pq["id"]]
+            note = note or str((state.get("a") or {}).get(pq["id"]) or "").strip()
+            if not picked and not note:
+                continue
+        q = title.rstrip("?.")
+        if kind == "rank":
+            short = ", ".join(re.sub(r"^\d+\. ", "", l) for l in ans.split("\n")[:3]) + (" …" if ans.count("\n") > 2 else "")
+            dtitle = f"{q}: {short or note}"
+            said = f"Your order:\n{ans}" if ans else ""
+        elif picked is not None:
+            dtitle = f"{q}: {', '.join(picked) or note}" + (f" ({note})" if picked and note else "")
+            said = "Chosen:\n" + "".join(f"- {p}\n" for p in picked) if picked else ""
+        else:
+            plain = " ".join(re.sub(r"```\w*", " ", ans or note).split())  # a pasted sample loses its fence
+            if kind == "pairs":
+                plain = "; ".join(l[2:] for l in ans.split("\n") if l.startswith("- ")) or note
+            dtitle = f"{q}: {plain}"
+            chose = key if key == ans else f"{key} · {ans}"  # options keyed by their own name ("C++")
+            said = (f"Chosen: {chose}" if key else f"Answer:\n{ans}" if "\n" in ans else f"Answer: {ans}") if ans else ""
+        dec = f"Asked: {title}\n\n" + (said.rstrip("\n") + "\n\n" if said else "") + (f"Your note: {note}" if note else "")
+        shown = ("\n".join(picked) if picked is not None else (chose if key else ans)) or ""
+        quote = "\n".join("> " + l for l in shown.split("\n") if l.strip())
+        why = f"Your answer in round {board}:\n\n" + (quote + "\n" if quote else "") + (f">\n> note: {note}\n" if quote and note else f"> note: {note}\n" if note else "")
+        alts = []
+        if pq["type"] == "options":
+            chosen = key or ((state.get("chips") or {}).get(pq["id"]) or [None])[0]
+            alts = [(k if k == t else f"{k} · {t}") + (" (Claude's pick)" if rec else "") for k, t, rec in pq["options"] if k != chosen]
+        elif pq["type"] == "chips":
+            have = picked if picked is not None else [t for _, t, _ in pq["options"] if t in ans]
+            alts = [t for _, t, _ in pq["options"] if t not in have]
+            if pq["options"] and not alts:
+                alts = ["none: you picked every choice on the card"]
+        ar = area or pq.get("area") or round_area or (guess_area(title) if guess_area(title) != "planning" else guess_area(title, ans))
+        log(n, dtitle, dec, why, alts, ar)
+    for i, verdict, text, actually in fb["playback"]:
+        if verdict != "WRONG" or not actually:
+            continue  # playback checks are confirmations; only a correction is a decision
+        first = re.split(r"(?<=[.!?])\s", text, 1)[0].rstrip(".")
+        dtitle = f"{one_line(first, 90)} → actually: {actually}"
+        dec = f"Claude's reading was:\n\n> {text}\n\nYou marked it wrong. Actually: {actually}"
+        why = f"Your correction in round {board}'s playback:\n\n> actually: {actually}\n"
+        log(f"pb{i}", dtitle, dec, why, [f"(Claude's reading) {text}"],
+            area or round_area or guess_area(text, actually), what="your correction")
+    return made_ids
+
+
+def log_round_cmd(args):
+    try:
+        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # like session-start: titles hold → etc.
+    except Exception:
+        pass
+    root = os.path.join(os.path.abspath(args.repo), ".planner")
+    total = 0
+    for fb in args.feedback:
+        ids = log_round(root, fb, pages=args.pages, area=args.area)
+        total += len(ids)
+        print(f"{os.path.basename(fb)}: {len(ids)} new decision(s)")
+    if len(args.feedback) > 1:
+        print(f"{total} new decision(s) in all")
+
+
 def main():
     ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
     sub = ap.add_subparsers(dest="cmd", required=True)
@@ -592,10 +907,28 @@ def main():
     rv.add_argument("--item", required=True)
     rv.add_argument("--base", help="branch to compare with (default main)")
     rv.add_argument("--max", type=int, default=400000, help="cut the diff at this many characters")
+    dc = sub.add_parser("decide", help="write a decision file (.planner/decisions/D-NNN.md); prints its ID")
+    dc.add_argument("--repo", required=True)
+    dc.add_argument("--title", required=True, help="one line: what was decided")
+    dc.add_argument("--area", default="planning", help="short: protocol, ui, build, planning, tracker, testing …")
+    dc.add_argument("--status", default="accepted", choices=["accepted", "proposed", "rejected", "superseded"])
+    dc.add_argument("--source", default="you", help="round:<board>#<n> | claude | you")
+    dc.add_argument("--why", help="the reason")
+    dc.add_argument("--decision", help="what was decided, in a sentence or two (default: the title)")
+    dc.add_argument("--alternative", action="append", help="an option not chosen (repeatable)")
+    dc.add_argument("--supersedes", help="D-xxx this replaces: it becomes superseded and links here")
+    dc.add_argument("--kind", help="lesson, for Claude's lessons (otherwise it's a choice)")
+    lr = sub.add_parser("log-round", help="a sent round's answers -> accepted decisions (safe to rerun)")
+    lr.add_argument("--repo", required=True)
+    lr.add_argument("--feedback", required=True, nargs="+", help="the round's feedback .md file(s)")
+    lr.add_argument("--pages", help="folder with the round pages, for the other choices on each card "
+                                    "(default: project.md's pages:, else .planner/rounds)")
+    lr.add_argument("--area", help="use this area for every decision instead of guessing")
     args = ap.parse_args()
     if not os.path.isfile(PAGE):
         sys.exit(f"missing {PAGE}")
-    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review, "failure": failure, "worktree": worktree, "attention": attention}[args.cmd](args)
+    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review, "failure": failure, "worktree": worktree,
+            "attention": attention, "decide": decide, "log-round": log_round_cmd}[args.cmd](args)
 
 
 if __name__ == "__main__":
diff --git a/skill/planner/scripts/serve_board.py b/skill/planner/scripts/serve_board.py
index 4988f24..b0005dd 100644
--- a/skill/planner/scripts/serve_board.py
+++ b/skill/planner/scripts/serve_board.py
@@ -8,7 +8,8 @@ Two commands, both run by Claude as background tasks:
          to it with:
            GET  /__ping                    -> {"ok": true, "live": true}
            POST /__feedback  {board, text, state}
-                writes <out>/<board>-<ts>.md + .json and an event file
+                writes <out>/<board>-<ts>.md + .json and an event file; with --planner it also
+                logs the answers as decisions in <planner>/decisions (planner.py log-round)
            POST /__explain   {board, qid, question, level, state}
                 writes an event file and returns {"ok": true, "id": ...};
                 Claude answers by writing <out>/explain/<id>.html
@@ -91,6 +92,25 @@ def set_status(out, board, message, state, nxt=None, reset=False):
     write_atomic(p, json.dumps(st, indent=2, ensure_ascii=False))
 
 
+def log_answers(planner, feedback_md, pages):
+    """T4: log a sent round's answers as decisions in <planner>/decisions (planner.py log_round).
+    Never lets a problem here break the send: returns the new IDs, or [] on any error."""
+    if not planner:
+        return []
+    try:
+        here = os.path.dirname(os.path.abspath(__file__))
+        if here not in sys.path:
+            sys.path.insert(0, here)
+        import planner as planner_py
+        return planner_py.log_round(planner, feedback_md, pages=pages, quiet=True)
+    except Exception as e:  # noqa: BLE001
+        try:
+            print(f"note: couldn't log {os.path.basename(feedback_md)} as decisions: {e!r}", file=sys.stderr, flush=True)
+        except Exception:
+            pass
+        return []
+
+
 def serve(args):
     root = os.path.abspath(args.dir)
     out = os.path.abspath(args.out)
@@ -225,7 +245,9 @@ def serve(args):
                 write_atomic(base + ".md", data.get("text", ""))
                 write_atomic(base + ".json", json.dumps(data.get("state", {}), indent=2, ensure_ascii=False))
                 set_status(out, board, "Sent your answers", "sent", reset=True)
-                event("feedback", board, {"kind": "feedback", "board": board, "text": base + ".md", "state": base + ".json"})
+                logged = log_answers(planner, base + ".md", root)
+                event("feedback", board, {"kind": "feedback", "board": board, "text": base + ".md", "state": base + ".json",
+                                          "decisions": logged})
                 return self._json(200, {"ok": True})
             if self.path == "/__explain":
                 qid = SAFE.sub("_", str(data.get("qid", "q")))
````
