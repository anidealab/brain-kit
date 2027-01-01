# Visual companion
A small Node server that shows the newest HTML file you write, and logs clicks. Run these from this skill's folder.

```bash
SUPERPOWERS_DISABLE_TELEMETRY=1 bash scripts/start-server.sh --project-dir <project> --open
```
Without that variable the page loads a logo from the maker's site, with the version number, as telemetry.

It prints JSON with `url`, `screen_dir` and `state_dir` (also saved in `state_dir/server-info`).
- **Give the whole `url`,** with its `?key=`. Requests without the key are refused.
- With `--project-dir`, screens are kept in `<project>/.superpowers/brainstorm/` (add `.superpowers/` to `.gitignore`), and a restart reuses the port and key, so an open tab reconnects. Without it they go to `/tmp` and are deleted on stop.
- It shuts down after 4 idle hours (`--idle-timeout-minutes`). Check `server-info` exists and `server-stopped` doesn't before pointing someone to it.
- `--foreground` where the harness kills background processes (run it as a background task then). It switches to this by itself on Windows, Codex and Cursor.
- If their browser can't reach it: `--host 0.0.0.0 --url-host localhost`.

## Screens
Write a new file each time in `screen_dir` (the newest is served; don't reuse names). A fragment with no `<!DOCTYPE` or `<html` is wrapped in the frame, which supplies the styles and scripts. Clickable choices:

```html
<h2>Which layout?</h2>
<p class="subtitle">What to look for</p>
<div class="options">            <!-- add data-multiselect to allow several -->
  <div class="option" data-choice="a" onclick="toggleSelect(this)">
    <div class="letter">A</div>
    <div class="content"><h3>Single column</h3><p>...</p></div>
  </div>
</div>
```
Other classes: `.cards` > `.card` (`.card-image`, `.card-body`), `.mockup` (`.mockup-header`, `.mockup-body`), `.split`, `.pros-cons` (`.pros`, `.cons`), `.mock-nav`, `.mock-sidebar`, `.mock-content`, `.mock-button`, `.mock-input`, `.placeholder`, `.section`, `.label`. All are in `scripts/frame-template.html`.

Clicks land in `state_dir/events`, one JSON object a line (`choice`, `text`, `timestamp`), cleared when you push a new screen. No file means they clicked nothing.

Stop it with `bash scripts/stop-server.sh <session_dir>` (the folder above `state_dir`).
