# Sessions and project chats
*Part of the [agent-tree skill](SKILL.md). Read this only when a job needs a chat started from a chat: a project chat over working chats (the exception, for a big build in phases), or a brief that names a session. Most jobs never need it: a chat hands work to agents, and hands itself on with the pasted line ([the handoff skill](../handoff/SKILL.md#telling-the-owner)).*

**A session started from a chat keeps the job's tiers.** It opens on a model of its own and "starts again at the top" for depth, but not for tiers: its prompt names the job's tiers by model id, as any brief does ([the tiers](SKILL.md#the-tiers)), and it never counts them again from its own model. A working chat is the coordinator of its phase, on the job's top tier.

## A session instead of an agent
Some tools can also start a whole new chat from inside a chat: a session. Claude's desktop app can (tried 8 Dec 2026). It's a different thing from an agent:

| | An agent | A session |
|---|---|---|
| What it is | A helper inside your turn | A chat of its own, in the owner's list of chats |
| What comes back | Its whole report, to you | A short note (the first 400 characters of its last message), so its work must be saved and pushed, with a report on the hand-offs shelf |
| Who can talk to it | Only whoever started it | The owner can open it, steer it and stop it |
| Depth | Uses one of the three levels | Starts again at the top, with three levels of its own under it. It keeps the job's tiers as its prompt gives them, never counted again from its own model |
| Start-up | 45k to 52k tokens | 53k to 75k, by what the app has switched on |

Use an agent when you need the result back in this turn. Use a session for a piece that outlives your turn, that the owner may want to open and steer themselves, or that needs a tree of its own.

- **An agent can start a session too,** at any level (an agent on the cheapest model and one a step down each did). So with sessions there's no bottom to the tree but usage, and nothing but the brief stops it.
- **A session can't go up a tier:** the session tool ignores a model dearer than the one asking. The agent tool has no such stop.
- **No brief, no session.** An agent starts a session only if its brief says it may, and how many. Each one lands in the owner's list of chats and costs a chat's start-up.
- **An agent won't think of it, and the tool is hidden from it until asked for.** So a brief that wants a session says so and points here.

**Starting one, in Claude's desktop app** (an agent a step down did it from these steps alone; where that tool isn't there: [which tool, by job](#which-tool-by-job)):
1. Load the tool. It's `mcp__ccd_session__start_session`, listed as deferred: ask the tool search for `select:mcp__ccd_session__start_session`.
2. Call it with all of these:
   - `initiation`: "user_asked". The tool's text says that means the person asked; your brief saying you may start one stands in for that. Not "offer", which stops and asks.
   - `title`: a few words. `context`: "fresh".
   - `prompt`: the brief, or the path of one on the hand-offs shelf with a line on the job.
   - `background`: at least 80 characters on what the job is part of.
   - `model`: the exact id your brief gave.
   - `use_worktree`: true if it will write files, false to share this checkout and only read. Never leave it out: the default depends on where you are.
3. End your turn; don't wait. When the session's turn ends, a note with the first 400 characters of its last message goes to the chat at the top of the tree, not to the agent that started it. So tell the session to save and push a report before it finishes and to put the report's path first in its last message, and name the session in your own report.
4. One that runs away is stopped with `mcp__ccd_session_mgmt__stop_session`.

### Not a card, for a hand-off
The same tool can put a card in the chat that starts a new chat when the owner clicks it (`initiation` "own_initiative"). Don't use it to hand a job on. AnIdeaLab tried it for a day, 8 Dec 2026, as the hand-off in the desktop app, and took it out on 9 Dec:
- A chat started from a card nests under the chat that put the card up, and it's archived when that chat is.
- The old, full chat is told each time the new one's turn ends.
- An agent can't move it to the top level: the app's `mcp__ccd_session_mgmt__detach_session` refuses a chat the owner started from a card, so only the owner can, with "Detach to top level" in the sidebar. Hand-offs by card would also chain, each new chat one level under the last.

So a hand-off, and a next task suggested at a job's end, is the pasted line ([the handoff skill](../handoff/SKILL.md#telling-the-owner)), which gives a chat of its own in any tool. Starting a chat from a chat is for the shape below, where nesting is the point.

## A project chat over working chats
High-level planning at the top, each phase planned in a chat of its own below it, and the building done by agents under that: so the owner has fewer new chats to start themselves as each one fills. AnIdeaLab tried it on 8 Dec 2026 with one throwaway chat; it hasn't run a real job yet.

**This is the exception.** Most jobs stay one chat that coordinates its own job and hands off with the pasted line; a list of nested chats is one more thing for the owner to find their way around. Reach for this for a big build in phases.

Three layers, and no chats under the working chats:

| Layer | What it is | What it does |
|---|---|---|
| The project chat | The chat the owner opened for the job | The whole job's plan and its task note or project page; each phase's brief; starting each working chat; one check of what comes back. It doesn't build, read big files or hold a phase's talk |
| A working chat, one per phase | A session the project chat starts, on the chat's own model | Where the owner talks the phase through. It's the phase's coordinator: it holds the phase's task note and hands the building down |
| Builders and helpers | Agents under the working chat | As in [the tiers](SKILL.md#the-tiers) |

**When:** a big job in phases that will outlive several chats, or the owner opens a chat with "coordinate this". Anything smaller stays one chat, which coordinates its own job. A working chat fills as fast as any chat the owner talks in; what this saves is the project chat, which stays small enough to hold the whole job.

**The project chat starts a working chat** with the steps in [a session instead of an agent](#a-session-instead-of-an-agent), with these differences: leave `model` out, so it opens on the chat's own model, since the owner talks in it; `use_worktree` true; and the `prompt` is the phase's task note path, then "continue", then the phase's next step, what done looks like, and "you're a working chat under a project chat: report up as the agent-tree skill says". Its `title` is the job, then the step's number and its name, "Shop website: step 2 of 5, the pricing page", so the chats listed under the project chat read as where the job is, like a printout of steps 1, 2, 3. The phase gets a task note of its own, which the working chat holds ([two chats, one note](../handoff/SKILL.md#two-chats-one-note)). Then tell the owner in a line, with a link to the chat. Working chats side by side follow the same rule as agents ([how many at once](SKILL.md#how-many-at-once)); phases that lean on each other go in order.

**A working chat reports up once,** at the phase's end, or when it's stopped by something only the project chat can settle. Never step by step, or the project chat fills with every step of every phase:
1. Bring the phase's task note up to date and push it. The note is the report; the message only points at it.
2. Send one message up. Load `mcp__ccd_session_mgmt__send_message` with the tool search and call it with `session_id` "parent" and a `message` under about 300 characters: done or stopped; the task note's path; one line on what's next. It starts a turn in the project chat, waiting its turn if that chat is busy, and it works after a turn the owner drove in the working chat (both tried, 8 Dec 2026).
3. Tell the owner in a line that the project chat has it. This takes the place of the pasted line: the project chat starts the next working chat. At its size nudge a working chat reports nothing: it saves, compacts itself and carries on.

After a turn the project chat itself began (the working chat's first, or one a message from above started), the app sends the first 400 characters of the working chat's last message up by itself. Then skip step 2 and start the last message with the path: doing both wakes the project chat twice with the same news.

**When a report lands, the project chat** pulls, reads the phase's task note (not the working chat's conversation), checks the work once, and brings the job's own status up to date. If the plan's next step is already agreed, it starts the next working chat and tells the owner in a line. If the next step is the owner's choice, it asks them. They can also just come back to the project chat and say "next".

**When the job is done,** the step chats are its record, all in one place under the project chat. They stay listed while the job runs; at the end the project chat offers to archive them all, and does it at the owner's word (`mcp__ccd_session_mgmt__archive_session` with each chat's id). Archive, never delete: an archived chat can be brought back.

**The project chat's own hand-off has no rule of its own**, and no token count of its own to watch. It gets the same nudge as any chat: it saves, compacts itself and carries on. If the owner does start a new one, with the pasted line, the next project chat carries on from the job's task note, which names each step's chat and note. Hand off between steps where you can: a working chat's report goes to the chat that started it, so one still out when you hand off reports to the old chat, and the new one reads that step's task note instead.

**The owner's words go where the work is.** If they talk a phase's detail in the project chat, pass their words to the working chat word for word (`SendMessage`, `to` its session id), or point them to it. Don't answer for the working chat, and don't let the phase's talk fill the project chat.

**Looking down without being told:** `mcp__ccd_session_mgmt__get_usage` with the working chat's id gives its size, and `list_events` its last messages. For a working chat that's gone quiet, not as routine reading.

**What it costs:** a working chat is a chat's start-up (54k tokens for the test chat). In the project chat, a phase costs the report message, a couple of hundred tokens, plus the note it reads and the brief it writes.

**In a cloud chat it's different** (AnIdeaLab tried two throwaway chats: one started from the desktop app, 8 Dec 2026, and one in a browser tab with the app closed, 9 Dec):
- **Which tools it has depends on whether the desktop app is connected.** Started from the app, a cloud chat gets a few of the app's tools a few seconds after it starts (`mcp__ccd_session__start_session`, which put up a card, and `list_sessions` and `get_session`), so a "not found" in its first moments isn't a real no: look again. In a browser tab with the app closed it has none of the `mcp__ccd_*` tools: no card, no task list, no next-step box.
- **Either way it has the cloud's own set,** `mcp__claude-code-remote__*`, loaded from the start. `create_session` starts a chat outright, with no approval asked and on a model you choose (one was started on a cheaper model than its starter's). `get_session` and `list_events` read a chat you started, and `get_session` with no id reads yourself, the context's size included. `send_message`, `set_session_title`, `list_sessions` and `archive_session` are there too.
- **Hearing back isn't free.** Nothing comes to the starter when a cloud chat's turn ends. A child's `SendMessage` to "parent" fails, since cloud chats aren't found by name. The cloud's `send_message` needs the parent's session id, which the child only has if its prompt gives it, and in the child the call stopped for the person's approval. With the id given and the approval answered, it hasn't been tried.
- **It can stop for a yes.** A cloud chat has no bypass mode. The app-started one waited 17 minutes for the owner to allow its first session tool; the browser one, in auto mode, started its child without asking, and the child's message was what waited. A brief for a cloud chat that uses a session tool says so, and tells the owner to expect the prompt.
- **So a cloud project chat pulls, it doesn't wait:** when the owner says "next", it reads the working chat's task note from git, or looks at the chat with `list_events`.

So the shape as written here, with reports that come up by themselves, is for local chats in the desktop app. In the cloud it works with the project chat pulling. Each job's tool in each, side by side: [which tool, by job](#which-tool-by-job).

**To find out what another kind of session has** (a browser tab, the phone, a terminal), the owner pastes [the session probe](session-probe.md)'s path into a chat there: it lists that session's chat tools, tries the safe ones once and saves a report on the hand-offs shelf.

Where the tool has no sessions at all, the task note and the pasted line do the same job, with the owner as the one who starts each chat.

## Which tool, by job
Which chat tools a session has doesn't follow from its kind: a cloud chat started from the desktop app has some of the app's tools and a browser tab has none, and nothing at the start says which you are (the session start's Device line says the app, a terminal or the cloud, no more). So this goes by the job, not by the kind of session: **look for the first tool in the job's row, and if it isn't there, take the next.** Don't work out what kind of chat you're in first.

| The job | The desktop app's tool | The cloud's own tool | With neither |
|---|---|---|---|
| Start a chat | `mcp__ccd_session__start_session` ([the steps](#a-session-instead-of-an-agent)) | `create_session`: starts it outright, on the model you name | The pasted line: the owner starts it ([the handoff skill](../handoff/SKILL.md#telling-the-owner)) |
| Report up, from a chat another chat started | `mcp__ccd_session_mgmt__send_message`, `session_id` "parent" ([when, and when to skip it](#a-project-chat-over-working-chats)) | `send_message` with the parent's session id, which only the prompt can give you. It stopped for the person's yes, and hasn't been tried past that | Push the task note, and tell the owner in a line |
| Hear back from a chat you started | Nothing to call: its last message's first 400 characters come up by themselves | Nothing comes. When the owner says "next": `list_events` or `get_session` with its id | Pull, and read its task note |
| Rename this chat | `mcp__ccd_session_mgmt__set_session_title`, `session_id` "self" | `set_session_title` | Skip it |
| Read a chat's size or last messages | `mcp__ccd_session_mgmt__get_usage` and `list_events`, with its id | `get_session` (no id: yourself) and `list_events` | The nudge is the only word on size |
| Stop a chat you started | `mcp__ccd_session_mgmt__stop_session` | `interrupt_session` (listed, not tried) | Ask the owner |
| Archive the step chats, at the owner's word | `mcp__ccd_session_mgmt__archive_session` | `archive_session` | The owner does it |

- **Finding a tool.** The app's are listed as deferred: ask the tool search for `select:<the full name>`. The cloud's are all named `mcp__claude-code-remote__<name>` and are there from the start. A tool that isn't in either list isn't there: take the next column.
- **A first "not found" in a cloud chat isn't a real no:** the app's tools join a few seconds after it starts. Look once more before moving along the row.
- **A tool that's there can still stop for a yes.** A cloud chat has no bypass mode, so a brief that leans on a session tool there tells the owner to expect the prompt.
- **The last column always works,** in any tool from any provider, because it's only git and the owner. So nothing above it is ever needed to finish a job: the tools save the owner a paste.
- **A new kind of session** (the phone, a terminal, another provider's tool): run [the session probe](session-probe.md) there once, and add what it finds as a column or a line here.

AnIdeaLab tried the app's column in local chats on 8 Dec 2026, and the cloud's on 8 and 9 Dec, in the two tries in [the cloud block above](#a-project-chat-over-working-chats). A provider's tools move: when one in the table isn't there any more, take the next column, and change the table.

