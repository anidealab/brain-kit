---
about: "Every routine in the brain (reminders, timers, scheduled jobs) and the rules for them. Read before adding, changing or checking a routine."
tags: [the-brain]
updated: {KIT_DATE}
---
# Routines

Anything that runs, or falls due, on a beat.

## The rules
1. **Keep three things apart:** what the job is (a script or skill in the repo), when it runs (its beat, in the owner's time zone, from the core's "The owner" table, which `reminders.py` reads), and where it runs (GitHub Actions, the PC runner, or a session the owner starts).
2. **Pick the kind:**
   - **Reminder,** for work that needs an AI or the owner. Nothing runs until the owner says yes in a session, so it uses none of their plan until then. `reminders.py` tells the agent when one is due.
   - **Code on a timer,** for work a script can do alone (a GitHub Actions `schedule:`, or a Windows task on the PC). It uses no AI.
   - **Scheduled AI job,** which uses the owner's plan by itself, only with their yes for that routine.
3. **Every routine has a row** in one of the two tables below: the brain's own, which brain updates from the kit add to, in "Running now", and the owner's in "The owner's own", so an update's new rows never meet theirs. The weekly tidy-up and the monthly deep tidy-up are the brain's own: every brain has them, since one that's never tidied gets worse as it grows. When the owner wants either at another time, put a row for it with their time, and the same log, in their table: `reminders.py` goes by the later of two reminders with one log.

## Running now
| Routine | Owner | Kind | When (the owner's time) | What runs | Where it runs | Log |
|---|---|---|---|---|---|---|
| Brain update check | The brain | Code on a timer | Once a day, at the day's first session | `brain_update.py notice`, run by `reminders.py`: asks the kit repo, and says so only if an update is waiting | A session the owner starts (Claude Code's session-start hook) | [brain updates](brain-updates/README.md) |
| Check keys | The brain | Code on a timer | Fridays 12:41 UTC, before the weekly tidy-up | `.github/workflows/check-keys.yml`: one free call per key in the brain's GitHub secrets, the date each answered into the [keys table](keys-and-accounts.md#keys), and what it printed into [the check log](keys-check-log.md), which the weekly tidy-up reads | GitHub Actions | [keys-check-log.md](keys-check-log.md) |
| Weekly tidy-up | The brain | Reminder | Saturdays 09:00, from {KIT_DATE} | the brain-audit skill | A session the owner starts | [audit-log.md](../areas/the-brain/audit-log.md) |
| Monthly deep tidy-up | The brain | Reminder | First Saturday of each month, 10:00, from two weeks after {KIT_DATE} | the deep audit in the brain-audit skill (deep-audit.md) | A session the owner starts | [deep-audit-log.md](../areas/the-brain/deep-audit-log.md) |
| Knowledge index rebuild | The brain | Code on a timer | Every 3 hours, at 17 past (UTC hours 0, 3, 6 ...) | `library.py build` in the brain-spec skill, then the library and link checks into the run summary, started by `.github/workflows/library.yml`. Until it next runs, an index can lag the cards: run `library.py build` to catch it up | GitHub Actions | The workflow's runs, and its commits of changed `README.md` indexes |

## The owner's own
**Time zone:** the owner's, in the core's "The owner" table (CLAUDE.md), which getting-started fills in; `reminders.py` reads every reminder's time in it. (A brain set up before that table kept it on this line, which `reminders.py` still reads when the table has none.)

<!-- The owner's routines go in this table, at its end. A reminder row looks like this:
| Look over the week's bookings | The owner | Reminder | Mondays 08:00, from 2 Nov 2026 | what the agent does, or the skill it uses | A session the owner starts | a link to a note with a dated heading per run |
-->
| Routine | Owner | Kind | When (the owner's time) | What runs | Where it runs | Log |
|---|---|---|---|---|---|---|

## Reminders
- **How they show up.** [reminders.py](../../skills/brain-spec/reminders.py) reads the rows in the tables above whose kind is "Reminder" and prints the ones that are due, or nothing. Any agent that starts a session with the owner runs `python3 skills/brain-spec/reminders.py` (the core says so). Claude Code runs it by itself, through a SessionStart hook in `.claude/settings.json`, in a new session started inside a clone of this repo.
- **When one counts as done.** Its log has a heading dated (UTC) on or after the day it fell due. A week the owner skips gets a heading too, like `## 25 Oct 2026: skipped (the owner)`, so the reminder stays quiet until next time.
- **Adding one.** Add a row with the kind "Reminder", a When like "Sundays 12:00" (add "from" and a date for the first time it's due, or "from two weeks after" a date), and a Log that links to a note with one `## <date>: ...` heading per run, newest first. Make the note if it doesn't exist yet. No code changes are needed. Beats are weekly, or the first of a weekday in each month, like "First Saturday of each month, 06:00", or in named months only, like "First Saturday of June and December, 07:00"; anything else needs a small change to reminders.py.
- **Nudges.** A row whose kind is "Nudge" is a line the owner asked to be told, not work to run. Its When can be "Daily 06:00". reminders.py prints it apart from the reminders, in the first session the owner starts each day, and the agent who tells them adds that day's heading to its log, dated in the owner's time zone.

## Missed or failed runs
GitHub's timer can start hours late or skip a slot, so a routine that must run at a set time needs a steadier timer. GitHub emails a scheduled workflow's failure to the account that created it or last changed its schedule, and whether that reaches the owner's inbox depends on their GitHub settings. A failed or missed run isn't reported anywhere else by itself, so for a routine the owner would miss, log it where the routine writes (an Action's run history or its commits, or a reminder's dated log note) and have the weekly tidy-up read it. How a failed run should reach the owner (GitHub's emails, a line at the start of a session, or both) is theirs to say.
