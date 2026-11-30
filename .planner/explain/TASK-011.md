---
id: TASK-011
updated: 2026-11-30 08:05
---

## Level 1 · 2026-11-30 08:05
**What it is.** When Claude finishes an item, the item's own page becomes the place you review it. You don't read a terminal or open the diff first.

**Why it matters.** In Explore round 2 you picked summary-first review: you want to know *what changed and why* before looking at code, and to merge from the same page.

**How it'll work:**
- Claude moves the item to **review** and writes three short sections on it: *What changed*, *Why this way*, *Evidence* (tests run, screenshots).
- Below that sits the diff of the item's branch, folded by file.
- **Merge & done** merges the branch into `main` (the server runs git) and marks the item done. **Reopen** sends it back to Claude with your note.

```html
<svg viewBox="0 0 640 120" font-family="system-ui" font-size="13">
  <defs><marker id="a11" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#8b93a7"/></marker></defs>
  <g fill="none" stroke="#8b93a7" stroke-width="1.4">
    <rect x="6" y="38" width="120" height="44" rx="8"/><rect x="176" y="38" width="130" height="44" rx="8"/>
    <rect x="356" y="38" width="120" height="44" rx="8" stroke="#7c8cff"/><rect x="526" y="8" width="108" height="40" rx="8" stroke="#4fbf7a"/><rect x="526" y="72" width="108" height="40" rx="8"/>
    <path d="M126 60H172" marker-end="url(#a11)"/><path d="M306 60H352" marker-end="url(#a11)"/><path d="M476 52L522 30" marker-end="url(#a11)"/><path d="M476 68L522 90" marker-end="url(#a11)"/>
  </g>
  <g fill="currentColor" text-anchor="middle">
    <text x="66" y="65">doing (branch)</text><text x="241" y="58">Claude writes</text><text x="241" y="74" font-size="11.5" opacity=".7">summary + evidence</text>
    <text x="416" y="58">review page</text><text x="416" y="74" font-size="11.5" opacity=".7">you read it</text>
    <text x="580" y="33">Merge &amp; done</text><text x="580" y="97">Reopen + note</text>
  </g>
</svg>
```

**Still open.** In Explore round 1 you said to try the full page but confirm it later against the drawer and inline-expand options. That check is part of T2's "Done when".
