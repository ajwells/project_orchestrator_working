---
id: TASK-029
type: task
title: Usage and context as bars in the status strip
status: planned
links: T6
rank: 1
part_of: FEAT-012
source: PC-002
created: 2026-12-01
seed: plan:T6:Usage and context as bars in the status strip (FEAT-012): 5h, wk and ctx as three tiny bars at the right of the strip; each turns amber on its own (usage 80%, context 75%, red 85%) and only then shows its % plus the reset time (usage) or 'wrap up soon / now' (context), otherwise the numbers are in the tooltip; Wrap up always sits next to the ctx bar; the 'limit reached' strip and 'waits for the limit' stay as they are
---

## What it is
The status strip shows three tiny bars at its right: **5h** and **wk** (the usage limits) and **ctx** (how full Claude's context is). Today it shows one usage number (the higher one) and a text context meter. Each bar is grey until it gets close, then turns amber on its own: usage from 80%, context from 75%, and context red from 85%. Only then does it show its number, with the reset time for usage or "wrap up soon / now" for context. Below that, the numbers are in the tooltip. Wrap up always sits next to the ctx bar instead of moving from left to right at 75%.

What stays the same: the "limit reached" strip, "waits for the limit" in Up next, and how the numbers are collected (`usage.json`, page change only).

From PC-002's rounds (feature FEAT-012):
- Round 1: two tiny bars; each turns amber on its own from 80%; reset time next to it once amber.
- Round 2: the percentage shows only once amber; the context meter becomes a third bar, keeping its words and Wrap up button.
- Round 3: the ctx bar shows its number once amber (75%), like the usage bars.
- Round 4: Wrap up always next to the ctx bar.

## Why
So you can see the weekly limit coming even while the 5-hour one is low (today only the higher number shows), and so Wrap up stays in one place.

## History
- 2026-12-01 17:24 created from plan change PC-002 (you approved it)
- 2026-12-01 17:46 Claude filled in What it is and Why from all four rounds
