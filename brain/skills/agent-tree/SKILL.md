---
name: agent-tree
description: "The one place for how a job is split and handed to agents: when to hand a piece on, how many at once (no cap), handing it over and saving its work, which model does each step, and how agents sit under agents: the chat's own model coordinates, a manager agent on the same model can run one phase of a big job, cheaper models build, read and do bulk work; for a big job in phases, a project chat on top with a working chat per phase that reports up once. Tiers are counted down from the chat's model, never named. With the test for sending a piece down a tier, three shapes of job, what the tree can and can't do, starting a whole new chat (a session) instead of an agent, and what a brief says about models. Use when planning a job that hands work to agents, when writing a brief, and before starting an agent from inside an agent."
---

# The agent tree
The most capable model is the dearest and the first to hit the owner's usage limit, and most of a job doesn't need it. But a cheap model's mistake that nobody notices costs more than it saved. So the best model does what would be costly to get quietly wrong, and everything else goes down a tier. The model a chat opens on is the most capable one the owner wants for it, so the tiers are counted down from there rather than named: the rule holds when the models change, and on any provider.

This skill is the one place for how a job is split and handed to agents: when to hand a piece on, how many at once, handing it over and keeping its work safe, which model does each piece, and agents under agents. One place, so a rule about agents can't say one thing here and another elsewhere. The brief and the report that carry a piece are the [handoff skill's](../handoff/SKILL.md#briefs-and-reports).

## When to hand work to an agent
An agent handed a piece of work with a short brief doesn't read the whole conversation, so it saves memory and the owner's usage. Hand a piece of work to another agent when one of these fits:
- **To keep your memory clear.** A build with many screenshots and fixes, long searches, big file reads, long logs, or research you only need the answer from. Everything in your thread stays there and is read again on every later turn, which uses the owner's plan, and a long session gets summarised, which loses detail. The agent's working stays in its own thread, and you get a short report.
- **To give each piece of a big job a clear head.** One agent per piece, each starting fresh, while you hold the plan and check that the pieces match.
- **To save real time side by side,** for pieces that don't depend on each other: [how many at once](#how-many-at-once).
- **For fresh eyes,** where a check needs an agent that hasn't seen the work or its answers. Routine work gets one check, by you ("one check is enough").
- **For design directions,** when how something looks or is laid out (visuals, site structure) is still open in planning: give two fresh agents the same brief, built from what the owner has said rather than a different style each, and let each make its own design without seeing the other's, so the owner sees fresh takes rather than variations on one agent's first idea. Two by default, more if the owner asks. The owner compares them at a check-in; to combine parts of each, a fresh agent combines them and reports back.
- **Not** for a job smaller than its brief, where writing the brief and reading the report cost more than doing it; work whose detail you need for your next step; or work that needs the owner's answers along the way, since the agent can't ask them (design directions are the exception: the owner's answer comes when they compare the designs).

## How many at once
**As many as the job has pieces that can run on their own.** There's no cap, and the number needs no yes of its own: the plan says how many agents and on which tier, and the owner's go on the plan covers them. In a run with no plan in front of the owner (a routine, an overnight job) it's the coordinator's call. Why no cap: agents side by side use about the same as the same pieces one after another, only faster, so a fixed number would only slow the job, and an owner on a bigger plan would be held to a smaller one's pace. What shapes the number is judgement:
- **Is each piece worth an agent?** An agent costs 45k to 52k tokens before it does anything ([below](#what-the-tree-can-and-cant-do)), plus a brief to write and a report to read, so a piece plainly smaller than that stays with whoever would have briefed it. It's a judgement made from the plan, the way a job gets its size, not something to measure first.
- **Do the pieces stand apart?** None needs another's result, and no two write the same file. Pieces that lean on each other go one after the other, or to one agent.
- **Each has a place of its own.** Agents side by side in one checkout each get their own worktree, or commit only their own paths (`git commit -- <paths>`), since a plain commit takes whatever is staged, another agent's work included; and each has a scratch folder of its own. The traps of several agents on one checkout: [session traps](../session-traps/SKILL.md#git-with-more-than-one-agent).
- **Can whoever starts them check them?** Every report gets its one check. When a batch's briefs, reports and checks would fill the coordinator's own conversation, a manager holds a group of them ([three shapes](#three-shapes)).
- **A usage limit may stop them all at once, and that's accepted.** The plan runs out for a few hours at a time, whether the pieces ran side by side or one after another. What protects the work is each agent saving as it goes ([handing a piece over](#handing-a-piece-over)): a stopped agent carries on from its branch once the limit resets. Start a big batch early in a chat, not late in a long one, so it isn't stopped before it starts.
- **A tier that's new for the work gets one piece first** ([would a mistake show up?](#would-a-mistake-show-up)), then the rest go together.

## The tiers
Count down from the model the chat opened on. That one is the **top tier**, whatever it's called. Below it: **a step down**, **two steps down**, and **the cheapest**. With fewer models, the bottom tiers fold together.

On Claude's plans in December 2026, top to cheapest: Fable 5.2 (`claude-fable-5-2`), Opus 5.5 (`claude-opus-5-5`), Sonnet 5.5 (`claude-sonnet-5-5`), Haiku 5.5 (`claude-haiku-5-5`). This line is the only place the names go, and it's the owner's to change: when the models change, or their plan or provider has others, put theirs here with the date. A brief gives its agent the exact id.

| Tier | What it does |
|---|---|
| Top (the chat's model) | Understands the ask and talks with the owner; the plan and its size; splitting the work and writing the briefs; the one check of what comes back; a build that's still being worked out as it's made |
| A step down | A build whose shape is settled: a page from an agreed design, a script with a clear job, notes rewritten from a survey |
| Two steps down | Reading and gathering: web research and checking sources, video frames and images, long logs, measuring |
| The cheapest | Bulk with nothing to judge: moves, renames, reformatting, pulling fields out of files |

## Would a mistake show up?
That's the test for going down a tier, not how big the piece is.
- Two hundred files renamed wrong fail a script at once. The cheapest model can do them.
- One wrong fact in a research note looks exactly like a right one. That needs a model you trust, however small the job.
- A page built from an agreed design is checked by looking at it. A step down builds it. A new look judged by eye has no design to check against, so the top tier makes it.

When you can't tell, give the cheaper model one piece and look at it before sending the other eleven. In AnIdeaLab's own tries, reading video frames went well two steps down and badly on the cheapest. Then add a line to the brain's tier log (`knowledge/areas/the-brain/tier-log.md`: the job, the tier, how it went), so the next plan starts from what happened, not a guess.

## Three shapes
| The job ([guide mode's sizes](../guide-mode/SKILL.md#sizing-a-job)) | Shape |
|---|---|
| Quick or small | The coordinator does it. An agent costs more than the job |
| Medium, or big in one or two pieces | The coordinator plans and briefs; builders a step down build; it checks |
| Big, in phases | The coordinator holds the whole job and talks with the owner. A **manager** agent on the top tier holds one phase: its plan, its briefs, its checks, its part of the task note. **Builders** a step down work under the manager. A builder may start one **helper** below it, for reading or bulk |

**A chat that picks a job up from its task note is the coordinator of what's left,** the same as the chat that started the job. One that does the work in its own conversation instead fills up fast, and the owner has to move to a new chat again soon. It reads the tiers off the note's Next and hands the building and the reading down ([starting from a task note](../handoff/SKILL.md#starting-from-a-task-note), step 5).

A fourth shape, for a big job in phases that the owner wants to talk through phase by phase: [a project chat over working chats](#a-project-chat-over-working-chats), where each phase's manager is a chat of its own, not an agent.

A manager is worth it when a phase has enough briefs, reports and checks to fill the coordinator's own conversation. For anything less, it's one more hand-off where detail gets lost.

## What the tree can and can't do
AnIdeaLab tried these in Claude Code's desktop app on 8 Dec 2026. Another tool, or the same one later, may differ.
- **Three levels of agents under the chat, and no further.** The chat's agent and that agent's agent can each start one; the third has no agent tool. So coordinator, manager, builder, helper is the whole depth.
- **An agent can start an agent on any model,** dearer ones too. An agent on the cheapest model started one on the top tier. Nothing in the tool stops it, so the brief has to (below).
- **The search and planning agent types can't start agents;** the general ones can.
- **Every agent costs 45k to 52k tokens before it does anything,** from the tools it loads (less with connectors switched off). A manager and three builders are near 200k of start-up. That's why the tree is for big jobs.
- **No cap on how many at once:** [how many at once](#how-many-at-once).

## A session instead of an agent
Some tools can also start a whole new chat from inside a chat: a session. Claude's desktop app can (tried 8 Dec 2026). It's a different thing from an agent:

| | An agent | A session |
|---|---|---|
| What it is | A helper inside your turn | A chat of its own, in the owner's list of chats |
| What comes back | Its whole report, to you | A short note (the first 400 characters of its last message), so its work must be saved and pushed, with a report on the hand-offs shelf |
| Who can talk to it | Only whoever started it | The owner can open it, steer it and stop it |
| Depth | Uses one of the three levels | Starts again at the top, with three levels of its own under it |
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
| Builders and helpers | Agents under the working chat | As in the tiers above |

**When:** a big job in phases that will outlive several chats, or the owner opens a chat with "coordinate this". Anything smaller stays one chat, which coordinates its own job. A working chat fills as fast as any chat the owner talks in; what this saves is the project chat, which stays small enough to hold the whole job.

**The project chat starts a working chat** with the steps in [a session instead of an agent](#a-session-instead-of-an-agent), with these differences: leave `model` out, so it opens on the chat's own model, since the owner talks in it; `use_worktree` true; and the `prompt` is the phase's task note path, then "continue", then the phase's next step, what done looks like, and "you're a working chat under a project chat: report up as the agent-tree skill says". Its `title` is the job, then the step's number and its name, "Shop website: step 2 of 5, the pricing page", so the chats listed under the project chat read as where the job is, like a printout of steps 1, 2, 3. The phase gets a task note of its own, which the working chat holds ([two chats, one note](../handoff/SKILL.md#two-chats-one-note)). Then tell the owner in a line, with a link to the chat. Working chats side by side follow the same rule as agents ([how many at once](#how-many-at-once)); phases that lean on each other go in order.

**A working chat reports up once,** at the phase's end, at its nudge, or when it's stopped by something only the project chat can settle. Never step by step, or the project chat fills with every step of every phase:
1. Bring the phase's task note up to date and push it. The note is the report; the message only points at it.
2. Send one message up. Load `mcp__ccd_session_mgmt__send_message` with the tool search and call it with `session_id` "parent" and a `message` under about 300 characters: done, at the nudge or stopped; the task note's path; one line on what's next. It starts a turn in the project chat, waiting its turn if that chat is busy, and it works after a turn the owner drove in the working chat (both tried, 8 Dec 2026).
3. Tell the owner in a line that the project chat has it. At the nudge, this takes the place of the pasted line: the project chat starts the next working chat.

After a turn the project chat itself began (the working chat's first, or one a message from above started), the app sends the first 400 characters of the working chat's last message up by itself. Then skip step 2 and start the last message with the path: doing both wakes the project chat twice with the same news.

**When a report lands, the project chat** pulls, reads the phase's task note (not the working chat's conversation), checks the work once, and brings the job's own status up to date. If the plan's next step is already agreed, it starts the next working chat and tells the owner in a line. If the next step is the owner's choice, it asks them. They can also just come back to the project chat and say "next".

**When the job is done,** the step chats are its record, all in one place under the project chat. They stay listed while the job runs; at the end the project chat offers to archive them all, and does it at the owner's word (`mcp__ccd_session_mgmt__archive_session` with each chat's id). Archive, never delete: an archived chat can be brought back.

**The project chat's own hand-off has no rule of its own**, and no token count of its own to watch. It gets the same nudge as any chat and hands off the same way, with the pasted line, and the next project chat carries on from the job's task note, which names each step's chat and note. Hand off between steps where you can: a working chat's report goes to the chat that started it, so one still out when you hand off reports to the old chat, and the new one reads that step's task note instead.

**The owner's words go where the work is.** If they talk a phase's detail in the project chat, pass their words to the working chat word for word (`SendMessage`, `to` its session id), or point them to it. Don't answer for the working chat, and don't let the phase's talk fill the project chat.

**Looking down without being told:** `mcp__ccd_session_mgmt__get_usage` with the working chat's id gives its size, and `list_events` its last messages. For a working chat that's gone quiet, not as routine reading.

**What it costs:** a working chat is a chat's start-up (54k tokens for the test chat). In the project chat, a phase costs the report message, a couple of hundred tokens, plus the note it reads and the brief it writes.

**In a cloud chat it's different** (AnIdeaLab tried two throwaway chats: one started from the desktop app, 8 Dec 2026, and one in a browser tab with the app closed, 9 Dec):
- **Which tools it has depends on whether the desktop app is connected.** Started from the app, a cloud chat gets a few of the app's tools a few seconds after it starts (`mcp__ccd_session__start_session`, which put up a card, and `list_sessions` and `get_session`), so a "not found" in its first moments isn't a real no: look again. In a browser tab with the app closed it has none of the `mcp__ccd_*` tools: no card, no task list, no next-step box.
- **Either way it has the cloud's own set,** `mcp__claude-code-remote__*`, loaded from the start. `create_session` starts a chat outright, with no approval asked and on a model you choose (an Opus chat started a Haiku one). `get_session` and `list_events` read a chat you started, and `get_session` with no id reads yourself, the context's size included. `send_message`, `set_session_title`, `list_sessions` and `archive_session` are there too.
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

## Handing a piece over
Two kinds of hand-off:
- **A fresh agent with a brief** is the default. It starts clean and sees only the brief and what it opens, so it costs least and gives real fresh eyes. The brief carries everything it needs: the goal, the owner's words, the files and repos, the gates that bear on it, and what to send back. The brief and the report are both hand-offs, in the [handoff skill's](../handoff/SKILL.md#briefs-and-reports) format, saved on the hand-offs shelf.
- **A copy of the conversation,** where the tool can make one, needs no brief and knows everything said so far. But it carries the whole conversation into each of its turns, so it uses more, and it can't be fresh eyes. Use it when the piece rests on a long talk with the owner that a brief would lose.
- Either way, check what comes back once, the normal way: look at the page, read the diff.
- **Save an agent's work as it comes in.** A usage limit can stop a session, and every agent in it, at any time, and work that's only in a session's container is lost when it stops. So the brief has the agent commit and push at each milestone (to a branch of its own where its work is checked before it goes live, like a site whose `main` deploys), and you commit what it reports straight away, before reading the next report or starting the next piece. A new session looks for pushed work first.
- **A run nobody is watching does the critical path first** (overnight, or while the owner is away). A usage limit can stop it part way, more than once, and a run that spent its first stretch on polish leaves the owner waking to nothing they can use. So order the pieces so that what the result can't exist without comes first (for a site: every page there and working, then the look; for a report: every section drafted, then the wording) and polish comes last. Every brief has its agent commit each working pass, so a stop leaves a branch to carry on from. Where the tool has a scheduler, set a timed wake-up for after the limit resets, so the run carries on by itself; where it hasn't, write a line in the task note for the owner's first message ("the run stopped at the limit; say continue"). An agent stopped by the limit keeps its memory: message it to carry on rather than starting a new one, after saving any uncommitted edits in its worktree as a work-in-progress commit on its own branch.
- **Research first, on a cheaper model:** when a piece starts with web research (finding and checking sources, pulling out facts), brief an agent on a cheaper tier (counted down from the chat's model, never named in a rule: [the tiers](#the-tiers)) to do only that and save it as a report, then brief a builder a step down from the coordinator to build from that report, one after the other. The builder, and your one check, are where a wrong fact gets caught.

## In a brief
Besides what the [handoff skill](../handoff/SKILL.md#briefs-and-reports) asks of a brief:
- **Say which model the agent runs on,** and start it on that one.
- **Say what it may start below it:** which tier, how many, or "start no agents"; and sessions only if named. Never a tier above its own: a cheapest-tier agent starting a top-tier one undoes the whole point.
- **Say which computer the piece runs on, and write any other way as a fallback.** Pick it by the my-pc skill's list, ["Which way onto the computer"](../my-pc/SKILL.md#which-way-onto-the-computer). A line for a session that starts somewhere else says first to get onto that computer, and gives the second way only for when it can't be reached: "only if the PC is off", never "if you're in a cloud session". A brief's cloud line was once read as the instruction, with the computer on and its GPU free.
- **Reports go up one level.** A builder reports to its manager; the manager checks the work once, and reports the phase to the coordinator in a few lines with where everything is.
- **The manager writes only its phase's part of the task note,** named in its brief. The coordinator holds the rest.
- **Size a piece to the room an agent has.** Agents that designed a thing and then built it, or read long logs and re-planned several times, ran out of context before the build; others spent their whole budget on a script before its first run. Split a big piece in two from the start (the plumbing, then the look), keep long logs out of context (`| tail`), and make the first real run, or push, the agent's first job.

## In the plan and the task note
Each step says who does it, in a few words at its end: "(the coordinator)", "(a manager, top tier)", "(an agent, a step down)", "(a cheap agent)". The owner sees where their best model's usage is going before they say go, and a fresh chat carrying the job on knows how to start each step.

## Where a tool can't do this
No agents, or no choice of model: the coordinator does the steps itself, in order, reading before building. The tiers still say which steps deserve the most care. A big piece can also go to a fresh session, with a brief or a task note of its own to start from. Doing the steps yourself, keep long output short: the tail of a log, the screenshots that matter, the part of a file you need.
