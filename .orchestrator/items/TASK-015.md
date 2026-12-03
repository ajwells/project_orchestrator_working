---
id: TASK-015
type: task
title: Test failures from Claude's runs → inbox
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T3:Test failures from Claude's runs → inbox
branch: item/TASK-015-test-failures
area: bugs
---

## What it is
When one of Claude's own test runs fails on something outside the item it's working on, Claude files the failure as an inbox item instead of losing it.

## Summary
- When a test run I make while working on a task fails on something the task didn't cause, I file it in your inbox instead of quietly fixing it on the wrong branch or forgetting it. New command: `planner.py failure`.
- The inbox bug holds the command, the exit code, the first real error line and the last 40 lines of output, plus my triage suggestion. The triage card says **from a failing test run · found while working on TASK-…**.
- The same failure again doesn't make a second item. It adds "Claude saw the same failure again" to the open one, so you can see how often it happens.
- Code blocks in items (like the test output) now show as a proper boxed block instead of loose lines, everywhere on the page.
- The skill's rules say when to use it: only for failures outside the task (failing on main too, or in code the task doesn't touch), and note it in the progress note. If it blocks the task, it goes under **Blocked on** instead.

## Evidence
- On a scratch copy of `.planner`: a pytest-style failing run created BUG-003, titled "Test failure: AssertionError: CRC 0x1f2e != 0x9a01 at offset 4096", with `found_during: TASK-015`, the triage I passed in and the output in a code block.
- A second run with different numbers (`0x77aa`, `offset 8192`) and no `FAILED` line was recognised as the same failure and only added "saw the same failure again" to BUG-003. A different command made a separate item.
- I fixed two problems the test found: the first version keyed on the `FAILED` summary line, so the repeat wasn't recognised (it now prefers the specific `…Error:` line); and an option called `--cmd` clashed with the command-line parser (renamed to `--command`).
- Screenshot of the triage card checked: the source line, the failure block and the suggestion all show.

**To check:** nothing to click for this one. It shows up the next time one of my runs fails outside the task I'm on. If you want to see a card now, ask in this task's chat and I'll file a sample.

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 17:44 you pressed Start (queued after TASK-011)
- 2026-11-30 17:49 Claude queued it after TASK-014: one task at a time, in the order you pressed Start
- 2026-11-30 18:03 Claude started it on branch item/TASK-015-test-failures (TASK-014 is merged)
- 2026-11-30 18:06 Claude marked it done on branch item/TASK-015-test-failures; waiting for you to review
- 2026-11-30 18:07 you verified it
- 2026-11-30 18:07 Claude merged item/TASK-015-test-failures into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T3 → M1; area → bugs (it was in T3)
