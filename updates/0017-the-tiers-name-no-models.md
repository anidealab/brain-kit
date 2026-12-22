# Brain update 17 from AnIdeaLab: new AI models need no edit

Sent 22 Dec 2026.

A small one, to one skill: the agent tree, which says which AI model does which part of a big job. It listed the models by name, and the list went out of date the day newer ones came out. Now the agent works the order out for itself, and picks a builder's model by what the piece needs.

**To the agent, not to read out.** Read the owner the summary below, and apply only on their go. A brain on 16: `python3 skills/brain-spec/brain_update.py apply > <a scratch file> 2>&1`, read that file whole, then do the steps below. A brain further behind takes everything waiting in one go, with one summary: update 15's note in its summary stands (its copy of `brain_update.py` put in by hand before `apply`; the one-liner takes the newest update's copy, the same script). On a Windows PC use `python` where `python3` isn't there, after `$env:PYTHONIOENCODING = 'utf-8'` in PowerShell.

## Summary for the owner
- **When a new AI model comes out, your brain copes by itself.** The model your chat runs on is the one in charge of a job, and it hands simpler parts to cheaper ones, in order of their maker's prices. It never uses a dearer model than the one you picked for the chat.
- **The model for each part of a big job is picked on value:** your chat's own model where its judgement shows, a cheaper one where that has done the same kind of work well. The plan says which and why before you say go.

Nothing changes on your computer, and nothing needs installing.

## What changed, and why
1. **The tiers name no models** (`skills/agent-tree/SKILL.md`, "The tiers"). The line listing four models by name is gone. In its place, four steps for the coordinator: the top is the model it's running on; list the models it can start, looked up and not remembered; order them by the provider's price per token, the newest of each line; leave out any dearer than its own. So a new model above today's best changes nothing in the skill. An agent somebody started does none of this: its brief gives its role and the tiers.
2. **Which model builds a piece is a judgement** (the same skill, the new section "Which model builds a piece"). It said a builder runs a step down. That's wrong for a piece still being worked out as it's made, and wasteful the other way when a cheaper model has done such work well. Two questions settle it now: what the piece needs, and what a cheaper model has been seen to do (the tier log). The tier table, the job shapes and the plan's step labels say the same.
3. **`skills/agent-tree/sessions.md`:** two model names out of an example. Nothing else in it changed.

## The setup this brain should have afterwards
- `skills/agent-tree/SKILL.md` with "Working the tiers out, with no model names to keep up to date" under "The tiers", the section "Which model builds a piece", and no list of models by name.
- `python3 skills/brain-spec/brain_update.py check` says the brain is up to date.

## What to do beyond the files
1. **Apply,** as the note above says. If it stops with an error, put the brain back (`git checkout -- . && git clean -fd`) and run it again once; if it stops again, the update waits, with the error in the report. **A brain on 15 or earlier:** do the steps of each update it's taking first, oldest first, as their messages say, then these.
2. **A model list of the brain's own.** The old line was the owner's to change, so this brain may have its own version of it. `grep -nE "top to cheapest|This line is the only place the names go" skills/agent-tree/SKILL.md` finds one that `apply` kept beside the kit's lines. The list goes: the four steps replace it. A rule of the owner's inside it (a model they never want used, one they always want for some kind of work) is theirs: keep it, in their words, where the brain spec's "The owner's own goes beside the kit's lines" says. If the grep finds nothing, there's nothing to do.
3. **Leave the records alone.** The tier log, reports, the owner's own words, a job's tiers in its task note, and code that calls a model by its id all name models on purpose.
4. **The report,** `0017-report.md`: fill in its sections (for a brain that took earlier updates in the same go, what their messages ask of the report goes in it too, since there's one report), saying whether step 2 found a list and what was kept from it. Then `python3 skills/brain-spec/brain_update.py finish`, commit and push. The "Send brain update reports" run for your push should say "Sent 0017-report.md"; if it says "didn't take", run that workflow by hand once.
5. **Tell the owner,** in a line or two: "Brain update from AnIdeaLab applied: when a new AI model comes out, your brain works out where it fits by itself." For a brain that took earlier updates too, their lines as their messages say.

The exemplar, the kit's brain at this update: https://github.com/AnIdeaLab/brain-kit/tree/1fcce70b4035790cd7d624e371d007fab9e9849e/brain. `compare` prints it too.
