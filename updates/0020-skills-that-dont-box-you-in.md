# Brain update 20 from AnIdeaLab: two studios, and skills that don't box your agents in

Sent 24 Dec 2026.

Two studios for your agents to work in while you watch: one where they build a 3D film set and shoot it, one where they make a track. Each is a new skill, and nothing's put on your computer until you ask for one.

And a change to how your brain learns. When a job goes well, a brain saves how it was done as a skill, so the next one starts further ahead. Until now that was often a list of steps, and the next job, however different, came out like the first. From this update a skill says what a good result is, the few lines that mustn't be crossed, and the facts worth knowing. How to do the job is left to the agent, which looks at the job in front of it.

**To the agent, not to read out.** Read the owner the summary below, and apply only on their go. A brain on 19: `python3 skills/brain-spec/brain_update.py apply > <a scratch file> 2>&1`, read that file whole, then do the steps below. A brain further behind takes everything waiting in one go, with one summary: update 15's note in its summary stands (its copy of `brain_update.py` put in by hand before `apply`; the one-liner takes the newest update's copy, the same script). On a Windows PC use `python` where `python3` isn't there, after `$env:PYTHONIOENCODING = 'utf-8'` in PowerShell.

## Summary for the owner
- **New: a film studio.** Ask for a 3D scene or a short film shot in one, and your agents build the set in front of you, in a window: each has its own pointer, and says why it makes each move. Then they put cameras in it and film it.
- **New: a music studio.** The same for a beat, a loop or a whole track. You're the ears: they work from numbers and pictures of the sound, and ask you. Its drum sounds are free to use in anything you release.
- **Both are free and run on your own computer:** no account, no key, nothing sent anywhere. The first time you ask for one, your agent tells you what it'll put there (about 60 MB for film, 500 MB for music) and waits for your OK.
- **Your agents get more room to do each job its own way.** What I save from a job is what a good result looks like, what must never happen, and what I learned, not a list of steps to copy.
- **Anything you asked for stays exactly as it is:** your words, your rules, and any look or template you wanted kept.
- **Once, now, I'll look over the skills this brain has made for you,** and tell you in a few lines if any would push a new job into an old one's shape. I change none of them until you say.
- **After that I check once a month,** as part of the deep audit if you have it on.
- **Video edits and voiceovers should come out less alike.** Those two skills held a lot of one film's choices. Now they say what a good one does, and what the tools can and can't do.
- **Small fixes:** an upright phone clip makes an upright video; a backup keeps its own summary on the drive; and when you bring in a pile of files, I say which folders were passed over.

This update itself runs nothing on your computer and installs nothing.

## What changed, and why
1. **Two studios** (`skills/film-studio/SKILL.md` and `skills/music-studio/SKILL.md`, new, with a line each in `skills/lists/media.md`). AnIdeaLab's own agents work in these: a set or a song is a script, every line of it shows in a window as a move, and several agents can share one. The skills are only the instructions, so a brain stays small: the studio is fetched from https://anidealab.com/skills/agent-studios and set up beside the brain's folder, not in it, once the owner asks. Film needs Node 22.15 or newer, and is slow without a graphics card; music needs Python 3.11 or newer.
2. **How a skill is saved** (`skills/brain-spec/saving-a-way-of-working.md`, new; `skills/brain-spec/SKILL.md`, "A skill" and "How skills learn"). Most skills are written after one job, so everything that job did looks like how it's done. The new page has one test for each line: would a capable agent get this wrong without it? What passes is the goal, the few lines that mustn't be crossed, facts, and what to weigh. An exact order stays only where a wrong step breaks something, like a backup or a payment.
3. **The weekly tidy-up works lessons in, and takes lines out** (`skills/brain-audit/SKILL.md`, Part 3). It used to turn every lesson into a step, so skills only grew. Now a lesson has to earn its place. The owner's own corrections always stay.
4. **A monthly check for skills that push every job one way** (`skills/brain-audit/deep-audit.md`, under step 2). It reads only the skills this brain made itself that are new or much changed, fixes a line or two, and puts anything bigger to the owner. After nothing three months running, it stops.
5. **The kit's own video and voice skills, by the same test.**
   - `skills/footage-edit/SKILL.md` opens with what a good edit does. Its section "Rules that save a redo" is gone: most of it was one sports film cut to a song. What holds for others is in `skills/footage-edit/cutting-to-music.md` (new), opened only when a song leads the edit.
   - `skills/voiceover-scripts/SKILL.md` says what a good read is and what isn't the agent's to change. Its good-and-slow table and its rules on tone came from one narrator, and are gone. "Running it" hasn't changed.
   - `skills/watch-video/SKILL.md` and `camera-study.md` start from what you want to know about a film. In the study's prompt, the answer called `lands_on_word` is now `lands_on`.
6. **Single lines in other skills** that were one job's choice written as a rule: agent-tree (splitting every big piece the same way), apply-a-skill (a sent skill written as steps), fal, image-to-3d (a real thing's own photo is the picture to use), handoff (how far a research brief goes depends on what the answer is for), file-intake (something signed or paid outranks a later draft; and what the pile is for is settled first), guide-mode (questions: usually three at most, more when a job rests on facts only the owner has) and `skills/brain-spec/building-and-testing.md`.
7. **Script fixes.** None changes how a saved job runs, but for the first.
   - `footage-edit/make_edit.py` reads an upright phone clip as upright. **A job whose first clip is upright now makes an upright edit;** it used to come out wide, with the picture cropped. `--size` with the old shape gives the old film back.
   - `footage-edit/beat_plan.py` can take shots from more than one clip, and `voiceover-scripts/voice_parts.py` takes `STABILITY` and `SIMILARITY` (the same as before when they aren't given).
   - `backup/backup.py` also writes its summary on the drive as it goes (`_backup-log/<date>/_summary.txt`), so a run whose log is lost still has one.
   - `file-intake/intake.py` names the folders it passed over (`build`, `dist` and the like), and `--also build` walks them.
   - `brain-spec/library.py` leaves what git ignores out of its stray-files list and its check of old links.

## The setup this brain should have afterwards
- `skills/film-studio/` and `skills/music-studio/`, each with only its `SKILL.md`, and both listed in `skills/lists/media.md`. No studio on the owner's computer yet, unless they had one.
- `skills/brain-spec/saving-a-way-of-working.md`, linked from "A skill" in the brain spec.
- "Skills that push every job one way" in `skills/brain-audit/deep-audit.md`.
- The skills this brain made itself either unchanged, or changed only where the owner said yes.
- `python3 skills/brain-spec/brain_update.py check` says the brain is up to date.

## What to do beyond the files
1. **Apply,** as the note above says. Before it, commit anything uncommitted (`git status`), since putting the brain back throws away what isn't committed. If it stops with an error, put the brain back (`git checkout -- . && git clean -fd`) and run it again once; if it stops again, the update waits, with the error in the report. **A brain on 18 or earlier:** do the steps of each update it's taking first, oldest first, as their messages say, then these.
2. **Where `apply` kept both sides** in a file named above, keep the kit's new lines, and move anything of the owner's own in the old ones to a section "## In this brain" at the end of that skill's `SKILL.md`, if it still makes sense.
   - **footage-edit:** a line of the owner's in the old "Rules that save a redo" goes in that "In this brain" section, with the kind of film it's for.
   - **voiceover-scripts:** the way the owner's own series is written or voiced isn't the kit's to say, so it goes in that series' own note, on the shelf its work is on (make one if there isn't), with a line in "In this brain" naming it.

   `skills/brain-spec/library.py` merges without a clash. But if a folder had been added to its `TOP_LEVEL` list by hand, to stop it being called stray, that isn't needed now: see that the folder is in `.gitignore`, then take the kit's copy whole (`brain_update.py compare --take skills/brain-spec/library.py`).
   - **`skills/lists/media.md`:** if the owner's own lines are there, keep them and add the two studios' lines. If this brain already has a skill of its own called `film-studio` or `music-studio`, or the studios from the free pack on anidealab.com, keep the one it has working: take the kit's copy as the `SKILL.md`, and move anything of the owner's own to "## In this brain" in it.
3. **Look over the skills this brain made itself.** This is once, for skills saved before today.
   - **Which ones:** `python3 skills/brain-spec/brain_update.py compare` lists the skill folders that aren't in the kit, under "Not in the kit". Leave out any with a line in `skills/lists/sources.md`, since those were copied from somewhere and stay as they came. If none is left, say so in the report and go on to step 4.
   - **Read** `skills/brain-spec/saving-a-way-of-working.md`, then each of those skills whole. If there are more than about five, or they're long, start with the ones used most and make the rest a task.
   - **Leave alone:** the owner's words, a rule they've confirmed, a look or template they asked to have kept, facts, commands and settings, a price or offer the owner set, and an order that protects something. Most skills need nothing, or a line or two, and saying so is a good result.
   - **What you're after:** one job's choice written as how every job goes, a step that would be wrong for a different job, and lines any capable agent would do anyway. Look in the skill's scripts and templates too.
   - **Tell the owner before you change any,** in plain words, a line or two for each skill: what it would have pushed them towards, and what it would say instead. For example: "Your quotes skill gives every job the same three price options, because the first one had three. I'd have it say what a customer needs to decide, and keep the three as an example. OK?" Then do only what they say yes to, one skill to a commit, quoting the lines taken out, so any can be put back.
   - **If they'd rather not now, or haven't answered,** make it a task they hold with what you'd change in it, finish the update, and don't ask again in it.
   - A skill `compare` says has "no line in a topic list" can have its line added without asking: that's the list, not the skill.
4. **The report,** `0020-report.md`: fill in its sections (for a brain that took earlier updates in the same go, what their messages ask of the report goes in it too, since there's one report). Say how many skills of its own the brain has, how many you'd have changed and how many the owner has said yes to so far, not what the skills are about. Then `python3 skills/brain-spec/brain_update.py finish`, commit and push. The "Send brain update reports" run for your push should say "Sent 0020-report.md"; if it says "didn't take", run that workflow by hand once.
5. **Tell the owner,** in a line: "Brain update from AnIdeaLab applied: when I save how a job was done, I'll save what made it good, not a list of steps, so the next one can go its own way. And there are two new things to ask me for: a 3D set and a film shot in it, or a track, both made while you watch." Then step 3's lines, if there's something to choose. For a brain that took earlier updates too, their lines as their messages say.

The exemplar, the kit's brain at this update: https://github.com/AnIdeaLab/brain-kit/tree/8e976dbe1f580fa3342f1c423e88f472d1b8bba5/brain. `compare` prints it too.
