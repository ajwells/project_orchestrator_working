---
id: TASK-024
---

## you · 2026-11-30 07:54
need to be able to change the connected .planner folder after one is selected

## Claude · 2026-11-30 08:58
Added. The folder pill at the top right is now a button: **📁 planning_skill · change**.
- Click it to get the folder picker again and choose another repo or `.planner` folder. The page switches to that project and forgets the old one's open panels.
- **Cancel, stay on …** takes you back without changing anything.
- The new folder is remembered for next time, like the first one.
- With the server, the pill reads **files: server · change**, and clicking it lets you open a folder instead.

I tested it with the stand-in folder: change → cancel → change → pick, and the Tracker reloads each time. Reload `planner.html` to get it. This is on TASK-024's branch, so Verify merges it with the rest.

