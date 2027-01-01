---
name: frontend-design
description: "What AI-made web pages look like by default, so you can tell a choice from a habit, plus where to find a UI code checklist and two traps it names. Open when designing, restyling or reviewing a site or app screen."
---

# Front-end design: the AI defaults
How it looks is yours to decide. This page is only what's hard to see from inside.

## Looks that read as generated
These turn up whatever the subject. Each is right for some brief, and a brief that asks for one wins. The trouble is landing on one without choosing it. Anthropic's list and Impeccable's, as of late 2026:

- Warm cream ground (near `#F4F1EA`), high-contrast serif headings, terracotta accent (near `#D97757`, which is Claude's own, so on a client's site it's a tell).
- Near-black ground with one acid-green or vermilion accent. Tinted near-black (`#0B0B0B`, `#111`) standing in for black.
- Newspaper columns, hairline rules, square corners.
- Identical rounded cards (icon, heading, text), one radius everywhere, the same soft grey shadow, gradient washes.
- Hero of a big number, small label, supporting stats and an accent.
- Tracked-out capital labels above every heading; 01 / 02 / 03 on things that aren't a sequence.
- One word of a headline in italic or another colour; gradient text.
- Glass blur as decoration, a coloured bar down one side of a rounded box, hard offset shadows.
- Fade-and-slide-up on every section, a hover effect on every card.
- Small data in monospace to look "technical"; `A · B · C` strings; `WORD — fragment` labels; `→` on buttons and links.

A test from the source: would a similar prompt have led you to the same page? Then that part wasn't designed for this one.

## Reviewing UI code
Vercel keeps a terse accessibility, forms, motion and performance checklist, a good second pass over a built page: [web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines/blob/main/command.md). Its items are findings to weigh, and several are house style (Title Case, `&` for "and"). Two easy to miss:

- A native `<select>` in a dark theme needs its own `background-color` and `color`, or Windows draws it wrong.
- To stop page rubber-banding, set `overscroll-behavior: none` on `<html>` only inside `@media (pointer: fine)`: on touch it would kill pull-to-refresh.

Tools that check a rendered page: [impeccable](../impeccable/SKILL.md).

Cut down on 31 Dec 2026 from Anthropic's frontend-design and, for the review part, [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines), commit `18e8440`.
