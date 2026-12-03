#!/usr/bin/env python3
"""FEAT-021: build the shareable package (a Claude Code plugin + marketplace) from the skill source.

  py tools/build_package.py --out <folder> [--version 0.1.0] [--owner "Your name"]

Writes, replacing whatever was there (except a .git folder, so --out can be a clone of the
package's own repo):

  <out>/.claude-plugin/plugin.json        name project-orchestrator, version, description
  <out>/.claude-plugin/marketplace.json   a marketplace listing that one plugin, source "./"
  <out>/skills/project-orchestrator/      skill/project-orchestrator (no __pycache__)
  <out>/README.md, <out>/docs/            from package/

Nothing else from this repo: no .orchestrator/ or .planner/ data, no mockups/, feedback/ or
examples/. It checks that before finishing. Standard library only.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

NAME = "project-orchestrator"
DESCRIPTION = ("Plan and run a software project in your browser: Claude asks in short visual rounds, "
               "nothing is built until you approve the plan, and a Tracker page holds the work, "
               "decisions and Claude's live progress as plain files in your repo.")
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILL = os.path.join(REPO, "skill", NAME)
PKG = os.path.join(REPO, "package")
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "Thumbs.db")
FORBIDDEN = {".orchestrator", ".planner", "mockups", "feedback", "examples", ".claude"}


def git_user():
    try:
        return subprocess.run(["git", "config", "user.name"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def main():
    ap = argparse.ArgumentParser(description="build the project-orchestrator plugin package")
    ap.add_argument("--out", required=True, help="the package folder (created; its contents are replaced, a .git kept)")
    ap.add_argument("--version", default="0.1.0")
    ap.add_argument("--owner", help="marketplace owner name (default: git config user.name)")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if not os.path.isfile(os.path.join(SKILL, "SKILL.md")):
        sys.exit(f"no skill at {SKILL} (run tools/rename_to_orchestrator.py first?)")
    if out == REPO or REPO.startswith(out + os.sep) or out.startswith(SKILL):
        sys.exit("--out must be a folder outside this repo's source")

    os.makedirs(out, exist_ok=True)
    for n in os.listdir(out):
        if n == ".git":
            continue
        p = os.path.join(out, n)
        shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)

    shutil.copytree(SKILL, os.path.join(out, "skills", NAME), ignore=IGNORE)
    shutil.copyfile(os.path.join(PKG, "README.md"), os.path.join(out, "README.md"))
    if os.path.isdir(os.path.join(PKG, "docs")):
        shutil.copytree(os.path.join(PKG, "docs"), os.path.join(out, "docs"), ignore=IGNORE)

    plugin = {"name": NAME, "version": a.version, "description": DESCRIPTION}
    owner = a.owner or git_user() or NAME
    market = {"name": NAME, "owner": {"name": owner},
              "plugins": [{"name": NAME, "source": "./", "description": DESCRIPTION, "version": a.version}]}
    cp = os.path.join(out, ".claude-plugin")
    os.makedirs(cp, exist_ok=True)
    for fn, data in (("plugin.json", plugin), ("marketplace.json", market)):
        with open(os.path.join(cp, fn), "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")

    # nothing of this project's own data
    files = []
    for d, dirs, fs in os.walk(out):
        dirs[:] = [x for x in dirs if x != ".git"]
        bad = FORBIDDEN.intersection(dirs)
        if bad:
            sys.exit(f"package check failed: {sorted(bad)} in {d}")
        files += [os.path.relpath(os.path.join(d, x), out).replace("\\", "/") for x in fs]
    print(f"built {out} ({len(files)} files, version {a.version})")
    for f in sorted(files):
        print("  " + f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
