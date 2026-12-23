# Brain update 19 from AnIdeaLab: a long chat carries on by itself

Sent 24 Dec 2026.

Until now, a long chat reached a point where the agent stopped and gave the owner a line to paste into a new chat. Now it saves its place and carries on in the same chat, and the owner does nothing.

**To the agent, not to read out.** Read the owner the summary below, and apply only on their go. A brain on 18: `python3 skills/brain-spec/brain_update.py apply > <a scratch file> 2>&1`, read that file whole, then do the steps below. A brain further behind takes everything waiting in one go, with one summary: update 15's note in its summary stands (its copy of `brain_update.py` put in by hand before `apply`; the one-liner takes the newest update's copy, the same script). On a Windows PC use `python` where `python3` isn't there, after `$env:PYTHONIOENCODING = 'utf-8'` in PowerShell.

## Summary for the owner
- **A long chat now carries on by itself.** When it gets long, I save where we're up to in your brain and keep working. A little later the chat shortens itself to a summary, and I pick up again from what I saved. You don't have to start a new chat.
- **You can still start a new chat whenever you like,** and for a different job it's still best.
- **It works in Claude Code,** which is what your brain's chats run on. In another AI tool, it goes the way it did before: I save, and give you a line to paste.
- **There may be one small job for you:** if you use your brain at claude.ai/code, on the web or your phone, a small set-up script there needs its new version. In a chat there, you tap to approve it. In any other chat, I'll give you a line to paste into a new one there.

Nothing runs on your computer and nothing is installed.

## What changed, and why
1. **The nudge means save and carry on** (`skills/handoff/SKILL.md`, "At the nudge"; `skills/handoff/nudge.py` and `nudge.json`). Claude Code shortens a long chat to a summary by itself ("compacting") and goes straight on, but a summary loses detail. So the agent is nudged first, saves the job's task note with "Carry on from <the note's path>" in the commit message, and keeps working. After the compact, a hook hands it that path, so it carries on from the note and not only the summary.
2. **Up to three nudges before each compact:** at 300,000 tokens; at 315,000, only if nothing has been saved yet; and at 330,000, always, for anything said since the save. They start again after each compact. The old ones came every 25,000 tokens, turned urgent at 400,000, and asked for a new chat. The reminder with every message after 500,000 stays, for a chat that somehow never compacts.
3. **Where a chat compacts is set** (`.claude/settings.json`): `autoCompactWindow` at 400,000, which compacts at about 370,000, and `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` at 305,000, so a chat left sitting isn't compacted before its first nudge. A new `SessionStart` hook, for `compact`, hands the note back. On a model with a smaller window a chat compacts sooner, before any nudge; the agent is then told to bring the task note up to date from the summary.
4. **The line to paste** is only for a different job, a chat that has to stop, a tool with no hook, or when the owner asks (`skills/handoff/SKILL.md`, "Telling the owner"; `skills/agent-tree/sessions.md`, guide mode and getting-started say the same).

An agent the chat hands work to keeps its own nudges, as they were.

## The setup this brain should have afterwards
- `skills/handoff/nudge.json` with `repeat_most` at 3 and a `compacted_message`, and the marks at the kit's numbers, or the owner's own where they'd set them.
- `.claude/settings.json` with `autoCompactWindow`, `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` under `env`, and two `SessionStart` entries: `startup` for the reminders and `compact` for nudge.py. Anything the owner added there is still there.
- `skills/handoff/nudge-settings.md` with "How a chat refreshes itself".
- The owner's cloud environment with the new `skills/handoff/cloud-setup.sh`, if they use claude.ai/code and said yes.
- `python3 skills/brain-spec/brain_update.py check` says the brain is up to date.

## What to do beyond the files
1. **Apply,** as the note above says. First commit anything uncommitted (`git status`), since putting the brain back throws away what isn't committed. If it stops with an error, put the brain back (`git checkout -- . && git clean -fd`) and run it again once; if it stops again, the update waits, with the error in the report. **A brain on 17 or earlier:** do the steps of each update it's taking first, oldest first, as their messages say, then these.
2. **The nudge's own numbers.** `apply` puts the kit's numbers over any the owner had in `skills/handoff/nudge.json`, and prints theirs under "This brain had". So look there, and in the owner's decisions, for a mark they chose themselves (the kit's `first_at` was 300,000 before too). Put their first mark back. Then keep the order: the last nudge comes at `first_at` plus twice `repeat_every`, and the compact, about 30,000 under `autoCompactWindow`, should be at least 30,000 after that. The idle setting goes just above `first_at`. So for a first mark of 225,000: 255,000 for the last nudge, a window of 315,000 or more, and 230,000 for the idle setting. If that brings the compact under `agent_at`, do what the nudge's note says under "To compact sooner". If they had turned the nudge off (`first_at` 0), leave it off.
3. **Settings the owner added.** `.claude/settings.json` must be valid JSON (`python3 -m json.tool .claude/settings.json`) with their own hooks and settings still in it. If they had already set `autoCompactWindow` or turned automatic compacting off (`autoCompactEnabled` false), keep theirs, and tell them in a line what it means: with it off, a long chat doesn't carry on by itself.
4. **Old lines that send the owner to a new chat.** If `apply` kept both sides in `skills/handoff/SKILL.md`, what the owner had changed in the old "At the nudge" steps is there under the new ones: take the old step out, and move anything of the owner's own from it to "## In this brain" at the skill's end, if it still makes sense. Then `grep -rnE "paste.{0,60}new chat|at the (size |hand-off )?nudge|again at 325,000" CLAUDE.md skills knowledge --include=*.md` finds them. Correct one that says how things work now at the nudge, such as a routine or a skill of the owner's own. Leave the kit's own files as `apply` left them, and dated records (reports, history, logs, the owner's words) and these update messages alone.
5. **The cloud environment.** This can only be done from a claude.ai/code chat, which has the environment tool. **In one,** call `get_environment`. If its setup script has the brain's part (it starts "# Brain hooks"), call `update_environment` with that part replaced by the new `skills/handoff/cloud-setup.sh` and everything else in the script kept, as the nudge's note says under "Setting it up". Tell the owner in a line first: "One tap to approve: it lets a long chat carry on by itself in the cloud too." If its script has no such part, offer to add it the same way. If they said no to the script before, don't ask again. Each environment has its own script, so an owner who uses more than one needs this in a chat on each.
   **In any other chat** (Claude Code on their computer, say), you can't do it from here, so don't skip it quietly: tell the owner at the end, with step 8's line, that if they use their brain at claude.ai/code there's one thing left, and give them this to paste into a new chat there, as a code block on its own:
   ```
   Put the new skills/handoff/cloud-setup.sh into this cloud environment's setup script, the way skills/handoff/nudge-settings.md says under "Setting it up". I'll tap approve.
   ```
   Make it a task the owner holds too (the tasks shelf), so it isn't lost if they don't do it today, and say in the report that it's waiting on them. If they never use claude.ai/code, there's nothing to do. Until it's done, a cloud chat with only the brain's repo still works; one with two or more repos gets the nudges, but isn't handed its note back.
6. **Don't test it by filling a chat.** To see that the script runs: `echo '{"session_id":"test-19","hook_event_name":"SessionStart","source":"compact"}' | python3 skills/handoff/nudge.py` prints a line starting `{"hookSpecificOutput"`.
7. **The report,** `0019-report.md`: fill in its sections (for a brain that took earlier updates in the same go, what their messages ask of the report goes in it too, since there's one report), saying which marks the brain has now and whether the cloud environment was updated. Then `python3 skills/brain-spec/brain_update.py finish`, commit and push. The "Send brain update reports" run for your push should say "Sent 0019-report.md"; if it says "didn't take", run that workflow by hand once.
8. **Tell the owner,** in a line: "Brain update from AnIdeaLab applied: when a chat gets long, I'll save where we're up to and carry on, so you don't need to start a new one." Then the cloud line from step 5, if it's still to do. It starts with the next new chat. For a brain that took earlier updates too, their lines as their messages say.

The exemplar, the kit's brain at this update: https://github.com/AnIdeaLab/brain-kit/tree/cb8ebf52ea680f8d3964ce51564aae166a1be53f/brain. `compare` prints it too.
