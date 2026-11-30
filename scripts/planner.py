#!/usr/bin/env python3
"""Set up and inspect a repo's .planner folder (standard library only).

  py planner.py init --repo PATH --name "Project name" [--milestones FILE]

Creates (never overwrites existing files):

  .planner/
    project.md          name of the project
    planner.html        the Tracker page; open it in Chrome / Edge and pick
                        this folder to use it without any server
    milestones/         one file per milestone (M1.md …), Markdown with a header
    items/              one file per bug / feature / task (BUG-014.md …)
    decisions/          one file per decision (T4)
    queue/  status/  events/   requests to Claude and Claude's live status (T2)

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
PAGE = os.path.join(HERE, "..", "planner", "tracker.html")
DIRS = ["milestones", "items", "decisions", "queue", "status", "events"]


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
    write_new(gi, "# live state, not history\nstatus/\nevents/\nworktrees/\n")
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("--repo", required=True)
    i.add_argument("--name", required=True)
    i.add_argument("--milestones")
    args = ap.parse_args()
    if not os.path.isfile(PAGE):
        sys.exit(f"missing {PAGE}")
    return {"init": init}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
