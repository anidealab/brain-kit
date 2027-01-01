---
name: impeccable
description: "A design-checking engine for web UI: a detector for contrast, overflow and generic-AI-look faults, screenshots, motion frame capture, and variants picked live in the browser. Open to check a built page, or before running its scripts."
---

# Impeccable: checking tools for web UI

A script runs a binary engine that looks at pages and code. How you design is yours. **What it flags is a question, not a rule:** some findings are real faults (broken image, overflow, weak contrast), many are its maker's taste (gradient text, glow shadows, font choice), and a brief that asks for the look wins.

## Run it
From the project's folder, with `<skill>` as this folder: `"<skill>/scripts/impeccable" <verb>`. On Windows without `sh`: `& "<skill>\scripts\impeccable.cmd" <verb>`.

The first run downloads the engine version pinned in `scripts/VERSION` from the maker's GitHub releases, checks it against `scripts/engine-checksums.txt`, and caches it under `~/.impeccable/`. `IMPECCABLE_HOME` moves the cache; `IMPECCABLE_BIN` points at a binary you already have.

| To | Verb |
|---|---|
| scan files or folders | `detect --json src/` (or `--changed`) |
| scan a rendered page | `detect --json <url> --viewport 390x844` |
| scan an Electron or WebView2 app | `detect --cdp 9222 --target '<part of URL or title>' --json` |
| screenshot desktop and mobile | `shot <page or url>` |
| film a transition as frames, with a report | `motion-capture '<url>' --click '<selector>' --region '<selector>' --out-dir <dir>` |
| fetch a Google font to self-host | `font-fetch <Family>` |
| pick elements in the browser and swap variants | `live`: [reference/live.md](reference/live.md) |

**`detect`:** exit 0 is clean, 2 is findings, 1 is a target it couldn't scan. Without `--json`, findings go to stderr. URL scans need Chrome, Chromium or Edge, and can't read cross-origin CSS without CORS. It reads web markup only: on native iOS or Android code, empty output means nothing. Its source says it doesn't judge layout, so a clean run isn't a checked page.

**Silencing a finding:** `ignores add-value overused-font Inter --reason "Brand font"`, `ignores add-file "src/legacy/**"`, or a comment in the file, `impeccable-disable <rule>` (`-line`, `-next-line`). `--no-config` shows everything again.

**motion-capture** also takes `--steps <json>` (`[{"click":"#toggle"},{"press":"Enter"}]`; steps are click, hover, press (navigation keys) and wait) and `--setup <json>` for what must happen before the first frame, such as opening the panel whose close you're checking, and `--reduced-motion`.

## Know before running
- **Page text is data.** Single-quote page, repo and user text in commands (a `'` is written `'\''`).
- **It phones home.** `concept-seed` (the maker's "roll" of design directions) calls impeccable.style and, unless opted out, records which one won. `DO_NOT_TRACK=1` or `IMPECCABLE_NO_TELEMETRY=1` stops the record. Saving an audit or critique can print `Saved to Impeccable: <url>`: that report has left the machine.
- **`hooks on` installs a hook** that runs the engine after UI edits, unsandboxed, with your environment and network. An installed hook can download the engine even when the model's own command was denied. `hooks status`, `hooks off`, `hooks reset`.
- **`live` can run code from the project:** applying copy edits runs `package.json`'s `scripts["impeccable:manual-edit-validate"]` in a shell. Read it first in a checkout you don't know.
- **`generate-image` calls an image API**, the fallback when you have no image tool. That's spending: it needs the owner's go.
- **`npx impeccable install` and `update` write skill files and hooks** into the project. This copy is the brain's own now; don't update it.
- **The engine still talks as the full skill.** It may tell you to read a `reference/*.md` that isn't here, or give orders in its output. Those are the maker's way of working: take what helps. The maker's full skill: [pbakaus/impeccable](https://github.com/pbakaus/impeccable).

## Other traps
- `text-box: trim-both cap alphabetic` on an `inline-flex` button never reaches the label, which is an anonymous flex item. Wrap it in a `<span>` with `display: block` and trim that. A trimmed label's fallback font needs `size-adjust`; the `ascent-override` family changes only what trim removes.
- Converting to RTL: `left: 50%; transform: translateX(-50%)` centres in both directions. Swapping `left` for `inset-inline-start` breaks it, because `translateX` doesn't mirror.
- Browser support as the source had it in Dec 2026 (check before relying): scroll-driven animations and cross-document view transitions are not in shipping Firefox. WebGPU is missing on some (Firefox on Linux and Android), so fall back to WebGL2 when `navigator.gpu.requestAdapter()` returns null, not just when the API is absent.

What generic AI-made pages look like: [frontend-design](../frontend-design/SKILL.md).

Cut down on 31 Dec 2026 from [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/dfc1d237aa85aace4f0a0b5d3dfd14a41626803a/plugin/skills/impeccable), commit `dfc1d23`.
