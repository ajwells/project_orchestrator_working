---
id: TASK-021
type: task
title: Explain this item
status: verified
links: M1
source: plan
created: 2026-11-29
seed: plan:T5:Explain this item
area: features
---

## What it is
An **Explain more** button on any item: Claude explains what it is, why it matters and how it'll work, and the answer is saved with the item so it's there next time. Each further ask goes one level deeper.

## Evidence
- Roadmap rows have ▸ More (description, chips, milestone's Done when) and Explain more; the item page has the same box
- Explain more sends `planner-explain-<ID>`; answers are saved in `.planner/explain/<ID>.md`, one section per level, and shown every time
- Checked headless: TASK-011's saved explanation renders with its diagram; Go deeper appears after the first answer

## History
- 2026-11-29 21:30 created by seeding (plan)
- 2026-11-30 08:10 Claude marked it done (built early at your request); waiting for you to verify
- 2026-11-30 07:34 you verified it
- 2026-12-02 08:33 Claude moved it to areas and M IDs (areas-migrate): links T5 → M1; area → features (it was in T5)
