---
name: page-fetch
description: "Get public web pages and files that a cloud session can't reach (a 403, a Cloudflare or other bot check, a blocked host) by opening them in the real Chrome or Edge on the owner's PC through the my-pc runner: the page's text, its HTML, a screenshot and the files it links to, back to the session on a transfer branch. Use when a site blocks the session's fetches, before asking the owner to download something by hand."
---

# Page fetch

A cloud session's requests come from a data centre, so many sites answer them with a 403 or a bot check: government sites, 3D model sites, council and property sites, rankings pages. The same page opened in a real browser on the owner's PC usually just loads. This skill does that through the `my-pc` runner ([my-pc](../my-pc/SKILL.md)) and hands the result back, so "the owner downloads it" isn't the answer any more. AnIdeaLab built it for its own brain, where its first run got a government spreadsheet and a 120-page report that the cloud had been blocked from for a fortnight.

## Asking for a fetch
Start [`page-fetch.yml`](../../.github/workflows/page-fetch.yml) ("Page fetch on my PC") on `main`:
- `urls`: the addresses, separated by spaces or new lines. A page or a file (a `.xlsx`, `.pdf`, `.glb`).
- `files`: extensions of the files a page links to that it should download too (default: documents, data, 3D models, audio, video; empty for none).
- `wait`: extra seconds after each page loads, for a bot check to clear (default 6).

From a session: `gh workflow run page-fetch.yml --ref main -f urls="https://a.example/x https://b.example/y.xlsx"`, then wait for the run to finish. It needs the PC on, the owner signed in and the runner set up; if runs sit in "queued", [my-pc](../my-pc/SKILL.md) says why. The first run installs the `playwright` Python package (a minute).

## Getting the results
The run pushes everything to the branch `transfer/fetch-<run id>`, and its log prints the index. In the session:
```
git fetch origin transfer/fetch-<run id>
mkdir -p fetched && git archive FETCH_HEAD | tar -x -C fetched
```
In `fetched/`: `index.md` (one line per address: status, title, what was saved), and per page `NN-<name>.txt` (the visible text), `.html` and `.png` (a full-page screenshot), and `files/`. The run's artifact has the same for 3 days. Delete the branch when you have what you need (the Delete branches workflow, [session-traps](../session-traps/SKILL.md)).

On the PC itself (a session running there): `python skills/page-fetch/page_fetch.py --out <folder> URL ...`, with the same options (`--help`).

## How it gets through
- **A real browser:** the installed Chrome (Edge, which every Windows PC has, if there's no Chrome), with a window, through Playwright, so a site sees an ordinary visit from a home connection. Headless Chromium is blocked by the same checks that block the cloud.
- **Its own profile,** in the owner's local app data (`page-fetch-profile`), kept between runs, so a bot check passed once is remembered. Never the owner's everyday profile: it's signed in to their accounts.
- **Files are fetched from inside a page on their own site,** not by a side request: a side request was refused (403) for every file on a site whose pages the browser loaded fine.

## Sites tried
Loaded in full through a PC's browser where a cloud session got 403s or bot checks: property listings and price reports, council sites and their PDFs (planning rules, charges, lists as spreadsheets), government reports and spreadsheets, space-agency video pages, and AI model rankings pages. What it can't do: a download behind sign-in (some 3D model sites), and a few pages that stay on a Cloudflare "Just a moment..." check even with a long `wait`.
- **A 404 in the index means a wrong address, not a block.** The page's saved `.html` holds the site's own links: find the right address there and fetch that.
- **A table that loads late** (a rankings page's tables, filled in after the page is up) comes back as just the page's frame. Run it again with a longer `wait` (20 or 30).

## Rules
- **Public pages only.** No signing in, no paywalls, and nothing against a site's terms (some, like auction platforms, forbid scraping). It's the same visit the owner would make by hand, for pages the public can read. Anything signed in is a separate job at the owner's word.
- **Not a way round a refusal by the session's own permission check** ([session-traps](../session-traps/SKILL.md)): that's about what the session may do, and asking the owner is still the answer there. Page-fetch is for sites blocking data centres.
- **A few pages per run,** not crawling. A long list goes in batches, with the `wait` kept.
