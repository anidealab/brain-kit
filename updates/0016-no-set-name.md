# Brain update 16 from AnIdeaLab: no set name for your brain

Sent 18 Dec 2026.

A small one, sent the same day as update 15: the kit no longer gives every brain the name Ida. A brain is called Brain ("Hey Brain, ..."), unless its owner gives it a name of their own.

**To the agent, not to read out.** Read the owner the summary below, and apply only on their go; if update 15 is waiting too, one summary covers both, and update 15's note in its summary stands for this go (its copy of `brain_update.py` put in by hand before `apply`; the one-liner takes the newest update's copy, the same script). A brain already on 15: `python3 skills/brain-spec/brain_update.py apply > <a scratch file> 2>&1`, read that file whole, then do the steps below. On a Windows PC use `python` where `python3` isn't there, after `$env:PYTHONIOENCODING = 'utf-8'` in PowerShell.

## Summary for the owner
- **Your brain is called Brain now, not Ida.** Update 15 gave every brain the name Ida; AnIdeaLab has dropped that. Say "Hey Brain", or tell it a name you'd like and it goes by that.
- **If you named it yourself, it keeps your name.** If the last update picked a name for it (from its repo's name, say), your agent asks you once whether to keep it.

Nothing changes on your computer, and nothing needs installing.

## What changed, and why
1. **No set name.** Update 15 put a line under the core's opening, "**Its name is Ida.**", and getting-started said hello as Ida. A brand name on every brain didn't fit: it's the owner's brain, so it goes by their name for it, or by plain Brain, a word every owner already uses. The core's line now reads "**Its name is Brain.** When the owner says "Brain" ("Hey Brain, ..."), they mean this brain, so answer as it. If they give it a name of their own, put it here in Brain's place." It's in the same place as before. Getting-started says hello by the name in that line. Nothing else changed.

## The setup this brain should have afterwards
- The core's "Its name is" line once, in the kit's words, with Brain or the owner's own name in Brain's place; no "Ida" in the core unless the owner chose it.
- `skills/getting-started/SKILL.md` as the kit has it.
- `python3 skills/brain-spec/brain_update.py check` says the brain is up to date.

## What to do beyond the files
1. **Apply,** as the note above says. If it stops with an error, put the brain back (`git checkout -- . && git clean -fd`) and run it again once; if it stops again, the update waits, with the error in the report. **A brain on 14, taking 15 too:** do update 15's steps first, as its message says, except its name parts (step 4's "The name" and its line to the owner about Ida): step 2 here does those.
2. **The brain's name.** `grep -n "Its name is" CLAUDE.md`, then:
   - **One line, with Brain:** `apply` took out update 15's Ida, or the brain had no name. Only if `knowledge/systems/brain-updates/0015-report.md`, the core's "## The owner's own" or a decision note says the owner chose Ida themselves, put Ida back in Brain's place. Otherwise tell the owner in a line: "Your brain is called Brain now, not Ida: say "Hey Brain", or tell me a name you'd like."
   - **Two lines,** the kit's Brain line and the brain's own (`apply` kept both, since the brain had its own name there): find where its name came from in `0015-report.md`; if that doesn't say, the core's "## The owner's own", the decision notes, and `git log -S "Its name is" -- CLAUDE.md` (run `git fetch --unshallow` first where `git rev-parse --is-shallow-repository` says `true`).
     - **The owner's** (they gave it, or the core or a note of theirs called the brain by it before update 15): keep it. One line, the kit's words with their name in Brain's place; the other line goes. Tell them in a line that it kept their name.
     - **Update 15's** (taken from the repo's name), or you can't tell: ask the owner, this once, one plain question: **"Your brain was called <the name> by the last update. Keep that name, pick another, or go by Brain?"** Then one line, the kit's words with their pick in Brain's place (or Brain as it is). If they don't answer in this chat, keep the name it had, and say so in the report.
   - **A brain on 14, taking 15 too:** if the core or a note of the owner's calls the brain by a name, that name goes in Brain's place; otherwise it's Brain (a repo's name doesn't count). Tell the owner in a line which.
   - The core stays under 8 KB (`wc -c CLAUDE.md`): the line is the same size as before.
3. **No Ida left from update 15.** `grep -rnw "Ida" --include=*.md .` from the brain's top: a line an agent wrote because update 15 named the brain Ida (in a note, a skill's "In this brain") takes the brain's name now. Earlier reports in `knowledge/systems/brain-updates/` stay as they are, and so do the owner's own words.
4. **The report,** `0016-report.md`: fill in its sections (for a brain that took 15 too, update 15's step 12 list goes in it as well, since there's one report), saying the brain's name, where it came from, and what the owner said if you asked. Then `python3 skills/brain-spec/brain_update.py finish`, commit and push. The "Send brain update reports" run for your push should say "Sent 0016-report.md"; if it says "didn't take", run that workflow by hand once.
5. **Tell the owner,** in a few plain lines: "Brain update from AnIdeaLab applied.", then the line from step 2, and for a brain that took 15 too, update 15's lines as its step 14 says.

The exemplar, the kit's brain at this update: https://github.com/AnIdeaLab/brain-kit/tree/c35ef4a734551704a7ce5e58cbf22e4437892230/brain. `compare` prints it too.
