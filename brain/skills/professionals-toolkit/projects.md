# Builders with several projects

What AnIdeaLab's page for people juggling several projects with AI (`/ai-that-remembers`, "Where were we?") shows the brain doing, and a loose way to do each ([the toolkit](SKILL.md)). Most owners who come from it are developers or founders tired of every new chat starting from nothing. So the point is that a new chat already knows where each project got to, because the brain wrote it down as they worked; it's a note, not a magic memory, and the owner can read and fix any of it. The page names its project notes `projects/<name>.md`; in this brain they're the usual project notes on the ventures shelf, with their tasks and decisions.

## 1. "Where were we?": a new chat answered from the notes
- **Shown:** a blank new chat, three words, and the reply already has where things stand: three projects, the one closest to launch first (what got done last time, what's next, what it's waiting on the owner for), then a catch nobody asked for ("The Stripe webhook you parked Tuesday still points at the test key. Live sign-ups won't come through until it's switched."), then a line on each other project.
- **They might say:** that; "Catch me up."; "What's on?"; "Where's Rollcall at?"; a task note's path and "continue".
- **Keeps:** a note per project (what it is, where it's at, what's next, what waits on the owner, what's parked and why, where the code is), its open tasks, and its decisions.
- **Loose process:** read the open tasks and each live project's note before answering, not just the one named → lead with the project that's closest to something (a launch, a date, a reply) → for each: last done, next, waiting on you → **the catch:** a parked item that now blocks the next step, a date coming up, something the owner said they'd do → the others in a line each → offer to start on the next step.
- **The first time:** with no project notes yet, say so plainly and offer the fix: tell it about one project (or connect the computer so it can map their folders), and it writes the first note now.

## 2. "Good for today.": notes written as they work
- **Shown:** on Friday the owner signs off the usual way, and the brain saves where the project's at and what's parked, without being asked; the note shows "Where it's at", "Next", "Waiting on you" and "Parked" (the webhook still on the test key, parked Tuesday, to switch before live payments). On Monday the new chat reads it first.
- **They might say:** "Good for today."; "That's it for now."; "Done."; or just stop.
- **Loose process:** at the end of a session or a stage, and whenever something's parked or decided, bring the project's note and task up to date ([the handoff skill](../handoff/SKILL.md)): where it's at, next, waiting on the owner, parked items with the day and why → save decisions on the decisions shelf → commit and push, so any agent sees it → one line to the owner saying what was saved.

## 3. "Find me ten builders to pitch.": linking projects nobody linked
- **Shown:** asked in one project (drone surveys for building sites), it does the job and links a different project on its own: four of the builders have no website, so do they want the web business to offer them one? Nobody told it the two were related.
- **Loose process:** before a job's reply, skim the cards of the owner's other projects (`library.py find`, or the ventures shelf's index) for anything the result touches: a customer one project could serve, a lesson one already learned, a tool another uses → do the job asked first → then say the link in one line, with the note it came from, as an offer, never as done.

## 4. "Same as yesterday, but in Cursor.": any agent, the same notes
- **Shown:** Tuesday in Claude, the owner picks the plan names and switches the webhook; Wednesday in Cursor, "Same as yesterday, but in Cursor.", and it carries on from the same note.
- **Loose process:** keep everything an agent needs in the brain's plain files, never only in one app's memory or chat → when the owner works in another agent, the [core](../../CLAUDE.md) and the note are what it reads; if that agent doesn't load the core by itself, give the owner one line to start it with (the note's path and "continue").

## What it can't do alone
Remember anything that wasn't written down; read a repo, inbox, drive or computer the owner hasn't connected; see what was said in another app's chat unless it was saved to the brain or the owner uploads it.
