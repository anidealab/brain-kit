---
name: taste-skill
description: "Two checks for a web page you built, full-page screenshots that draw effects and sticky parts properly and a local speed and weight check, plus traps with WebGL, brand icons and pages that read as model-made. Open when building or checking a website."
---

# Checking and unsticking a website
**How the site looks, reads and moves is yours.** This page is two scripts and a few traps.

## Screenshots and speed
Both need Node 22+ and Chrome (or set `CHROME_PATH`), no packages. Each serves a local file or folder over http, because module scripts don't load from `file://`. For a built site whose links start at `/`, add `--root <build folder>`.

```bash
node skills/taste-skill/scripts/shoot.mjs --url <page or url> --w 1440 --out shots/1440.png
node skills/taste-skill/scripts/perf.mjs <page | folder | url>
```

- **shoot.mjs** scrolls a screen at a time and stitches, so lazy pictures, sticky parts and WebGL show. One full-page capture of a tall page with many WebGL canvases can hang Chrome. It also saves one tile per section. `--w 390`, `--reduced` and `--dark` work too.
- **perf.mjs** runs at 1440 and 390 wide: bytes, images, fonts, WebGL contexts, layout shift, broken requests. Its PASS, WARN and FAIL lines are its source's own budget, not rules.

## Traps
- **WebGL in headless Chrome with no GPU** needs `--headless=new --disable-gpu --use-angle=swiftshader --enable-unsafe-swiftshader`. Shaders then run on the CPU, so timings aren't what a visitor gets.
- **GLSL ES reserved words as names** (`flat`, `smooth`, `sample`, `filter`, `input`) break a shader on a real GPU, while headless Chrome's CPU WebGL compiles some of them. A screenshot never proves a shader builds, and a fallback picture hides the failure.
- **Brand logos:** [gilbarbara/logos](https://github.com/gilbarbara/logos) (CC0, full colour) has no colour mark for some, such as Google Docs, Sheets, Slides, Forms, Chat, Tasks and Calendly. [Simple Icons](https://github.com/simple-icons/simple-icons) has them in one colour. The source dropped theSVG: the licence it records per mark is its own label, not the owner's grant.
- **Chrome drops a CSS mask image on a `file://` page,** so masked icons vanish there.

## What makes a page read as model-made
The tells move with each model, and banning one habit breeds its stand-in ("not X but Y" comes back as "rather than"). Ones the source saw in late 2026 that look like good copy: invented specifics ("Batch No. 047"), a row of figures with one-word labels, "Twelve rooms. Three ways to stay.", a dry quip closing each paragraph, the same warm wry voice for every client, and the same invented people and firms (Priya, Okafor, Northwind, Halcyon). Specifics have to come from the client's facts.

## More at the source
Its repo has 25 shader backgrounds drawn in code (`assets/effects/`) and a renderer that makes product stills from a list of parts (`assets/objects/product-render/`). MIT, [licence](../sources/leonxlnx-taste-skill/LICENSE).

Cut down on 31 Dec 2026 from [taste-skill](https://github.com/Leonxlnx/taste-skill/tree/f6b7657/skills/taste-skill), commit `f6b7657`.
