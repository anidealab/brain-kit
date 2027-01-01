---
name: superpowers-brainstorming
description: "Shaping something too big or vague to start on: finding out what the person wants and why, a fresh reader to find the design's holes, throwaway prototypes, and a browser tool for clickable mockups. Open before planning a new product, business or big feature."
---

# Shaping a big idea
For what [guide mode](../guide-mode/SKILL.md) calls too big for one session. Guide mode covers how work is agreed; this adds ways to find out what they want. How you run the talk is yours.

## Worth knowing
- What you think they want is usually thinner than it feels. Until you know why they want it, ask open questions with no example answers attached: options steer, and their own words carry intent yours can't. Once you know why, concrete choices with your pick help.
- Easy to miss: what would make it a failure even if it works, what they've tried, and what they've seen elsewhere and loved or hated.
- Someone who talks about outcomes is handing you the how. Someone who raises tools or trade-offs wants to choose.
- Keep what they said apart from what you filled in. A default they never heard is one they couldn't reject, and a yes to an idea doesn't cover a document they haven't seen.
- Several independent projects in one? Split them and shape one at a time.

## A fresh reader for the design
Before handing over a written design, give a fresh agent only the document and ask: "You're a talented [builder in this domain] planning this, and you can't talk to its author. What would you still have to guess, where a wrong guess would matter? Rank them. Skip what's left to the builder and wording nitpicks. If nothing important is left, say so." Answer what you already can, settle the small ones and mark them as your calls, and ask the person only what's theirs.

## Trying it with a throwaway build
A quick build is often the cheapest way to learn what they want. Keep it marked as a prototype, in memory, with no tests or polish, no writes to real data (stub them, or use a scratch database), and out of the main branch afterwards (a throwaway branch keeps it). Write down the question it answered and the verdict.
- **Does this logic or data model feel right?** One self-contained HTML file a non-developer can double-click: the state shown in plain words, a button for every action, and a few scripted walkthroughs of the awkward cases. Keep the logic in a pure block, apart from the page, so it can move into the real code.
- **What should it look like?** Describe two or three directions first and let the owner pick; build samples when they ask to see them. Variants are easiest to judge on the existing page with its real data, switched by `?variant=`, and they have to differ in structure, not colour. Hide the switcher in production builds.

## Showing mockups
`scripts/start-server.sh` serves whatever HTML you write and records what the person clicks: [visual-companion.md](visual-companion.md). Only useful when their browser can reach the machine you're on.

Cut down on 31 Dec 2026 from [obra/superpowers](https://github.com/obra/superpowers/tree/522986d/skills/brainstorming), commit `522986d`, with the prototype part from [mattpocock/skills](https://github.com/mattpocock/skills/tree/688f28b/skills/engineering/prototype), commit `688f28b`.
