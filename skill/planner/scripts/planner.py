#!/usr/bin/env python3
"""Set up and inspect a repo's .planner folder (standard library only).

  py planner.py init --repo PATH --name "Project name" [--milestones FILE]
  py planner.py seed --repo PATH      milestones -> planned tasks, TODO / FIXME -> inbox (safe to rerun)
  py planner.py session-start --repo PATH   what a new Claude session should know (used by the hook)
  py planner.py hook --repo PATH      install that as a SessionStart hook in <repo>/.claude/settings.local.json
                                      (plus a status line that saves the usage % for the page)
  py planner.py usage --repo PATH     the status line: saves rate_limits to .planner/status/usage.json

Creates (never overwrites existing files):

  .planner/
    project.md          name of the project
    planner.html        the Tracker page; open it in Chrome / Edge and pick
                        this folder to use it without any server
    milestones/         one file per milestone (M1.md …), Markdown with a header
    items/              one file per bug / feature / task (BUG-014.md …)
    decisions/          one file per decision (T4)
    queue/  status/  events/   requests to Claude and Claude's live status
    rounds/  feedback/  round pages and the answers sent from them

--milestones takes a JSON list of {"id", "name", "done": [...]} and writes
one milestone file each, in order.

Every file is Markdown with a small header:

    ---
    id: BUG-014
    status: inbox
    links: R2.2, M1
    ---
    ## Repro
    ...
"""
import argparse
import base64
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "assets", "tracker.html")
DIRS = ["milestones", "items", "decisions", "explain", "chat", "review", "queue", "status", "events", "rounds", "feedback"]


def header(fields, body=""):
    lines = ["---"] + [f"{k}: {v}" for k, v in fields.items() if v not in (None, "")] + ["---", ""]
    return "\n".join(lines) + body


def write_new(path, text):
    if os.path.exists(path):
        print(f"  kept     {path}")
        return
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"  created  {path}")


def init(args):
    root = os.path.join(os.path.abspath(args.repo), ".planner")
    os.makedirs(root, exist_ok=True)
    for d in DIRS:
        os.makedirs(os.path.join(root, d), exist_ok=True)
    write_new(os.path.join(root, "project.md"), header({"name": args.name}))
    # The page is a copy so the folder works on its own; refresh it on every init.
    shutil.copyfile(PAGE, os.path.join(root, "planner.html"))
    print(f"  updated  {os.path.join(root, 'planner.html')}")
    gi = os.path.join(root, ".gitignore")
    write_new(gi, "# live state, not history\nstatus/\nevents/\nworktrees/\nfeedback/events/\nfeedback/status/\n")
    if args.milestones:
        with open(args.milestones, encoding="utf-8") as f:
            ms = json.load(f)
        for i, m in enumerate(ms):
            body = "## Done when\n" + "".join(f"- {d}\n" for d in m.get("done", []))
            if m.get("builds"):
                body += "\n## What gets built\n" + "".join(f"- {d}\n" for d in m["builds"])
            write_new(os.path.join(root, "milestones", f"{m['id']}.md"),
                      header({"id": m["id"], "name": m["name"], "order": i}, body))
    print(f"\nOpen the Tracker:\n  with the server: py serve_board.py serve --dir <pages> --out <feedback> --planner \"{root}\"  then /planner"
          f"\n  without a server: open {os.path.join(root, 'planner.html')} in Chrome or Edge and pick the .planner folder")


# ---------- seed: milestones -> planned tasks, TODO / FIXME comments -> inbox ----------
import re
import subprocess
from datetime import datetime

TODO_RE = re.compile(r"(?:^|\s)(?:#|//|/\*|<!--|--)\s*(TODO|FIXME)\b[:\s]*(.*?)\s*(?:\*/|-->)?\s*$")
CODE_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs", ".java", ".go", ".rs",
            ".html", ".css", ".sh", ".ps1", ".cmake", ".yaml", ".yml", ".toml", ".sql", ".lua", ".rb", ".kt", ".swift"}
PREFIX = {"bug": "BUG", "feature": "FEAT", "task": "TASK"}


def read_doc(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\r?\n(.*?)\r?\n---[ \t]*\r?\n?(.*)$", text, re.S)
    if not m:
        return None, text
    h = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            h[k.strip()] = v.strip()
    return h, m.group(2)


def bullets(body, heading):
    m = re.search(r"^##\s+" + heading + r"\s*$(.*?)(?=^##\s|\Z)", body, re.M | re.S | re.I)
    return [re.sub(r"^\s*[-*]\s+", "", l) for l in (m.group(1).splitlines() if m else []) if re.match(r"^\s*[-*]\s+", l)]


def repo_files(repo):
    try:
        out = subprocess.run(["git", "-C", repo, "ls-files"], capture_output=True, text=True, check=True).stdout
        files = [l for l in out.splitlines() if l]
        if files:
            return files
    except Exception:
        pass
    found = []
    for d, dirs, files in os.walk(repo):
        dirs[:] = [x for x in dirs if not x.startswith(".") and x not in ("node_modules", "build", "dist", "__pycache__")]
        found += [os.path.relpath(os.path.join(d, f), repo).replace("\\", "/") for f in files]
    return found


def seed(args):
    repo = os.path.abspath(args.repo)
    root = os.path.join(repo, ".planner")
    items_dir = os.path.join(root, "items")
    if not os.path.isdir(items_dir):
        sys.exit("no .planner/items here: run init first")
    existing, used, planned = set(), {}, 0
    for f in os.listdir(items_dir):
        if f.endswith(".md"):
            h, _ = read_doc(os.path.join(items_dir, f))
            if h:
                existing.add(h.get("seed", ""))
                pre, _, n = h.get("id", "").partition("-")
                if n.isdigit():
                    used[pre] = max(used.get(pre, 0), int(n))
                if h.get("status") == "planned":
                    planned += 1
    now = datetime.now()
    stamp = now.strftime("%Y-%m-%d %H:%M")
    made = []

    def make(kind, title, status, links, source, key, body=""):
        nonlocal planned
        if key in existing:
            return
        pre = PREFIX[kind]
        used[pre] = used.get(pre, 0) + 1
        iid = f"{pre}-{used[pre]:03d}"
        h = {"id": iid, "type": kind, "title": " ".join(title.split())[:200], "status": status, "links": links,
             "source": source, "created": now.strftime("%Y-%m-%d"), "seed": key}
        if status == "planned":
            planned += 1
            h["rank"] = planned
        hist = f"\n## History\n- {stamp} created by seeding ({source})\n"
        write_new(os.path.join(items_dir, f"{iid}.md"), header(h, body + hist))
        existing.add(key)
        made.append((iid, status))

    if not args.no_milestones:
        ms_dir = os.path.join(root, "milestones")
        ms = []
        for f in os.listdir(ms_dir):
            if f.endswith(".md"):
                h, body = read_doc(os.path.join(ms_dir, f))
                if h and h.get("id"):
                    ms.append((int(h.get("order", 0) or 0), h, body))
        for _, h, body in sorted(ms, key=lambda x: x[0]):
            for b in bullets(body, "What gets built"):
                make("task", b, "planned", h["id"], "plan", f"plan:{h['id']}:{b}")
    if not args.no_todos:
        for rel in repo_files(repo):
            if rel.startswith(".planner/") or os.path.splitext(rel)[1].lower() not in CODE_EXT:
                continue
            try:
                with open(os.path.join(repo, rel), encoding="utf-8") as f:
                    lines = f.readlines()
            except (UnicodeDecodeError, OSError):
                continue
            for n, line in enumerate(lines, 1):
                m = TODO_RE.search(line)
                if m:
                    text = m.group(2) or f"{m.group(1)} in {rel}"
                    make("bug" if m.group(1) == "FIXME" else "task", text, "inbox", "", "code",
                         f"code:{rel}:{text}", f"\n## Where\n- {rel}:{n}\n")
    print(f"\nseeded {sum(1 for m in made if m[1] == 'planned')} planned, {sum(1 for m in made if m[1] == 'inbox')} inbox items")


# ---------- session start: what a new Claude session should know ----------
def items(root):
    out = []
    d = os.path.join(root, "items")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith(".md"):
            h, body = read_doc(os.path.join(d, f))
            if h and h.get("id"):
                out.append((h, body))
    return out


def session_start(args):
    repo = os.path.abspath(args.repo)
    root = os.path.join(repo, ".planner")
    if not os.path.isdir(root):
        return 0  # not a planner project: say nothing
    proj, _ = read_doc(os.path.join(root, "project.md")) if os.path.isfile(os.path.join(root, "project.md")) else ({}, "")
    its = items(root)
    by = lambda s: [(h, b) for h, b in its if h.get("status") == s]
    queue = []
    qd = os.path.join(root, "queue")
    for f in sorted(os.listdir(qd)) if os.path.isdir(qd) else []:
        if f.endswith(".json"):
            try:
                with open(os.path.join(qd, f), encoding="utf-8") as fh:
                    queue.append(json.load(fh))
            except Exception:
                pass
    title = {h["id"]: h.get("title", "") for h, _ in its}
    here = os.path.dirname(os.path.abspath(__file__))
    py = f'"{sys.executable}"'
    pages = (proj or {}).get("pages", ".planner/rounds")       # project.md may say where its round pages live
    fb = (proj or {}).get("feedback", ".planner/feedback")
    L = [f"# Planner project: {(proj or {}).get('name', os.path.basename(repo))}",
         "This repo tracks its plan and work in `.planner/` with the planner skill. The user works in the Tracker page "
         "and presses buttons there; start the server and the waiter (as background tasks) so those reach you:",
         f"    {py} \"{os.path.join(here, 'serve_board.py')}\" serve --dir {pages} --out {fb} --planner .planner",
         f"    {py} \"{os.path.join(here, 'serve_board.py')}\" wait --out {fb} --planner .planner",
         "Read the planner skill's references/tracker.md for how to handle each event.", ""]
    if queue:
        L.append(f"## {len(queue)} request(s) queued while no session was connected")
        L.append("The waiter hands these to you first, oldest first. Tell the user you're picking them up.")
        for e in queue:
            iid = e.get("item", "")
            L.append(f"- {e.get('at', '')} {e.get('event', '?')} {iid} {title.get(iid, '')}".rstrip() + (f" (note: {e['note']})" if e.get("note") else ""))
        L.append("")

    # TASK-019: the rest comes in sections, in the order `read_order:` in project.md gives
    # (a comma list of section keys; keys it leaves out follow in the default order).
    rank = lambda h: int(float(h.get("rank") or 1e9)) if re.match(r"^\d+(\.\d+)?$", str(h.get("rank") or "")) else int(1e9)
    ids = lambda v: [x.strip() for x in re.sub(r"^after\s+", "", str(v or ""), flags=re.I).split(",") if x.strip()]
    decs = []
    dd = os.path.join(root, "decisions")
    for f in sorted(os.listdir(dd)) if os.path.isdir(dd) else []:
        if f.endswith(".md"):
            try:
                h, _ = read_doc(os.path.join(dd, f))
            except Exception:
                h = None
            if h and h.get("id"):
                decs.append(h)

    def s_progress():
        out = []
        for h, b in by("doing"):
            out.append(f"- {h['id']} {h.get('title', '')}" + (f" on branch `{h['branch']}`" if h.get("branch") else ""))
            out += ["  " + x for x in bullets(b, "Progress")[:3]]
        stopped = [(h, b) for h, b in by("planned") if h.get("branch") and bullets(b, "Progress")]
        for h, b in stopped:   # stopped part-way: ▶ Start resumes from the note
            out.append(f"- {h['id']} {h.get('title', '')} (stopped, back in planned) on branch `{h['branch']}`")
            out += ["  " + x for x in bullets(b, "Progress")[:2]]
        unmerged = [h for h, _ in by("done") if h.get("branch") and "merged" not in h["branch"]]
        if unmerged:
            out.append("- Done, not merged yet (waiting for the user's review):")
            out += [f"  - {h['id']} {h.get('title', '')} on `{h['branch'].split(' ')[0]}`" for h in unmerged]
        return "## In progress (pick up from the progress note)", out or ["- nothing in progress"]

    def s_waiting():
        rev, inbox = by("done"), by("inbox")
        prop = [d for d in decs if d.get("status") == "proposed"]
        out = [f"- To review: {len(rev)}" + (f" ({', '.join(h['id'] for h, _ in rev)})" if rev else ""),
               f"- Inbox to triage: {len(inbox)}"]
        if prop:
            out.append(f"- Decisions waiting for their OK: {len(prop)} ({', '.join(d['id'] for d in prop)})")
        return "## Waiting on the user", out

    def s_queue():
        queued = [h for h, _ in its if h.get("status") == "planned" and h.get("queued")]
        order, seen = [], set()

        def walk(iid):
            for q in sorted((q for q in queued if q["id"] not in seen and iid in ids(q["queued"])), key=rank):
                seen.add(q["id"]); order.append(q); walk(q["id"])
        for h, _ in by("doing"):
            walk(h["id"])
        for h, _ in its:
            if h.get("status") not in ("doing", "planned"):
                walk(h["id"])
        for q in sorted((q for q in queued if q["id"] not in seen), key=rank):
            seen.add(q["id"]); order.append(q); walk(q["id"])
        out = [f"{n}. {q['id']} {q.get('title', '')} ({q['queued']})" for n, q in enumerate(order, 1)]
        return "## Up next (queued, in order)", out or ["- nothing queued"]

    def s_decisions():
        ok = [d for d in decs if d.get("status") == "accepted" and not d.get("superseded_by")]
        ok.sort(key=lambda d: (d.get("made", ""), d["id"]), reverse=True)
        out = [f"- {d['id']} {d.get('title', '')} ({d.get('area') or 'general'}, {(d.get('made') or '?').split(' ')[0]})" for d in ok[:10]]
        more = f" (newest first; {len(ok) - 10} older in .planner/decisions/)" if len(ok) > 10 else " (newest first)"
        return "## Recent decisions" + (more if ok else ""), out or ["- none recorded yet (.planner/decisions/)"]

    def s_plan():
        ms = []
        md = os.path.join(root, "milestones")
        for f in sorted(os.listdir(md)) if os.path.isdir(md) else []:
            if f.endswith(".md"):
                h, _ = read_doc(os.path.join(md, f))
                if h and h.get("id"):
                    ms.append(h)
        ms.sort(key=lambda m: int(m.get("order", 0) or 0) if str(m.get("order", "0")).isdigit() else 0)
        out, cur = [], None
        for m in ms:
            mine = [h for h, _ in its if h.get("status") not in ("inbox", "later", "dismissed", "merged")
                    and m["id"] in [x.strip() for x in h.get("links", "").split(",")]]
            closed = sum(1 for h in mine if h.get("status") in ("done", "verified"))
            here_ = cur is None and closed < len(mine)
            cur = m["id"] if here_ else cur
            out.append(f"- {m['id']} {m.get('name', '')}: {closed}/{len(mine)} closed" + (" (current)" if here_ else ""))
        planned = sorted((h for h, _ in by("planned")), key=rank)
        if planned:
            out.append(f"- Next planned: {planned[0]['id']} {planned[0].get('title', '')}")
        if (proj or {}).get("plan"):
            out.append(f"- Full plan page: {proj['plan']}")
        return "## The plan (milestones, closed / total)", out or ["- no milestones yet"]

    sections = {"progress": s_progress, "waiting": s_waiting, "queue": s_queue, "decisions": s_decisions, "plan": s_plan}
    order = []
    for k in [x.strip().lower() for x in (proj or {}).get("read_order", "").split(",")] + ["progress", "waiting", "queue", "decisions", "plan"]:
        if k in sections and k not in order:
            order.append(k)
    for k in order:
        head, body = sections[k]()
        L += [head] + body + [""]
    text = "\n".join(L).rstrip() + "\n"
    # utf-8 whatever the console's code page: titles hold → and other non-cp1252 characters
    sys.stdout.flush()
    sys.stdout.buffer.write(text.encode("utf-8"))
    sys.stdout.buffer.flush()
    return 0


def hook(args):
    repo = os.path.abspath(args.repo)
    # settings.local.json: the command holds this machine's paths, so it stays out of git
    path = os.path.join(repo, ".claude", "settings.local.json")
    base = f'"{sys.executable}" "{os.path.abspath(__file__)}"'
    want = {  # event -> (the planner.py subcommand it runs, the full command)
        "SessionStart": ("session-start", f'{base} session-start --repo "{repo}"'),
        # BUG-008: a permission prompt shows on the page, and clears once Claude moves on
        "Notification": ("attention", f'{base} attention --repo "{repo}"'),
        "PostToolUse": ("attention", f'{base} attention --repo "{repo}"'),
    }
    cfg = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    for event, (sub, cmd) in want.items():
        groups = cfg.setdefault("hooks", {}).setdefault(event, [])
        for g in groups:
            for h in g.get("hooks", []):
                if "planner.py" in h.get("command", "") and sub in h.get("command", ""):
                    h["command"] = cmd
                    break
            else:
                continue
            break
        else:
            groups.append({"hooks": [{"type": "command", "command": cmd}]})
        print(f"  {event} hook: {cmd}")
    # BUG-011: a status line that saves the usage percentages for the page. A status line of the
    # user's own is kept: `usage --then` runs it after saving and prints its output instead.
    sl = cfg.get("statusLine") if isinstance(cfg.get("statusLine"), dict) else {}
    old = str(sl.get("command", "") or "")
    if "planner.py" in old and " usage " in old:
        m = re.search(r"--then (\S+)", old)
        theirs = m.group(1) if m else ""
    else:
        theirs = base64.urlsafe_b64encode(old.encode("utf-8")).decode("ascii") if old.strip() else ""
    cmd = f'{base} usage --repo "{repo}"' + (f" --then {theirs}" if theirs else "")
    cfg["statusLine"] = {**sl, "type": "command", "command": cmd}
    print(f"  statusLine: {cmd}" + ("  (runs your own status line after it)" if theirs else ""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cfg, f, indent=2)
        f.write("\n")
    print(f"  in {path}")
    return 0


def usage(args):
    """Claude Code status line (BUG-011), its JSON on stdin. Saves `rate_limits` (the 5-hour and weekly
    usage, only there when Claude Code knows them) to .planner/status/usage.json for the Tracker and
    prints a short line for the terminal. With --then, runs the user's own status line (base64) on the
    same input and prints its output instead. Never fails: exit 0 whatever the input."""
    raw = b""
    line = ""
    try:
        raw = sys.stdin.buffer.read()
    except Exception:
        pass
    try:
        try:
            data = json.loads(raw.decode("utf-8", "replace") or "{}")
        except Exception:
            data = {}
        rl = data.get("rate_limits") if isinstance(data, dict) else None
        out, parts = {}, []
        for key, label in (("five_hour", "5h"), ("seven_day", "week")):
            w = rl.get(key) if isinstance(rl, dict) else None
            if not isinstance(w, dict):
                continue
            try:
                pct = float(w.get("used_percentage"))
            except Exception:
                continue
            try:
                resets = int(float(w.get("resets_at")))
            except Exception:
                resets = None
            out[key] = {"pct": round(pct, 1), "resets_at": resets}
            parts.append(f"{label} {round(pct)}%")
        line = " · ".join(parts)
        pl = os.path.join(os.path.abspath(args.repo), ".planner")
        if out and os.path.isdir(pl):
            out["at"] = int(datetime.now().timestamp() * 1000)
            p = os.path.join(pl, "status", "usage.json")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(out, f, indent=2)
            os.replace(tmp, p)
    except Exception:
        pass
    try:
        if args.then:
            cmd = base64.urlsafe_b64decode(args.then.encode("ascii")).decode("utf-8")
            # run it the way Claude Code runs a status line: in Git Bash on Windows, sh elsewhere
            bash = os.environ.get("CLAUDE_CODE_GIT_BASH_PATH", "")
            if os.name == "nt" and not os.path.isfile(bash):
                d = os.path.dirname(shutil.which("git") or "")   # …\Git\cmd or …\Git\mingw64\bin
                for _ in range(3):
                    d = os.path.dirname(d)
                    if d and os.path.isfile(os.path.join(d, "bin", "bash.exe")):
                        bash = os.path.join(d, "bin", "bash.exe")
                        break
            argv = [bash, "-c", cmd] if os.name == "nt" and os.path.isfile(bash) else cmd
            r = subprocess.run(argv, shell=isinstance(argv, str), input=raw, capture_output=True, timeout=15)
            if r.stdout.strip():
                sys.stdout.flush()
                sys.stdout.buffer.write(r.stdout)
                sys.stdout.buffer.flush()
                return 0
    except Exception:
        pass
    try:
        sys.stdout.flush()
        sys.stdout.buffer.write(line.encode("utf-8"))
        sys.stdout.buffer.flush()
    except Exception:
        pass
    return 0


def attention(args):
    """Claude Code hook (Notification / PostToolUse), JSON on stdin. A permission prompt sets
    `waiting` in .planner/status/claude.json so the Tracker shows it; any finished tool call clears it.
    Idle "waiting for your input" notifications are ignored: between button presses that's normal.
    Never fails: a hook must not get in Claude's way."""
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except Exception:
        data = {}
    try:
        p = os.path.join(os.path.abspath(args.repo), ".planner", "status", "claude.json")
        if not os.path.isdir(os.path.dirname(p)):
            return 0
        try:
            with open(p, encoding="utf-8") as f:
                st = json.load(f)
        except Exception:
            st = {}
        event = data.get("hook_event_name", "")
        msg = str(data.get("message", ""))
        if event == "Notification" and ("permission" in msg.lower() or data.get("notification_type") == "permission_prompt"):
            st["waiting"] = {"kind": "permission", "message": msg[:300], "item": st.get("item", ""), "at": int(datetime.now().timestamp() * 1000)}
        elif event != "Notification" and st.get("waiting"):
            st.pop("waiting", None)
        else:
            return 0
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f, indent=2, ensure_ascii=False)
        os.replace(tmp, p)
    except Exception:
        pass
    return 0


def git(repo, *a):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("git " + " ".join(a) + ": " + r.stderr.strip())
    return r.stdout


def review(args):
    """Write .planner/review/<ID>.md: the item branch's changes against main (stat + diff,
    leaving out .planner itself), which the item page shows under Claude's summary."""
    repo = os.path.abspath(args.repo)
    root = os.path.join(repo, ".planner")
    it = next((h for h, _ in items(root) if h.get("id") == args.item), None)
    if not it:
        sys.exit(f"no item {args.item}")
    branch = (it.get("branch") or "").split(" ")[0]
    if not branch:
        sys.exit(f"{args.item} has no branch: field")
    base = args.base or "main"
    stacked = (it.get("base") or "").split(" ")[0]
    if not args.base and stacked and stacked != "main":
        # FEAT-002: built on another item's branch. Compare with it while it's unmerged, so the
        # review shows only this item's own changes.
        has = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", stacked], capture_output=True).returncode == 0
        merged = has and subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", stacked, "main"], capture_output=True).returncode == 0
        if has and not merged:
            base = stacked
    rng = f"{base}...{branch}"
    excl = ["--", ".", ":(exclude).planner"]
    stat = git(repo, "diff", "--stat=100", rng, *excl).rstrip()
    log = git(repo, "log", "--format=%h %s", f"{base}..{branch}").rstrip()
    diff = git(repo, "diff", "--no-color", rng, *excl)
    cut = ""
    if len(diff) > args.max:
        diff = diff[:args.max]
        diff = diff[:diff.rfind("\n") + 1]
        cut = f"\nThe diff is cut at {args.max // 1000} KB. The full one: `git diff {rng}`\n"
    os.makedirs(os.path.join(root, "review"), exist_ok=True)
    out = os.path.join(root, "review", args.item + ".md")
    fence = "````" if "```" in diff else "```"
    text = (f"---\nid: {args.item}\nbranch: {branch}\nbase: {base}\nmade: {datetime.now():%Y-%m-%d %H:%M}\n---\n\n"
            f"## Commits\n{log or '(none)'}\n\n## Stat\n{stat or '(no changes outside .planner)'}\n\n"
            f"## Diff\n{fence}diff\n{diff}{fence}\n{cut}")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(out)


# the error line that names the failure: specific ones (AssertionError: …, panic: …) before summaries (FAILED, 1 failed)
ERR_RES = [re.compile(r"\b\w*(Error|Exception)\b\s*:|\bassert(ion)?\b|\bpanic(ked)?\b|\bfatal\b", re.I),
           re.compile(r"(error|exception|fail|failed|failure|traceback)", re.I)]
NOISE_RE = re.compile(r"0x[0-9a-f]+|\d+(\.\d+)?|'[^']*'|\"[^\"]*\"|\s+", re.I)


def failure(args):
    """File a failing test run that is outside the item Claude is working on as an inbox bug.
    The same failure again (same command, same first error line once numbers, addresses and
    quoted values are stripped) adds a "seen again" line to the open item instead of a new one."""
    repo = os.path.abspath(args.repo)
    root = os.path.join(repo, ".planner")
    out = sys.stdin.read() if args.output == "-" else open(args.output, encoding="utf-8", errors="replace").read()
    lines = out.rstrip("\n").split("\n")
    first = next((l.strip() for rx in ERR_RES for l in lines if rx.search(l)), lines[-1].strip() if lines else "")
    import hashlib
    key = hashlib.sha1((args.run_cmd.strip() + "|" + NOISE_RE.sub(" ", first).strip().lower()).encode()).hexdigest()[:10]
    now = datetime.now()
    when = f"{now:%Y-%m-%d %H:%M}"
    during = f" while working on {args.during}" if args.during else ""
    for h, body in items(root):
        if h.get("failure_key") == key and h.get("status") not in ("verified", "dismissed", "merged"):
            path = os.path.join(root, "items", h["id"] + ".md")
            text = open(path, encoding="utf-8").read().rstrip("\n")
            text += f"\n- {when} Claude saw the same failure again{during} (exit {args.exit})\n"
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            print(f"{h['id']} (seen again)")
            return
    used = [int(h["id"].split("-")[1]) for h, _ in items(root) if h.get("id", "").startswith("BUG-") and h["id"].split("-")[1].isdigit()]
    n = max(used, default=0) + 1
    while os.path.exists(os.path.join(root, "items", f"BUG-{n:03d}.md")):
        n += 1
    iid = f"BUG-{n:03d}"
    clean = re.sub(r"^[A-Z]\s{2,}", "", first)  # pytest's "E   " marker
    title = args.title or ("Test failure: " + clean)[:120]
    tail = "\n".join(lines[-args.tail:])
    fence = "````" if "```" in tail else "```"
    h = {"id": iid, "type": "bug", "title": title, "status": "inbox", "source": "claude-test",
         "created": f"{now:%Y-%m-%d}", "failure_key": key}
    if args.during:
        h["found_during"] = args.during
    if args.links:
        h["suggest_links"] = args.links
    if args.priority:
        h["suggest_priority"] = args.priority
    if args.why:
        h["suggest_why"] = args.why
    body = (f"\n## Failure\n- Command: `{args.run_cmd}` (exit {args.exit}){during}\n- First error: `{clean[:300]}`\n"
            + (f"- {args.note}\n" if args.note else "")
            + f"\n{fence}text\n{tail}\n{fence}\n\n## History\n- {when} filed by Claude from a failing test run{during}\n")
    write_new(os.path.join(root, "items", iid + ".md"), header(h, body))
    print(iid)


def worktree(args):
    """Parallel work: give an item its own git worktree (next to the repo) on its own branch,
    and record it on the item (worktree:, branch:). --remove takes it away after the merge."""
    repo = os.path.abspath(args.repo)
    root = os.path.join(repo, ".planner")
    it = next((h for h, _ in items(root) if h.get("id") == args.item), None)
    if not it:
        sys.exit(f"no item {args.item}")
    path = os.path.join(os.path.dirname(repo), os.path.basename(repo) + "-worktrees", args.item)
    if args.remove:
        wt = it.get("worktree") or path
        if os.path.isdir(wt):
            git(repo, "worktree", "remove", wt)
        git(repo, "worktree", "prune")
        try:
            os.rmdir(os.path.dirname(wt))  # the <repo>-worktrees folder, once it's empty
        except OSError:
            pass
        print(f"removed {wt}")
        return
    slug = re.sub(r"[^a-z0-9]+", "-", (it.get("title") or "").lower()).strip("-")[:30].rstrip("-") or "work"
    branch = (it.get("branch") or "").split(" ")[0] or f"item/{args.item}-{slug}"
    exists = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", branch], capture_output=True).returncode == 0
    if not os.path.isdir(path):
        git(repo, "worktree", "add", path, branch) if exists else git(repo, "worktree", "add", "-b", branch, path, args.base or "main")
    p = os.path.join(root, "items", args.item + ".md")
    text = open(p, encoding="utf-8").read()
    head, sep, body = text.partition("\n---\n")
    for k, v in (("branch", branch), ("worktree", path)):
        if re.search(rf"^{k}:", head, re.M):
            head = re.sub(rf"^{k}:.*$", lambda m, k=k, v=v: f"{k}: {v}", head, flags=re.M)  # v may hold backslashes
        else:
            head += f"\n{k}: {v}"
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(head + sep + body)
    print(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("--repo", required=True)
    i.add_argument("--name", required=True)
    i.add_argument("--milestones")
    sd = sub.add_parser("seed", help="milestones' 'What gets built' -> planned tasks; TODO / FIXME comments -> inbox")
    sd.add_argument("--repo", required=True)
    sd.add_argument("--no-milestones", action="store_true")
    sd.add_argument("--no-todos", action="store_true")
    ss = sub.add_parser("session-start", help="print what a new Claude session should know (the hook runs this)")
    ss.add_argument("--repo", required=True)
    hk = sub.add_parser("hook", help="install the session-start hook in <repo>/.claude/settings.local.json")
    hk.add_argument("--repo", required=True)
    fl = sub.add_parser("failure", help="file a failing test run outside the current item as an inbox bug (or note a repeat)")
    fl.add_argument("--repo", required=True)
    fl.add_argument("--command", dest="run_cmd", required=True, help="the command that failed, exactly as run")
    fl.add_argument("--exit", default="1", help="its exit code")
    fl.add_argument("--output", default="-", help="file with the run's output, or - for stdin")
    fl.add_argument("--during", help="the item Claude was working on")
    fl.add_argument("--title", help="default: 'Test failure: <first error line>'")
    fl.add_argument("--note", help="one line on why it's not part of --during")
    fl.add_argument("--links"); fl.add_argument("--priority"); fl.add_argument("--why")
    fl.add_argument("--tail", type=int, default=40, help="lines of output to keep")
    at = sub.add_parser("attention", help="(run by Claude Code hooks) show / clear a permission prompt on the Tracker")
    at.add_argument("--repo", required=True)
    us = sub.add_parser("usage", help="(run as the Claude Code status line) save the usage percentages for the Tracker")
    us.add_argument("--repo", required=True)
    us.add_argument("--then", help="your own status line command, base64: run after saving, its output printed instead")
    wt = sub.add_parser("worktree", help="parallel work: give an item its own git worktree (or --remove it)")
    wt.add_argument("--repo", required=True)
    wt.add_argument("--item", required=True)
    wt.add_argument("--base", help="branch to start from (default main)")
    wt.add_argument("--remove", action="store_true")
    rv = sub.add_parser("review", help="write .planner/review/<ID>.md (the item branch's diff) for the item page")
    rv.add_argument("--repo", required=True)
    rv.add_argument("--item", required=True)
    rv.add_argument("--base", help="branch to compare with (default main)")
    rv.add_argument("--max", type=int, default=400000, help="cut the diff at this many characters")
    args = ap.parse_args()
    if not os.path.isfile(PAGE):
        sys.exit(f"missing {PAGE}")
    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review, "failure": failure, "worktree": worktree, "attention": attention, "usage": usage}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
