# Live mode: variants picked in the browser
The person picks an element on their running page, you write variants into the source, the dev server hot-reloads them, and they accept one. Needs a local checkout with a hot-reload dev server, or a static HTML file. Not for production sites. Web only.

Every command is `"<skill>/scripts/impeccable" <verb>`. Its JSON output carries `_instructions`, which are current where this page has aged.

## Start
- **Person picks the element:** `live --allow-missing-context --dev-url --auto-config` (all three flags; `--target <path>` in a monorepo). Open `devUrl`, never `serverPort`, which is the helper. Then `live-poll`.
- **You already know the element:** `live-generate --selector ".pricing-grid" --action bolder --count 3 --boot --dev-url http://127.0.0.1:5173/ --wait-for-browser 60000` (count up to 8; actions: `bolder`, `quieter`, `distill`, `polish`, `typeset`, `colorize`, `layout`, `adapt`, `animate`, `delight`, `overdrive`, or `impeccable` with `--prompt` for anything else; `--prompt`, `--text`, `--index`, `--target` optional; add `--open` if you have no browser tool). `--dev-url` takes the origin only.

## The loop
Run `live-poll` again after every event and reply. Its default timeout is long (600000 ms): don't pass a short `--timeout=`. Claude Code: run it as a background task.

- **`generate`:** use `event.scaffold` if present, else `live-wrap --id EVENT_ID --count N --element-id 'ID' --classes 'a,b' --tag 'div' --text 'first 80 chars'` (keep the flags separate; drop id and classes if the element has none). Read `screenshotPath` if given. Write all variants in one edit, then `live-poll --reply EVENT_ID done --file <path from project root>`. On failure: `live-poll --reply EVENT_ID error 'Short reason'`.
- Each variant is `<div data-impeccable-variant="N">` holding one element with the original's tag, all but the first `style="display: none"`, with CSS in `<style data-impeccable-css="SESSION_ID">` written the way the returned `cssAuthoring` says.
- **`sourceWritten: false`:** the helper didn't touch the file. Put the variants into `scaffold.wrapperBlock` and replace lines `[replaceStartLine, replaceEndLine]` in one edit.
- **`accept`** with `_acceptResult.carbonize: true`: move the chosen CSS into the real stylesheet, unwrap the variant div, delete every `data-impeccable-*`, `data-p-*` and carbonize marker, then `live-complete --id SESSION_ID` until it says `phase: "completed"`.
- **`steer`** (a page-wide message): act on it, then `live-poll --reply EVENT_ID steer_done`.
- **`manual_edit_apply`** (they pressed Apply on their own text edits): make them in source, only inside `projectRoot`, then `live-poll --reply EVENT_ID done --data '{"status":"done","appliedEntryIds":["8hexid"],"failed":[],"files":["src/page.html"],"notes":[]}'` (`partial` or `error` with `failed` if not all went in; on Windows put the JSON in a file and use `--data-file`).
- **`variant_mount_failed`:** fix the variant files, reply `done --file <path>`.
- **`exit`**, or done: `live-server stop` removes the injected script. Leave the dev server running.

Lost your place: `live-status`, then `live-resume --id SESSION_ID`, before editing by hand.

**A Content Security Policy blocks the picker:** `detect-csp` says how the site sets it. Allow `http://localhost:8400` (or the reported `serverPort`) in `script-src` and `connect-src`, for development only.
