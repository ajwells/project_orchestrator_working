#!/usr/bin/env python3
"""Set up and inspect a repo's .planner folder (standard library only).

  py planner.py init --repo PATH --name "Project name" [--milestones FILE]
  py planner.py seed --repo PATH      milestones -> planned tasks, TODO / FIXME -> inbox (safe to rerun)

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
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "assets", "tracker.html")
DIRS = ["milestones", "items", "decisions", "explain", "chat", "queue", "status", "events", "rounds", "feedback"]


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
    args = ap.parse_args()
    if not os.path.isfile(PAGE):
        sys.exit(f"missing {PAGE}")
    return {"init": init, "seed": seed}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
