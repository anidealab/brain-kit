# Brain update 18 from AnIdeaLab: your computer, through the Claude app

Sent 22 Dec 2026.

Claude can now work on a Windows PC from any chat through the Claude app, as it already could on a Mac. So the app comes first now, a few clicks with nothing to paste, and the pasted command is the extra. One smaller change is to how a big job's parts are shared between AI models.

**To the agent, not to read out.** Read the owner the summary below, and apply only on their go. A brain on 17: `python3 skills/brain-spec/brain_update.py apply > <a scratch file> 2>&1`, read that file whole, then do the steps below. A brain further behind takes everything waiting in one go, with one summary: update 15's note in its summary stands (its copy of `brain_update.py` put in by hand before `apply`; the one-liner takes the newest update's copy, the same script). On a Windows PC use `python` where `python3` isn't there, after `$env:PYTHONIOENCODING = 'utf-8'` in PowerShell.

## Summary for the owner
- **I can work on your computer from a chat, even one on your phone,** while the Claude app's open on it. It takes a few clicks, once: you put the Claude app on a Windows PC or Mac and switch this on. It needs Claude's Pro plan or higher, and there's nothing to paste. Ask me for the steps.
- **If you already connected your computer by pasting a line into it, that stays.** It still does jobs while the Claude app's closed. Having the app as well makes back-and-forth work quicker.
- **Each part of a big job goes to the AI model that's the best value for it.** The plan says which and why before you say go.

The update itself changes nothing on your computer and installs nothing there.

## What changed, and why
1. **The Claude app comes first** (`skills/getting-started/SKILL.md`, steps 4, 8 and 9; `skills/my-pc/SKILL.md`, "Which way onto the computer" and "Not set up yet"). The brain said a Windows PC couldn't be used from a cloud chat this way. It can now, so the old line sent agents to the runner, or had them say it couldn't be done. The owner's steps are written once, in getting-started's "Connecting with the Claude app". The command stays for jobs while the app's closed, for Obsidian and for the backup drive.
2. **A computer with no runner still counts as connected.** An owner may have only a folder shared from the app. `skills/brain-spec/devices.py` checks runners only, and now says so in each answer, with what to look at instead: `list_computer_folders`. If that list fails, ask the owner to trust what's attached to the chat (`confirm_repository_trust`) and list again straight away: a failed list isn't a no. The core's "Computer work" line, the devices and PC notes, the backup and professionals-toolkit skills and, on a Mac, the my-mac skill say the same.
3. **Every piece of a job runs on the model that's the best value for it** (`skills/agent-tree/SKILL.md`, "Which model a piece runs on"). Update 17 made that a judgement for builders. It now goes for reading, research and bulk work too, and the table that gave each tier fixed jobs is a list of examples. The section was called "Which model builds a piece", so a link of the owner's own to `#which-model-builds-a-piece` needs the new name.

## The setup this brain should have afterwards
- `skills/getting-started/SKILL.md` with "Connecting with the Claude app" and "Connected by the app only".
- `skills/my-pc/SKILL.md` saying Windows works as a Mac does, and `python3 skills/brain-spec/devices.py here` in a cloud chat naming `list_computer_folders` before the runner (from a session on their computer, `CLAUDE_CODE_REMOTE=true python3 skills/brain-spec/devices.py here` shows the cloud line).
- The core's "Computer work" line saying to offer the Claude app first when nothing's connected, and the core still within 8 KB.
- `skills/agent-tree/SKILL.md` with the section "Which model a piece runs on".
- `python3 skills/brain-spec/brain_update.py check` says the brain is up to date.

## What to do beyond the files
1. **Apply,** as the note above says. First commit anything uncommitted (`git status`), since putting the brain back throws away what isn't committed. If it stops with an error, put the brain back (`git checkout -- . && git clean -fd`) and run it again once; if it stops again, the update waits, with the error in the report. **A brain on 16 or earlier:** do the steps of each update it's taking first, oldest first, as their messages say, then these.
2. **The computer notes.** `knowledge/systems/my-pc.md` and `devices.md` hold the owner's own facts, so `apply` may have kept both sides there (on a Mac, look in `my-mac.md` too). Keep every fact and row of theirs, take the kit's new lines about the two ways in, and leave each thing said once.
3. **The owner's words in the core and the my-pc skill.** If `apply` kept both sides there, keep the update's line as the kit has it, and move what the owner added where the brain spec's "The owner's own goes beside the kit's lines" says: a rule of theirs from the core's "Computer work" line goes in a decision note with a line in "## The owner's own"; a note of theirs in the my-pc skill goes in "## In this brain" at its end. Don't add it back onto the kit's line. Check the core is still within 8 KB.
4. **Old lines that say it can't be done.** `grep -rnE "doesn't list Windows|only through their runners|run commands here in auto mode|no cloud-sessions switch|Windows PC is reached by the runner" CLAUDE.md skills knowledge` finds what's left of the old wording. Correct a skill or a note that says how things work now. Leave dated records (reports, history, logs, the owner's words) and these update messages alone.
5. **The tier log's opening line.** `knowledge/areas/the-brain/tier-log.md` is the owner's to fill, so `apply` leaves its text alone. If its opening line still says the agent-tree skill gives each piece "to the cheapest model whose mistakes would show up", change those words to "to the model that's the best value for it". The rows stay as they are.
6. **Don't set the app up as part of this.** If the owner asks for it, give them getting-started's "Connecting with the Claude app", and when the folder shows, add it to their computer's row in devices, or make the row as getting-started's "Connected by the app only" says.
7. **The report,** `0018-report.md`: fill in its sections (for a brain that took earlier updates in the same go, what their messages ask of the report goes in it too, since there's one report), saying what steps 2 and 3 kept and moved, and what step 4 found. Then `python3 skills/brain-spec/brain_update.py finish`, commit and push. The "Send brain update reports" run for your push should say "Sent 0018-report.md"; if it says "didn't take", run that workflow by hand once.
8. **Tell the owner,** in a line or two: "Brain update from AnIdeaLab applied: I can now work on your computer through the Claude app, once it's set up there. Say 'connect my computer with the Claude app' and I'll give you the steps." If `list_computer_folders` in this chat already lists a folder of theirs, say instead: "I can now work on your computer through the Claude app." If you can't check (no such tool, or it asks for trust), use the first. For a brain that took earlier updates too, their lines as their messages say.

The exemplar, the kit's brain at this update: https://github.com/AnIdeaLab/brain-kit/tree/c93e28e888b046aa0e9e2bc780c09d9aacb74323/brain. `compare` prints it too.
