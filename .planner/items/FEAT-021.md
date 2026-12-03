---
id: FEAT-021
type: feature
title: Package the skill to share: a README and a plugin manifest
status: inbox
source: you
created: 2026-12-02
suggest_area: other
suggest_priority: medium
suggest_type: feature
suggest_why: It's packaging, not part of the Tracker or the rounds, so it goes in other. Medium: nothing is broken, but it's what lets anyone else use the skill.
round: FEAT-021-plan-2.html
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

## History
- 2026-12-02 18:38 made from your project chat; in the inbox
- 2026-12-02 20:40 Claude made discovery round 1 (FEAT-021-discover): which repo, name and version, README contents, done-when
- 2026-12-02 20:50 you answered round 1 (separate repo, all 7 README parts, 4 done-when lines; D-132..D-135) and asked for a new name; Claude made round 2 (FEAT-021-discover-2)
- 2026-12-02 20:54 you answered round 2: rename everything with a move for old projects (D-139), and suggested 'Claude Code Project Orchestrator'; Claude made round 3 (FEAT-021-discover-3)
- 2026-12-02 20:56 you answered round 3 (project-orchestrator, D-142) and chose Propose the plan; Claude made the plan page FEAT-021-plan
- 2026-12-02 20:59 you asked on the plan page how the marketplace finds the skill; Claude answered it on a revised plan page (FEAT-021-plan-2), plan unchanged
