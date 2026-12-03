#!/usr/bin/env python3
"""FEAT-021: rename the planner skill to project-orchestrator (standard library only).

  py tools/rename_to_orchestrator.py [--repo .] [--dry-run]

Re-runnable. It only touches the skill source, examples/ and the repo's .gitignore (never
.planner/ / .orchestrator/ data, mockups/ or feedback/):

  - skill/planner/**            -> skill/project-orchestrator/**  (a file already there is replaced,
                                   so code merged into skill/planner later is renamed too)
  - scripts/planner.py          -> scripts/orchestrator.py
  - text in the skill: .planner -> .orchestrator, planner.py -> orchestrator.py, planner.html ->
    orchestrator.html, --planner -> --orchestrator (the flag keeps --planner as an alias),
    the /planner page -> /orchestrator (/planner still served), "Planner" -> "Project Orchestrator"
  - examples/*/.planner         -> examples/*/.orchestrator (its planner.html -> orchestrator.html)

Left alone on purpose (internal names nothing outside sees, so live pages keep working): the
`planner-<event>-<ID>` event names, POST /__planner_event, localStorage / IndexedDB keys, and Python
variable names. scripts/migrate_folder.py is never edited: it has to name the old folder.

Running it on an already renamed tree changes nothing. Afterwards: git add -A skill examples .gitignore
"""
import argparse
import os
import re
import shutil
import sys

OLD = os.path.join("skill", "planner")
NEW = os.path.join("skill", "project-orchestrator")
FILE_RENAMES = {"scripts/planner.py": "scripts/orchestrator.py"}
SKIP = {"scripts/migrate_folder.py"}          # names .planner on purpose
TEXT_EXT = {".py", ".md", ".html", ".js", ".css", ".json", ".txt"}
KEEP = re.compile(r"<!-- keep -->.*?<!-- /keep -->", re.S)   # regions never rewritten

# exact strings that must survive the general rules below (the backward-compatible aliases)
PROTECT = [
    '("/orchestrator", "/orchestrator/", "/planner", "/planner/")',
    '"--orchestrator", "--planner", dest="planner"',
]

ALIASES = [  # applied first, then protected: the server still answers /planner, the CLI still takes --planner
    (r'u\.path in \("/planner", "/planner/"\)', 'u.path in ("/orchestrator", "/orchestrator/", "/planner", "/planner/")'),
    (r'add_argument\("--planner"', 'add_argument("--orchestrator", "--planner", dest="planner"'),
]

RULES = [  # (pattern, replacement), in order
    # the skill folder and the main script
    (r'\bskill(s?)([\\/])planner\b', r'skill\1\2project-orchestrator'),
    (r'\bimport planner\b', 'import orchestrator'),
    (r'\bplanner\.py\b', 'orchestrator.py'),
    (r'\bplanner\.html\b', 'orchestrator.html'),
    # the project folder (not `x.planner` property / attribute access)
    (r'(?<![\w$\]])\.planner\b', '.orchestrator'),
    # the CLI flag in docs and messages (not the quoted alias)
    (r'--planner\b(?!["\'])', '--orchestrator'),
    # the Tracker's address
    (r'(?<![\w.\-/<>])/planner\b(?![\w.\-])', '/orchestrator'),
    (r'(?<=[>:\d])/planner\b(?![\w.\-])', '/orchestrator'),
    # the product name
    (r'^name: planner(?=\r?$)', 'name: project-orchestrator'),
    (r'(?<=<)planner(?=>)', 'orchestrator'),   # the <planner> folder in comments
    (r'''even if they don't say "planner"''', '''even if they don't name it (e.g. "start project orchestrator")'''),
    (r'\bthe planner skill\b', 'the project-orchestrator skill'),
    (r'\bplanner (server|project)\b', r'Project Orchestrator \1'),
    (r'(?<![\w$])Planner(?![\w$])', 'Project Orchestrator'),
]

# added once, after the first line that matches the anchor (or at the end)
INSERTS = {
    "SKILL.md": ("migrate_folder.py", r"^- `scripts/orchestrator\.py`",
                 "<!-- keep -->\n- `scripts/migrate_folder.py --repo .`: a project from before the rename (a `.planner/` folder and no "
                 "`.orchestrator/`) is moved once: the folder, its Tracker copy, the hooks and status line in "
                 "`.claude/settings*.json` and the repo's `.gitignore`. Run it when you find a `.planner/` folder, with the "
                 "server stopped, then commit.\n<!-- /keep -->\n", "before"),
}


def rewrite(text):
    keep = []

    def hide(s):
        keep.append(s)
        return f"\x00{len(keep) - 1}\x00"

    text = KEEP.sub(lambda m: hide(m.group(0)), text)
    for pat, rep in ALIASES:
        text = re.sub(pat, rep, text, flags=re.M)
    for p in PROTECT:
        text = text.replace(p, hide(p))
    for pat, rep in RULES:
        text = re.sub(pat, rep, text, flags=re.M)
    for _ in range(3):  # nested hides
        text = re.sub("\x00(\\d+)\x00", lambda m: keep[int(m.group(1))], text)
    return text


def rel(path, base):
    return os.path.relpath(path, base).replace("\\", "/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    old, new = os.path.join(repo, OLD), os.path.join(repo, NEW)
    changed = []

    def do(msg, fn=None):
        changed.append(msg)
        print(("  would " if a.dry_run else "  ") + msg)
        if fn and not a.dry_run:
            fn()

    # 1. skill/planner -> skill/project-orchestrator (a newer file in the old folder wins)
    if os.path.isdir(old):
        for d, dirs, files in os.walk(old):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for f in files:
                src = os.path.join(d, f)
                r = rel(src, old)
                r = FILE_RENAMES.get(r, r)
                dst = os.path.join(new, *r.split("/"))

                def mv(src=src, dst=dst):
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    if os.path.exists(dst):
                        os.remove(dst)
                    shutil.move(src, dst)
                do(f"move {rel(src, repo)} -> {rel(dst, repo)}", mv)
        do(f"remove {OLD}", lambda: shutil.rmtree(old, ignore_errors=True))
    if not os.path.isdir(new) and not a.dry_run:
        sys.exit(f"no {OLD} or {NEW} under {repo}")
    for o, n in FILE_RENAMES.items():  # an old-named file merged straight into the new folder
        so, sn = os.path.join(new, *o.split("/")), os.path.join(new, *n.split("/"))
        if os.path.isfile(so):
            do(f"rename {rel(so, repo)} -> {rel(sn, repo)}", lambda so=so, sn=sn: os.replace(so, sn))

    # 2. examples/*/.planner -> .orchestrator
    ex = os.path.join(repo, "examples")
    for name in sorted(os.listdir(ex)) if os.path.isdir(ex) else []:
        po, pn = os.path.join(ex, name, ".planner"), os.path.join(ex, name, ".orchestrator")
        if os.path.isdir(po) and not os.path.exists(pn):
            do(f"move examples/{name}/.planner -> .orchestrator", lambda po=po, pn=pn: os.rename(po, pn))
        base = pn if os.path.isdir(pn) else po
        ph = os.path.join(base, "planner.html")
        if os.path.isfile(ph):
            do(f"rename examples/{name}/.orchestrator/planner.html -> orchestrator.html",
               lambda ph=ph, base=base: os.replace(ph, os.path.join(base, "orchestrator.html")))

    # 3. the text
    targets = []
    if os.path.isdir(new):
        for d, dirs, files in os.walk(new):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for f in files:
                p = os.path.join(d, f)
                if os.path.splitext(f)[1].lower() in TEXT_EXT and rel(p, new) not in SKIP:
                    targets.append(p)
    gi = os.path.join(repo, ".gitignore")
    if os.path.isfile(gi):
        targets.append(gi)
    for p in targets:
        with open(p, encoding="utf-8", newline="") as f:
            text = f.read()
        out = rewrite(text)
        r = rel(p, new) if p.startswith(new) else None
        if r in INSERTS:
            marker, anchor, block, where = INSERTS[r]
            if marker not in out:
                m = re.search(anchor, out, re.M)
                if m and where == "before":
                    out = out[:m.start()] + block + out[m.start():]
                else:
                    out = out.rstrip("\n") + "\n" + block
        if out != text:
            def wr(p=p, out=out):
                with open(p, "w", encoding="utf-8", newline="") as f:
                    f.write(out)
            do(f"rewrite {rel(p, repo)}", wr)

    # 4. the example's Tracker copy is the current page
    tr = os.path.join(new, "assets", "tracker.html")
    for name in sorted(os.listdir(ex)) if os.path.isdir(ex) else []:
        oh = os.path.join(ex, name, ".orchestrator", "orchestrator.html")
        if os.path.isfile(oh) and os.path.isfile(tr):
            with open(oh, "rb") as f1, open(tr, "rb") as f2:
                same = f1.read() == f2.read()
            if not same:
                do(f"refresh examples/{name}/.orchestrator/orchestrator.html", lambda oh=oh: shutil.copyfile(tr, oh))

    print(f"{'would change' if a.dry_run else 'changed'} {len(changed)} thing(s)" if changed else "nothing to change: already renamed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
