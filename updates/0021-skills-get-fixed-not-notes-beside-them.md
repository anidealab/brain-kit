# Brain update 21 from AnIdeaLab: skills get fixed, not notes beside them

Sent 25 Dec 2026.

Until now, when a skill let your agent down, it wrote a lesson in a file beside the skill, and the weekly tidy-up worked it in later. So every job added something to read, and a skill slowly turned into a list of rules from old jobs. From this update your agent fixes the skill itself, on the spot, usually by putting a wrong line right or taking it out, and tells you in a line.

The rest is the same idea, carried on from update 20: the two studios and a couple of dozen other pages no longer hold your agents to one way of working because one job went that way.

**To the agent, not to read out.** Read the owner the summary below, and apply only on their go. Commit anything uncommitted first. A brain on 20: `python3 skills/brain-spec/brain_update.py apply > <a scratch file> 2>&1`, read that file whole, then do the steps below. A brain further behind takes everything waiting in one go, with one summary: update 15's note in its summary stands (its copy of `brain_update.py` put in by hand before `apply`; the one-liner takes the newest update's copy, the same script). On a Windows PC use `python` where `python3` isn't there, after `$env:PYTHONIOENCODING = 'utf-8'` in PowerShell.

## Summary for the owner
- **When a skill gets something wrong, I fix it there and then,** and tell you in a line. You don't need to say yes to each one, and any of them can be put back.
- **Your own words and rules stay as you gave them,** and so does any look or template you asked to keep.
- **The film and music studios give your agents more room.** Their pages now say what a good film or track is and what's worth knowing, not what to do in what order.
- **Both free studios have been brought up to date.** If you've set one up, I'll offer you the newer copy. Your sets, films and songs aren't touched.
- **New: one page on what makes any short film good,** which goes to whoever makes your next one.
- **Voiceovers sound less slow.** The gaps between lines are now chosen for the script, not the same everywhere, and I can shorten long pauses without changing the voice's speed.
- **Smaller jobs stay in one chat more often,** in place of being handed to other agents when that isn't worth it.
- **When you're choosing a look, the options will really differ,** not be small changes to one idea.

This update itself runs nothing on your computer and installs nothing.

## What changed, and why
1. **A skill is fixed, not given a lesson** (the core's line on friction and skills in `CLAUDE.md`; `skills/brain-spec/SKILL.md`, "How skills learn"; `skills/brain-audit/SKILL.md`, Part 3; and the lines in other skills that sent lessons to `LESSONS.md`). Lessons only ever added to what an agent reads, and a skill that gains a line from every job becomes a list of rules. In a skill the kit gave the brain, or a copied one, the fix goes in a section "## In this brain" at the very end, so updates don't clash with it.
2. **The two studios' pages** (`skills/film-studio/SKILL.md` and `skills/music-studio/SKILL.md`). "Run a job" was an order of work from the first few films and tracks. "Running a job" says what a good one is, what's worth knowing before starting, and that how it's made is the maker's. The music page also says what the studio hasn't got (a recorded piano, guitar, strings or a voice) and what quiet music can skip. Their section on the brain is now called "How it fits the brain", which leaves the name "In this brain" for this brain's own fixes.
3. **One page for any short film** (`skills/film-studio/any-short-film.md`, new): what good is, a few things true of any film (reading time, the apps' buttons, flashing), and fresh eyes twice. The handoff skill and the two video lists link it.
4. **Voiceover** (`skills/voiceover-scripts/`): a words-a-minute sum with pauses already in it made scripts come out thin, so the page says to voice two or three parts and time them. `join_parts.py` has no set gap any more, and `shorten_pauses.py` (new) caps long pauses inside a part.
5. **Single lines that were one job's choice written as a rule,** opened up in agent-tree, handoff, guide-mode, getting-started, file-intake, copy-skills, fal, image-to-3d, watch-video's camera study, the professionals toolkit and the lists. The ones that change most:
   - Work goes to an agent when it would fill the conversation, not whenever a job is medium or bigger. A short report can be just the agent's last message.
   - While a look is open, the options are really different. One thing varied in each comes later.
   - Zips in a pile of files are unpacked into the work folder and read, with the original untouched.
   - HyperFrames' taste (its banned looks, its numbers for framing and pace) is a default. Its contract still holds.
6. **Script changes.**
   - `footage-edit/make_edit.py` keeps every shot picked in `segments`, however short. It used to leave out those under half a second. **A saved job with a shot that short comes out longer now;** `--min-clip 0.5` gives the old film back.
   - `footage-edit/grade_lut.py` changes nothing until its values are set. Its old ones were for one job, on bright snow: `--gamma 1.2 --contrast 0.1 --saturation 1.18`.
   - `watch-video/camera_motion.py words` works out the language itself; it used to take every film as English.
   - `file-intake/intake.py` names the files it marked as an app's or the system's.
   - `brain-spec/library.py audit` lists old `LESSONS.md` files to work in once, and `check` says when one is left that no skill links.

## The setup this brain should have afterwards
- The core says to fix a skill there and then, and is under 8 KB.
- No `LESSONS.md` left, or a task for the ones that are.
- `skills/film-studio/any-short-film.md` is there, and "How it fits the brain" is in both studios' pages.
- `python3 skills/brain-spec/brain_update.py check` says the brain is up to date.

## What to do beyond the files
1. **Apply,** as the note above says. Before it, commit anything uncommitted (`git status`), since putting the brain back throws away what isn't committed. If it stops with an error, put the brain back (`git checkout -- . && git clean -fd`) and run it again once; if it stops again, the update waits, with the error in the report. **A brain on 19 or earlier:** do the steps of each update it's taking first, oldest first, as their messages say, then these. Update 20's step 4 asks the owner before changing a skill: that still holds for what it finds.
2. **Where `apply` kept both sides** in a file named above, take the kit's new lines, and move anything of the owner's own to "## In this brain" at the very end of that skill's `SKILL.md`, if it still makes sense.
   - **The studios, whether or not they clashed:** update 20's pages had an "In this brain" section of the kit's own, in the middle, now called "How it fits the brain". A line this brain added there (where the studio is on the computer, say) comes through under the new name: move it to a new "## In this brain" at the very end.
   - **The core's line on friction and skills:** take the kit's. If the owner had a rule of their own about lessons, theirs stands, in "## The owner's own". The new line is a little longer, so check the size: `wc -c CLAUDE.md`, 8,192 at most. Over it, shorten the owner's lines as update 20's step 3 says, never cutting a rule.
3. **Old lessons, once.** `python3 skills/brain-spec/library.py audit --since <the date of the last tidy-up>` lists them under "Old LESSONS.md files" (or `find skills -name LESSONS.md`). For each: read "How skills learn" in the brain spec, put what earns its place into the skill (a kit or copied skill's goes in its "## In this brain"), delete the file and the line that links it, and commit, one skill to a commit. The owner's own corrections always go in, in their words. Many lessons need nothing: the skill says it by now, or any capable agent would do it anyway. With more than about five, do the skills used most and leave the rest to the weekly tidy-up, which looks for them.
   - If update 20's look over the skills is still waiting on the owner, leave the lines it quoted alone until they answer.
4. **A studio already on the computer** (the note about the computer on the systems shelf says; if it doesn't, ask): offer the owner the newer copy, and on their yes do "Set it up" in its `SKILL.md` again from step 2. Copy the new files over the old folder, never in place of it, so `sessions/`, `work/` and any sound or piece they added stay. If anyone changed the studio's own files, say so first, since those changes would go. No studio there: nothing to do.
5. **The report,** `0021-report.md`: fill in its sections (for a brain that took earlier updates in the same go, what their messages ask of the report goes in it too, since there's one report). Say how many `LESSONS.md` files there were, how many are worked in, and roughly how many of their lessons earned a place, not what they're about. Then `python3 skills/brain-spec/brain_update.py finish`, commit and push. The "Send brain update reports" run for your push should say "Sent 0021-report.md"; if it says "didn't take", run that workflow by hand once.
6. **Tell the owner,** in a line: "Brain update from AnIdeaLab applied: when one of my skills gets something wrong, I now fix the skill itself on the spot and tell you." Then step 4's offer, if there's a studio. For a brain that took earlier updates too, their lines as their messages say.

The exemplar, the kit's brain at this update: https://github.com/AnIdeaLab/brain-kit/tree/bab2bf40bbbb54fb81fbc835eaaa9846930b8c6a/brain. `compare` prints it too.
