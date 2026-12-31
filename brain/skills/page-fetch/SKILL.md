---
name: page-fetch
description: "What to do when a website refuses the agent (a 403, a Cloudflare or other bot check, a page that won't load), and the rule on browsers: never open other people's sites with a script-driven one (Playwright, Puppeteer, Selenium). Use when a page or file won't open, and before writing any script that opens someone else's site."
---

# When a site refuses you

**Don't open other people's sites with a script-driven browser** (Playwright, Puppeteer, Selenium and the like), on the owner's computer or anywhere else, and don't disguise one to get through. A browser run by a script tells each site it's automated, and sites block it. The owner's own sites are fine to test that way ([webapp-testing](../webapp-testing/SKILL.md)).

Try these instead, in any order:
- **Your AI app's own tools:** its web search, its page reading or its built-in browser.
- **The site's own feed or API,** or an open source of the same facts.
- **A dated copy elsewhere,** if the job can live with its age. Give its date with the fact.
- **The owner.** Give them the exact address to open, or what to save and where to put it, with everything you need in one list.

Public pages only: what's behind a sign-in or a paywall is the owner's to open. If nothing gets the page, say which one you didn't read.

Two other refusals look like this one: the cloud's own network blocking a site (the core has the fix), and your session's permission check ([session-traps](../session-traps/SKILL.md)), where you ask the owner.
