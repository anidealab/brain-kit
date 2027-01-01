---
name: agent-tree
description: "The one place for how a job is split and handed to agents. Start with which role you are (the chat the owner talks to coordinates; a brief names a manager, builder or helper), then: when to hand a piece on, how many at once (no cap), which model does each piece (the best value for it, by judgement; tiers set once per job by the coordinator and written into every brief as model ids), agents under agents, and what a brief says. Sessions and project chats, the exception, are in sessions.md beside it. Use when planning a job that hands work to agents, when writing a brief, and before starting an agent from inside an agent."
---

# The agent tree
The most capable model is the dearest and the first to hit the owner's usage limit, and most of a job doesn't need it. But a cheap model's mistake that nobody notices costs more than it saved. So every piece of a job runs on the model that's the best value for it, judged by whoever hands the piece out ([which model a piece runs on](#which-model-a-piece-runs-on)). No kind of work has a fixed tier, and the owner isn't asked which model. This skill is the one place for how a job is split and handed to agents, so a rule about agents can't say one thing here and another elsewhere. The brief and the report that carry a piece are the [handoff skill's](../handoff/SKILL.md#briefs-and-reports).

## First: which are you?
Find your row before reading on. Read the rest for your role only.

| You are | How you know | Your job | Read |
|---|---|---|---|
| **The coordinator** | You're the chat the owner is talking to, whether they opened it fresh or started it from a task note or a pasted line | Understand the ask, plan, set the job's tiers, pick each piece's model, write the briefs, check each report once, keep the task note. Hand down building and reading that would fill your conversation | All of this skill |
| **A manager** | Your brief says "manager" | One phase: its plan, its pieces' models, its briefs, its one check of each report, its part of the task note. Report the phase up | [The tiers](#the-tiers), [how many at once](#how-many-at-once), [in a brief](#in-a-brief) and the [handoff skill's briefs](../handoff/SKILL.md#briefs-and-reports), [handing a piece over](#handing-a-piece-over) |
| **A builder** | Your brief says "builder", or gives you a piece to make | Build the piece the brief gives, on the model it names. Save and push as you go, and report up | [Handing a piece over](#handing-a-piece-over); [the tiers](#the-tiers) only if your brief lets you start a helper |
| **A helper** | Your brief says "helper", or gives you reading or bulk work | Do the reading or the bulk, and report up | Nothing more |
| **A working chat** | A chat another chat started, whose prompt says "working chat" | The coordinator of one phase | [Sessions and project chats](sessions.md#a-project-chat-over-working-chats) |

- **Your brief settles your role,** and any limit in it (how many agents, which models) wins over this skill's defaults. Without a brief, you're the chat the owner talks to, so you're the coordinator.
- **A chat picking a job up from its task note is the coordinator of what's left.** One that does all the work in its own conversation fills up fast and loses detail. It sets the job's tiers from its own model (the note says what they were) and reads who does each step off the note's Next. Steps name a tier, not a model, so they follow the new tiers. Then it puts its plan up as guide mode says and hands the work down ([starting from a task note](../handoff/SKILL.md#starting-from-a-task-note), step 5).

## The tiers
**The coordinator sets the job's tiers once, from its own model, and writes them into every brief as model ids.** Its model is the job's **top tier**, whatever it's called, on any provider. Below it: **a step down**, **two steps down**, and **the cheapest**. With fewer models below the top, the bottom tiers fold into the cheapest one there is. Everyone below the coordinator takes the tiers from their brief and never counts them again from their own model. "A step down" always means a step down from the job's top tier, never from you.

**Working the tiers out, with no model names to keep up to date**. Only the coordinator does this; everyone else has a brief that names their role and the tiers.
1. **The top is the model you're running on.** Your session's opening text usually names it; if it doesn't, ask the owner.
2. **List the models you can start an agent on:** your session's opening text, the agent tool's own choices, or the provider's page of current models. Look, don't remember: newer ones come out after a model has learnt the list.
3. **Put them in order by the provider's price per token,** dearest first, keeping only the newest version of each line. The next one cheaper than yours is a step down, and so on to the cheapest.
4. **Leave out any that's dearer than yours.**

So a new model above today's best changes nothing here: a chat opened on it counts it as the top and the old best as a step down, and a chat on the old best leaves it alone. **The tiers only put the models in order. They don't say what each one does:** that's the next section's judgement.

### Which model a piece runs on
Whoever hands a piece out picks its model on value: what a better model would add to this piece, against the usage it takes from the rest of the job. That goes for every piece, not only builds: reading, research, bulk work, a check by fresh eyes, managing a phase. Sometimes the answer is your own model and sometimes the cheapest there is. It isn't the cheapest that would do, and it isn't the best there is by default. A fixed place for a kind of work would be wrong on some model sooner or later, and the models change, so it's a judgement. Three questions settle it:
- **What does the piece need?** A piece still being worked out as it's made needs the best judgement the job has: the first of its kind, judged by eye or taste, with nothing agreed to check it against. A piece whose shape is settled needs care, not invention: built from an agreed design, a pattern, or a list of named fixes.
- **[Would a mistake show up?](#would-a-mistake-show-up)** The quieter a mistake would be, the more a better model is worth.
- **What has a cheaper model been seen to do?** The brain's tier log (`knowledge/areas/the-brain/tier-log.md`) says how each model handled each kind of work. Where a cheaper model has done this kind of piece well, a dearer one adds little, so the cheaper one does it and your own model's usage goes to the pieces where it shows. Where the dearer one came out clearly better, or the owner picked it for quality, it's worth what it costs. Where a model hasn't been tried on the work, give it one piece first and log how it went.

**Where it has usually landed** in AnIdeaLab's own work, as examples to judge from, never as rules:
- Planning, managing a phase, and a build still being worked out: the top, since everything after rests on them.
- A build whose shape is settled (a page from an agreed design, a script with a clear job): often a step down.
- Reading and gathering (web research, long logs, measuring): often lower again, when the report says where each fact came from, so a wrong one can be caught.
- Video frames and images: above the cheapest, which read numbers well and saw the pictures worse when it was tried. A newer cheap model that reads one piece well changes that.
- Bulk with nothing to judge (moves, renames, reformatting, pulling fields out of files): the cheapest.

So the answer changes with the model you're on and with what the log has seen, and no rule has to say how. Each step in the plan says which model and why, in a few words, so the owner sees where the usage is going before their go.

### Would a mistake show up?
This matters more than how big the piece is.
- Two hundred files renamed wrong fail a script at once. The cheapest model can do them.
- One wrong fact in a research note looks exactly like a right one. That needs a model you trust, however small the job.
- A page built from an agreed design is checked by looking at it. A cheaper model that has built such pages well builds it. A new look judged by eye has no design to check against, so a better model earns its cost.

When you can't tell, give the cheaper model one piece and look at it before sending the other eleven. Whoever gave the piece and checked it then adds a line to the tier log (the job, the tier and model, how it went), so the next plan starts from what happened, not a guess.

## When to hand work to an agent
An agent handed a piece of work with a short brief doesn't read the whole conversation, so it saves memory and the owner's usage. Hand a piece of work to another agent when one of these fits:
- **To keep your memory clear.** A build with many screenshots and fixes, long searches, big file reads, long logs, or research you only need the answer from. Everything in your thread is read again on every later turn, which uses the owner's plan, and a long session gets summarised, which loses detail. The agent's working stays in its own thread, and you get a short report.
- **To give each piece of a big job a clear head.** One agent per piece, each starting fresh, while you hold the plan and check that the pieces match.
- **To save real time side by side,** for pieces that don't depend on each other: [how many at once](#how-many-at-once).
- **For fresh eyes,** where a check needs an agent that hasn't seen the work or its answers. Routine work gets one check, by you ("one check is enough").
- **For something new where taste decides** (a film, a track, a logo, a site's look), the maker is a fresh agent that [reads only the brief](../handoff/SKILL.md#new-creative-work-the-maker-reads-only-the-brief).
- **For design directions,** when how something looks or is laid out (visuals, site structure) is still open in planning: give two fresh agents the same brief, built from what the owner has said rather than a different style each, and let each make its own design without seeing the other's, so the owner sees fresh takes rather than variations on one agent's first idea. Two by default, more if the owner asks. The owner compares them at a check-in; to combine parts of each, a fresh agent combines them and reports back. Each agent makes one design and no more.
- **Not** for a job smaller than its brief, where writing the brief and reading the report cost more than doing it; work whose detail you need for your next step; or work that needs the owner's answers along the way, since the agent can't ask them (design directions are the exception: the owner's answer comes when they compare the designs).

## How many at once
**As many as the job has pieces that can run on their own.** There's no cap, and the number needs no yes of its own: the plan says how many agents and on which tier, and the owner's go on the plan covers them. In a run with no plan in front of the owner (a routine, an overnight job) it's the coordinator's call. Why no cap: agents side by side use about the same as the same pieces one after another, only faster, so a fixed number would only slow the job, and an owner on a bigger plan would be held to a smaller one's pace. What shapes the number:
- **Is each piece worth an agent?** An agent costs about 45k tokens before it does anything, plus a brief to write and a report to read, so a piece plainly smaller than that stays with whoever would have briefed it. Judge it from the plan; don't measure first.
- **Do the pieces stand apart?** None needs another's result, and no two write the same file. Pieces that lean on each other go one after the other, or to one agent.
- **Each has a place of its own.** Agents side by side in one checkout each get their own worktree, or commit only their own paths (`git commit -- <paths>`), since a plain commit takes whatever is staged, another agent's work included; and each has a scratch folder of its own. The traps of several agents on one checkout: [session traps](../session-traps/SKILL.md#git-with-more-than-one-agent).
- **Can whoever starts them check them?** Every report gets its one check. When a batch's briefs, reports and checks would fill the coordinator's conversation, a manager holds a group of them ([the shapes](#the-shapes)).
- **A usage limit may stop them all at once, and that's accepted.** The plan runs out for a few hours at a time, whether the pieces ran side by side or one after another. Each agent saving as it goes protects the work ([handing a piece over](#handing-a-piece-over)): a stopped agent carries on from its branch once the limit resets. Start a big batch early in a chat, not late in a long one.
- **A tier that's new for the work gets one piece first** ([would a mistake show up?](#would-a-mistake-show-up)), then the rest go together.

## The shapes
| The job ([guide mode's sizes](../guide-mode/SKILL.md#sizing-a-job)) | Shape |
|---|---|
| Quick or small | The coordinator does it. An agent costs more than the job |
| Medium, or big in one or two pieces | The coordinator plans, then builds it or briefs [builders](#when-to-hand-work-to-an-agent), each on the model its piece is worth, and checks |
| Big, in phases | The coordinator holds the whole job and talks with the owner. A **manager** agent, usually on the top tier, holds one phase: its plan, its briefs, its checks, its part of the task note. **Builders** work under the manager, each on the model its piece is worth ([which model a piece runs on](#which-model-a-piece-runs-on)). A builder may start **helpers** below it, for reading or bulk, if its brief says so |
| Big, in phases, that the owner wants to talk through phase by phase (the exception) | A project chat over working chats, where each phase's manager is a chat of its own: [sessions and project chats](sessions.md#a-project-chat-over-working-chats) |

A manager is worth it when a phase has enough briefs, reports and checks to fill the coordinator's conversation. For anything less, it's one more hand-off where detail gets lost.

**How deep the tree goes,** in Claude Code's desktop app (tried 8 Dec 2026): the chat, then up to three levels of agents under it. The chat starts a manager, the manager starts builders, and a builder starts a helper; a helper has no agent tool. The search and planning agent types can't start agents; the general ones can. An agent can start an agent on any model, dearer ones included, so the brief has to say what it may start ([in a brief](#in-a-brief)). A manager and three builders are near 200k tokens of start-up, which is why the tree is for big jobs. Another tool, or the same one later, may differ.

## Handing a piece over
- **A fresh agent with a brief** is the default. It starts clean and sees only the brief and what it opens, so it costs least and gives real fresh eyes. A brief or report worth keeping goes on the hand-offs shelf, in the [handoff skill's](../handoff/SKILL.md#briefs-and-reports) format.
- **A copy of the conversation,** where the tool can make one, needs no brief and knows everything said so far, but carries the whole conversation into each of its turns and can't be fresh eyes. Use it only when the piece rests on a long talk with the owner that a brief would lose.
- **Check what comes back once,** the normal way: look at the page, read the diff.
- **Research that would crowd the build can go first, to an agent of its own:** it saves a report, and a builder builds from that. Each runs on the model its piece is worth, and the researcher's is usually the cheaper. The builder, and your one check, are where a wrong fact gets caught.
- **Save the work as it comes in.** A usage limit can stop a session, and every agent in it, at any time, and work that's only in a session's container is lost when it stops. So the agent commits and pushes at each milestone, to a branch of its own where its work is checked before going live (like a site whose `main` deploys), and whoever briefed it commits what it reports straight away, before reading the next report or starting the next piece. A new session looks for pushed work first.
- **A builder that works in rounds hands on before its memory clouds.** Work judged by eye over and over fills a builder with its own tries, and it starts judging against its last one, not the target. So its brief says what a round is, to stop early when a round changes nothing that matters, and after how many rounds to push and write where it got up to: what's set and why, what's close, what's off, what didn't work. A fresh builder gets the same brief and that note, and judges the work against the target itself. A manager stops the rounds when what's left belongs to a later step or needs the owner.
- **A run nobody is watching does the critical path first** (overnight, or while the owner is away): what the result can't exist without comes first and polish last (for a site, every page there and working, then the look); every agent commits each working pass, so a stop leaves a branch to carry on from; and a timed wake-up is set for after the limit resets (the tool's scheduler where it has one, else a line in the task note for the owner's first message: "the run stopped at the limit; say continue"). An agent stopped by the limit keeps its memory: message it to carry on rather than start a new one, after saving any uncommitted edits in its worktree as a work-in-progress commit on its own branch. Agents started by a workflow script are different: cut off part way, they can end with no report, and running that script again may redo the finished ones. Start a small new one with only the unfinished pieces, each told what's already made.

## In a brief
Besides what the [handoff skill](../handoff/SKILL.md#briefs-and-reports) asks of a brief, every brief that starts an agent opens with these lines, filled in:

```
Your role: <manager | builder | helper>, under <who briefed you>.
This job's tiers (set by the coordinator; don't recount them from your own model):
  top <id> · a step down <id> · two steps down <id> · the cheapest <id>
You run on: <id>. Start it on that one.
You may start: <"no agents" | up to N agents, on <id> or cheaper>. Sessions: <none | named here>.
Runs on: <the computer>. Only if it can't be reached: <the fallback>.
Report to: <who briefed you>, as <the report's path on the hand-offs shelf>.
```

- **Never a tier above the agent's own** in "You may start": a cheapest-tier agent starting a top-tier one undoes the whole point.
- **Sessions only if named.** A brief that wants one points to [sessions and project chats](sessions.md#a-session-instead-of-an-agent): an agent won't think of it, and the tool is hidden from it until asked for.
- **The computer, and the fallback as a fallback.** Pick the computer by the my-pc skill's list, ["Which way onto the computer"](../my-pc/SKILL.md#which-way-onto-the-computer). Write the other way as "only if the PC can't be reached", never "if you're in a cloud session": a brief's cloud line was once read as the instruction, with the computer on and its GPU free.
- **Reports go up one level.** A builder reports to its manager; the manager checks the work once and reports the phase to the coordinator. A report worth keeping is a file on the hand-offs shelf, and the last message gives its path and a few lines; a short one is just the last message.
- **Size a piece to the room an agent has.** Agents that designed a thing and then built it, or read long logs and re-planned, ran out of context before the build; others spent their whole budget on a script before its first run. Weigh splitting a big piece where one part can be finished and checked alone (on one build, the plumbing, then the look), keep logs out of context (`| tail`), and have one real thing taken right through early: the first run or push, or the first document done.
- **A manager writes only its phase's part of the task note,** named in its brief. The coordinator holds the rest.

## In the plan and the task note
Each step says, in a few words at its end, who does it, on which tier, and why that model: "(the coordinator)", "(a builder, top tier: the first of its kind, judged by eye)", "(a builder, a step down: named fixes, built well there before)", "(an agent, two steps down: research with its sources, read once)", "(an agent, the cheapest: renames a script checks)" ([which model a piece runs on](#which-model-a-piece-runs-on)). The owner sees where their best model's usage is going before they say go, and a fresh chat carrying the job on knows how to start each step. The task note names the job's tiers by model id. A chat that picks the job up is its new coordinator: it sets the tiers again from its own model, and writes the new ones in the note if they changed.

## Only if a tool has no agents
Look for the agent tool first: in some tools it's hidden until you search for it (Claude Code's tool search lists deferred tools), so a first look that finds nothing isn't a no. Only if the tool truly has no agents, or no choice of model, does the coordinator do the steps itself, in order, reading before building, keeping long output short (the tail of a log, the screenshots that matter, the part of a file it needs). The tiers still say which steps deserve the most care, and a big piece can go to a fresh session with a brief or a task note of its own to start from.
