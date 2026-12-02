---
id: FEAT-003
type: feature
title: Need to be able to cancel a current task, dequeue a queued task, and re-order queued tasks
status: verified
source: you
created: 2026-11-30
suggest_links: M1
suggest_priority: high
suggest_why: Right now a pressed Start can't be taken back, and the order is fixed by when you pressed it, so with five tasks queued this is the missing control. Three parts: Cancel on the item in doing (Claude stops, keeps the branch, moves it back to planned); Dequeue on a queued item (clears queued:, back to ▶ Start); and drag to reorder the queued ones (the order goes in the queued: chain). Same area as FEAT-002 (when the queue moves on), so the two fit in one pass.
approved: Proposed fix · 2026-11-30 17:55
branch: item/FEAT-003-queue-controls
base: item/FEAT-002-continue-queue
area: branches
---

## Proposed fix · 2026-11-30 17:55
- **Stop the current task.** The task in doing gets a **■ Stop** button on its row and its page. It sends `planner-cancel-<ID>`. Claude commits the unfinished work to the item's branch as "wip", moves the item back to planned and keeps `branch:`, so a later ▶ Start carries on from there. Then the next queued task starts. Nothing is merged and nothing is deleted.
- **Take a task out of the queue.** A queued task's button reads **Queued · after X** and gets a small **✕** beside it. Pressing ✕ clears `queued:`, so it's back to ▶ Start, and joins the task behind it to the one in front, so the queue stays one chain. This happens on the page alone: Claude reads `queued:` when it picks the next task, so no message is needed.
- **Reorder the queue.** At the top of the Roadmap, **Up next** lists the running task and then the queued ones in order, as a drag list like the roadmap's. Dragging rewrites the `queued: after …` chain. Claude always takes the task whose `queued:` names the one that just finished.
- Files: `assets/tracker.html` (Stop button, ✕, Up next), `references/tracker.md` (the cancel event, queue chain rules), `SKILL.md` (event list).

**Why this way:** the queue already lives in each task's `queued:` field (TASK-010), so dequeue and reorder are plain edits the page can make, and only Stop needs Claude, which has to commit and switch branches. Stop keeps the work instead of throwing it away. You can delete a branch later if you want, but you can't get lost work back.

**Risks:** stopping mid-edit leaves half-done code on the branch. It's committed as wip and not merged, and the next Start says it's resuming. If you reorder while Claude is picking the next task, Claude rereads the chain just before it starts.

**How I'd test it:** folder-mode run with three queued tasks: dequeue the middle one and check the chain; drag the last to the front and check the `queued:` fields; Stop on a doing task sends `cancel`. Then a real Stop on a scratch task to check the wip commit and the branch switch.

**With FEAT-002:** if you also plan FEAT-002 (continue without waiting for verify), Up next is where you'd see that, so I'd build them together.

## Summary
- **Up next**, at the top of the Roadmap: the task I'm on, then the queued ones in the order I'll take them. Drag a queued task up or down to change the order.
- **■ Stop** on the task I'm on (there, on its roadmap row and on its page). After you confirm, I save the unfinished work on its branch and move it back to planned. Nothing is merged or deleted, and ▶ Start later carries on from there.
- **✕** beside a queued task takes it out of the queue (back to ▶ Start); the task behind it moves up. **⇉** starts it now, in parallel, in its own worktree (this is BUG-004's request).
- The queue now lives entirely in the tasks' `queued:` lines, which the page edits itself. When I finish a task, I read the chain to pick the next, so your changes count right away.

## Evidence
- Folder-mode test with one running and three queued stand-in tasks: Up next listed "now TASK-950, 1 TASK-951, 2 TASK-952, 3 TASK-953", and the running task's button was **■ Stop**.
- Dragging the last task above the first gave the order 953, 951, 952, with `queued:` rewritten to after 950, after 953 and after 951.
- **✕** on 951 cleared its `queued:`, and 952 moved up to wait on 953.
- **⇉** on 952 cleared its `queued:` and sent `start` with `note: parallel with TASK-950`.
- **■ Stop** (after the confirm) sent `cancel TASK-950` and the button changed to "Stopping…". Screenshot of Up next checked.
- The rules now cover `cancel` (wip commit on the branch, back to planned, branch kept, nothing merged or deleted, then the next in the queue) and the queue chain.
- This branch is stacked on FEAT-002 (not merged yet), so its review shows only FEAT-003's changes, and its Merge & done also merges FEAT-002 first.

**To check:** on the Roadmap, look at Up next: BUG-002 and FEAT-004 are queued. Drag one, or press ✕ and then ▶ Start again. Here, the button should read **Merge & done (also merges FEAT-002)**.

## History
- 2026-11-30 17:54 created by you (quick-add)
- 2026-11-30 17:57 Claude suggested triage: links T2, priority high (pairs with FEAT-002)
- 2026-11-30 17:55 Claude proposed a fix (Stop, dequeue, Up next with drag to reorder); waiting for your approval
- 2026-11-30 17:57 you approved Claude's fix (Proposed fix · 2026-11-30 17:55) and it's queued after TASK-014
- 2026-11-30 17:58 Claude queued it after FEAT-002, which it pairs with (one task at a time, in the order you pressed Start)
- 2026-11-30 18:16 Claude started it on branch item/FEAT-003-queue-controls, stacked on FEAT-002 (done, not merged yet), building the approved fix
- 2026-11-30 18:18 Claude marked it done on branch item/FEAT-003-queue-controls (stacked on FEAT-002); waiting for you to review
- 2026-11-30 18:19 you verified it
- 2026-11-30 18:20 Claude merged item/FEAT-003-queue-controls into main and deleted the branch
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): suggest_links T2 → M1; area → branches (triage suggested T2)
