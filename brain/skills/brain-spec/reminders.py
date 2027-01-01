#!/usr/bin/env python3
"""Tell the agent, at the start of a session, which reminders in knowledge/systems/routines.md are due.

Work that needs an AI or the owner can be a reminder instead of a scheduled AI job.
When the owner starts a session after one is due and it hasn't been done, the agent
tells them, and they decide whether to run it. Each reminder is a row in the
table in knowledge/systems/routines.md whose Kind is "Reminder":
- its When cell gives a weekday and a time in the owner's time zone, like "Saturdays 05:00",
  or the first of a weekday in each month, like "First Saturday of each month, 06:00" (for
  the monthly deep tidy-up), or only in some months, like "First Saturday of June and
  December, 06:00", and can add "from 24 Oct 2026" for the first time it's due, or "from two
  weeks after 24 Oct 2026" (the deep audit's row, so a new brain isn't asked for one in its first days);
- its Log cell links to a note with one heading per run (or skipped week), newest
  first, starting "## <day> <month> <year>", like the audit log. When two reminders share a
  log, the later row stands: that's how an owner's own time for a tidy-up wins over the brain's.

The owner's time zone is in the core's "The owner" table (CLAUDE.md), which getting-started fills in:
a time zone's name, like Pacific/Auckland or Europe/London. A brain set up before that table read it
from the "**Time zone:**" line in routines.md, under "The owner's own", which still counts when the
table has none.
Until it's set, or where Python can't read it (no time zone database, on some Windows
installs), times are read in this computer's own time zone, which in a cloud session is UTC,
and the agent is told to ask the owner where they live.

A reminder counts as done when its log has a heading dated on or after the UTC date of
the latest due time that has passed. For a morning in a time zone ahead of UTC that UTC
date can be the day before, so a run logged late the evening before counts. A heading
dated after tomorrow is ignored, so a typo can't switch a reminder off for weeks.

Any agent can run it: python3 skills/brain-spec/reminders.py. Claude Code runs it at the start of a
session through a SessionStart hook in .claude/settings.json, and what it prints goes
into the session. It prints nothing when nothing is due. It reads only this repo and
needs nothing outside Python's standard library. In a brain started from the AnIdeaLab brain
kit, it also runs brain_update.py notice beside it, which asks the kit repo at most once a day
whether AnIdeaLab has sent an update or a message to every brain, and prints only when one is waiting,
so a day with neither costs the session nothing.
It first brings this copy of the brain up to date with main, a fast-forward only (session_pull.py),
and says so in a line when it pulled or couldn't.
A row whose Kind is "Nudge" is a line the owner asked to be told, not work to run: its When can be
daily, like "Daily 06:00", and it's printed apart from the reminders, once a day until its log
has a heading for that day in the owner's time zone.
It starts with one line saying which computer the session is on, from devices.py, then one saying who
the owner is and what time it is where they live, from the core's first line ("<Name>'s second brain"),
their note in knowledge/people/ and the time zone, so every session knows both without being told again.
A tidy-up that keeps being missed is asked about more firmly: see missed(). It still never runs without a yes.
Try it: python3 skills/brain-spec/reminders.py --now 2026-10-24T03:00Z
"""
import os
import re
import subprocess
import sys
import time
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/brain-spec/ is two folders down
ROUTINES = os.path.join(ROOT, "knowledge", "systems", "routines.md")
ROUTINES_DIR = os.path.dirname(ROUTINES)  # the Log links are relative to routines.md
UTC = timezone.utc
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]  # weekday() counts Monday as 0
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
DATE = r"(\d{1,2})\s+([A-Za-z]{3})[A-Za-z]*\s+(\d{4})"
HEADING = re.compile(r"^##\s+" + DATE, re.M)
SKIPPED = re.compile(r"\W*skip", re.I)  # what follows the date in "## 25 Oct 2026: skipped (owner)"
WHEN = re.compile(r"\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\s+(\d{1,2}):(\d{2})", re.I)
MONTHLY = re.compile(r"\bfirst\s+(mon|tue|wed|thu|fri|sat|sun)[a-z]*\b.*?(\d{1,2}):(\d{2})", re.I)
DAILY = re.compile(r"\b(?:daily|every\s+day)\b.*?(\d{1,2}):(\d{2})", re.I)
MONTH_NAMES = re.compile(r"\b(january|february|march|april|may|june|july|august|september|october|november|december)\b", re.I)
MONTHS_PART = re.compile(r"\bfirst\s+[a-z]+\s+of\s+(.*?)\d{1,2}:\d{2}", re.I)  # "of June and December, 07:00"
FROM = re.compile(r"\bfrom\s+(two\s+weeks\s+after\s+)?" + DATE, re.I)
LINK = re.compile(r"\[([^\]]*)\]\(([^)\s#]*)[^)]*\)")
# The owner's time zone: a name from the time zone database (Area/City, like Pacific/Auckland), or UTC.
# The kit's line says "not set yet" until getting-started fills it in, which this doesn't match.
ZONE_LINE = re.compile(r"(?m)^\*\*Time zone:\*\*[ \t]*([A-Za-z][A-Za-z_]*(?:/[A-Za-z0-9_+-]+)+|UTC)\b")


def core_owner(root):
    """The owner's row from the core's "The owner" table: {name, note, place, zone}, or None until it's filled in."""
    try:
        with open(os.path.join(root, "CLAUDE.md"), encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return None
    m = re.search(r"(?m)^## The owner\s*$(.*?)(?=^## |\Z)", text, re.S)
    rows = [l.strip().strip("|").split("|") for l in (m.group(1) if m else "").splitlines()
            if l.strip().startswith("|") and not re.match(r"^\|[\s:|-]*\|$", l.strip())]
    if len(rows) < 2 or len(rows[1]) < 3:
        return None
    cells = [c.strip() for c in rows[1]]
    link = re.match(r"\[([^\]]+)\]\(([^)]+)\)", cells[0])
    name = (link.group(1) if link else cells[0]).strip()
    if not name or name.lower() in ("not set yet", "-", "—"):
        return None
    return {"name": name, "note": link.group(2) if link else None, "place": cells[1], "zone": cells[2].strip("` ")}


def owner_zone():
    """The owner's time zone: (its name, or None if not set; the zone, or None if Python can't read it).
    From the core's owner table, or else routines.md's Time zone line."""
    owner = core_owner(ROOT)
    name = owner["zone"] if owner and re.match(r"^([A-Za-z][A-Za-z_]*(/[A-Za-z0-9_+-]+)+|UTC)$", owner["zone"]) else None
    if name is None:
        try:
            with open(ROUTINES, encoding="utf-8") as fh:
                m = ZONE_LINE.search(fh.read())
        except OSError:
            m = None
        name = m.group(1) if m else None
    if name is None:
        return None, None
    try:
        from zoneinfo import ZoneInfo
        return name, ZoneInfo(name)
    except Exception:  # no time zone database (some Windows installs), or not a zone's name
        return name, None


ZONE_NAME, ZONE = owner_zone()


def to_date(day, month, year):
    try:
        return date(int(year), MONTHS.index(month.lower()) + 1, int(day))
    except ValueError:
        return None


def start_date(found):
    """The first day a row can fall due, from its FROM match, or None."""
    day = to_date(*found.groups()[1:]) if found else None
    return day + timedelta(days=14) if day and found.group(1) else day


def owner_wall(utc):
    """The owner's clock time at a UTC time, without a time zone (this computer's, if theirs can't be read)."""
    if ZONE is not None:
        return utc.astimezone(ZONE).replace(tzinfo=None)
    return utc.astimezone().replace(tzinfo=None)


def owner_to_utc(wall):
    """The UTC time when the owner's clocks show a given time (this computer's, if theirs can't be read)."""
    if ZONE is not None:
        return wall.replace(tzinfo=ZONE).astimezone(UTC)
    return datetime.fromtimestamp(time.mktime(wall.timetuple()), UTC)


def latest_due(now, weekday, hour, minute):
    """The latest time at or before now when the owner's clocks show that weekday and time, in UTC."""
    local = owner_wall(now)
    due = (local - timedelta(days=(local.weekday() - weekday) % 7)).replace(
        hour=hour, minute=minute, second=0, microsecond=0)
    if due > local:
        due -= timedelta(days=7)
    return owner_to_utc(due)


def latest_due_daily(now, hour, minute):
    """The latest time at or before now when the owner's clocks show that time, in UTC."""
    local = owner_wall(now)
    due = local.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if due > local:
        due -= timedelta(days=1)
    return owner_to_utc(due)


def latest_due_monthly(now, weekday, hour, minute, months=None):
    """The latest time at or before now when the owner's clocks show the first of that weekday in a month (only the
    given months, 1 to 12, when there are some), in UTC."""
    local = owner_wall(now)
    year, month = local.year, local.month
    due = None
    for _ in range(14):
        if months and month not in months:
            year, month = (year, month - 1) if month > 1 else (year - 1, 12)
            continue
        first = date(year, month, 1)
        day = first + timedelta(days=(weekday - first.weekday()) % 7)
        due = datetime(day.year, day.month, day.day, hour, minute)
        if due <= local:
            return owner_to_utc(due)
        year, month = (year, month - 1) if month > 1 else (year - 1, 12)
    return owner_to_utc(due)


def last_logged(path, today):
    """The newest date heading in a log note up to tomorrow (UTC), or None."""
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return None
    dates = [d for d in (to_date(*m) for m in HEADING.findall(text))
             if d is not None and d <= today + timedelta(days=1)]
    return max(dates) if dates else None


def last_run(path, today):
    """The newest date heading in a log that isn't a skip, up to tomorrow (UTC), or None."""
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return None
    dates = [to_date(*m.groups()) for m in map(HEADING.match, lines)
             if m and not SKIPPED.match(m.string[m.end():])]
    return max((d for d in dates if d is not None and d <= today + timedelta(days=1)), default=None)


def missed(row, due, ran, now):
    """How far a tidy-up has been let go: (0, 1 or 2, whole weeks). A skipped week doesn't start the count again.
    Weekly: 1 at two weeks since it last ran, 2 at three. Monthly: 1 at two weeks past the first one missed, 2 at four.
    One that never ran counts from the row's "from" date; with neither, it has only just fallen due."""
    since = ran or row["start"]
    if since is None:
        return 0, 0
    if row["monthly"]:
        while True:
            before = latest_due_monthly(due - timedelta(minutes=1), row["weekday"], row["hour"], row["minute"], row["months"])
            if before >= due or before.date() <= since:
                break
            due = before
        days = (now.date() - due.date()).days
        return (2 if days >= 28 else 1 if days >= 14 else 0), days // 7
    days = (now.date() - since).days
    return (2 if days >= 21 else 1 if days >= 14 else 0), days // 7


def plain(cell):
    """A table cell as plain text: links become their words, bold marks go."""
    return LINK.sub(r"\1", cell).replace("**", "").replace("`", "").strip()


def read_reminders():
    """The reminder rows in knowledge/systems/routines.md, and a note of any it couldn't read."""
    try:
        with open(ROUTINES, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return [], ["knowledge/systems/routines.md is missing, so no reminders were checked."]
    rows, problems, cols = [], [], None
    for line in lines:
        if not line.lstrip().startswith("|"):
            cols = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols is None:
            names = [plain(c).lower() for c in cells]
            found = {key: next((i for i, n in enumerate(names) if n.startswith(key)), None)
                     for key in ("routine", "owner", "kind", "when", "what", "log")}
            if None not in found.values():
                cols = found
            continue
        if len(cells) <= max(cols.values()) or plain(cells[cols["kind"]]).lower() not in ("reminder", "nudge"):
            continue
        name = plain(cells[cols["routine"]])
        monthly = MONTHLY.search(cells[cols["when"]])
        daily = None if monthly else DAILY.search(cells[cols["when"]])
        when = monthly or daily or WHEN.search(cells[cols["when"]])
        start = FROM.search(cells[cols["when"]])
        log = LINK.search(cells[cols["log"]])
        if not when or not log or not log.group(2):
            problems.append(f'in knowledge/systems/routines.md, the reminder row "{name}" needs a weekday and time in When '
                            '(like "Saturdays 05:00", or "Daily 06:00") and a link to its log in Log. Fix the row.')
            continue
        rows.append({
            "name": name,
            "owner": plain(cells[cols["owner"]]),
            "what": plain(cells[cols["what"]]),
            "monthly": bool(monthly),
            "nudge": plain(cells[cols["kind"]]).lower() == "nudge",
            "months": {MONTHS.index(m.lower()[:3]) + 1 for m in MONTH_NAMES.findall(MONTHS_PART.search(cells[cols["when"]]).group(1))}
                      if monthly and MONTHS_PART.search(cells[cols["when"]]) else None,
            "daily": bool(daily),
            "weekday": None if daily else DAYS.index(when.group(1).lower()[:3]),
            "hour": int(when.group(1 if daily else 2)),
            "minute": int(when.group(2 if daily else 3)),
            "start": start_date(start),
            "log": os.path.normpath(os.path.join(ROUTINES_DIR, log.group(2))),
        })
    last = {r["log"]: i for i, r in enumerate(rows) if not r["nudge"]}  # two reminders, one log: the later row
    return [r for i, r in enumerate(rows) if r["nudge"] or last[r["log"]] == i], problems


def owner_line(now):
    """Who the owner is, where they live, their note and their clock now; None until the first session has set them up."""
    owner = core_owner(ROOT)
    name, note, place = (owner["name"], owner["note"], owner["place"]) if owner else (None, None, "")
    if name is None:  # a brain set up before the core's owner table: "<Name>'s second brain"
        try:
            with open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8") as fh:
                m = re.search(r"^(\S[^\n]*?)['\u2019]s second brain\b", fh.read(4000), re.M)
        except OSError:
            m = None
        if m:
            name = m.group(1).strip()
            guess = "knowledge/people/" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".md"
            note = guess if os.path.isfile(os.path.join(ROOT, guess)) else None
    if name is None and ZONE is None:
        return None
    parts = []
    if name:
        parts.append(f"Owner: {name}" + (f", in {place}" if place else "") +
                     (f" (their note, {note}: read it before a job for them)" if note else ""))
    if ZONE is not None:
        local = now.astimezone(ZONE)
        parts.append(f"their time now: {local:%A} {local.day} {local:%b %Y}, {local:%H:%M} ({ZONE_NAME})")
    line = "; ".join(parts) + "."
    return line[0].upper() + line[1:]


def main(argv):
    now = datetime.now(UTC)
    if len(argv) == 3 and argv[1] == "--now":
        now = datetime.fromisoformat(argv[2].replace("Z", "+00:00")).astimezone(UTC)
    pull = os.path.join(HERE, "session_pull.py")
    if os.path.isfile(pull) and len(argv) == 1:  # this copy brought up to date with main first
        try:
            r = subprocess.run([sys.executable, pull], capture_output=True, text=True, timeout=75)
            if r.stdout.strip():
                print(r.stdout.strip())
        except (OSError, subprocess.SubprocessError):
            pass
    here = os.path.join(HERE, "devices.py")
    if os.path.isfile(here) and len(argv) == 1:  # which computer this session is on
        try:
            r = subprocess.run([sys.executable, here, "here"], capture_output=True, text=True, timeout=8)
            if r.returncode == 0 and r.stdout.strip():
                print(r.stdout.strip())
        except (OSError, subprocess.SubprocessError):
            pass
    who = owner_line(now)
    if who:
        print(who)
    rows, problems = read_reminders()
    due_lines, tidy_levels, nudge_lines = [], [], []
    zone = f"{ZONE_NAME} time" if ZONE is not None else "this computer's time"
    for r in rows:
        if r["daily"]:
            due = latest_due_daily(now, r["hour"], r["minute"])
        else:
            due = (latest_due_monthly(now, r["weekday"], r["hour"], r["minute"], r["months"]) if r["monthly"]
                   else latest_due(now, r["weekday"], r["hour"], r["minute"]))
        local = owner_wall(due)
        if r["start"] is not None and local.date() < r["start"]:
            continue
        last = last_logged(r["log"], now.date())
        # A nudge's log is dated in the owner's time, so one told on their evening doesn't hide the next morning's.
        if last is not None and last >= (local.date() if r["nudge"] else due.date()):
            continue
        log = os.path.relpath(r["log"], ROOT).replace(os.sep, "/")
        newest = "it has no entries yet" if last is None else (
            f"its newest entry is dated {last.day} {last:%b %Y}")
        if r["nudge"]:
            nudge_lines.append(f"- {r['name']} ({r['owner']}): {r['what']} Log: {log}.")
            continue
        behind = ""
        if "audit" in (r["what"] + r["name"] + r["log"]).lower() or "tidy" in r["name"].lower():
            ran = last_run(r["log"], now.date())
            level, weeks = missed(r, due, ran, now)
            tidy_levels.append(level)
            if level:
                behind = (f" MISSED, {'firmest' if level == 2 else 'firmer'} wording: "
                          + (f"{weeks} weeks past due" if r["monthly"] else f"{weeks} weeks without one")
                          + (f", last run {ran.day} {ran:%b %Y}." if ran else ", and it has never run."))
        due_lines.append(
            f"- {r['name']} ({r['owner']}): due {local:%A} {local.day} {local:%b %Y}, {local:%H:%M} {zone} "
            f"[UTC date {due.day} {due:%b %Y}]. What runs: {r['what']}. "
            f"Log: {log}; {newest}.{behind}")
    if due_lines:
        print(
            "Reminders due, from knowledge/systems/routines.md. The brain's rule: a reminder is not a "
            "scheduled AI job. When the owner starts a session after one is due and it hasn't been "
            "done, tell them, and they decide whether to run it.\n" + "\n".join(due_lines) + "\n"
            "In your first reply, tell the owner in one line each what's due and ask whether they want "
            "to run it. Then carry on with what they asked, and don't run a reminder unless they say "
            "so. If they say to skip it this time, add a heading to its log dated today (UTC), like "
            '"## 25 Oct 2026: skipped (owner)", so it stays quiet until it is next due. Ignore '
            "this if the owner didn't start this session (a scheduled run or another agent's session), "
            "or if, after you pull, the log has an entry dated on or after the UTC date given."
        )
        if tidy_levels:
            print(
                "For a tidy-up, weekly or monthly, keep it to one short, friendly line, not a chore or a "
                "warning (\"audit\" can sound like a chore): call it a tidy-up, say it keeps their brain's "
                "answers sharp and is worth it if answers have felt a bit off lately, that it only tidies their notes, "
                "and that \"not now\" is fine. Example: \"Your weekly tidy-up is due: it keeps answers sharp, handy if "
                "things have felt a bit off. Want me to run it, or leave it for now?\""
            )
        if 1 in tidy_levels:
            print(
                "Where a tidy-up says MISSED, firmer wording: say how long it's been and that you'd do it today. Example: "
                "\"It's been two weeks since your brain's last tidy-up, and notes drift out of date without one. I'd do "
                "it today. Shall I run it?\""
            )
        if 2 in tidy_levels:
            print(
                "Where a tidy-up says MISSED, firmest wording: make it the first thing in your reply, say how long it's "
                "been and what it costs them, and recommend running it before anything else. Example: \"Your brain hasn't "
                "been tidied in three weeks. Out-of-date notes build up, and that's when I start getting things wrong. "
                "I recommend we do it now, before anything else. Shall I?\" Still plain and kind, never a telling-off; "
                "if they say no, leave it and get on with what they asked."
            )
    if nudge_lines:
        print(
            "Nudges for the owner, from knowledge/systems/routines.md: a line they asked to be told once a day, "
            "not a job to run.\n" + "\n".join(nudge_lines) + "\n"
            "In your first reply, give the owner each one in a line, in its words, and carry on with what they "
            "asked. Then add a heading dated today in their time zone (not UTC) to its log, like "
            "\"## 27 Nov 2026: told\", and commit it, so the nudge shows once a day. Ignore this if the owner "
            "didn't start this session, or if, after you pull, the log already has a heading dated today there."
        )
    if rows and ZONE is None:
        problems.append(
            ("the owner's time zone isn't set" if ZONE_NAME is None else
             f"Python couldn't read the time zone {ZONE_NAME} (not a time zone's name, or no time zone database here: "
             "on Windows, py -m pip install tzdata adds one)")
            + ", so reminders were read in this computer's time, which in a cloud session is UTC. Ask the owner where "
            "they live, in a line, and fill in the core's \"The owner\" table (CLAUDE.md): their town and country, and "
            "their time zone's name, like Europe/London; then commit.")
    for p in problems:
        print("skills/brain-spec/reminders.py: " + p)
    update = os.path.join(HERE, "brain_update.py")
    if os.path.isfile(update) and len(argv) == 1:  # a brain started from the kit: is a brain update waiting?
        try:
            r = subprocess.run([sys.executable, update, "notice"], capture_output=True, text=True, timeout=8)
            if r.returncode == 0 and r.stdout.strip():
                print(r.stdout.strip())
        except (OSError, subprocess.SubprocessError):
            pass  # silent: it asks again at the next session


if __name__ == "__main__":
    main(sys.argv)
