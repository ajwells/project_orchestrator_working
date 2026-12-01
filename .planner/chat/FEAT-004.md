---
id: FEAT-004
---

## you · 2026-11-30 18:07
provide a picture mockup

## Claude · 2026-11-30 18:08
Here's how it would look. Two places: the **task's own page** gets a live panel at the top, and the **roadmap row** shows the current step under the task.

**1 · On the task page** (while I'm working on it)

```html
<svg viewBox="0 0 620 300" xmlns="http://www.w3.org/2000/svg" font-family="system-ui, sans-serif" style="width:100%;max-width:620px">
  <rect x="1" y="1" width="618" height="298" rx="12" fill="#3b5bdb" fill-opacity="0.07" stroke="#3b5bdb" stroke-opacity="0.6"/>
  <circle cx="22" cy="26" r="6" fill="#2b8a3e"><animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></circle>
  <text x="36" y="31" font-size="14" font-weight="700" fill="currentColor">Claude is working on this</text>
  <text x="604" y="31" font-size="12" text-anchor="end" fill="currentColor" opacity="0.6">started 18:07 · 14 min · last update 1 min ago</text>
  <rect x="16" y="46" width="588" height="40" rx="8" fill="#ffffff" fill-opacity="0.85" stroke="#3b5bdb" stroke-opacity="0.35"/>
  <text x="30" y="64" font-size="11" fill="#3b5bdb" font-weight="700">NOW</text>
  <text x="30" y="79" font-size="13.5" fill="#1d1d1f">Testing worktree add / remove on a scratch repo</text>
  <text x="16" y="110" font-size="11" font-weight="700" fill="currentColor" opacity="0.6">STEPS SO FAR</text>
  <line x1="27" y1="122" x2="27" y2="208" stroke="currentColor" stroke-opacity="0.25" stroke-width="2"/>
  <circle cx="27" cy="126" r="5" fill="#2b8a3e"/><text x="42" y="130" font-size="12.5" fill="currentColor">Planning parallel starts in git worktrees</text><text x="604" y="130" font-size="11.5" text-anchor="end" fill="currentColor" opacity="0.55">18:07 · 3 min</text>
  <circle cx="27" cy="152" r="5" fill="#2b8a3e"/><text x="42" y="156" font-size="12.5" fill="currentColor">planner.py worktree: create, record on the item</text><text x="604" y="156" font-size="11.5" text-anchor="end" fill="currentColor" opacity="0.55">18:10 · 6 min</text>
  <circle cx="27" cy="178" r="5" fill="#2b8a3e"/><text x="42" y="182" font-size="12.5" fill="currentColor">Start button: queue or run in parallel</text><text x="604" y="182" font-size="11.5" text-anchor="end" fill="currentColor" opacity="0.55">18:16 · 4 min</text>
  <circle cx="27" cy="204" r="5" fill="none" stroke="#3b5bdb" stroke-width="2"/><text x="42" y="208" font-size="12.5" font-weight="600" fill="#3b5bdb">Testing worktree add / remove on a scratch repo</text><text x="604" y="208" font-size="11.5" text-anchor="end" fill="#3b5bdb">18:20 · now</text>
  <line x1="16" y1="226" x2="604" y2="226" stroke="currentColor" stroke-opacity="0.15"/>
  <text x="16" y="248" font-size="11" font-weight="700" fill="currentColor" opacity="0.6">NEXT</text>
  <text x="70" y="248" font-size="12.5" fill="currentColor">Docs, then mark it done with evidence</text>
  <text x="16" y="274" font-size="11" font-weight="700" fill="#c92a2a">BLOCKED ON</text>
  <text x="96" y="274" font-size="12.5" fill="currentColor" opacity="0.6">nothing</text>
  <rect x="514" y="256" width="90" height="28" rx="7" fill="none" stroke="#c92a2a" stroke-opacity="0.7"/>
  <text x="559" y="275" font-size="12.5" text-anchor="middle" fill="#c92a2a" font-weight="600">■ Stop</text>
</svg>
```

- **Now** is the step I last reported; it updates by itself while the page is open.
- **Steps so far** is a timeline of every step with when it started and how long it took, so you can see where the time went. It's kept with the task, so it's still there afterwards.
- **Next** and **Blocked on** come from the task's Progress note. Blocked on turns red when it isn't "nothing".
- **■ Stop** is FEAT-003's button, placed here.
- If I haven't reported anything for 15 minutes, the dot turns grey and it says "no update for 15 min".

**2 · On the roadmap** (the task's row)

```html
<svg viewBox="0 0 620 92" xmlns="http://www.w3.org/2000/svg" font-family="system-ui, sans-serif" style="width:100%;max-width:620px">
  <rect x="1" y="1" width="618" height="52" rx="8" fill="#ffffff" fill-opacity="0.9" stroke="currentColor" stroke-opacity="0.2"/>
  <text x="14" y="32" font-size="11.5" font-family="ui-monospace, monospace" fill="#3b5bdb">TASK-022</text>
  <text x="84" y="32" font-size="13.5" fill="#1d1d1f">Start in parallel (worktrees)</text>
  <rect x="440" y="17" width="54" height="20" rx="10" fill="#3b5bdb" fill-opacity="0.15"/><text x="467" y="31" font-size="11" text-anchor="middle" fill="#3b5bdb" font-weight="600">doing</text>
  <rect x="506" y="13" width="100" height="28" rx="7" fill="none" stroke="currentColor" stroke-opacity="0.3"/><text x="556" y="32" font-size="12.5" text-anchor="middle" fill="#1d1d1f">▸ More</text>
  <circle cx="22" cy="72" r="4.5" fill="#2b8a3e"><animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></circle>
  <text x="34" y="76" font-size="12.5" fill="currentColor" opacity="0.75">Testing worktree add / remove on a scratch repo · step 4 · 14 min</text>
</svg>
```

- One quiet line under the row: the current step, which step it is and how long so far. Click it to open the task's panel.
- With parallel work (TASK-022, which I'm building now) each running task shows its own line.

Does this match what you had in mind? If you want something different, such as a separate "Claude" tab listing every task I'm on or a smaller panel, say so here and I'll redraw it.

## you · 2026-11-30 18:09
yes that works accept this as a proposed fix

## Claude · 2026-11-30 18:09
Done: it's written up as the **Proposed fix** on this task, so **▶ Approve & start** and **Not this…** are now just above this chat. The write-up adds one thing the mockup didn't show: where the steps come from. Each progress report I make is also saved to a small per-task log, so the timeline stays after I finish.

Approving it also plans the task. It then queues behind what's already waiting (TASK-022 now, then FEAT-002, FEAT-003, BUG-002). It sits well next to FEAT-003, since the panel is where Stop goes.

