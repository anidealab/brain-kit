---
name: handoff
description: "How any agent in this brain hands work on. To a fresh chat: the job's task note, kept up to date as the work goes (it took the place of the session hand-off at brain update 6), brought up to date at the end of a stage or at the size nudge (after which the chat compacts itself and carries on), and its path given to the owner to paste only when a new chat is due (a chat stopping, or they ask), not at every stage, never a card. To an agent: a brief, and a report back (at the end of its work, or at its own nudge), on the hand-offs shelf. Saving what's lasting first, leaving every task the chat touched true, what to do at the nudge, and how to start from a task note or an old hand-off. Use whenever you hand a job on, brief an agent, report back, get the nudge, or are given a task's or hand-off's path."
---

# Hand-offs
One way for every agent and sub-agent to hand work on, saved in the brain so the coordinator, or any later session, can pick it up, and that always says where everything is.

**Why it matters.** Everything said in a conversation is read again on every reply, so a long conversation uses more of the owner's plan with each turn, gets slower, and in the end gets summarised, which loses detail. A note saved in the brain doesn't. The next chat or agent starts clean, reads one note, and carries on.

**Why the task note.** A job used to get a new session hand-off at each stage and each nudge, each copying the last one's open list, so finding where a job really stood meant reading down a trail of them. Now each job has one note whose status is rewritten as the work moves, so it's always true and always in the same place. There are no new session hand-offs.

It's plain Markdown and git, so any agent can follow it. The nudge is a Claude Code hook (a setting that makes Claude Code run a small script at set moments, like after each tool call): a shortcut. How it works, its settings, how it reaches every cloud chat, and handing off by hand where no hook runs are in [the nudge's note](nudge-settings.md), for whoever changes the nudge or works without one.

## Three ways work is handed on
| What | From and to | Where it lives |
|---|---|---|
| The task note | This chat to a fresh one, or to whoever picks the job up | The [tasks shelf](../../knowledge/tasks/README.md), one note per job, updated as the work goes |
| A brief | A coordinator to an agent | The [hand-offs shelf](../../knowledge/handoffs/README.md), `kind: brief` |
| A report | An agent back to its coordinator | The hand-offs shelf, `kind: report` |

## The task note
Its shape is on the tasks shelf's page ([a task note is the job's live status](../../knowledge/tasks/README.md#a-task-note-is-the-jobs-live-status)); when to update it and how two chats share one are [below](#when-to-update-a-task-note). In short:
- **Check the board before making one:** if a task already covers the job or something like it, fit the job into that one ([how](../../knowledge/tasks/README.md#before-you-make-one)).
- **The status is rewritten, never stacked:** Where it stands, Next, Waiting on and Where everything is always say what's true now.
- **The record only grows:** the ask in the owner's words, decisions, watch-outs, and a dated Progress line per stage or chat.
- **Update it** when the job starts, when a stage or a working piece is finished, when the owner decides something, when something starts waiting, and before you stop for any reason.
- **One holder writes the status;** any other chat only adds a Progress line, or takes a piece with a note of its own.

No task note is needed for a job finished in one go with nothing left for anyone (git has the change), or for a quick search or read whose answer goes straight into your work.

There's no length limit and no checker: some jobs need more written down than others, and the agent is trusted to judge. Decide what each job needs, and skip a part that has nothing in it.

## When to update a task note
- **When the job starts,** if it will outlive the chat, wait on someone or be handed on: check the board first ([how](../../knowledge/tasks/README.md#before-you-make-one)), then make the note, with the ask and the plan as Next. Set `holder` to your session link and push that first, so the board shows the job is taken.
- **When a stage or a piece that works is finished:** rewrite Where it stands and Next, and add one Progress line, in the same push as the work.
- **When the owner decides something or changes the ask:** their words go in then, not at the end.
- **When something starts waiting,** on the owner, an agent or a timer, or stops waiting.
- **At the size nudge,** before the chat compacts itself ([how](#at-the-nudge)).
- **Before you stop, whatever the reason:** the end of the chat, the owner's plan running out, the owner leaving. Add The last messages if the talk is mid-way.
- **When it's done or dropped:** the status, a last Progress line, and what was learned saved to the library.
- **Not** after every reply or tool call. A job finished in one go needs no task note at all.

Each update also changes the card: `status`, `holder`, `updated`, and `about` when where it stands has moved. When Progress passes 10 lines, save what's still true in the old ones, then move all but the last 5 ([how](../../knowledge/tasks/README.md#its-shape)).

### Two chats, one note
There's no lock and nothing in the middle keeping order: git is the only thing every chat shares, so these rules are what keep two chats from writing over each other.
- **One holder writes the status.** Only the chat named in `holder` rewrites the top four parts and Where everything is. To take a job, set `holder` to yourself and push that alone before you start. If the push is refused because another chat just took it, it's theirs.
- **Everyone else only adds.** A chat that isn't the holder adds one line at the end of Progress (or under The ask, if the owner said it to them), and touches nothing else.
- **A second chat on the same job gets a piece, with a note of its own.** The holder lists the piece under Next with a link; the other chat holds that note, and the holder folds it in when the piece is done. Two chats never share one status. Once a job runs in several chats at once, make it a project page early, in its project's folder: the phases, a task each, where everything is, and what the owner has settled. Each chat's progress goes on its phase's task, and the owner's own task stays one current list that answered items leave; otherwise hand-offs pile up, the owner's task swells, and an agreed piece gets lost between chats.
- **Pull, edit, push, in one go.** `git pull --rebase origin main` right before you edit the note, commit only that file (`git commit -- <path>`), and push at once. Never leave it edited and unpushed while you work.
- **If the rebase clashes:** keep both sides' Progress lines, in time order. In the status the holder's text stands, and the other side's facts become a Progress line. Nothing either side wrote is dropped.
- **A holder that's gone quiet:** if the holder is a chat and the note hasn't changed for two days (`git log -1 --format=%cs -- <path>`), take it over and say so in Progress.

## Save what's lasting first
Before you bring the task note up to date, or write a brief or a report, put what should outlive the job where it belongs, as the [brain spec](../brain-spec/SKILL.md#saving-knowledge) says: the owner's answers on the decisions shelf (a line in the project's `answers.md`, or a note of its own for a big choice), research and facts in their notes, how to do a kind of job better in its skill, friction in the friction log, and jobs still to do as tasks of their own (the owner's with `holder: owner`). The task note links to them rather than copying them. So it stays short, the brain stays the memory, and a later chat finds a fact on its shelf, not buried in a finished task.

## Leave every task the chat touched true
An owner talks about more than one job in a chat, and the task board is what they and the next agent go by. A task nobody went back to keeps asking for something they've already answered, or looks taken when it isn't. So each time you hand on or finish, go through every task this chat touched, not only its own job: what the owner told you, what you asked them, and what your work changed.

| What happened in this chat | Its note |
|---|---|
| It's finished, or the owner says it is or drops it | Close it: `done` or `dropped` |
| They answered what it asked | Save their words, take it out of Waiting on, and give it its next holder |
| It now waits on them | `holder: owner`, with what they're asked, and your suggested answer, under Waiting on |
| It moved on | `about`, `due`, `updated` and Where it stands say what's true now |
| You're stopping with work left | Your link comes off `holder`: `open`, or `owner` if they're next |
| They asked for something, or agreed to it, and no task has it | Fit it into one that covers it, or make one. Something only floated goes on the [ideas shelf](../../knowledge/ideas/README.md) |

A note another chat holds gets a Progress line, not a new status ([two chats, one note](#two-chats-one-note)).

## At the end of a stage, or when a chat has to stop
A big job runs in stages ([guide mode](../guide-mode/SKILL.md)). At the end of each, and whenever a chat has to stop before the work is done (the owner leaving, their plan's limit coming):
1. **Save what's lasting** (above).
2. **Bring the task note up to date:** rewrite its status, add a Progress line, and add The last messages, word for word, if the talk with the owner is mid-way. Cut long tool output, never the owner's words. Then the [other tasks this chat touched](#leave-every-task-the-chat-touched-true).
3. **Commit and push** it: `git pull --rebase origin main`, run `python3 skills/brain-spec/library.py build`, commit only your paths (`git commit -- <paths>`), and push to `main`. A note only on your disk hands nothing on.
4. **Tell the owner** in a few plain lines where things stand. No carry-on line here: the stage's end updates the note quietly, and the line comes only when a new chat is due (below).

## At the nudge
In Claude Code, a hook tells you when the conversation has grown long. It isn't time for a new chat: the chat compacts itself soon after, by itself, and you carry on in it from the task note. Until the nudge comes, there's nothing to watch or tell the owner about the conversation's size: the nudge is the only word on it, and saying how much room is left only pulls attention onto it. Then:
1. **Finish the step you're on,** to a safe point.
2. **Save what's lasting, and rewrite the job's task note** so it's true now, as at a stage's end. Put in what only this conversation holds: anything the owner said that the job still depends on, in their words, and any agent or command still running. Rewrite, don't add on, and move old Progress lines out, so the note stays small however often this happens. If the job has no task note yet, make one. If the chat covers more than one job, update each one's note ([what to check](#leave-every-task-the-chat-touched-true)).
3. **Commit it with "Carry on from <the note's path>" in the message,** and push. That line is how the right note is handed back to you, so name the job you're on now.
4. **Go straight on with the work, in the same turn.** A chat that stops here has nothing to wake it. If the owner is owed an answer, give it in full. If everything left waits on them or on something still running, finish as usual: their message, or the agent or command finishing, starts you again.

**There can be up to three nudges before each compact:** the second only if you haven't saved yet, the last always, for anything said or done since your save.

**After the compact,** a message names your note. Read it before your next step. Where it and the summary differ, the note is right. If it says nothing was saved, bring the note up to date from the summary first. This isn't picking up a task afresh: no new "Picked up" line, and a note past its size waits for the end of the stage.

**A new chat is still right** for a different job, or when the owner asks for one. **Where no hook runs** (another AI tool, an agent with no hooks), nothing hands the note back: save the same way, then give the owner [the line to paste](#telling-the-owner) ([the signs to go by](nudge-settings.md#by-hand-where-no-hook-runs)).

### Telling the owner
**When to give it:** only when a new chat is actually due: when a chat has to stop with work left (the owner leaving, a usage limit coming), when a job ends with something left for a later chat, when it's a brief they'll run themselves, or when they ask. Not at every check-in or the end of every stage: the task note is still brought up to date there, quietly, and the line waits until it's needed, so the owner isn't asked to start a new chat over and over.

**The line, never a card.** Claude's desktop app lets an agent put a card in the chat that starts a new chat at a click. Don't use it for a hand-off: a chat started from a card nests under the chat that put it up, is archived with it, and can't be moved to the top level by an agent ([the agent tree](../agent-tree/sessions.md#not-a-card-for-a-hand-off)). The pasted line gives a chat of its own, in any tool. Give it at the times above, and also when a job finishes and a next task follows from it: that task's path, for the best next job, not a menu.

**Rename this chat when you give the line,** where the tool lets you. The app named it from its first message, before anyone knew what it would do; by now you know, and a true name is what the owner looks for in their list of chats later. In Claude's desktop app, load `mcp__ccd_session_mgmt__set_session_title` with the tool search (it's hidden until asked for) and call it with `session_id` "self" and the new `title`: the project or area, a colon, then what the chat did, in plain words under about 50 characters ("Brain: weekly tidy-up and two fixes", "Shop: pricing page live"). Where that tool isn't there, the agent tree's table has the next one to look for ([which tool, by job](../agent-tree/sessions.md#which-tool-by-job)). Skip it if the name already says that, or the owner named the chat themselves.

Whenever you tell the owner a fresh chat can carry on from a file, give the line as a code block on its own: the file's path from the brain's top folder as plain text, then "continue", like this:
```
knowledge/tasks/shop-website.md continue
```
The chat app puts a copy button on a code block, so it pastes straight into a new chat. Never a link, a clickable file reference or a path inside a sentence: a link only opens the file, which doesn't start anything.

The agent never moves the owner to a new chat by itself, and nothing starts up on its own: the owner pastes the path. The pasted path says exactly which job, even with several chats going.

## Starting from a task note
When someone gives you a task's path, the owner pasting it or a coordinator in a brief:
1. **Pull** (`git pull --rebase origin main`), so you have it.
2. **Read the core, the task note, and what its Where everything is names for the next step.** Nothing else up front; open more only when the work needs it.
3. **Take it:** set `holder` to your session link and `status: doing`, add a Progress line, `**Picked up** {KIT_DATE}, by <your session link>`, and commit and push that alone, so the board shows it's taken and no second chat starts on it too. If the holder is another chat, check it's really idle first (in a cloud session, your app's session tool, like `get_session` with its id; or the time of its last push on the job's branches): a note saying what's lost "if the chat ends" doesn't mean it has. If it's still at work, don't take it, or two chats do the same work: ask the owner which carries on, add a Progress line, or ask for a piece with a note of its own.
4. **Check what moved since it was last updated** (`git log --since=<its date> --oneline`), and **its size:** `python3 skills/brain-audit/read_load.py <the task>`. Past the line, the tidy is the job's first stage ([tidy first](#tidy-first), below). Then carry on from its Next. If the owner said more than "continue", their words come first, and go under The ask.
5. **If the owner started you from it, you're the job's coordinator now, not only its builder.** A chat that picks a job up tends to do all the work in its own conversation, which fills up fast and loses detail. Your conversation is for the owner, the plan, the briefs and the one check of what comes back. Each step in Next says who does it; where one doesn't, size it first ([guide mode](../guide-mode/SKILL.md#sizing-a-job)). A build or reading that would fill your conversation goes to an agent on the tier [the agent tree](../agent-tree/SKILL.md) names, which saves its report on the shelf and sends back the path and a few lines. Quick and small steps you still do yourself: an agent costs more than the job. An agent given the path in a brief is the builder, and does the work.
6. **Delete The last messages** once you've acted on them.

### Tidy first
A task whose read is too big clouds every agent that starts from it, and what it saves for later is muddier too. **The line:** the task note past 14 KB (`library.py check` names it), or the note and the brain notes it links past 40,000 words (`read_load.py <the task>` counts them; a linked skill counts whole, so it runs high). Past either, the tidy is the job's first stage, and the say-back says so. A new brain rarely has one; the weekly audit catches the few.
1. **Hand it to an agent** with a brief (noisy reading, a clear job: [the agent tree](../agent-tree/SKILL.md)). It tidies the task note and the brain notes it links, never copied skills:
   - **Contradictions settled:** the owner's newest decision stands; an earlier agent's advice or design is its date's thinking (the core's "Judgements age"). One it can't settle goes in its report as a question.
   - **Finished work and old Progress moved** to the task's history note, leaving a line and a link; two reports on one subject merged to one, or the older marked superseded.
   - **The owner's quotes cut** to a few words and a link to the decision note that holds them. A quote stays where its wording is the rule itself. Words of theirs found nowhere but the task note go to a decision note first, then get trimmed.
   - **It reads through:** the status rewritten short, nothing said twice.
2. **Put its questions to the owner** in one message, each with a suggested answer, and save their answers. Building waits for them.
3. **Then the job,** from the tidied note. In the report or the Progress line: the read's count before and after.

**Given an old session hand-off's path** (a note with `kind: session` on the hand-offs shelf, from before brain update 6): read it the same way, mark it `picked-up`, move where it stands into the job's task note (making one if there's none), and mark the hand-off `done`. From then on the task note is the status. Old ones stay on the shelf as the record until the weekly tidy-up moves them to `history/`.

## Briefs and reports
The chat the owner talks to is the coordinator, and the agents it hands work to are its helpers, each in a clean thread of its own, and each hands its work back to the coordinator in a hand-off of its own. When to hand work to an agent at all, and how many at once, is in the agent-tree skill ([when to hand work to an agent](../agent-tree/SKILL.md#when-to-hand-work-to-an-agent)).
- **A brief** is a hand-off with `kind: brief`, saved on the shelf and pushed; give the agent its path, with a line on the job in the prompt. Cut it to what the agent needs, add the gates that bear on the job, and say what to send back: a report on the shelf and its path, or for a small job just the last message. The agent can't ask the owner, so put in what it would ask. Agents given too much spend their whole budget reading and build nothing, so:
  - **One job a brief,** with the facts it needs written in rather than a list of files to read, line ranges rather than whole files, sized well inside its nudge, and pushing each piece as it's made. For a big area, the survey and the rewrites go to separate agents, or the one agent stops at the survey and reports, and the rewriters are told not to survey again.
  - **One light check, then the report:** the build or tests and a look at the main states, for the agent itself. Work judged by eye or ear gets [its rounds](../agent-tree/SKILL.md#handing-a-piece-over) instead, pushed as they go, since long ones can hit the usage limit before the report.
  - **A research brief says what the answer is for,** since that tells the agent when to stop. Picking a tool or a way that can be changed later: a brief comparison and one pick from what's quick to find; deeper tests only when the owner asks. Something relied on, published or hard to undo (the law, money, health): the source itself opened, where each fact came from, and what couldn't be confirmed.
  - **Changing something that already runs starts with tracing it:** the brief has the agent follow how it really works end to end first (the pages, the code, the emails, where the data lives, the brain's notes on it) and write that up before building. An owner who asks for such a build to be "researched" may mean this or reading the web: say back which you take it to be. Outside research when they name it, or when the job rests on something the brain and the code can't tell you.
  - **Fresh eyes get the owner's words and the material,** never your own picks, and the brief keeps the agent off notes and commits that hold them, or it finds your ideas again.
  - **When the obvious answers are crowded** (where to get written about, who to approach, names, ideas), agents with the same brief mostly make the same first search and bring back the same list. So give each its own place to start: end its brief with an ordinary person to work as, from the world of a real customer or one of the owner's interests and one step sideways (for a dog groomer, whoever edits a breed club's newsletter), and have it start from what that person reads, belongs to and turns up to. Before that it writes down the ten answers any AI would give, and leaves those names out, but not the whole kind of thing. Send one plain agent too, since the obvious answer is sometimes the best. Then pick from all the lists for use, not oddness. It widens a search rather than making it better: in AnIdeaLab's one try, about four in five of these agents' finds were ones the plain agents had missed, but no more of them were worth using. Not for facts, law, prices, code or anything else with one right answer.
  - **A run nobody is watching** (overnight, or while the owner is away) does the critical path first, commits each working pass, and wakes itself after a usage limit resets: [handing a piece over](../agent-tree/SKILL.md#handing-a-piece-over).
  - **Agents side by side echo each other** (the same example business, the same names): tell each what the others are using, and read across their work before it ships.
  - **An agent in a worktree of its own** has a guard that refuses what it can't prove stays inside it: here-documents, `git -C <path>`, `cd <path> && git`, `git -c`, and clones outside the worktree or the scratchpad. So the brief names a scratchpad path for side clones, says to write files with the write tool and run plain git from inside each checkout, and has it test on `main` or a branch it can delete.
- **A report** is a hand-off with `kind: report` and `before` naming the brief. The agent saves it on the shelf, commits only its own paths, pushes, and sends back its path and a few lines as its last message. An agent that can't write files sends the report itself, and the coordinator saves it.
- **The coordinator** reads the report, checks the work once the normal way, saves what's lasting, and marks the brief and the report `done`.
- **The board** is the shelf's own index: the open and picked-up hand-offs, newest first, rebuilt by `library.py build`. A coordinator reads it to see what's in flight, not every hand-off.
- **The coordinator's own task note,** brought up to date at the nudge like any chat's, also says what's in flight (agents running, briefs out) under Where everything is and Waiting on.

**What goes in a brief or a report,** each part only if it has something in it: the ask (the coordinator's, with the owner's words where they set it); where it stands, and the next step; where everything is: the repo and branch and whether it's pushed, files, commits, and anything outside the repo, like a folder on the owner's PC (in the brain's folder there, as [the PC's note](../../knowledge/systems/my-pc.md) gives it), a preview's address or a job on the PC runner; decisions made and who made them; open questions; what to read first, in order; and watch-outs. A brief links the job's task note; the agent adds a Progress line to it only if the brief says so, since the coordinator holds it.

**Its card and where it goes:** one note each on the hand-offs shelf, `knowledge/handoffs/`, named with the date and what it's about, `{KIT_ISO}-shop-website-brief.md`:
```
---
about: "Brief: <the work>, for <who>. Read to do it."
tags: [<project or area>]
kind: brief
status: open
before: <file name of the brief a report answers, or the report a new brief carries on from, if any>
updated: {KIT_DATE}
---
```
`kind` is `brief` or `report` (`session` only on notes from before brain update 6). Statuses: `open` when written, `picked-up` once someone starts from it, `done` once its work is finished; whoever does each step changes it. Save it where anyone can get it: pull, run `python3 skills/brain-spec/library.py build`, commit only your paths, and push to `main`.

**Several agents on one job, or a queue of them:**
- Each gets a branch, a folder and a note of its own, and new files only; nothing on `main` but its note. Agents in one checkout break git ("Cannot rebase onto multiple branches", "cannot lock ref"): give each a worktree, and retry the push.
- **Push every piece as it's made.** An agent cut off by a usage limit that had pushed lost nothing; a build left unpushed overnight is lost with its session.
- **An overnight or unwatched run does the critical path first,** and wakes itself after a usage limit resets: [handing a piece over](../agent-tree/SKILL.md#handing-a-piece-over).
- They talk only through git and their notes; a need in someone else's file goes in your own note for the coordinator. A worker whose usage ran out leaves no word: a branch gone quiet is the sign. Agents building side by side echo each other (two pages with the same example business and name), so tell each the names, places and pictures the others are using, and read across their work before it ships.
- Don't start a second session on a note while the first is still at work on it: two sessions did the same work twice.
- Don't fork a long session for a piece; the fork starts with the whole conversation and runs out fast. Brief a fresh agent from the note.

## New creative work: the maker reads only the brief
The default for making something new where taste decides if it's good: a film, a track, a new site's look, a logo, a brand, a game. Skip it when that matters for the job, and say why.

**What it's for:** whatever a maker has read pulls on what it makes, so it sees this job and not everything the brain has said about jobs like it. In two blind pairs of short films, the team given one page beat the team given about 21,000 words of notes both times. [One page for any short film](../film-studio/any-short-film.md) is the general half of that page. Music, sites and the rest haven't been tried that way, so tell the owner how it went.

- **Start in the brain, like any job.** Your chat has the talk with the owner, writes the brief, then finishes, publishes and files what was learned.
- **The one who makes the creative choices is the fresh one,** not you: by then you've read too much. On a big job that's a lead who starts its own makers ([agent tree](../agent-tree/SKILL.md)).
- **The brief says what to read, and to leave the brain's other notes on that craft alone.** A tool's own manual still gets read. If the maker needs a fact from one of those notes, put the fact in the brief.
- **When the owner wants to talk to the maker itself,** as with a track, which no agent can hear, start it as a chat of its own on the same brief.

**It isn't worth it** for emails, captions, posts and small edits, or for changing something that's already up: those lean on the owner's voice and past decisions.

## The sub-agent nudge
An agent you hand work to (a sub-agent) gets nudges of its own, by its own conversation's size. A long agent's work loses detail the same way, and its report has to fit back into the chat. Sizing the job first ([guide mode](../guide-mode/SKILL.md)) stays the main way work is split; this is the safety net for when a job turns out bigger than you thought.
- **The agent, at its nudge:** finish the step you're on, write your report back as above (what's done, what's left, and where everything is), and stop. The owner has nothing to paste. An agent that carries on gets more nudges, then an urgent one: stop now, push what you have, and report.
- **The chat that started it** picks up from the report: it checks what's done, and carries on what's left itself or hands it to a fresh agent with the report as its brief.
- **It's separate from the chat's own nudge:** an agent's nudge doesn't use up the chat's, and the chat's never reaches an agent.
