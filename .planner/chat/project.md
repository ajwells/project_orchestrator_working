---
id: project
---

## you · 2026-12-01 08:29
at this point is this better suited as an app that interacts with claude or a skill

## Claude · 2026-12-01 08:30
Honest answer: it's halfway to an app already. Whether to go the rest of the way depends on which half is hurting.

**What it is today:** a skill (the rules for how I plan, ask in rounds and track work) plus a small local app around it: a ~2,100-line Tracker page, a server, a waiter and hooks. I drive it from a Claude Code session in your terminal.

**The pains in the backlog are mostly about not controlling the session:**
- I restart the waiter after every button press, and the server stops after 12 hours.
- The page can't see permission prompts (BUG-008, BUG-012) or the usage limit (BUG-011) without hooks and a status line reporting them indirectly.
- Clearing my context needs you to type /clear (FEAT-010), and "a fresh session per task" was set aside because a skill can't start sessions.
- Parallel work runs as helpers inside one session, so they share its limits and its permission prompts.

**An app built on the Claude Agent SDK** (the library behind Claude Code) would own the sessions instead:
- start a fresh one per task;
- get each permission request directly and show it on the page;
- know the context size;
- need no waiter loop.

The cost: it becomes a program you install and keep running. Sign-in and billing may work differently from your Claude Code subscription, which would need checking. And you'd talk to me through the app, not the terminal.

**What the skill does well:** nothing to install. It works in any repo, inside the session you already have, and everything lives as plain files in `.planner/`. The planning itself (rounds, playback, decisions, the rules in the reference) is the valuable part, and it doesn't depend on which of the two runs it.

**My suggestion:** keep the skill as the planning brain and the `.planner` file format. Treat "an Agent SDK app that runs the Tracker and owns the sessions" as a possible next stage, not a rewrite now. The clearest signal it's time: when FEAT-010's "fresh session per task" or the permission-prompt workarounds become the main thing in the way. If you want to look at it properly, **Make it an item** on your message and run a discovery round on it.

## you · 2026-12-01 17:03
does the pro claude plan support api usage?

## Claude · 2026-12-01 17:10
No, the API is billed separately.

- **Pro** is a subscription to Claude itself: claude.ai, the desktop and mobile apps, and **Claude Code** (what's running this project). Its usage limits are the "5h / week" numbers on the strip.
- **The API** (calling Claude from your own code through `api.anthropic.com` with an API key) is pay-as-you-go. You buy credits in the Claude Console and pay per token, and none of it comes out of the Pro subscription.

The planner itself doesn't call the API: everything goes through this Claude Code session, so Pro covers it. Prices and plan details change, so check Anthropic's pricing page before relying on any of this.
