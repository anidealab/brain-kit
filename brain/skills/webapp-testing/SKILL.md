---
name: webapp-testing
description: "Testing a local web app with Python Playwright, and a script that starts its servers, waits for their ports, runs your test and stops them. Open when a test needs a server running."
---

# Testing a local web app
Write ordinary Python Playwright scripts (headless Chromium). The test is yours.

`scripts/with_server.py` starts one or more servers, waits for each port, runs your command and stops them:

```bash
python scripts/with_server.py \
  --server "cd backend && python server.py" --port 3000 \
  --server "cd frontend && npm run dev" --port 5173 \
  -- python your_test.py
```

What to know about it:
- It waits 30 seconds per server (`--timeout`).
- "Ready" only means something answers on the port. An old server still on it passes, and you test the wrong one.
- It pipes each server's output and never reads it: you see no server logs, and a chatty server can stall when the pipe fills. Send it to a file inside `--server` (`npm run dev > /tmp/dev.log 2>&1`).
- It stops the shell it started. A grandchild such as a dev server can survive and hold the port.

On a page built by JavaScript, `page.wait_for_load_state('networkidle')` before reading the DOM. To see a page with no server at all: [building and testing](../brain-spec/building-and-testing.md).

Cut down on 31 Dec 2026 from [anthropics/skills](https://github.com/anthropics/skills/tree/719bc4d/skills/webapp-testing), commit `719bc4d`.
