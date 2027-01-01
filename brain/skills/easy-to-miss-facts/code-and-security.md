# Code and security: facts that are easy to miss
*Part of [easy-to-miss facts](SKILL.md).*

Saved on 27 Dec 2026 from general skills AnIdeaLab had copied from other makers, just before it deleted them as things an agent already knows. **Each fact is as the skill had it, not checked**, so look at the source before anything rests on it: apps, limits and dates change. The skill it came from is in brackets.

## Package installs
- Dependency install scripts, as the skill had them (a point-in-time snapshot, so check the pinned version's docs): npm 11.18 still runs unreviewed ones with only a warning unless `strict-allow-scripts=true`; npm 12 skips them by default (the same setting makes the install fail); both are reviewed with `npm install-scripts`. pnpm 11+ fails on unreviewed builds (`strictDepBuilds` true; on pnpm 10 it defaults to false). Yarn 4.14+ disables postinstalls by default. (addyosmani-security-and-hardening)

## Browser testing
- `chrome-devtools-mcp` uses its own Chrome profile by default, and `--isolated` a throwaway one. `--autoConnect` (Chrome 144+, remote debugging switched on at `chrome://inspect/#remote-debugging`) attaches to the running default profile and can reach all its open windows, signed-in sites included. (addyosmani-browser-testing-with-devtools)

## Git and CI
- In a shallow clone (the CI default), every path last changed below the cut resolves to the boundary commit, so a "did the doc change with the code" check by `git log -1` wrongly reports them as changed together; fetch full history first. (addyosmani-documentation-and-adrs)

## Logging and tools
- In the Elastic Common Schema, `source.*` is reserved for network fields, so it's the wrong name for a "which entry point wrote this line" log field. (addyosmani-observability-and-instrumentation)
- Lighthouse CI's npm package is `@lhci/cli`; the unscoped `lhci` package is something else. (addyosmani-performance-optimization)

## Security references
- OWASP Top 10:2025 renumbered several categories: SSRF is folded into A01 Broken Access Control, A03 is Software Supply Chain Failures and A10 is Mishandling of Exceptional Conditions, so a category number needs its year. (addyosmani-security-and-hardening)

## Running other models and testing skills
- Headless Antigravity (`agy`) can exit 0 after denying a tool, so exit code alone doesn't show a review finished, and headless mode alone doesn't make the workspace read-only. (trailofbits-second-opinion)
- `agy` takes the prompt attached as `-p="..."` with other flags before it, so a very large prompt can hit the OS argument limit; `--disable-slash-commands` stops text in a supplied diff expanding as commands. (trailofbits-second-opinion)
- `codex exec review` scope flags can't be combined with a written prompt; `codex exec` takes the prompt on stdin, with `--sandbox read-only --ephemeral` and `--output-schema`. (trailofbits-second-opinion)
- `codex mcp-server` was removed in Codex CLI 0.154.0. (trailofbits-second-opinion)
- Some Gemini CLI accounts now get `UNSUPPORTED_CLIENT` and are sent to Antigravity; reinstalling doesn't fix it. (trailofbits-second-opinion)
- In headless skill-trigger tests, a crash, timeout or rate limit looks like "didn't trigger". Count the Skill call before checking exit status (the other order lost 9 of 12 sessions that had called it), and read failures from the final `result` record on stdout, not stderr. (trailofbits-property-based-testing)
- A skill's `effort` frontmatter overrides the session's level in both directions, and `--effort` is ignored once the skill loads, so an effort comparison can silently run everything at one level. (trailofbits-property-based-testing)

## Framework traps and fixed versions
- Next.js Server Actions encrypt closed-over values, but not values passed with `.bind`. (openai-security-best-practices)
- Next.js "React2Shell" (CVE-2025-66478): fixed in 15.0.5, 15.1.9, 15.2.6, 15.3.6, 15.4.8, 15.5.7 and 16.0.7; earlier releases on those lines are affected. (openai-security-best-practices)
- Flask's `SERVER_NAME` doesn't restrict the Host header; `TRUSTED_HOSTS` (Flask 3.1) does. (openai-security-best-practices)
- Starlette fixed StaticFiles path traversal in 0.27.0, a multipart denial of service in 0.40.0 and a FileResponse Range denial of service in 0.49.1. (openai-security-best-practices)
- Werkzeug's `safe_join` had a Windows device-name flaw, CVE-2025-66221. (openai-security-best-practices)

## Tooling
- ty's `python-version` goes under `[tool.ty.environment]`, not `[tool.ty]`. (trailofbits-modern-python)
- To hold back freshly published packages, Dependabot has `cooldown.default-days` and prek has `auto-update --cooldown-days`. (trailofbits-modern-python)
- `git diff --no-index` returns 1 both for differences and for some read errors; `-c core.safecrlf=false` stops line-ending warnings looking like errors. (trailofbits-second-opinion)

## Excel add-ins
- In Office JS, calling `.merge()` and then setting `.values` on the merged range throws `InvalidArgument`, because the range still reports its old size. Writing the top-left cell first, then merging and formatting, avoids it. (financial-analysis-3-statement-model, financial-analysis-comps-analysis)
