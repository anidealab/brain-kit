# Brain update 22 from AnIdeaLab: tidy-ups for every brain

Sent 28 Dec 2026.

A brain that's never tidied gets worse as it grows: old plans sit beside new ones, notes repeat each other, and answers drift. So the weekly tidy-up and the deeper monthly check are now part of every brain, not something set up on the side.

It also brings the full scan: your agent can get to know you from the documents on your computer, in place of asking you questions.

**To the agent, not to read out.** Read the owner the summary below, and apply only on their go. Commit anything uncommitted first. A brain on 21: `python3 skills/brain-spec/brain_update.py apply > <a scratch file> 2>&1`, read that file whole, then do the steps below. A brain further behind takes everything waiting in one go, with one summary: update 15's note in its summary stands (its copy of `brain_update.py` put in by hand before `apply`; the one-liner takes the newest update's copy, the same script). On a Windows PC use `python` where `python3` isn't there, after `$env:PYTHONIOENCODING = 'utf-8'` in PowerShell.

## Summary for the owner
- **Your brain now gets a quick tidy-up each week and a deeper check each month.** I'll tell you when one's due, and run it when you say yes that day. They keep my answers sharp as your brain grows.
- **If you had these already, nothing changes,** including the times you picked.
- **New: the full scan.** I can read through the documents on your computer to learn who you are, what you're working on and what's outstanding, then tell you what I found and where I'd help most. Ask for it whenever you like.

This update itself runs nothing on your computer and installs nothing.

## What changed, and why
1. **Both reminders are the brain's own rows** (`knowledge/systems/routines.md`, "Running now"): the weekly tidy-up on Saturdays at 09:00 and the monthly deep audit on the first Saturday of the month at 10:00. They were examples in a comment, added to the owner's table once they said yes to an offer, so a brain whose owner never got that far was never tidied. The first session (`skills/getting-started/SKILL.md`, step 6) now says they're there and asks nothing.
2. **`reminders.py`:** when two reminders share a log, the later row stands, so an owner's own time in "The owner's own" wins over the brain's. A row can also start "from two weeks after" a date, so a new brain isn't asked for a deep audit in its first days.
3. **The full scan** (`skills/file-intake/whole-computer.md`, new): finds the documents on the owner's computer, turns them into text there, and ends with who the owner is, what can't wait, and the two or three jobs the brain would help with most. The agent leaves private papers closed by itself. It's the next step in a new brain's first session, and any owner can ask for it.
4. **The friction log** (the brain spec's table of where things go): it takes a row at the end of the "Open" table. Some brains had bullets under the table, which the tidy-up misses.
5. **AnIdeaLab's icon** (`skills/my-pc/anidealab.ico`) is the newer one. `apply` lists it as replaced: nothing to do.

## The setup this brain should have afterwards
- "Running now" in `knowledge/systems/routines.md` has the rows "Weekly tidy-up" and "Monthly deep audit". "The owner's own" has one of them only where the owner's time differs.
- `skills/file-intake/whole-computer.md` is there.
- `python3 skills/brain-spec/brain_update.py check` says the brain is up to date.

## What to do beyond the files
1. **Apply,** as the note above says. Before it, commit anything uncommitted (`git status`), since putting the brain back throws away what isn't committed. If it stops with an error, put the brain back (`git checkout -- . && git clean -fd`) and run it again once; if it stops again, the update waits, with the error in the report. **A brain on 20 or earlier:** do the steps of each update it's taking first, oldest first, as their messages say, then these.
2. **The routines note.** Open `knowledge/systems/routines.md` and make it right:
   - Both rows are in "Running now". If either isn't, add it from the exemplar's copy, with today's date in place of its date placeholder. Don't ask the owner first: every brain has them now.
   - In "The owner's own", take out a tidy-up or deep audit row at the same day and time as the brain's. Leave one with a time of the owner's own: it's the one that counts.
   - Where `apply` kept both sides, keep the owner's rows and the kit's new lines, once each.
   - If the owner has asked, in their own words, for these reminders to stop, that stands: take that row out of "Running now" and say so in the report. Having passed on the old offer, or never answered it, isn't that.
3. **Friction log.** In `knowledge/ideas/friction-log.md`, make any bullets under the "Open" table into rows of it, keeping their words.
4. **See that it works:** `python3 skills/brain-spec/reminders.py`. A brain that has never had a tidy-up will say one is due, and that's right: offer it once the update is done, not before.
5. **The report,** `0022-report.md`: fill in its sections (for a brain that took earlier updates in the same go, what their messages ask of the report goes in it too, since there's one report). Say whether the brain had the two reminders before, and any place `apply` kept both sides. Then `python3 skills/brain-spec/brain_update.py finish`, commit and push. The "Send brain update reports" run for your push should say "Sent 0022-report.md"; if it says "didn't take", run that workflow by hand once.
6. **Tell the owner,** in a line: "Brain update from AnIdeaLab applied: your brain now gets a quick tidy-up each week and a deeper check each month, and I'll tell you when one's due." For a brain that took earlier updates too, their lines as their messages say.

The exemplar, the kit's brain at this update: https://github.com/AnIdeaLab/brain-kit/tree/fd4fffc89edb2517fa4d9088f375b387a6113ea9/brain. `compare` prints it too.
