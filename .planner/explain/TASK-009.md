---
id: TASK-009
updated: 2026-11-30 07:37
---

## Level 1 · 2026-11-30 07:37
**What it is.** A **Start** button on a planned item. It's how you tell Claude "work on this one now" from the page instead of typing it in the terminal.

**Why it matters.** It covers three answers from your tracking rounds:
- *A branch per item, merged by you.* Nothing lands on `main` until you press Merge & done in review (TASK-011).
- *One worker by default.* Start in parallel (TASK-022) comes later as an option.
- *A progress note on the item,* so a new session, or you the next morning, can see where things stand without asking.

**How it'll work:**
- Press **Start** on a planned item. The page sends a `planner-start-<ID>` event, which wakes Claude the same way Explain more just did.
- Claude creates a branch such as `item/TASK-009-start-button`, moves the item to **doing** and adds a line to its history.
- While working, Claude keeps a short `## Progress` section on the item up to date: what's done, what's next, anything blocking.
- The strip at the top shows the live step, e.g. *Claude · TASK-009 · running tests (3/5)*.
- When it's finished, the item moves to **review** with its evidence. That's where TASK-011's review page takes over.

```html
<svg viewBox="0 0 640 130" font-family="system-ui" font-size="13">
  <defs><marker id="a9" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#8b93a7"/></marker></defs>
  <g fill="none" stroke="#8b93a7" stroke-width="1.4">
    <rect x="6" y="40" width="110" height="46" rx="8" stroke="#7c8cff"/><rect x="166" y="40" width="120" height="46" rx="8"/>
    <rect x="336" y="6" width="140" height="40" rx="8"/><rect x="336" y="80" width="140" height="40" rx="8"/><rect x="526" y="40" width="108" height="46" rx="8" stroke="#4fbf7a"/>
    <path d="M116 63H162" marker-end="url(#a9)"/><path d="M286 56L332 30" marker-end="url(#a9)"/><path d="M286 70L332 96" marker-end="url(#a9)"/>
    <path d="M476 30L522 54" marker-end="url(#a9)"/><path d="M476 96L522 72" marker-end="url(#a9)"/>
  </g>
  <g fill="currentColor" text-anchor="middle">
    <text x="61" y="60">you press</text><text x="61" y="76" font-weight="600">Start</text>
    <text x="226" y="60">Claude wakes</text><text x="226" y="76" font-size="11.5" opacity=".7">planner-start event</text>
    <text x="406" y="25">branch + doing</text><text x="406" y="39" font-size="11.5" opacity=".7">item/TASK-009-…</text>
    <text x="406" y="99">progress note</text><text x="406" y="113" font-size="11.5" opacity=".7">+ live strip</text>
    <text x="580" y="60">review</text><text x="580" y="76" font-size="11.5" opacity=".7">TASK-011</text>
  </g>
</svg>
```

**Still open (I'll use these unless you say otherwise):**
- **Another item already in doing:** Start asks whether to pause that one or queue this one, rather than running two at once.
- **Uncommitted changes on your working copy:** Claude stops and asks you before branching, and never stashes your work silently.
- **No Claude session running:** the press goes to the queue (TASK-010) and is picked up when a session starts.
