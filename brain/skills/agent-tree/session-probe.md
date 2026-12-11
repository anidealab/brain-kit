# What can this session do? A probe

For any session to run, wherever it was started: the desktop app, a browser tab, the phone, a terminal. It finds out what kind of session it is and which of the tools for starting, messaging and reading other chats it really has, and saves one report. It takes a few minutes and changes nothing but that report (and the shelf's index).

The person starts it by pasting this file's path into a new chat with a few words on where they are, for example: `skills/agent-tree/session-probe.md run this probe; I'm in a browser tab with the desktop app closed`. Their words go in the report as they said them. No plan and no questions first: this note is the plan.

Why: the tools differ by where a session runs, the docs don't list them, and a session can't see another kind's tools. So each kind is tried once and written down ([the agent tree](sessions.md#a-project-chat-over-working-chats) says what's known so far).

## 1. What kind of session
- What the session-start hook printed at the top of the chat, word for word.
- The operating system, and the folder you're working in.
- Run `env | grep -E '^(CLAUDE|ANTHROPIC)' | cut -d= -f1 | sort` for the names of Claude's environment variables. Give the values of `CLAUDE_CODE_ENTRYPOINT`, `CLAUDE_CODE_REMOTE`, `CLAUDE_CODE_DESKTOP_APP_VERSION`, `CLAUDE_CODE_CHILD_SESSION` and `CLAUDE_CODE_SESSION_ATTENDED` (say "not set" where one isn't; `CLAUDE_CODE_CHILD_SESSION` was 1 in a browser chat nobody's chat had started, so it doesn't mean "started by a chat"). Names only for the rest: never print a value whose name has KEY, TOKEN, SECRET or AUTH in it.
- The permission mode, if you can tell (the status line, or `get_session` in step 3).

## 2. Which tools
List by exact name what you have in each family, and say for each whether it was loaded from the start or found by the tool search:
- `mcp__ccd_session__*`, `mcp__ccd_session_mgmt__*`, `mcp__ccd_turn__*`, `mcp__ccd_view__*`, `mcp__ccd_window__*` (the desktop app's)
- `mcp__claude-code-remote__*` (the cloud's)
- `SendMessage`, `ListAgents`, `Agent` (and whether its model can be chosen), `Workflow`
- anything else that starts, lists, messages, renames or reads another chat, session or thread

Search by exact name (`select:<name>`) and by keyword ("session", "start session", "message session"). **Then wait a minute and search once more:** the app's tools can join a cloud session a few seconds after it starts, so a first "not found" isn't a real no. Say which turned up only the second time.

## 3. Try each safe one once
Give each result word for word. If a call stops for the person's approval, say so in the chat ("this is waiting for your yes") and note in the report that it did.
- **A card:** `mcp__ccd_session__start_session` with `initiation` "own_initiative", `title` "Probe card (don't start)", `context` "fresh", `prompt` "Reply with the word pong and stop.", `background` "A throwaway card from the session probe, to see whether this kind of session can put one up. If started, it only replies pong and stops." If that tool isn't there but `spawn_task` is, try that the same way.
- **Read yourself:** `get_session` for this session (the app's with "self", or the cloud's with no id), and `get_usage` with "self" if it exists.
- **List:** the sessions this one started (`list_sessions` with `linked: true`, or the cloud's with `children: true`).
- **Don't** rename this chat, message any chat that isn't yours, or archive anything (confirmed: the rules table).

## 4. One throwaway chat under you
Only if step 2 found a tool that starts a session outright (the cloud's `create_session`, or the app's `start_session` with "user_asked"). The person asked for this by starting the probe.
- First get your own session id (`get_session` from step 3). Then start one chat, on the cheapest model the tool lets you choose, titled "Probe child (throwaway)", with this prompt, your id put in: "A throwaway test. The session that started you has the id <your session id>. Send it the words 'pong from the child': with the desktop app's `mcp__ccd_session_mgmt__send_message` and `session_id` "parent" if you have that tool, else the cloud's `mcp__claude-code-remote__send_message` with that session id. If a call waits for approval, say so in the chat. Then end with one line saying which tool you used and its result, or that you found none. Change no files." (The first run, 9 Dec 2026, gave the child no id: its `SendMessage` to "parent" failed and the cloud's tool had nowhere to send.)
- Note the start's result word for word. Then end your turn with one line saying you're waiting on the child.
- If anything arrives from the child (a message, or a note that its turn ended), note exactly what arrived and how it was marked. If nothing has arrived by the time the person next speaks, or after one look at the child with `list_events` or `get_session` a few minutes on, say so: that's a finding too.

## 5. The report
Save it as `knowledge/handoffs/<today's date, like 2026-12-08>-session-probe-<kind>.md`, where `<kind>` is a few words with hyphens ("browser-tab-app-closed", "phone", "terminal"), starting with this card:
```
---
about: "Report: the session probe run in <where>, <date>: what kind of session it is and which chat tools it has. Read before leaning on those tools there."
tags: [the-brain]
kind: report
status: open
updated: <date>
---
```
Then: the person's words on where they are; a three-line answer (can this kind of session put up a card, start a chat, and hear back from one?); and steps 1 to 4's findings under a heading each. Then `git pull --rebase origin main`, `python3 skills/brain-spec/library.py build`, commit only the report and the shelf's `README.md` if the build changed it, and `git push origin HEAD:main` (pull and try once more if it's refused). If the report can't be pushed, give it whole as your last message.

End with the report's path first, then the three-line answer. If a child is still out, save the report now and add what arrives later.
