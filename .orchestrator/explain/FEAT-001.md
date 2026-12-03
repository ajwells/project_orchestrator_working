---
id: FEAT-001
updated: 2026-11-30 07:48
---

## Level 1 · 2026-11-30 07:48
**What it is.** Today one Claude session listens for one project. The waiter (`serve_board.py wait --planner <folder>`) writes "Claude is listening" into that project's `.planner/status/claude.json` every 5 seconds. If you open the Tracker for a second project (msgdef, say) while this session runs, it shows **Claude not connected**, and its buttons go nowhere until a session starts in that repo.

**Two ways to read "more than one project":**

| | what it means | what it takes |
|---|---|---|
| **A. One Claude, many projects** | one session listens to several `.planner` folders and answers buttons from any of them | effort **M**: `wait` takes `--planner` more than once, events say which project they're from, and Claude switches repos to answer. Risky: one session's context fills with several projects. |
| **B. One Claude per project** (today's design) | each repo has its own session; the page says clearly which project is connected and queues the rest | effort **S**: the strip names the session's project, and buttons on an unconnected project go to its queue (TASK-010, already planned in T2). |

**Where it fits.** T2, next to the queue (TASK-010) and the session-start hook. B mostly comes free with those. A would be extra work on top.

**My suggestion: B.** It matches how you've used it so far, a session per repo with the user starting each stage, and it keeps every session's memory focused on one project. If you agree, I'd **merge this into TASK-010** rather than keep it as a separate feature. If you really do want one Claude watching several projects at once, plan A as its own T2 item, medium priority.
