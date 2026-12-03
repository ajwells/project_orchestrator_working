---
id: FEAT-021
type: feature
title: Package the skill to share as project-orchestrator
status: verified
source: you
created: 2026-12-02
round: FEAT-021-plan-2.html
area: other
branch: item/FEAT-021-package-the-skill-to-share-as
worktree: D:\claude\planning_skill-worktrees\FEAT-021
---

## What it is
Make `skill/planner` easy for others to install and use:
- **A README** for people who haven't seen it: what the planner is, what it needs (Claude Code, Python 3, a browser; no installs), the three ways to install it (copy the folder into `~/.claude/skills/`, commit it in a shared repo under `.claude/skills/`, or install it as a plugin), how to start ("start planning skill"), and a screenshot or two of the Tracker and a round.
- **A plugin manifest**, so people can run `/plugin marketplace add <you>/<repo>` and then `/plugin install planner`: `.claude-plugin/plugin.json` (name, version, description) and a marketplace file, with the skill placed where a plugin expects it.
- **Only the skill gets shared:** this repo's own `.planner/`, `mockups/` and `feedback/` are your project's data and stay out of the package.

From your project chat (2026-12-02 18:35 "how can I share this skill with others?", then 18:38 "make an item to package it with readme and plugin manifest").

**Open questions** for a discovery round:
- Ship it from this repo, or from a separate public repo?
- What to call the plugin and set as its version?
- Which screenshots to include?
- Should the README also cover the Tracker's buttons, or just installing?

Note: there's no git remote yet, so publishing needs one (you'd create it; I won't push without asking).

## What gets built
From round FEAT-021-plan-2.html:
- [ ] Rename to project-orchestrator everywhere: the skill (SKILL.md name and wording), the scripts (planner.py → orchestrator.py), page titles, and each project's folder (.planner/ → .orchestrator/)
- [ ] A one-time move command for existing projects (moves .planner/ to .orchestrator/ and fixes the paths inside); run it on this project
- [ ] One command builds the package folder: .claude-plugin/plugin.json and marketplace.json (name project-orchestrator, version 0.1.0), skills/project-orchestrator/, README.md, and nothing from this project's data
- [ ] The README: what it is, what you need, the 3 ways to install, how to start, a short tour of the Tracker's buttons, screenshots of the Tracker and a round, and how it stores things
- [ ] Done when: a fresh folder with only the package installs and starts it; the README alone is enough to get going; none of this project's data is in the package; one command rebuilds the package

## Summary
- The skill is renamed **project-orchestrator** on its branch: the folder `skill/project-orchestrator`, `orchestrator.py`, "Project Orchestrator" in page titles, and `.orchestrator/` for each project's data. Old commands keep working: `--planner` and `/planner` are still accepted.
- `migrate_folder.py --repo .` moves an existing project over once. It moves `.planner/` to `.orchestrator/` and fixes the paths inside, the hooks, the status line and `.gitignore`. It's safe to run again and has `--dry-run`. It hasn't been run on this project yet; that happens at merge.
- `py tools/build_package.py --out <dir>` builds the shareable package in one command: the plugin manifest and marketplace file (version 0.1.0), the skill, the README and its 2 screenshots. It refuses to include any project data.
- The README covers all 7 parts you picked, including the 3 ways to install and "start project orchestrator".

## Evidence
- The package was built to a scratch folder: 14 files, with no `.planner`, `.orchestrator`, mockups or feedback in it.
- A fresh folder with only the packaged skill installed: init and serve worked, the Tracker opened with 0 script errors, and `session-start` printed the new commands.
- The move command, on a copy of this repo's data: the folder moved, and all 6 hook and status-line commands now point at `orchestrator.py`. A second run says "already moved".
- The rename is one script, `tools/rename_to_orchestrator.py`. A second run says "nothing to change". A rehearsed merge against fake FEAT-019 edits cleared every conflict by rerunning it.

**To check:**
- The README screenshots show this project's own Tracker, with its item titles. Retake them if that shouldn't be public.
- marketplace.json's owner is your git name; `--owner` changes it.
- The README uses `<github-user>` until the GitHub repo exists.
- Merging this renames the live skill folder, so the server and waiter restart afterwards. It merges last, after FEAT-019 and FEAT-022.

## History
- 2026-12-02 18:38 made from your project chat; in the inbox
- 2026-12-02 20:40 Claude made discovery round 1 (FEAT-021-discover): which repo, name and version, README contents, done-when
- 2026-12-02 20:50 you answered round 1 (separate repo, all 7 README parts, 4 done-when lines; D-132..D-135) and asked for a new name; Claude made round 2 (FEAT-021-discover-2)
- 2026-12-02 20:54 you answered round 2: rename everything with a move for old projects (D-139), and suggested 'Claude Code Project Orchestrator'; Claude made round 3 (FEAT-021-discover-3)
- 2026-12-02 20:56 you answered round 3 (project-orchestrator, D-142) and chose Propose the plan; Claude made the plan page FEAT-021-plan
- 2026-12-02 20:59 you asked on the plan page how the marketplace finds the skill; Claude answered it on a revised plan page (FEAT-021-plan-2), plan unchanged
- 2026-12-02 21:00 planned through round FEAT-021-plan-2.html (you approved the plan): area other, 5 build line(s) as its checklist; no milestone change
- 2026-12-02 21:01 you pressed Start
- 2026-12-02 21:02 you pressed Start while FEAT-019 was in progress; Claude queued it after FEAT-019 (the rename touches the same files)
- 2026-12-02 21:03 you started it now, in parallel with FEAT-019
- 2026-12-02 21:03 you asked for it in parallel with FEAT-019; Claude started it in its own worktree on item/FEAT-021-package-the-skill-to-share-as
- 2026-12-02 22:25 Claude built it (in its worktree); done, waiting for your review. Merge it last: it reruns the rename on top of FEAT-019 and FEAT-022
- 2026-12-03 05:53 you verified it
- 2026-12-03 17:58 merged to main by Claude (you pressed Merge & done at 05:53; held back until now, the rename rerun on main's newer skill)
