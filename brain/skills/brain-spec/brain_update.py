#!/usr/bin/env python3
"""Apply brain updates from AnIdeaLab, and send their reports to AnIdeaLab's inbox.

This brain was started from the AnIdeaLab brain kit, and AnIdeaLab sends updates to it
(fixes, new rules, new parts) through the kit's public repo, AnIdeaLab/brain-kit:
- brain/ holds the kit's brain as a fresh one would get it, with its two date placeholders
  left in for each brain's own start date;
- updates/NNNN-<words>.md is each update's message: a summary for the owner, what changed and
  why, and anything to do beyond the files. The commit that added it holds brain/ as of that update.

The owner decides: the agent reads them a summary of what's waiting, and applies it only if they say go
after hearing it, even when they asked for the update by name. Updates go in together: one go brings
this brain from the update it's on to the newest, the kit as it is now, in one merge with one report.
A "no" is "not now": nothing is recorded, and the next go brings everything sent since.

    python3 skills/brain-spec/brain_update.py check        # the updates this brain hasn't had, with each one's summary, oldest first
    python3 skills/brain-spec/brain_update.py apply        # the owner said go: bring them all in, start the report, print their messages
    python3 skills/brain-spec/brain_update.py compare      # this brain against the kit's brain at the update it's on
    python3 skills/brain-spec/brain_update.py compare --diff skills/brain-spec/library.py   # or --take, to put the kit's copy in
    python3 skills/brain-spec/brain_update.py finish       # after doing the messages: run the checks and compare, add them to the report
    python3 skills/brain-spec/brain_update.py mac-parts --from 13   # a brain with a Mac: the Mac's parts since update 13, where an older copy ran the apply
    python3 skills/brain-spec/brain_update.py notice       # reminders.py runs this at session start: says if an update or a message is waiting
    python3 skills/brain-spec/brain_update.py read         # the owner said yes: mark the waiting messages from AnIdeaLab read
    python3 skills/brain-spec/brain_update.py send         # the "Send brain update reports" workflow runs this

`apply` takes each file the kit changed in brain/ between the update this brain is on and the newest,
and puts the change into this brain with a three-way merge (git merge-file), so the brain's own changes elsewhere in a file stay. Where both
changed the same lines, a note (a Markdown file, and the root .gitattributes and .gitignore) keeps both sides: the
update's lines, then the brain's own lines from there that neither kit copy has, with the brain's rows kept on a table
just above. Git takes the whole clashing stretch, and the notes an owner fills in (logs, tables, routines) start as kit
placeholders, so taking the update's side there lost the owner's rows; this way the worst is a note to tidy, and `apply`
lists each one. Elsewhere (scripts, workflows) the update's lines go in, and it prints both sides of each place for the
agent to put back what's the owner's own (but not the brain's own old fixes to kit parts, which give way to the kit's:
the brain spec's "Brain updates" says why). Obsidian's settings files keep the brain's own lines, since the owner set
them. The core's "## The owner's own" section sits out the merge and goes back whole at the end, and .claude/settings.json
is merged key by key: the update's keys and values, with the brain's own (an env line, a permission, a hook) beside
them. A file the update adds is written (merged against nothing, where this brain already has its own .gitattributes or
.gitignore), one it changed that this brain no longer has is
written again, and one it deleted is deleted. In a brain with a Mac (one that has skills/my-mac/), the
Mac's parts go in the same way: the runner's workflow, the my-mac skill and its scripts, and the Mac's note,
which the kit keeps in install/mac-brain/, outside brain/, so a brain with no Mac never gets them.

Three things `apply` never merges line by line. A copied skill (one with a line in skills/lists/sources.md)
is kept as it came, so the update's copy of each changed file replaces this brain's whole, with the
brain's "In this brain" section put back at the end of its SKILL.md and its LESSONS.md untouched. But
where this brain has brought a source up to date itself (`skill_updates.py update` moved its commit on
in sources.md, so it isn't the kit's), the skill is left whole as it is, with that source's "From" line
and its entry in the copied skills' map: an update never takes a skill back to an older copy. Where the kit has
dropped that source from its record (its skills taken out, or cut down and made the brain's own), they go or change
here too, refreshed or not, and `apply` names any this brain had changed before they went. A source the kit has
added since the update this brain is on isn't one of those, even where this brain had copied it itself before: the
kit's copy of each skill comes in, with the kit's "From" line and map entry in place of this brain's. A copied
skill whose set has no commit is replaced only if this brain's copy is the kit's earlier one. A shelf's
index, between its markers, is left for `library.py build`, which `finish` runs. And the "On kit update"
line of the brain-updates note is this script's own; the rest of that note is merged like any other. `apply`
says what it left. Then it records the
update in knowledge/systems/brain-updates/README.md and starts knowledge/systems/brain-updates/NNNN-report.md
with what it did and a section for each thing the agent must say. `finish` runs the brain's checks, adds
them to the report, and won't finish while a section is still empty, so every report says enough. An update an
older copy of this script marked as skipped is waiting again, and goes in with the rest at the next go: the merge
starts from the update before it.

`compare` checks this brain against the exemplar, the kit's brain/ at the update this brain is on
(26 Oct 2026, from update 3). Files that should match the kit exactly (the scripts, workflows, the
kit's own skills, the copied skills, the brain graph) are listed where they differ, with the copied
skills this brain has brought up to date itself, and those with no source commit, listed apart as
expected; files the owner
fills in (the core, the front door, the skills list and lists, the knowledge library) are checked for
their shape, not their words. In a brain with a Mac, the Mac's parts are held to the kit's
install/mac-brain/ the same way. It prints counts and file names only, and only counts the owner's own
notes and files. `finish` runs it and puts its summary in the report.

`notice` is the daily check: reminders.py runs it when a session starts, it asks the kit repo at most
once a day (and remembers the answer in ~/.cache/brain-updates), and it prints only when an update is
waiting, so the agent tells the owner. When it asks, it also brings the sign-off's links
(knowledge/systems/sign-off-links.md) up to the kit repo's copy, the one thing that changes without the
owner's go, and tells only the agent, to commit it. The rest, and when to use it: the brain spec's
"Brain updates" section.

The same check brings AnIdeaLab's messages: messages/NNNN-<words>.md in the kit repo, one AnIdeaLab
sends to every brain at once, for something everyone should know (a security fix, big news). It needs
no update, since it changes no file. `notice` prints each one this brain hasn't read word for word,
then asks whether to mark it read; `read` adds its row to knowledge/systems/brain-updates/messages.md,
which every later session reads, so it isn't shown again. One sent before this brain was started
isn't shown, and one deleted from the kit repo is withdrawn.

It needs git and network access to github.com, and nothing outside Python's standard library.
The kit repo is kept as a small partial clone in ~/.cache/brain-updates.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import date, datetime

GITHUB_REPO = "AnIdeaLab/brain-kit"
SOURCE = os.environ.get("BRAIN_KIT_URL") or f"https://github.com/{GITHUB_REPO}"  # another copy, for testing an update
AUDIENCE = "anidealab-brain-reports"  # the inbox only takes GitHub sign-in tokens made for it
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/brain-spec/ is two folders down
FOLDER = "knowledge/systems/brain-updates"
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "brain-updates", "kit.git")
ON = re.compile(r"\*\*On kit update:\*\* ([^\n]*)")
SKIPPED = re.compile(r"\*\*Skipped:\*\* ([^\n]*)")
UPDATE = re.compile(r"^updates/(\d{4})-[a-z0-9-]+\.md$")
MESSAGE = re.compile(r"^messages/(\d{4})-[a-z0-9-]+\.md$")  # AnIdeaLab's messages to every brain, outside brain/ and updates/
MESSAGES_READ = FOLDER + "/messages.md"  # the messages this brain's owner has read, a row each
READ_ROW = re.compile(r"^\|\s*(\d+)\s*\|", re.M)
REPORT = re.compile(r"^\d{4}-report\.md$")
# The kit repo's date placeholders, spelt in two parts so the kit's build doesn't fill them in here.
DATE_MARK, ISO_MARK = ("{" + "KIT_DATE}").encode(), ("{" + "KIT_ISO}").encode()
MARK = 15  # conflict markers this long can't be mistaken for a Markdown line of seven = signs
SHOW = 40  # lines of each side of a clash to print
EXEMPLAR = "https://github.com/" + GITHUB_REPO + "/tree/{}/brain"  # the kit's brain as of an update's commit
NOTICE = os.path.join(os.path.dirname(CACHE), "last-check.json")  # when the daily check last asked the kit repo, and what it found
NOTICE_TIME = 6  # seconds the daily check gives git, inside the session-start hook's 10
LIBRARY = "knowledge/systems/sign-off-links.md"  # the sign-off's links by field: AnIdeaLab's file, which the daily check refreshes
MESSAGES_NOTE = """---
about: "The messages from AnIdeaLab this brain's owner has read, a row each, so no later session shows them again. Read when a message is waiting."
tags: [the-brain]
updated: """ + "{" + """KIT_DATE}
---
# Messages from AnIdeaLab

AnIdeaLab sends a message to every brain at once only for something everyone should know, like a security fix or big news. The check at the start of a session shows one in the first session the owner starts, word for word, and asks whether to mark it read; once they say yes, `python3 skills/brain-spec/brain_update.py read` adds its row here, so no later session shows it again. A message sent before this brain was started isn't shown ([how](../../../skills/brain-spec/SKILL.md#brain-updates)).

| Message | Sent | Read | First line |
|---|---|---|---|
"""  # the note brain/ has; `read` writes it if a brain doesn't
MAC_PARTS = "install/mac-brain/"  # the kit's parts for a brain with a Mac, outside brain/: the Mac installer adds them
LIBRARY_IN_KIT = "sign-off-links.md"  # the kit repo's copy, outside brain/, so a field can be added without an update


NO_SIGN_OFF = re.compile(rb"^- \*\*No sign-off\*\*.*$", re.M)  # the owner dropped the sign-off: the brain spec's fixed line
KIT_SIGN_OFF = re.compile(rb"^- \*\*The sign-off[.:]\*\*.*$", re.M)  # the kit's line, in the core and the starting rules


def keep_no_sign_off(rel, mine, new):
    """An owner who dropped the sign-off has the fixed "No sign-off" line where the kit has its sign-off line, in the core
    and the starting rules. A merge that brings the kit's line back gets the brain's line put back in its place. Returns
    the file and whether it did."""
    if mine is None or not (rel == "CLAUDE.md" or re.fullmatch(r"knowledge/decisions/the-brain/\d{4}-\d{2}-\d{2}-starting-rules\.md", rel)):
        return new, False
    ours = NO_SIGN_OFF.search(mine)
    if not ours or NO_SIGN_OFF.search(new) or not KIT_SIGN_OFF.search(new):
        return new, False
    return KIT_SIGN_OFF.sub(lambda _: ours.group(0), new, count=1), True


def owner_setting(rel):
    """Obsidian's settings files, which the owner changes in Obsidian; a plugin's manifest is the plugin's own."""
    return rel.startswith(".obsidian/") and rel.endswith(".json") and not rel.endswith("/manifest.json")


def git(*args, repo=CACHE, check=True, text=True, timeout=None):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=text, timeout=timeout)
    if check and r.returncode:
        err = r.stderr if text else r.stderr.decode(errors="replace")
        sys.exit(f"brain_update: git {' '.join(args[:2])} failed: {err.strip()[:300]}")
    return r.stdout


def remove(dest):
    """Delete a file the update took out, and any folder that leaves empty (a renamed skill's old folder stayed on disk, empty,
    where git doesn't see it but Obsidian does). A folder with anything else in it, such as a LESSONS.md, stays."""
    os.remove(dest)
    folder = os.path.dirname(dest)
    while os.path.normcase(os.path.abspath(folder)) != os.path.normcase(os.path.abspath(ROOT)):
        try:
            os.rmdir(folder)
        except OSError:
            break
        folder = os.path.dirname(folder)

def clear(path):
    """Delete a folder whole. Git's pack files are read-only, which on Windows stops a plain delete part-way and leaves a
    broken cache behind, so a file that won't go is made writable and tried again. If the folder still can't be
    deleted (a file in it is open elsewhere), it's moved aside, so the old cache is never taken for a good one."""
    def writable(func, target, _):
        try:
            os.chmod(target, 0o700)
            func(target)
        except OSError:
            pass
    shutil.rmtree(path, **({"onexc": writable} if sys.version_info >= (3, 12) else {"onerror": writable}))
    if os.path.exists(path):
        aside = f"{path}.old-{os.getpid()}"
        try:
            os.rename(path, aside)
        except OSError:
            sys.exit(f"brain_update: couldn't clear {path}, the copy of the kit kept on this computer. Delete that folder and run this again.")
        shutil.rmtree(aside, ignore_errors=True)


def fetch(timeout=None):
    """Make or refresh the partial clone of the kit repo; return its newest commit on main.
    A new clone is made beside the cache and moved into place once it's whole, so one cut short
    (the daily check gives git a few seconds) never leaves a broken cache. A cache cloned from somewhere else (the kit
    repo before it moved to AnIdeaLab/brain-kit, or a test copy) is cloned again from SOURCE."""
    if os.path.isdir(CACHE):
        r = subprocess.run(["git", "-C", CACHE, "remote", "get-url", "origin"], capture_output=True, text=True, timeout=timeout)
        if r.returncode or r.stdout.strip() != SOURCE:
            clear(CACHE)
    if not os.path.isdir(CACHE):
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        part = CACHE + ".part"
        if os.path.isdir(part):
            clear(part)
        r = subprocess.run(["git", "clone", "-q", "--bare", "--filter=blob:none", SOURCE, part],
                           capture_output=True, text=True, timeout=timeout)
        if r.returncode:
            sys.exit(f"brain_update: couldn't reach {SOURCE}: {r.stderr.strip()[:300]}")
        os.rename(part, CACHE)
    git("fetch", "-q", "--filter=blob:none", "origin", "main", timeout=timeout)
    return git("rev-parse", "FETCH_HEAD").strip()


def updates(head):
    """Every update in the kit repo: {number: (file, commit, date)}, from the newest commit that added each."""
    out = git("log", "--diff-filter=A", "--no-renames", "--format=@%H %cs", "--name-only", head, "--", "updates/")
    found, commit, day = {}, None, None
    for line in out.splitlines():
        if line.startswith("@"):
            commit, day = line[1:].split()
        elif UPDATE.match(line):
            found.setdefault(int(UPDATE.match(line).group(1)), (line, commit, day))
    there = set(git("ls-tree", "--name-only", head, "updates/").split())
    return {n: f for n, f in found.items() if f[0] in there}  # one deleted from the kit since is withdrawn


def messages(head):
    """Every message from AnIdeaLab in the kit repo: {number: (file, date)}, from the commit that added each. One deleted
    since is withdrawn."""
    out = git("log", "--diff-filter=A", "--no-renames", "--format=@%H %cs", "--name-only", head, "--", "messages/")
    found, day = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            day = line.split()[1]
        elif MESSAGE.match(line):
            found.setdefault(int(MESSAGE.match(line).group(1)), (line, day))
    there = set(git("ls-tree", "--name-only", head, "messages/").split())
    return {n: f for n, f in found.items() if f[0] in there}


def read_messages():
    """The numbers of the messages this brain's owner has marked read."""
    try:
        return {int(n) for n in READ_ROW.findall(open(os.path.join(ROOT, MESSAGES_READ), encoding="utf-8").read())}
    except OSError:
        return set()


def first_line(text):
    return next((l.strip().lstrip("#").strip() for l in text.splitlines() if l.strip()), "")


def waiting_messages(mine):
    """The messages to show: not read, and not sent before this brain was started. Oldest first: [(number, date, text)]."""
    try:
        start = kit_start().isoformat()
    except SystemExit:
        start = ""
    done = read_messages()
    return [(int(n), e[0], e[1]) for n, e in sorted(mine.get("messages", {}).items(), key=lambda kv: int(kv[0]))
            if e[1] and int(n) not in done and e[0] >= start]


def kit_start():
    """The day this brain was started from the kit, from its starting-rules note's name."""
    folder = os.path.join(ROOT, "knowledge", "decisions", "the-brain")
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        m = re.match(r"(\d{4}-\d{2}-\d{2})-starting-rules\.md$", name)
        if m:
            return date.fromisoformat(m.group(1))
    sys.exit("brain_update: can't find knowledge/decisions/the-brain/<date>-starting-rules.md, so can't tell when this brain started.")


def current(found):
    """The last update this brain has. Before its first one, it's the last update sent before the kit it started from."""
    readme = os.path.join(ROOT, FOLDER, "README.md")
    if os.path.isfile(readme):
        m = ON.search(open(readme, encoding="utf-8").read())
        if m and m.group(1)[:1].isdigit():
            return int(m.group(1).split()[0])
    start = kit_start().isoformat()
    return max([n for n, (_, _, day) in found.items() if day < start], default=0)


def standing(found, head):
    """(the update this brain is on, the updates waiting for it, oldest first, the kit commit its files are at for sure).
    Waiting: every update after the one it's on, and any an older copy of this script marked as skipped. The merge
    starts from the update before the oldest of those, so a skipped one's changes come in too; changes the brain
    already has merge with nothing to do."""
    on = current(found)
    waiting = sorted(n for n in found if n > on or n in skipped())
    had = waiting[0] - 1 if waiting else on
    before = [n for n in found if n <= had]
    base = found[max(before)][1] if before else git("rev-list", "--max-parents=0", head).split()[0]
    return on, waiting, base


def skipped():
    """The updates an older copy of this script marked as skipped, which are waiting again."""
    readme = os.path.join(ROOT, FOLDER, "README.md")
    m = SKIPPED.search(open(readme, encoding="utf-8").read()) if os.path.isfile(readme) else None
    return {int(x) for x in re.findall(r"\d+", m.group(1))} if m else set()


def message(head, found, n):
    """An update's message as the kit has it now, so a fix to its wording reaches every brain."""
    path, target, _ = found[n]
    return (blob(head, path) or blob(target, path)).decode("utf-8", errors="replace")


def opening(text):
    """What a message says between its title and "Summary for the owner" (its "Sent" line aside): the note the agent
    reads before the summary, which `check` printed none of before update 16."""
    m = re.search(r"(?ms)\A#[^\n]*\n(.*?)^## Summary for the owner\n", text)
    if not m:
        return ""
    return "\n\n".join(p.strip() for p in m.group(1).split("\n\n") if p.strip() and not p.strip().startswith("Sent "))


def summary(text):
    """The message's "Summary for the owner" section, or its first paragraph if it has none."""
    m = re.search(r"(?ms)^## Summary for the owner\n+(.*?)(?=^## |\Z)", text)
    if m:
        return m.group(1).strip()
    paras = [p.strip() for p in text.split("\n\n") if p.strip() and not p.startswith("#")]
    return paras[0] if paras else ""


def fill(data, start):
    return data.replace(DATE_MARK, f"{start.day} {start:%b %Y}".encode()).replace(ISO_MARK, start.isoformat().encode())


FETCHED = {}  # {(commit, path): the kit's file, or None where the commit hasn't it}: what `apply` fetched before it began


def blob(commit, path):
    if (commit, path) in FETCHED:
        return FETCHED[(commit, path)]
    r = subprocess.run(["git", "-C", CACHE, "show", f"{commit}:{path}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def prefetch(wanted):
    """Fetch every kit file `apply` will read, [(commit, path)], in one request, before it changes a file. The partial
    clone has only names until asked, and asking for each file in turn took one brain 12 minutes before a fetch came
    back empty and stopped `apply` half done. So the files come in one go, and if any didn't come, nothing is changed."""
    paths = {}
    for commit, path in wanted:
        paths.setdefault(commit, set()).add(path)
    oids = {}  # {(commit, path): blob id}
    for commit, want in paths.items():
        for entry in git("ls-tree", "-r", "-z", "--full-tree", commit).split("\0"):
            if entry:
                meta, path = entry.split("\t", 1)
                if path in want and meta.split()[1] == "blob":
                    oids[(commit, path)] = meta.split()[2]
        for path in want:
            FETCHED.setdefault((commit, path), None)  # not in that commit: blob() says so without asking git
    data = blobs(oids.values(), lazy=False)
    missing = sorted({path for (_, path), oid in oids.items() if data.get(oid) is None})
    if missing:
        taken = os.environ.get("BRAIN_UPDATE_TAKEN") == "1"
        sys.exit(f"brain_update: couldn't fetch all of the update's files from the kit ({len(missing)} of {len(set(oids.values()))} "
                 f"didn't come, such as `{missing[0]}`), so nothing in this brain was changed"
                 + (" (only this script, which the update's copy replaced first, as every go does)" if taken else "")
                 + ". Check the connection to GitHub and run `python3 skills/brain-spec/brain_update.py apply` again.")
    for key, oid in oids.items():
        FETCHED[key] = data[oid]


CRLF, LF = b"\r\n", b"\n"
FRONT = re.compile(rb"\A---\n.*?\n---\n", re.S)  # a note's front matter (the card), line endings already LF
UPDATED = re.compile(rb"(?m)^updated: *(\d{1,2} [A-Z][a-z]{2} \d{4}) *$")


def merge3(mine, base, theirs, keep="theirs"):
    """Three-way merge with git merge-file. Where both changed the same lines, the update's lines win
    (or this brain's, with keep="ours"; or, with keep="both", the update's lines and then this brain's own, see keep_both).
    Returns the merged file and each clash as (brain's lines, update's lines).
    Line endings are made LF on all three sides first whenever this brain's copy has CRLF (a Windows checkout with
    autocrlf, or a kit copy with this brain's index put in, see with_own): one side's CRLF makes every line differ, a
    clash where nothing clashes. The result is LF, as the brain's .gitattributes saves it, unless the kit's own copy is CRLF."""
    crlf = bool(theirs) and CRLF in theirs and LF not in theirs.replace(CRLF, b"")  # a kit file kept CRLF (.cmd, .bat)
    if mine and CRLF in mine or crlf:
        mine, base, theirs = (x.replace(CRLF, LF) if x else x for x in (mine, base, theirs))
    merged, hunks = merge_lf(mine, base, theirs, keep)
    return (merged.replace(LF, CRLF) if crlf else merged), hunks


def merge_lf(mine, base, theirs, keep):
    if keep == "both" and mine and theirs and FRONT.match(mine) and FRONT.match(theirs):
        # A note's front matter merges as front matter: the update's lines where both changed it (the newer `updated:`
        # date kept), never kept both ways, which once put the brain's `updated:` line into the note's body.
        heads = [FRONT.match(x).group(0) if x and FRONT.match(x) else b"" for x in (mine, base, theirs)]
        head, _ = merge_lf(heads[0], heads[1], heads[2], "theirs")
        head = newer_updated(heads[0], head)
        body, hunks = merge_lf(*(x[len(h):] if x else x for x, h in zip((mine, base, theirs), heads)), keep)
        return head + body, hunks
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for name, data in (("mine", mine), ("base", base), ("theirs", theirs)):
            p = os.path.join(tmp, name)
            with open(p, "wb") as f:
                f.write(data)
            paths.append(p)
        marked = subprocess.run(["git", "merge-file", "-p", "--diff3", f"--marker-size={MARK}", *paths], capture_output=True)
        if keep == "both":
            if marked.returncode < 0 or marked.returncode > 127:
                sys.exit(f"brain_update: git merge-file failed: {marked.stderr.decode(errors='replace')[:300]}")
            merged, kept = keep_both(marked.stdout)  # a clash that left none of the brain's own lines is the update's, as a merge
            return merged, [c for c, own in zip(clashes(marked.stdout), kept) if own] if marked.returncode > 0 else []
        r = subprocess.run(["git", "merge-file", "-p", f"--{keep}", *paths], capture_output=True)
        if r.returncode:
            sys.exit(f"brain_update: git merge-file failed: {r.stderr.decode(errors='replace')[:300]}")
        return r.stdout, clashes(marked.stdout) if marked.returncode > 0 else []


def lf(data):
    """A file with LF line endings, to tell whether two copies differ in more than their line endings (a binary file as it is)."""
    return data if b"\0" in data else data.replace(CRLF, LF)

def newer_updated(mine, head):
    """The front matter `head`, with this brain's `updated:` date where it's newer than the one `head` has."""
    ours, now = UPDATED.search(mine), UPDATED.search(head)
    if not ours or not now:
        return head
    try:
        newer = datetime.strptime(ours.group(1).decode(), "%d %b %Y") > datetime.strptime(now.group(1).decode(), "%d %b %Y")
    except ValueError:
        return head
    return head[:now.start(1)] + ours.group(1) + head[now.end(1):] if newer else head

def keep_both(marked):
    """A merge written with conflict markers, each clash settled by keeping both sides (both_sides). In a note, the
    owner's rows next to a kit line the update changed would otherwise go with the brain's side; this way the worst a
    clash can do is leave a note to tidy. Returns the merged file and, for each clash, whether the brain's lines stayed."""
    out, side, parts, kept = [], None, {}, []
    for line in marked.splitlines(keepends=True):
        if line.startswith(b"<" * MARK):
            side, parts = "ours", {"ours": [], "base": [], "theirs": []}
        elif line.startswith(b"|" * MARK) and side == "ours":
            side = "base"
        elif line.startswith(b"=" * MARK) and side in ("ours", "base"):
            side = "theirs"
        elif line.startswith(b">" * MARK) and side == "theirs":
            lines, own = both_sides(parts["ours"], parts["base"], parts["theirs"], out[-1] if out else b"")
            out += lines
            kept.append(own)
            side = None
        elif side:
            parts[side].append(line)
        else:
            out.append(line)
    return b"".join(out), kept


def both_sides(ours, base, theirs, before=b""):
    """One clash, kept both ways: the update's lines, then this brain's own, the lines neither kit copy has (the kit's
    earlier words there, which the update changed or took out, go). A table's header stays above the brain's rows in it,
    and rows that carry on a table just above the clash come before the update's lines. Returns (lines, whether any of
    the brain's own stayed)."""
    plain = lambda line: line.rstrip(b"\r\n").rstrip()
    kit = {plain(line) for line in base + theirs if plain(line)}
    keep = [not plain(line) or plain(line) not in kit for line in ours]
    for i, line in enumerate(ours):  # the brain's rows keep the header (and heading) of their table, even where it's the kit's
        if plain(line) and keep[i] and line.startswith(b"|") and not (i and keep[i - 1] and ours[i - 1].startswith(b"|")):
            j = i - 1
            while j >= 0 and ours[j].startswith(b"|"):
                keep[j], j = True, j - 1
            if j >= 0 and ours[j].startswith(b"#") and j < i - 1:
                keep[j] = True
    own = [line for line, k in zip(ours, keep) if k]
    while own and not plain(own[0]):
        own.pop(0)
    while own and not plain(own[-1]):
        own.pop()
    own = [line for i, line in enumerate(own) if plain(line) or plain(own[i - 1])]  # no doubled blank lines left where kit lines went
    if not own:
        return theirs, False
    if not own[-1].endswith(b"\n"):
        own[-1] += b"\n"
    if plain(before).startswith(b"|") and own[0].startswith(b"|"):  # the owner's rows in a table above: they go on it
        return own + ([b"\n"] if theirs and theirs[0].startswith(b"#") else []) + theirs, True
    out = list(theirs)
    if out and not out[-1].endswith(b"\n"):
        out[-1] += b"\n"
    if out and plain(out[-1]) and own[0].startswith(b"#"):
        out.append(b"\n")  # a heading of the brain's gets its blank line before it
    if ours and not plain(ours[-1]):
        own.append(b"\n")  # and the brain's side keeps its blank line before what follows
    return out + own, True


def clashes(marked):
    """The clashing places in a merge written with conflict markers: (this brain's lines, the update's lines)."""
    found, side, ours, theirs = [], None, [], []
    for line in marked.decode("utf-8", errors="replace").splitlines():
        if line.startswith("<" * MARK):
            side, ours, theirs = "ours", [], []
        elif line.startswith("|" * MARK) and side == "ours":
            side = "base"
        elif line.startswith("=" * MARK) and side in ("ours", "base"):
            side = "theirs"
        elif line.startswith(">" * MARK) and side == "theirs":
            found.append((ours, theirs))
            side = None
        elif side == "ours":
            ours.append(line)
        elif side == "theirs":
            theirs.append(line)
    return found


def counted(n, thing):
    """A count and its thing, one or more: "1 note", "3 notes"."""
    return f"{n} {thing}" + ("" if n == 1 else "s")


def show(lines):
    if not lines:
        return "    (nothing)"
    out = ["    | " + line for line in lines[:SHOW]]
    if len(lines) > SHOW:
        out.append(f"    ... and {len(lines) - SHOW} more lines")
    return "\n".join(out)


def do_check(_args):
    head = fetch()
    found = updates(head)
    on, waiting, _ = standing(found, head)
    if not waiting:
        print(f"Up to date: this brain has kit update {on}, the newest." if found else "The kit hasn't sent any updates yet.")
        return
    newest = max(found)
    again = [n for n in waiting if n <= on]
    print(f"This brain has kit update {on}. Waiting, oldest first"
          + (f" (with {', '.join(map(str, again))}, skipped before updates went in together)" if again else "") + ":\n")
    for n in waiting:
        path, _, day = found[n]
        text = message(head, found, n)
        intro = opening(text)
        print(f"Update {n}, sent {day}: {text.splitlines()[0].lstrip('# ')}\n\n" + (f"{intro}\n\n" if intro else "")
              + f"Summary for the owner:\n{summary(text)}\n")
    many = len(waiting) > 1
    print((f"These {len(waiting)} go in together, in one go, and bring this brain to update {newest}, the kit as it is now. Give the owner "
           f"one summary of them all, in a few plain lines (the ones above, shortened and put together)" if many else
           "Read the owner its summary") +
          ", then ask whether to go ahead and wait for their answer. That holds even if they asked for the update by name "
          "(\"apply the brain update\"): asking for it isn't the go, since they haven't heard what it does. Go: brain_update.py apply. "
          "Not now: nothing to run; " + ("they come" if many else "it comes") + " up again at the next day's first session, with anything sent meanwhile.")


def do_apply(args):
    head = fetch()
    found = updates(head)
    on, waiting, base = standing(found, head)
    if not waiting:
        sys.exit(f"brain_update: this brain already has update {on}, the newest.")
    n = max(found)  # updates go in together: the newest, with every one before it
    if args.number is not None and args.number != n:
        sys.exit(f"brain_update: updates go in together now, so one go brings {', '.join(map(str, waiting))} in, up to {n}, the newest. "
                 f"Give the owner the summary `check` prints for them all, and on their go run `brain_update.py apply` with no number.")
    path, target, day = found[n]
    start = kit_start()
    up_to_date(target, start)  # the update's own copy of this script does the merge, so its fixes protect this go too
    changes = git("diff", "--name-status", "--no-renames", base, target, "--", "brain/").splitlines()
    wanted = [(c, "brain/" + SOURCES) for c in (base, target)] + [(c, line.split("\t", 1)[1]) for line in changes for c in (base, target)]
    if has_mac():
        for line in git("diff", "--name-status", "--no-renames", base, target, "--", MAC_PARTS).splitlines():
            kit_path = line.split("\t", 1)[1]
            wanted += [(base, kit_path), (target, kit_path), (target, "brain/" + kit_path[len(MAC_PARTS):])]
    wanted += [(c, found[m][0]) for m in waiting for c in (head, found[m][1])]  # the messages, printed at the end
    prefetch(wanted)
    done = {"added": [], "merged": [], "clashed": [], "both": [], "kept": [], "replaced": [], "restored": [], "deleted": [], "same": [],
            "own": []}  # own: the merged files this brain had changed itself, for the report's heading
    no_sign_off = []  # files where the owner's "No sign-off" line was put back
    places = []  # (file, how, [(brain's lines, update's lines)])

    # The copied skills, by the kit's record before and after the update, and the sources this brain has brought up to date itself.
    def kit_sources(commit):
        data = blob(commit, "brain/" + SOURCES)
        return read_sources(fill(data, start).decode("utf-8", errors="replace")) if data else ({}, {})
    (old_skills, old_repos), (new_skills, new_repos) = kit_sources(base), kit_sources(target)
    mine_repos = {}
    if os.path.isfile(os.path.join(ROOT, SOURCES)):
        mine_repos = read_sources(open(os.path.join(ROOT, SOURCES), encoding="utf-8", errors="replace").read())[1]
    # Only a source the kit had at the update this brain is on can be one it moved on. A source the kit has added since, that this
    # brain had copied itself before, comes in like any new one: the kit's copy of each skill (with this brain's "In this brain"
    # sections and LESSONS.md kept), and the kit's record of it in sources.md and the map in place of this brain's.
    own = {repo: line for repo, line in own_commits(mine_repos, old_repos, new_repos).items() if repo in old_repos}
    # One the kit has dropped from its record goes here too, however new this brain's copy: else its old skills would stay, with
    # no line in any list. `own` still goes into the kit's copies of the record, so its section comes out with no clash.
    dropped = {repo for repo in old_repos if repo not in new_repos}
    new_to_kit = {repo: mine_repos[repo] for repo in new_repos if repo in mine_repos and repo not in old_repos}
    kept_lines = []  # this brain's lines in sources.md for skills from those sources that the kit doesn't have
    kit_copied = {**old_skills, **new_skills}  # each copied skill's source
    copied = {}  # {copied skill: its files the update changed}, taken or left a whole skill at a time, below

    for line in changes:
        status, kit_path = line.split("\t", 1)
        rel = fill(kit_path[len("brain/"):].encode(), start).decode()
        dest = os.path.join(ROOT, rel)
        mine = open(dest, "rb").read() if os.path.isfile(dest) else None
        if rel == f"{FOLDER}/README.md" and mine is not None and status != "M":
            continue  # this brain's own record of its updates: never replaced or deleted, only merged
        record_out = False  # this brain's own record of a source new to the kit, taken out so the kit's goes in alone
        if new_to_kit and mine is not None and rel in (SOURCES, MAP):
            was = mine
            mine, kept, moved = without_own_record(rel, mine, new_to_kit, {s for s, r in new_skills.items() if r in new_to_kit})
            kept_lines += kept
            record_out = mine != was
        parts = rel.split("/")
        if len(parts) >= 3 and parts[0] == "skills" and parts[1] in kit_copied:
            copied.setdefault(parts[1], []).append((status, rel, dest, mine, kit_path))
            continue
        if status == "D":
            if mine is not None:
                remove(dest)
                done["deleted"].append(rel)
            continue
        # What's this brain's whatever the update says (a shelf's index, its own sources' commits) goes into both kit copies first.
        theirs = with_own(rel, mine, fill(blob(target, kit_path), start), own)
        old = with_own(rel, mine, fill(blob(base, kit_path), start), own) if status == "M" else None
        if mine is not None and theirs is not None and lf(mine) == lf(theirs) and not record_out:
            done["same"].append(rel)
            continue
        setting = owner_setting(rel)
        if mine is None:
            new = theirs
            done["added" if status == "A" else "restored"].append(rel)
        elif (old is None and rel not in GIT_LISTS) or b"\0" in theirs or b"\0" in mine:
            new = mine if setting else theirs
            done["kept" if setting else "clashed"].append(rel)
            places.append((rel, "whole", []))
        else:
            # In a note, or git's own lists of patterns, a clash keeps both sides; one the update adds that this brain has
            # already merges against nothing, so the brain's own lines stay after the kit's.
            how = "ours" if setting else "both" if rel.endswith(".md") or rel in GIT_LISTS else "theirs"
            old = b"" if old is None else old
            body, section = owner_part(mine) if rel == "CLAUDE.md" else (mine, b"")  # the core's owner section sits out the merge
            new = merge_settings(mine, old, theirs) if rel == CLAUDE_SETTINGS else None
            hunks = []
            if new is None:
                new, hunks = merge3(body, old, theirs, keep=how)
            if section:
                new = new.rstrip(b"\r\n") + b"\n\n" + section.rstrip(b"\r\n") + b"\n"
            if lf(new) == lf(mine) and not hunks and not record_out:  # the update only changed what's this brain's to keep, or this brain had the change already
                done["same"].append(rel)
                continue
            done[{"ours": "kept", "both": "both", "theirs": "clashed"}[how] if hunks else "merged"].append(rel)
            if not hunks and changed_here(mine, old):
                done["own"].append(rel)
            if hunks:
                places.append((rel, how, hunks))
        if record_out and rel == SOURCES and moved and moved.strip() not in new.decode("utf-8", errors="surrogateescape"):
            new = new.rstrip(b"\r\n") + b"\n" + moved.encode("utf-8", errors="surrogateescape") + b"\n"  # the merge took them with the kit's end
        new, signed = keep_no_sign_off(rel, mine, new)
        if signed:
            no_sign_off.append(rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "wb").write(new)

    # A copied skill is kept as it came, so it's never merged line by line: the update's copy of each changed file goes in
    # whole, or the whole skill stays as this brain has it.
    left, edited = [], []  # (skill, why it was left); files replaced that had this brain's own changes
    gone = {}  # {skill the update took out: what of this brain's went with it, or is left in its folder}
    taken, extra = {}, []  # {source new to the kit: [(skill, whether this brain had its own copy)]}; files the kit's copies don't have
    for name in sorted(copied):
        repo = kit_copied[name]
        files = [(status, rel, dest, mine,
                  fill(blob(base, kit_path), start) if status != "A" else None,
                  fill(blob(target, kit_path), start) if status != "D" else None)
                 for status, rel, dest, mine, kit_path in copied[name]]
        if files and all(status == "D" for status, _, _, _, _, _ in files) and name not in new_skills and (repo is None or repo in dropped):
            what = []
            if any(mine is not None and rel == f"skills/{name}/SKILL.md" and IN_THIS_BRAIN.search(mine) for _, rel, _, mine, _, _ in files):
                what.append("its \"In this brain\" section")
            changed = [rel for _, rel, _, mine, old, _ in files if mine is not None and as_it_came(rel, mine) != as_it_came(rel, old)]
            if changed:
                what.append(f"{counted(len(changed), 'file')} not as the kit gave {'it' if len(changed) == 1 else 'them'}")
            listed_files = {rel for _, rel, _, _, _, _ in files}
            here = os.path.join(ROOT, "skills", name)
            stay = [os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for d, _, names in os.walk(here) for f in names]
            stay = [rel for rel in stay if rel not in listed_files]
            if stay:
                what.append("still in its folder, not the kit's: " + listed(stay))
            if what:
                gone[name] = "; ".join(what)
        if repo in own and repo not in dropped:
            kit_commit = (new_repos.get(repo) or old_repos[repo])[0][:7]
            left.append((name, f"this brain has brought {repo} up to date itself, to commit `{mine_repos[repo][0][:7]}` (the kit's copy is at `{kit_commit}`)"))
            continue
        if repo in new_to_kit:
            taken.setdefault(repo, []).append((name, os.path.isdir(os.path.join(ROOT, "skills", name))))
            kit_files = {rel for status, rel, _, _, _, _ in files if status != "D"}
            for folder, _, names in os.walk(os.path.join(ROOT, "skills", name)):
                for f in names:
                    rel = os.path.relpath(os.path.join(folder, f), ROOT).replace(os.sep, "/")
                    if f != "LESSONS.md" and rel not in kit_files:
                        extra.append(rel)
        if repo is None and name in new_skills and any(mine is not None and as_it_came(rel, mine) not in (as_it_came(rel, old), as_it_came(rel, new))
                                for _, rel, _, mine, old, new in files):
            left.append((name, "its set has no source commit to go by, and this brain's copy isn't the kit's earlier one, so it may be a newer copy this brain brought in"))
            continue
        for status, rel, dest, mine, old, new in files:
            if new is None:
                if mine is not None:
                    remove(dest)
                    done["deleted"].append(rel)
                continue
            if mine is not None and rel == f"skills/{name}/SKILL.md":
                new = with_section(mine, new)
            if mine == new:
                done["same"].append(rel)
                continue
            if mine is None:
                done["added" if status == "A" else "restored"].append(rel)
            else:
                done["replaced"].append(rel)
                if as_it_came(rel, mine) != as_it_came(rel, old) and repo not in new_to_kit:  # this brain's own earlier copy isn't an edit
                    edited.append(rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, "wb").write(new)

    if has_mac():
        mac_parts(base, target, start, done, places)  # the Mac's parts aren't in brain/, so the pass above didn't bring them

    before = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "unknown"
    record(n, "applied")
    came = [f"{repo} (this brain's own copy at `{mine_repos[repo][0][:7]}`, the kit's at `{new_repos[repo][0][:7]}`): "
            + ", ".join(f"`{name}`" + ("" if had else " (new here)") for name, had in skills)
            for repo, skills in sorted(taken.items())]
    report = start_report(n, [(m, found[m][0], found[m][2]) for m in waiting], done, waiting[0] - 1, start, before, places, left, came, gone)
    print(("Update" if len(waiting) == 1 else f"Updates {', '.join(map(str, waiting[:-1]))} and") + f" {n} ({day}): {len(done['added'])} added, {len(done['merged'])} merged, {counted(len(done['both']), 'note')} with both sides kept "
          f"where both changed the same place, {len(done['clashed'])} with the update's lines "
          f"over this brain's, {len(done['kept'])} Obsidian settings kept as this brain had them, {counted(len(done['replaced']), 'copied-skill file')} "
          f"replaced whole, {len(done['restored'])} brought back, {len(done['deleted'])} deleted, {len(done['same'])} already the same.")
    if no_sign_off:
        print("\nThe owner dropped the sign-off, so this brain's \"No sign-off\" line was put back where the update brought the kit's "
              "sign-off line: " + ", ".join(no_sign_off) + ". Nothing to do for it.")
    if done["replaced"]:
        print("\nCopied skills are kept as they came, so the update's copy of each changed file replaced this brain's whole, with no "
              "line-by-line merge. Each one's \"In this brain\" section and LESSONS.md stay.")
        if edited:
            print("These had changes of this brain's own outside that section, which went with the old copy (`git diff HEAD -- <file>` "
                  "shows them; put back only what's the owner's own, in the \"In this brain\" section): " + ", ".join(edited))
    if gone:
        print("\nSkills the update took out where this brain's copy wasn't just the kit's. It may be only a refresh from the skill's "
              "source, or the owner's own: `git log -- skills/<name>` and `git show HEAD:<file>` tell. What's the owner's own goes in a "
              "skill that stays or one of theirs; to keep a skill, `git checkout HEAD -- skills/<name>` and give it a line in a topic list.")
        for name, what in sorted(gone.items()):
            print(f"  - {name}: {what}.")
    if came or (new_to_kit and kept_lines):
        print("\nSources the kit has added since this brain's last update, that this brain had copied itself before. They aren't ones it "
              "brought up to date itself, so they came in like any new copied skill: the kit's copy of each file, with each skill's "
              "\"In this brain\" section put back and its LESSONS.md as it was. Each source's \"From\" line in "
              f"{SOURCES} and its entry in {MAP} are now the kit's, in place of this brain's. Nothing to do for these"
              + (", but what's said below:" if extra or kept_lines else "."))
        for line in came:
            print(f"  - {line}.")
        if extra:
            print("  Files in those skills' folders that the kit's copies don't have, left as they are: the owner's own (keep them), or ones "
                  "the source has dropped since this brain's copy (delete them): " + listed(extra) + ".")
        if kept_lines:
            print(f"  This brain's lines in {SOURCES} for skills from them that the kit doesn't have moved to a heading of their own at the "
                  "end of the file, with no \"From\" line, so the scripts treat them as copied skills with no source commit. Each still needs "
                  "a line in a topic list. If its source has dropped it, ask the owner whether to keep it: " + ", ".join(kept_lines) + ".")
    if left:
        print("\nCopied skills the update changed that were left whole as this brain has them. Nothing to do for these: don't take the "
              "kit's copies back, and `compare` lists them apart.")
        for name, why in left:
            print(f"  - {name}: {why}.")
        if own:
            print(f"  Those sources' \"From\" lines in {SOURCES} and their entries in {MAP} stay this brain's too; "
                  "the weekly tidy-up's `skill_updates.py check` carries them on from there.")
    if places:
        print_places(places)
    if len(waiting) == 1:
        print(f"Report started: {report}\n\nThe update's message, to do now:\n\n{message(head, found, n)}\n\n"
              f"Then fill in the report's sections in italics, and run: python3 skills/brain-spec/brain_update.py finish")
        return
    print(f"Report started: {report}\n\nThe {len(waiting)} updates' messages, oldest first, to do now. Their files are all in already; what's "
          "left is each message's \"What to do beyond the files\", in turn, oldest first. Each was written for a brain that had the ones "
          "before it, so where a later message changes the same thing again, end where the later one says, and skip an earlier step "
          "that a later update undoes (say so in the report). Each message's \"The setup this brain should have afterwards\" is "
          f"superseded by the next one's; update {n}'s is the one to end with.")
    for m in waiting:
        print(f"\n\n========== Update {m}'s message ==========\n\n{message(head, found, m)}")
    print(f"\n\nThen fill in the report's sections in italics, one for each update's steps, and run: "
          f"python3 skills/brain-spec/brain_update.py finish")


SELF = "skills/brain-spec/brain_update.py"  # this script, as a brain has it


def up_to_date(target, start):
    """Bring this script to the update's copy before it merges anything, and run that copy with the same arguments in
    its place: a fix to how `apply` merges then protects the go that brings it, not only the next one. Once per go."""
    if os.environ.get("BRAIN_UPDATE_TAKEN") == "1":
        return
    data = blob(target, "brain/" + SELF)
    here = os.path.join(ROOT, SELF)
    mine = open(here, "rb").read() if os.path.isfile(here) else None
    if data is None or mine is None or fill(data, start).replace(b"\r\n", b"\n") == mine.replace(b"\r\n", b"\n"):
        return
    with open(here, "wb") as f:
        f.write(fill(data, start))
    print("brain_update: took the update's copy of this script first, and ran it for the rest of this go.", flush=True)
    r = subprocess.run([sys.executable, here, *sys.argv[1:]], env={**os.environ, "BRAIN_UPDATE_TAKEN": "1"})
    sys.exit(r.returncode)


def has_mac():
    """Whether this brain has the Mac's parts, which the Mac installer adds to a brain: its skill is the sign."""
    return os.path.isfile(os.path.join(ROOT, "skills", "my-mac", "SKILL.md"))


def mac_parts(base, target, start, done, places):
    """Bring the kit's changes to the Mac's parts between two commits into a brain that has them. They live in the kit's
    install/mac-brain/, not brain/ (which is made for a Windows PC), so a brain with no Mac never gets them. Each
    changed file goes in as brain/'s do: a three-way merge, the update's lines over this brain's where both changed
    the same place, both sides listed in places. A part that brain/ has taken in is left to brain/'s own change."""
    for line in git("diff", "--name-status", "--no-renames", base, target, "--", MAC_PARTS).splitlines():
        status, kit_path = line.split("\t", 1)
        if blob(target, "brain/" + kit_path[len(MAC_PARTS):]) is not None:
            continue
        rel = fill(kit_path[len(MAC_PARTS):].encode(), start).decode()
        dest = os.path.join(ROOT, rel)
        mine = open(dest, "rb").read() if os.path.isfile(dest) else None
        if status == "D":
            if mine is not None:
                remove(dest)
                done["deleted"].append(rel)
            continue
        theirs = fill(blob(target, kit_path), start)
        old = fill(blob(base, kit_path), start) if status == "M" else None
        if mine is not None and mine.replace(b"\r\n", b"\n") == theirs.replace(b"\r\n", b"\n"):
            done["same"].append(rel)
            continue
        if mine is None:
            new = theirs
            done["added" if status == "A" else "restored"].append(rel)
        elif old is None or b"\0" in theirs or b"\0" in mine:
            new = theirs
            done["clashed"].append(rel)
            places.append((rel, "whole", []))
        else:
            how = "both" if rel.endswith(".md") else "theirs"  # in a note, a clash keeps both sides, as in brain/'s
            new, hunks = merge3(mine, old, theirs, keep=how)
            if new == mine and not hunks:
                done["same"].append(rel)
                continue
            done.setdefault({"both": "both", "theirs": "clashed"}[how] if hunks else "merged", []).append(rel)
            if not hunks and changed_here(mine, old):
                done.setdefault("own", []).append(rel)
            if hunks:
                places.append((rel, how, hunks))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "wb").write(new)
        if git("ls-tree", target, "--", kit_path).startswith("100755"):  # a script the Mac runs keeps its run bit
            os.chmod(dest, os.stat(dest).st_mode | 0o111)
            subprocess.run(["git", "-C", ROOT, "update-index", "--add", "--chmod=+x", "--", rel], capture_output=True)
    mac_lines()


MAC_LINE = "- [my-mac]("  # the Mac installer's line for the my-mac skill, in the skills list and the-brain topic list


def mac_lines():
    """Put back a my-mac line that this go's merge of brain/ dropped. The Mac installer puts the line right under the
    my-pc line in the skills list and a topic list, where brain/ has no line, so an update that changes the my-pc
    line, or adds one under it, clashes with it there; the update's side wins a clash and has no my-mac line, so
    the line went (on two Mac brains' updates). It comes back from the brain's last commit, in the brain's own
    words, under the my-pc line again (or the line it was under), and the agent is told. A my-mac line the merge kept but
    moved away from the my-pc line (it stayed under the line the update put in where its neighbour was) goes back under
    it, where the brain's last commit had it there."""
    back, lost, moved = [], [], []
    files = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "--name-only", "HEAD", "--", "skills/README.md", "skills/lists/"],
                           capture_output=True, text=True).stdout.split()
    for rel in files:
        if not rel.endswith(".md"):
            continue
        r = subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{rel}"], capture_output=True)
        before = r.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n").split("\n") if r.returncode == 0 else []
        had = [i for i, line in enumerate(before) if line.startswith(MAC_LINE)]
        path = os.path.join(ROOT, rel)
        if not had or not os.path.isfile(path):
            continue
        text = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in text else "\n"
        lines = text.split(nl)
        now = [j for j, line in enumerate(lines) if line.startswith(MAC_LINE)]
        if now:
            pc = [j for j, line in enumerate(lines) if line.startswith("- [my-pc](")]
            if had[0] and before[had[0] - 1].startswith("- [my-pc](") and pc and now[0] != pc[0] + 1:
                line = lines.pop(now[0])
                pc = next(j for j, line in enumerate(lines) if line.startswith("- [my-pc]("))
                lines.insert(pc + 1, line)
                open(path, "w", encoding="utf-8", newline="").write(nl.join(lines))
                moved.append(rel)
            continue
        i = had[0]
        above = before[i - 1] if i else None
        at = next((j for j, line in enumerate(lines) if line.startswith("- [my-pc](")), None)
        if at is None and above:
            at = next((j for j, line in enumerate(lines) if line == above), None)
        if at is None:
            lost.append(rel)
            continue
        lines.insert(at + 1, before[i])
        open(path, "w", encoding="utf-8", newline="").write(nl.join(lines))
        back.append(rel)
    if moved:
        print("\nThe my-mac line, which the merge had kept but moved away from the my-pc line, is back right under it in: "
              + ", ".join(moved) + ". Nothing to do for it.")
    if back:
        print("\nThe my-mac line, which the merge dropped where the update changed the line beside it, is back under the "
              "my-pc line in: " + ", ".join(back) + ". Nothing to do for it, unless the update's message gives it new words.")
    if lost:
        print("\nThe merge dropped the my-mac line in " + ", ".join(lost) + ", and there's no my-pc line to put it under: "
              "put it back by hand from `git show HEAD:<file>`, under \"The brain's own\".")


def do_mac_parts(args):
    """The Mac's parts from one update to the one this brain is on now. `apply` does this itself in a brain whose copy
    of this script has it; this is for the go that brought the script in, whose apply an older copy ran."""
    if not has_mac():
        sys.exit("brain_update: this brain has no Mac parts (no skills/my-mac/SKILL.md), so there's nothing to bring.")
    head = fetch()
    found = updates(head)
    on = current(found)
    if args.since not in found or on not in found or args.since >= on:
        sys.exit(f"brain_update: --from takes the update this brain was on before its last go, a number below {on}, the one it's on now.")
    done = {k: [] for k in ("added", "merged", "both", "clashed", "restored", "deleted", "same")}
    places = []
    mac_parts(found[args.since][1], found[on][1], kit_start(), done, places)
    print(f"The Mac's parts, from update {args.since} to {on}: " + ", ".join(
        f"{len(done[k])} {label}" for k, label in (("added", "added"), ("merged", "merged"), ("both", "with both sides kept"),
                                                  ("clashed", "with the update's lines over this brain's"), ("restored", "brought back"), ("deleted", "deleted"), ("same", "already the same"))) + ".")
    for k, label in (("added", "Added"), ("merged", "Merged"), ("both", "Both sides kept, to tidy"), ("clashed", "The update's lines over this brain's"), ("restored", "Brought back"), ("deleted", "Deleted")):
        if done[k]:
            print(f"  {label}: " + ", ".join(done[k]))
    if places:
        print_places(places)
    print("\nSay in the update's report which of these changed, and what of the owner's own you put back.")


def print_places(places):
    """Both sides of each place where this brain and the update changed the same lines."""
    if any(how == "both" for _, how, _ in places):
        print("\nNotes where this brain and the update changed the same lines. Nothing of this brain's was dropped: each place has\n"
              "the update's lines, then this brain's own lines from there (those the kit's copies don't have), so the note may read\n"
              "twice or out of place. Tidy each one: the owner's rows back in their table or section, under the update's lines,\n"
              "and this brain's own old wording of a kit line taken out where the update's says it now. To tidy:\n  "
              + "\n  ".join(sorted({rel for rel, how, _ in places if how == "both"})))
    if any(how != "both" for _, how, _ in places):
        print("\nWhere this brain and the update changed the same lines. Git takes the whole clashing stretch, so read each one.\n"
              "If this brain's side is the owner's own (their notes, a skill or list they added, their PC's folders, a line\n"
              "about their own setup), put it back beside the update's lines. If it's this brain's own earlier fix or\n"
              "workaround for a kit part, leave it out: the kit's version is the one to keep (the brain spec's \"Brain updates\"\n"
              "says why).")
    print("Say in the report what you kept, tidied or let go at each place, without the owner's own words.")
    for rel, how, found in places:
        if how == "whole":
            print(f"\n{rel}: no earlier kit version to merge against, or not a text file, so "
                  + ("this brain's copy was kept." if owner_setting(rel) else "the update's copy replaced this brain's.")
                  + f" git diff HEAD -- {rel} shows the difference.")
            continue
        for i, (ours, theirs) in enumerate(found, 1):
            print(f"\n{rel}, place {i} of {len(found)}"
                  + {"ours": ": this brain's lines were kept, since the owner sets these in Obsidian.",
                     "both": ": both sides kept, the update's lines then this brain's own."}.get(how, ":"))
            print("  This brain had:\n" + show(ours))
            print(("  The update put in:\n" if how == "theirs" else "  The update had:\n") + show(theirs))


def do_skip(_args):
    """Updates go in together, and a "no" is "not now", so there's nothing to record."""
    print("Nothing to record: a \"no\" is \"not now\". The waiting updates come up again at the next day's first session, "
          "and the owner's next go brings in everything sent by then (brain_update.py apply). Say so to the owner in a line.")


def record(n, how):
    """Say in this brain's brain-updates note which update it has."""
    readme = os.path.join(ROOT, FOLDER, "README.md")
    if not os.path.isfile(readme):
        os.makedirs(os.path.dirname(readme), exist_ok=True)
        open(readme, "w", encoding="utf-8", newline="\n").write(
            '---\nabout: "Brain updates from AnIdeaLab: which one this brain has, and a report of each."\n'
            f"tags: [the-brain]\nupdated: {date.today().day} {date.today():%b %Y}\n---\n# Brain updates\n")
    text = open(readme, encoding="utf-8").read()
    today = f"{date.today().day} {date.today():%b %Y}"
    m = ON.search(text)
    has = int(m.group(1).split()[0]) if m and m.group(1)[:1].isdigit() else None
    if has is None or n >= has:
        line = f"**On kit update:** {n} ({how} {today})"
        text = ON.sub(lambda _: line, text, count=1) if m else text.rstrip() + f"\n\n{line}\n"
    text = re.sub(r"(?m)^updated: .*$", f"updated: {today}", text, count=1)  # the card's date: the note changed today
    # Updates go in together, so an applied one brings every skipped one in with it: the line goes.
    text = re.sub(r"\n*\*\*Skipped:\*\* [^\n]*", "", text, count=1)
    open(readme, "w", encoding="utf-8", newline="\n").write(text)


SECTIONS = [  # what the agent must say in every report, and the line that stands in until it does
    ("The owner's answer", "*Did the owner say go after hearing the summary, or ask for it some other way? Their words, if they said more.*"),
    ("The message's steps", "*Each step in the message's \"What to do beyond the files\", and what you did for it.*"),
    ("Clashes", "*For each clash listed above: what this brain's side had and what the update's had, in a few words, and what you kept, put back or let go, and why. \"None\" if there were none.*"),
    ("What broke or puzzled you", "*Errors with their exact text, checks that failed and how you fixed them, and anything in the update that was unclear or seemed wrong. \"Nothing\" if nothing did.*"),
    ("Code you changed", "*Any file you changed beyond what the script did, and why. \"None\" if none.*"),
    ("How big a job", "*Quick, small, medium or big, and roughly how long it took.*"),
]
OLD_PLACEHOLDER = re.compile(r"^\*The agent that applied it fills this in[^\n]*\*$", re.M)  # reports started before update 2
KIT_PATHS = ("skills/", ".github/", ".obsidian/", "CLAUDE.md", "README.md", f"{FOLDER}/")  # problems here aren't the owner's notes


STEPS = '*Each step in update {}\'s "What to do beyond the files", and what you did for it.*'  # one per update, when several go in together
STEPS_LEFT = re.compile(r"^\*Each step in update (\d+)'s \"What to do beyond the files\", and what you did for it\.\*$", re.M)


def changed_here(mine, old):
    """Whether this brain had changed a file from the kit's earlier copy, whatever its line endings."""
    return old is not None and mine.replace(b"\r\n", b"\n") != old.replace(b"\r\n", b"\n")


def listed(paths, limit=40):
    """Files named in a list, at most `limit` of them, then how many more: a report stays a few KB however much an update brings."""
    return ", ".join(f"`{p}`" for p in paths[:limit]) + (f" and {len(paths) - limit} more" if len(paths) > limit else "")


def start_report(n, jumped, done, on, start, before, places, left=(), came=(), gone={}):
    """The report of one go: n is the newest update, jumped is (number, message's path, day sent) for each update it brought in."""
    today = f"{date.today().day} {date.today():%b %Y}"
    def sent(day):
        d = date.fromisoformat(day)
        return f"{d.day} {d:%b %Y}"
    link = lambda m, path: f"[update {m}](https://github.com/{GITHUB_REPO}/blob/main/{path})"
    if len(jumped) == 1:
        _, path, day = jumped[0]
        what = (f"Applied {today}, after update {on}. The update was sent on {sent(day)} ([its message](https://github.com/{GITHUB_REPO}/blob/main/{path})). ")
        title = f"How brain update {n} from AnIdeaLab went in this brain"
    else:
        numbers = [m for m, _, _ in jumped]
        what = (f"Applied {today}, after update {on}: updates {', '.join(map(str, numbers[:-1]))} and {n} together, in one go. Their messages: "
                + "; ".join(f"{link(m, path)}, sent {sent(day)}" for m, path, day in jumped) + ". ")
        title = f"How brain updates {numbers[0]} to {n} from AnIdeaLab went in this brain, together"
    lines = ["---",
             f'about: "{title}: what went in, what clashed, what broke. Sent to AnIdeaLab\'s inbox."',
             "tags: [the-brain]", f"updated: {today}", "---",
             f"# Brain update {n}: how it went", "",
             what + f"This brain was started from the kit of {start.day} {start:%b %Y}, and was at commit `{before}` before the update.", "",
             "## What the script did",
             f"{counted(sum(len(v) for k, v in done.items() if k not in ('same', 'own')), 'file')} changed: " + ", ".join(
                 (counted(len(done[k]), thing) if thing else str(len(done[k]))) + " " + label
                 for k, thing, label in (("added", "", "added"), ("merged", "", "merged"), ("both", "note", "with both sides kept"),
                                         ("clashed", "", "with the update's lines over this brain's"),
                                         ("kept", "", "Obsidian settings kept as the owner had them"),
                                         ("replaced", "copied-skill file", "replaced whole"), ("restored", "", "brought back"), ("deleted", "", "deleted"))
                 if done.get(k)) + f"; {len(done['same'])} already the same.", ""]
    names = {"added": "New files", "merged": "Merged with this brain's own changes",
             "both": "Notes where both changed the same place, with the update's lines and then this brain's own kept, for the agent to tidy",
             "clashed": "The update's lines over this brain's, where both changed the same place",
             "kept": "This brain's Obsidian settings kept over the update's, where both changed the same place",
             "replaced": "Copied skills' files replaced whole with the update's copies (never merged line by line)",
             "restored": "Brought back (the update changed them, and this brain had deleted them)", "deleted": "Deleted"}
    for key, label in names.items():
        files = done.get(key, [])
        if key == "merged":  # only the ones this brain had changed itself go under "its own changes"
            own = set(done.get("own", ()))
            plain = [p for p in files if p not in own]
            if plain:
                lines.append(f"- **Brought up to date (this brain hadn't changed them), {len(plain)}:** " + listed(plain))
            files = [p for p in files if p in own]
        if files:
            lines.append(f"- **{label}, {len(files)}:** " + listed(files))
    if not any(done.get(k) for k in names):
        lines.append("- Nothing: every file was already the same.")
    if left:
        lines.append("- **Copied skills the update changed, left whole as this brain has them:** " + "; ".join(f"`{name}` ({why})" for name, why in left))
    if gone:
        lines.append("- **Skills the update took out where this brain's copy wasn't just the kit's:** "
                     + "; ".join(f"`{name}` ({what})" for name, what in sorted(gone.items())))
    if came:
        lines.append("- **Sources new to the kit that this brain had copied itself, now the kit's copies (with each skill's \"In this brain\" "
                     "section and LESSONS.md kept):** " + "; ".join(came))
    if places:
        lines += ["", "Where both changed the same lines (how many lines each side had there; what each said is in the section below, in the agent's words):"]
        for rel, how, hunks in places:
            if how == "whole":
                lines.append(f"- `{rel}`: the whole file, " + ("this brain's kept" if owner_setting(rel) else "the update's put in") + " (no earlier kit version to merge against, or not text)")
            else:
                sizes = "; ".join(f"{len(ours)} of this brain's against {len(theirs)} of the update's" for ours, theirs in hunks)
                lines.append(f"- `{rel}`: {len(hunks)} place{'s' if len(hunks) > 1 else ''} ({sizes}), " + {"ours": "this brain's lines kept", "both": "both kept, to tidy"}.get(how, "the update's lines put in"))
    for title, placeholder in SECTIONS:
        if title == "The message's steps" and len(jumped) > 1:
            lines += ["", f"## {title}", "Each update's, oldest first."]
            for m, _, _ in jumped:
                lines += ["", f"### Update {m}", STEPS.format(m)]
            continue
        lines += ["", f"## {title}", placeholder]
    lines.append("")
    report = f"{FOLDER}/{n:04d}-report.md"  # with / on Windows too, as the agent reads it
    open(os.path.join(ROOT, report), "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    return report


def do_finish(args):
    """After the messages are done: make sure every section is filled in, run the checks, and add them to the report."""
    n = args.number
    if n is None:  # the update this brain is on, which apply recorded
        readme = os.path.join(ROOT, FOLDER, "README.md")
        m = ON.search(open(readme, encoding="utf-8").read()) if os.path.isfile(readme) else None
        if not (m and m.group(1)[:1].isdigit()):
            sys.exit("brain_update: this brain has no update applied yet, so there's no report to finish. Apply first: brain_update.py apply.")
        n = int(m.group(1).split()[0])
    rel = f"{FOLDER}/{n:04d}-report.md"  # with / on Windows too
    report = os.path.join(ROOT, rel)
    if not os.path.isfile(report):
        sys.exit(f"brain_update: there's no {rel}. Apply the updates first: brain_update.py apply.")
    text = open(report, encoding="utf-8").read()
    # A report started by an older copy of this script: drop its single empty section, add the ones it lacks.
    text = re.sub(r"(?ms)^## How it went\n+" + OLD_PLACEHOLDER.pattern[1:-1] + r"\n*(?=^## |\Z)", "", text)
    text = re.sub(r"(?ms)^## (?:Checks|Compared with the kit)\b.*?(?=^## |\Z)", "", text).rstrip() + "\n"
    for title, placeholder in SECTIONS:
        if not re.search(r"(?m)^## " + re.escape(title) + r"\s*$", text):
            text += f"\n## {title}\n{placeholder}\n"
    open(report, "w", encoding="utf-8", newline="\n").write(text)
    empty = ([title for title, placeholder in SECTIONS if placeholder in text] + (["How it went"] if OLD_PLACEHOLDER.search(text) else [])
             + [f"The message's steps for update {m}" for m in STEPS_LEFT.findall(text)])
    if empty:
        sys.exit(f"brain_update: {rel} still needs these sections filled in: " + "; ".join(empty) +
                 ". Replace each line in italics with what happened, then run this again.")
    checks = []
    for script, cmd in (("library.py build", ["library.py", "build"]), ("library.py check", ["library.py", "check"]),
                        ("check_links.py", ["check_links.py"]), ("test_library.py", ["test_library.py"])):
        r = subprocess.run([sys.executable, os.path.join(HERE, cmd[0]), *cmd[1:]], cwd=ROOT, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        if script == "test_library.py":
            summary = [l for l in out if l.startswith(("Ran ", "OK", "FAILED"))]
            checks.append(f"- **{script}:** " + (" ".join(summary) or f"exit {r.returncode}"))
            continue
        first = out[0] if out else f"exit {r.returncode}"
        detail = [l[2:] for l in out[1:] if re.match(r"^  \S", l)]  # a problem line; the link check's size list is indented further
        mine = [l for l in detail if re.sub(r"^[a-z ]+: ", "", l).startswith(KIT_PATHS)]
        line = f"- **{script}:** {first}"
        if script != "library.py build":
            if mine:
                line += " " + "; ".join(f"`{l}`" for l in mine[:15])
            others = len(detail) - len(mine)
            if others:  # said so it can't read as more problems than the counts in the first line
                line += (f" (and {others} more in the owner's own notes, not listed)" if mine else
                         " (that one is in the owner's own notes, not listed)" if others == 1 else
                         f" (all {others} are in the owner's own notes, not listed)")
        checks.append(line)
    diff = subprocess.run(["git", "-C", ROOT, "diff", "--shortstat", "HEAD"], capture_output=True, text=True).stdout.strip()
    today = f"{date.today().day} {date.today():%b %Y}"
    text = text.rstrip() + f"\n\n## Checks\nRun by `brain_update.py finish` on {today}, before committing" + (f" ({diff})" if diff else "") + ":\n" + "\n".join(checks) + "\n"
    try:  # this brain against the kit's brain at this update, in counts and the kit's file names
        shown, compared = compare(n)
    except (SystemExit, subprocess.SubprocessError, OSError) as e:
        shown, compared = [], [f"Couldn't compare with the kit: {e}"]
    text += "\n## Compared with the kit\n" + "\n".join(compared) + "\n"
    text = re.sub(r"(?m)^updated: .*$", f"updated: {today}", text, count=1)
    open(report, "w", encoding="utf-8", newline="\n").write(text)
    print(f"Report finished: {rel}\n" + "\n".join(checks) + "\n\n" + "\n".join(shown) +
          f"\n\nIf a check or the comparison found a problem in the brain's files, fix it and run this again. Then commit everything as one commit, "
          f"\"Brain update {n} from AnIdeaLab: <what>\", and push: that sends the report.")


# What `compare` holds this brain to. The owner fills these in, so only their shape is checked.
FILLED = ("CLAUDE.md", "README.md", "skills/README.md", "skills/lists/", "knowledge/")
# The owner's settings, and the copied skills' map, which skill_updates.py rewrites when they add skills: counted, not held to the kit.
SETTINGS = (".obsidian/", ".gitignore", "skills/sources/upstream.json")
IN_THIS_BRAIN = re.compile(rb"(?m)^#+ In this brain")  # the section a brain adds at the end of a skill the kit gave it, for its own fixes
LESSONS_LINK = re.compile(rb"(?m)^Lessons from using this skill in (?:the|this) brain: \[LESSONS\.md\]\(LESSONS\.md\)\.?[ \t]*\n")  # the line the brain spec gave until update 21, when lessons went in that file
SKILL_LINK = re.compile(r"\]\(\.\./([a-z0-9-]+)/SKILL\.md\)")
LEAD_LINK = re.compile(r"\s*- \[[^\]]*\]\(\.\./([a-z0-9-]+)/SKILL\.md\)")  # a list's line that starts with a skill's link: that skill's own line
SOURCE_LINE = re.compile(r"From \[[^\]]+\]\(https://github\.com/[^)\s]+\), commit `[0-9a-f]{7,40}`")
INDEX_MARKS = ("<!-" + "- index:start -->", "<!-" + "- index:end -->")
INDEX_PART = re.compile("(?s)(?<=" + re.escape(INDEX_MARKS[0]) + ").*?(?=" + re.escape(INDEX_MARKS[1]) + ")")  # a shelf's index: library.py build writes it
SOURCES = "skills/lists/sources.md"  # the record of copied skills: a "From" line with the commit for each source, and its skills
MAP = "skills/sources/upstream.json"  # where each copied skill sits in its source, which skill_updates.py writes
FROM_LINE = re.compile(r"From \[[^\]]+\]\(https://github\.com/([\w.-]+/[\w.-]+?)/?\), commit `([0-9a-f]{7,40})`[^\r\n]*")
ON_LINE = re.compile(r"(?m)^\*\*On kit update:\*\*[^\r\n]*")


def read_sources(text):
    """The record of copied skills, read: ({copied skill: its source's repo, or None where its set has no commit},
    {repo: (the commit this copy is at, its whole "From" line)})."""
    skills, repos, repo = {}, {}, None
    for line in re.sub(r"(?s)```.*?```", "", text).splitlines():
        m = FROM_LINE.search(line)
        if re.match(r"^#{1,6} ", line):
            repo = None
        elif m:
            repo = m.group(1)
            repos[repo] = (m.group(2), m.group(0))
        elif line.lstrip().startswith("- "):
            for name in SKILL_LINK.findall(line):
                skills[name] = repo
    return skills, repos


def own_commits(mine, *kit):
    """The sources this brain has brought up to date itself (skill_updates.py update moves a source's commit on in
    sources.md): {repo: this brain's "From" line} for each source the kit has too, at a commit that isn't this brain's.
    `mine` and each of `kit` are a sources.md's {repo: (commit, line)}; commits are written at different lengths."""
    same = lambda a, b: a.startswith(b) or b.startswith(a)
    return {repo: line for repo, (commit, line) in mine.items()
            if any(repo in k for k in kit) and not any(same(commit, k[repo][0]) for k in kit if repo in k)}


def with_own(rel, mine, data, own):
    """A kit copy of a file with the parts that are this brain's whatever an update says put into it, so a merge finds
    nothing changed there and they stay: a shelf's index, which library.py build writes from this brain's notes; the
    "On kit update" line of the brain-updates note, which this script writes; and, for each source this brain has
    brought up to date itself, its "From" line in sources.md and its entry in the copied skills' map."""
    if data is None or mine is None or b"\0" in data or b"\0" in mine or not rel.endswith((".md", ".json")):
        return data
    text, was = data.decode("utf-8", errors="surrogateescape"), mine.decode("utf-8", errors="surrogateescape")
    if rel.endswith(".md"):
        index = INDEX_PART.search(was)
        if index:
            text = INDEX_PART.sub(lambda _: index.group(0), text, count=1)
        line = ON_LINE.search(was) if rel == f"{FOLDER}/README.md" else None
        if line:
            text = ON_LINE.sub(lambda _: line.group(0), text, count=1)
        if rel == SOURCES and own:
            text = FROM_LINE.sub(lambda m: own.get(m.group(1), m.group(0)), text)
    elif rel == MAP and own:
        try:
            was = json.loads(was)
            kept = {s.get("repo"): s for s in was["sources"]}
            now = json.loads(text)
            now["made"] = was.get("made", now.get("made"))  # this brain made its map again when it brought them up to date
            now["sources"] = [kept.get(s.get("repo"), s) if s.get("repo") in own else s for s in now["sources"]]
            text = json.dumps(now, indent=1) + "\n"  # as skill_updates.py map writes it
        except (ValueError, KeyError, TypeError, AttributeError):
            pass
    return text.encode("utf-8", errors="surrogateescape")


def without_own_record(rel, mine, repos, kit_skills):
    """This brain's sources.md or copied skills' map with its own record of `repos` taken out, so a merge puts the kit's
    record of them in alone: these are sources the kit has added since this brain's last update, that this brain had copied
    itself. In sources.md, each one's section goes (its heading, "From" line and skill lines); lines for skills the kit's copy
    doesn't have stay, moved to the end of the file under a heading of their own with no "From" line, so the scripts treat
    them as copied skills with no source commit. In the map, each one's entry goes. Returns (the file, the skills kept, the
    lines moved, to put back if the merge takes them out where the kit changed the end of the file too)."""
    text = mine.decode("utf-8", errors="surrogateescape")
    if rel == MAP:
        try:
            data = json.loads(text)
            data["sources"] = [s for s in data["sources"] if s.get("repo") not in repos]
            return (json.dumps(data, indent=1) + "\n").encode("utf-8", errors="surrogateescape"), [], ""
        except (ValueError, KeyError, TypeError, AttributeError):
            return mine, [], ""
    sections, kept = [[]], []
    for line in text.splitlines(keepends=True):
        if re.match(r"^#{1,6} ", line):
            sections.append([])
        sections[-1].append(line)
    out, moved = [], []
    for section in sections:
        theirs = [m for line in section for m in FROM_LINE.finditer(line) if m.group(1) in repos]
        if not theirs or not section or not re.match(r"^#{1,6} ", section[0]):
            out += section  # before the first heading, the page's own opening stays
            continue
        left = [line.rstrip("\r\n") for line in section if line.lstrip().startswith("- ") and SKILL_LINK.findall(line)
                and not set(SKILL_LINK.findall(line)) <= kit_skills]
        if left:
            repo, commit = theirs[0].group(1), theirs[0].group(2)[:7]
            moved += ["", f"## {repo}: skills of this brain's own earlier copy", "",
                      f"This brain copied these from {repo} itself, at commit `{commit}`, before the kit had that source. The kit's copy "
                      "doesn't have them, so they stay as this brain has them, with no source commit.", ""] + left
            kept += [name for line in left for name in SKILL_LINK.findall(line)]
    text, moved = "".join(out), "\n".join(moved)
    if moved:
        text = text.rstrip("\r\n") + "\n" + moved + "\n"
    return text.encode("utf-8", errors="surrogateescape"), kept, moved


def as_it_came(rel, data):
    """A copied skill's file without what a brain adds to one: the "In this brain" section at the end of its SKILL.md,
    the line linking its LESSONS.md, and its own line endings. None for no file."""
    if data is None:
        return None
    data = data.replace(b"\r\n", b"\n")
    if rel.count("/") == 2 and rel.endswith("/SKILL.md"):
        data = re.sub(rb"\n{3,}", b"\n\n", LESSONS_LINK.sub(b"", IN_THIS_BRAIN.split(data)[0]))
    return data.rstrip()


def with_section(mine, new):
    """The kit's copy of a copied skill's SKILL.md with this brain's "In this brain" section put back
    at the end: skill_updates.py update keeps it too."""
    m = IN_THIS_BRAIN.search(mine)
    if not m or IN_THIS_BRAIN.search(new):
        return new
    return new.rstrip() + b"\n\n" + mine[m.start():]


OWNER_PART = re.compile(rb"(?m)^## The owner(?:'|\xe2\x80\x99)s own[ \t]*\r?$")  # the core's last section, the owner's own rules


def owner_part(mine):
    """The core without its "## The owner's own" section, and the section (to the next "## " heading or the end), so
    `apply` merges the kit's lines without it and puts it back whole at the end, as the brain spec says it goes."""
    m = OWNER_PART.search(mine)
    if not m:
        return mine, b""
    after = re.compile(rb"(?m)^## ").search(mine, m.end())
    end = after.start() if after else len(mine)
    section = mine[m.start():end]
    if b"\r\n" in section and b"\r\n" not in mine[:m.start()]:
        section = section.replace(b"\r\n", b"\n")
    return mine[:m.start()] + mine[end:], section


GIT_LISTS = (".gitattributes", ".gitignore")  # the brain's root lists of patterns for git, where the owner may add their own lines
CLAUDE_SETTINGS = ".claude/settings.json"  # Claude Code's settings: the kit's keys, and any the owner added (an env line, permissions, hooks)


def merge_settings(mine, base, theirs):
    """A settings file merged key by key: the update's keys and values go in, and this brain's own entries stay beside
    them (a key, a list item or a hook the kit's copies don't have, a value the owner changed where the update didn't).
    A key or item the kit had before and has taken out goes. None if a copy isn't JSON, for the line merge instead."""
    try:
        m, b, t = (json.loads(x.decode("utf-8-sig")) for x in (mine, base, theirs))
    except (ValueError, UnicodeDecodeError, AttributeError):
        return None

    def group(item):  # a hook group is the same one whatever its hooks, by its matcher
        return ("hooks", item.get("matcher")) if isinstance(item, dict) and isinstance(item.get("hooks"), list) else None

    def merge(m, b, t):
        if isinstance(m, dict) and isinstance(t, dict):
            b = b if isinstance(b, dict) else {}
            out = {k: merge(m[k], b.get(k), v) if k in m else v for k, v in t.items()}
            out.update((k, v) for k, v in m.items() if k not in t and k not in b)
            return out
        if isinstance(m, list) and isinstance(t, list):
            b = b if isinstance(b, list) else []
            out, paired = [], []
            for v in t:
                pair = [x for x in m if group(v) and group(x) == group(v) and not any(x is p for p in paired)]
                was = [x for x in b if group(v) and group(x) == group(v)]
                if pair:
                    paired.append(pair[0])
                out.append(merge(pair[0], was[0] if was else None, v) if pair else v)
            return out + [x for x in m if x not in t and x not in b and not any(x is p for p in paired)]
        return m if t == b else t

    text = json.dumps(merge(m, b, t), indent=2, ensure_ascii=False) + "\n"
    return text.encode("utf-8")


def kind(rel):
    """Which of compare's three kinds a kit file is: filled in by the owner, the owner's settings, or the kit's own."""
    if rel in FILLED or rel.startswith(tuple(p for p in FILLED if p.endswith("/"))):
        return "filled"
    # The brain graph's own files are the kit's, but its data.json is the owner's setting, as apply keeps it.
    if owner_setting(rel) or ((rel.startswith(SETTINGS) or rel in SETTINGS) and not rel.startswith(".obsidian/plugins/brain-graph/")):
        return "settings"
    return "kit"


def kit_tree(commit, start):
    """{this brain's path: blob id} for every file in the kit's brain/ at a commit, with the start date filled into names.
    In a brain with a Mac, the Mac's parts too, which the kit keeps in install/mac-brain/: the brain is held to them as
    to the rest, and brain/'s copy is the one that counts where it has the same file."""
    out = {}
    for prefix in ("brain/", MAC_PARTS) if has_mac() else ("brain/",):
        for entry in git("ls-tree", "-r", "-z", commit, "--", prefix).split("\0"):
            if entry:
                meta, path = entry.split("\t", 1)
                out.setdefault(fill(path[len(prefix):].encode(), start).decode(), meta.split()[2])
    return out


def brain_files():
    """This brain's files: tracked ones, and new ones git doesn't ignore."""
    out = subprocess.run(["git", "-C", ROOT, "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True).stdout
    return sorted({p for p in out.decode("utf-8", errors="replace").split("\0") if p and os.path.isfile(os.path.join(ROOT, p))})


def hashes(paths):
    """{path: the blob id git would give this brain's copy}, with its line-ending rules applied."""
    paths = [p for p in paths if "\n" not in p]
    r = subprocess.run(["git", "-C", ROOT, "hash-object", "--stdin-paths"], input="\n".join(paths) + "\n",
                       capture_output=True, text=True, cwd=ROOT)
    return dict(zip(paths, r.stdout.split())) if r.returncode == 0 else {}


def blobs(oids, lazy=True):
    """The kit's files by blob id, the ones the cache hasn't got fetched in one request (the partial clone has only names
    until asked). One that still didn't come is None, or with lazy, asked for on its own, as git does by itself."""
    out = read_blobs(oids)
    missing = [oid for oid, data in out.items() if data is None]
    if missing:
        subprocess.run(["git", "-C", CACHE, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags", "--no-write-fetch-head",
                        "--recurse-submodules=no", "--filter=blob:none", "--stdin", "origin"], input=("\n".join(missing) + "\n").encode(), capture_output=True)
        out.update(read_blobs(missing, lazy))
    return out


def read_blobs(oids, lazy=False):
    """{blob id: its bytes, or None where the cache hasn't it}, read in one git process. Without lazy, git is told not to
    fetch a missing one itself (git 2.45 on; an older git still does, one at a time)."""
    oids = sorted(set(oids))
    if not oids:
        return {}
    env = None if lazy else {**os.environ, "GIT_NO_LAZY_FETCH": "1"}
    data = subprocess.run(["git", "-C", CACHE, "cat-file", "--batch"], input=("\n".join(oids) + "\n").encode(),
                          capture_output=True, env=env).stdout
    out, at = {}, 0
    for oid in oids:  # git answers in the order asked: "<id> blob <size>", the bytes and a newline, or "<id> missing"
        end = data.find(b"\n", at)
        head = data[at:end].split() if end >= 0 else []
        at = end + 1 if end >= 0 else len(data)
        out[oid] = None
        if len(head) == 3 and head[2].isdigit():
            size = int(head[2])
            if head[1] == b"blob" and head[0].decode() == oid:
                out[oid] = data[at:at + size]
            at += size + 1
    return out


def headings(text):
    return [line.lstrip("#").strip() for line in text.splitlines() if re.match(r"^#{1,6} ", line)]


def topic_lines(text, own_lines=()):
    """(skill, the heading its line sits under) for each skill a list's lines name; a link in its prose isn't a line.
    A skill with a line of its own (one that starts with its link), in this list or any in `own_lines`' lists, is placed
    by that line alone: its link in another skill's line ("beside [x]"), here or in another list, is a mention, and
    once put it in two topic lists. A skill with none is placed by the lines that name it among others."""
    lead, named, heading = [], [], None
    for line in re.sub(r"(?s)```.*?```", "", text).splitlines():
        if re.match(r"^#{1,6} ", line):
            heading = line.lstrip("#").strip()
        elif line.lstrip().startswith("- "):
            first = LEAD_LINK.match(line)
            if first:
                lead.append((first.group(1), heading))
            named += [(name, heading) for name in SKILL_LINK.findall(line[first.end():] if first else line)]
    own_line = {name for name, _ in lead} | set(own_lines)
    return lead + [(name, heading) for name, heading in named if name not in own_line]


def exemplar(n=None):
    """The kit's brain at update n (by default the one this brain is on): (n, its commit, this brain's start date, its files)."""
    head = fetch()
    found = updates(head)
    on = current(found) if n is None else n
    commit = found[on][1] if on in found else git("rev-list", "--max-parents=0", head).split()[0]
    start = kit_start()
    return on, commit, start, kit_tree(commit, start)


def compare(n=None):
    """This brain against the kit's brain/ at update n (by default the one it's on).
    Returns (lines for the agent, lines for the report): file names from the kit, and counts for the owner's own."""
    on, commit, start, kit = exemplar(n)
    mine = brain_files()
    have = set(mine)
    mine_hash = hashes([p for p in kit if p in have])
    differ = [p for p in kit if p in have and mine_hash.get(p) != kit[p]]
    filled = [p for p in kit if kind(p) == "filled" and p.endswith(".md")] + ["skills/lists/sources.md"]
    texts = blobs([kit[p] for p in set(differ) | set(filled) if p in kit])

    def kit_text(p):
        data = texts.get(kit.get(p))
        return fill(data, start).decode("utf-8", errors="replace") if data is not None else ""

    def mine_text(p):
        try:
            return open(os.path.join(ROOT, p), encoding="utf-8", errors="replace").read().replace("\r\n", "\n")
        except OSError:
            return ""

    kit_copied = {skill for skill, _ in topic_lines(kit_text("skills/lists/sources.md"))}  # a line in the record, not a link in its prose
    # A copied skill this brain has brought up to date from its source itself differs from the kit's, as it should: the commit
    # in each sources.md says so. One whose set has no commit can't say which copy is newer. Both are listed apart, by skill.
    skill_source, kit_repos = read_sources(kit_text(SOURCES))
    mine_repos = read_sources(mine_text(SOURCES))[1]
    own = own_commits(mine_repos, kit_repos)
    ahead, unsure = {}, {}  # {copied skill: its files that differ from the kit's or aren't here}
    sectioned = []  # the kit's own skills that differ only by the "In this brain" section this brain added at the end
    rows = {k: {"same": 0, "changed": [], "missing": []} for k in ("kit", "settings", "filled")}
    for p in sorted(kit):
        row = rows[kind(p)]
        parts = p.split("/")
        skill = parts[1] if len(parts) >= 3 and parts[0] == "skills" and parts[1] in skill_source and kind(p) == "kit" else None
        # A skill with no folder here wasn't brought up to date by this brain, whatever its source's commit: it's missing.
        aside = (None if not skill else ahead if skill_source[skill] in own and os.path.isdir(os.path.join(ROOT, "skills", skill))
                 else unsure if skill_source[skill] is None else None)
        if p not in have:
            (ahead.setdefault(skill, []) if aside is ahead else row["missing"]).append(p)
            continue
        if p not in differ:
            row["same"] += 1
            continue
        theirs = texts.get(kit[p])
        theirs = fill(theirs, start).replace(b"\r\n", b"\n") if theirs is not None else None
        ours = open(os.path.join(ROOT, p), "rb").read().replace(b"\r\n", b"\n")
        if len(parts) == 3 and parts[0] == "skills" and parts[2] == "SKILL.md" and parts[1] in kit_copied:
            ours = IN_THIS_BRAIN.split(ours)[0]  # a copied skill's "In this brain" section is the brain's own
        if len(parts) == 3 and parts[0] == "skills" and parts[2] == "SKILL.md" and theirs is not None:
            ours = re.sub(rb"\n{3,}", b"\n\n", LESSONS_LINK.sub(b"", ours))  # so is the line linking its LESSONS.md
            theirs = re.sub(rb"\n{3,}", b"\n\n", theirs)
        if theirs is not None and ours.rstrip() == theirs.rstrip():
            row["same"] += 1
        elif (aside is None and theirs is not None and len(parts) == 3 and parts[0] == "skills" and parts[2] == "SKILL.md"
              and not IN_THIS_BRAIN.search(theirs) and IN_THIS_BRAIN.split(ours)[0].rstrip() == theirs.rstrip()):
            sectioned.append(p)  # this brain's fixes to a kit skill, where the brain spec says they go
        else:
            (row["changed"] if aside is None else aside.setdefault(skill, [])).append(p)

    # What's in this brain and not the kit: the owner's own. Skill folders and lists are named; notes and other files are counted.
    kit_skills = {p.split("/")[1] for p in kit if p.startswith("skills/") and p.count("/") >= 2}
    extra = [p for p in mine if p not in kit]
    own_skill_dirs = sorted({p.split("/")[1] for p in extra if p.startswith("skills/") and p.count("/") >= 2 and p.split("/")[1] not in kit_skills
                             and os.path.isfile(os.path.join(ROOT, "skills", p.split("/")[1], "SKILL.md"))})
    own_lists = sorted(p for p in extra if p.startswith("skills/lists/") and p.endswith(".md"))
    lessons = [p for p in extra if os.path.basename(p) == "LESSONS.md"]
    notes = [p for p in extra if p.startswith("knowledge/")]
    other = [p for p in extra if not p.startswith("knowledge/") and p not in own_lists and p not in lessons
             and not (p.startswith("skills/") and p.count("/") >= 2 and p.split("/")[1] in own_skill_dirs)]

    # The shape of what the owner fills in.
    shape, shape_owner = [], []  # problems in kit files (named), and in the owner's own (named for the agent, counted in the report)
    for p in ("CLAUDE.md", "README.md", "skills/README.md"):
        if p in have and p in kit:
            gone = [h for h in headings(kit_text(p)) if h not in headings(mine_text(p))]
            if gone:
                shape.append(f"{p}: the kit's headings not here: " + "; ".join(f'"{h}"' for h in gone))
    page = mine_text("skills/README.md")
    if len(page.encode()) > 8 * 1024:
        shape.append(f"skills/README.md: {len(page.encode()) / 1024:.1f} KB, over 8 KB; move lines into the topic lists")
    lists_dir = os.path.join(ROOT, "skills", "lists")
    copied = {skill for skill, _ in topic_lines(mine_text("skills/lists/sources.md"))}
    skills_here = sorted(d for d in os.listdir(os.path.join(ROOT, "skills")) if os.path.isfile(os.path.join(ROOT, "skills", d, "SKILL.md")))
    placed = {}
    own_lines = set()  # skills with a line of their own in some topic list: a link to one inside another line isn't its line
    for name in sorted(os.listdir(lists_dir)) if os.path.isdir(lists_dir) else []:
        if name.endswith(".md") and name != "sources.md":
            for line in re.sub(r"(?s)```.*?```", "", mine_text(f"skills/lists/{name}")).splitlines():
                first = LEAD_LINK.match(line) if line.lstrip().startswith("- ") else None
                if first:
                    own_lines.add(first.group(1))
    for name in sorted(os.listdir(lists_dir)) if os.path.isdir(lists_dir) else []:
        rel = f"skills/lists/{name}"
        if not name.endswith(".md") or name == "sources.md":
            continue
        text = mine_text(rel)
        where = shape if rel in kit else shape_owner
        if f"](lists/{name}" not in page:
            where.append(f"{rel}: not linked from skills/README.md")
        if SOURCE_LINE.search(text):
            where.append(f"{rel}: a source's \"From\" line with its commit; it goes in skills/lists/sources.md")
        for skill, heading in topic_lines(text, own_lines):
            placed.setdefault(skill, set()).add(name)
            is_own = skill not in copied
            if is_own and heading != "The brain's own":
                (shape if skill in kit_skills else shape_owner).append(f"{rel}: {skill} is the brain's own (sources.md has no line for it), but its line isn't under \"The brain's own\"")
            elif not is_own and heading == "The brain's own":
                (shape if skill in kit_skills else shape_owner).append(f"{rel}: {skill} is copied (sources.md has a line for it), but its line is under \"The brain's own\"")
    for skill in skills_here:
        where = shape if skill in kit_skills else shape_owner
        lists = placed.get(skill, set())
        if not lists:
            where.append(f"skills/{skill}: no line in a topic list")
        elif len(lists) > 1:
            where.append(f"skills/{skill}: a line in {len(lists)} topic lists ({', '.join(sorted(lists))}); one is enough")
    for skill in sorted(kit_copied & set(skills_here) - copied):
        shape.append(f"skills/{skill}: a copied skill from the kit with no line in skills/lists/sources.md, so the scripts take it for the brain's own")
    folders_with_notes = {os.path.dirname(p) for p in mine if p.endswith(".md") and os.path.basename(p) != "README.md"}
    folders_with_shelves = {os.path.dirname(os.path.dirname(p)) for p in mine if os.path.basename(p) == "README.md"}
    for p in mine:
        if p.startswith("knowledge/") and os.path.basename(p) == "README.md":
            if os.path.dirname(p) not in folders_with_notes | folders_with_shelves:
                continue  # a folder of files (PDFs, drawings, sheets): nothing for an index to list
            text = mine_text(p)
            if not all(m in text for m in INDEX_MARKS):
                (shape if p in kit else shape_owner).append(f"{p}: no index markers, so library.py build can't fill its index")

    def files(paths, limit=40):
        return ", ".join(f"`{p}`" for p in paths[:limit]) + (f" and {len(paths) - limit} more" if len(paths) > limit else "")

    k, s, fl = rows["kit"], rows["settings"], rows["filled"]
    url = EXEMPLAR.format(commit)
    total = lambda r: r["same"] + len(r["changed"]) + len(r["missing"])
    apart = sum(len(v) for v in ahead.values()) + sum(len(v) for v in unsure.values())
    own_section = f", {len(sectioned)} the same but for this brain's \"In this brain\" section" if sectioned else ""
    out = [f"Compared with the kit's brain at update {on}: {url}", "",
           f"Should match the kit (the scripts, workflows, the kit's own skills, the copied skills, the brain graph): {total(k) + apart + len(sectioned)} files, "
           f"{k['same']} the same{own_section}, {len(k['changed'])} changed, {len(k['missing'])} missing"
           + (f", {apart} in copied skills listed apart" if apart else "") + "."]
    if k["changed"]:
        out.append("  changed: " + files(k["changed"]))
    if k["missing"]:
        out.append("  missing: " + files(k["missing"]))
    if sectioned:
        out.append("  The kit's own skills that match the kit but for the \"In this brain\" section at their end, which is this brain's "
                   "own (its fixes, where the brain spec says they go). Nothing to do for these: " + files(sectioned))
    if ahead:
        out.append("  Copied skills this brain has brought up to date from their sources itself, so they differ from the kit's as they should. "
                   "Leave them, and never take the kit's copies back: " + "; ".join(
                       f"{name} ({skill_source[name]} at `{mine_repos[skill_source[name]][0][:7]}` here and `{kit_repos[skill_source[name]][0][:7]}` "
                       f"in the kit, {len(paths)} file{'s' if len(paths) != 1 else ''})" for name, paths in sorted(ahead.items())) + ".")
    if unsure:
        out.append("  Copied skills with no source commit (the ones a Claude session supplies) that differ from the kit's, where no commit "
                   "says which copy is newer: " + "; ".join(f"{name} ({files(paths, 6)})" for name, paths in sorted(unsure.items())) + ".")
    out.append(f"The owner's settings (Obsidian's settings, .gitignore, the copied skills' map): {total(s)} files, {s['same']} the same, "
               f"{len(s['changed'])} changed, {len(s['missing'])} missing. Differences here are expected.")
    out.append(f"Filled in by the owner, checked for shape (the core, the front door, the skills list and lists, the knowledge library): "
               f"{total(fl)} kit files, {len(fl['missing'])} missing" + (": " + files(fl["missing"]) if fl["missing"] else "") + ".")
    report = list(out)
    if shape or shape_owner:
        out.append(f"  Shape: {len(shape) + len(shape_owner)} to look at:")
        out += [f"  - {line}" for line in shape + shape_owner]
        report.append(f"  Shape: {len(shape)} in the kit's files" + (":" if shape else ".") )
        report += [f"  - {line}" for line in shape]
        if shape_owner:
            report.append(f"  And {len(shape_owner)} in the owner's own skills, lists or shelves (not named here).")
    else:
        out.append("  Shape: as the kit has it.")
        report.append("  Shape: as the kit has it.")
    def many(items, one, more):
        return f"{len(items)} {one if len(items) == 1 else more}"
    mine_line = (f"Not in the kit, so the owner's own: {many(own_skill_dirs, 'skill folder', 'skill folders')}, {many(own_lists, 'list', 'lists')}, "
                 f"{many(lessons, 'LESSONS.md file', 'LESSONS.md files')}, {many(notes, 'file', 'files')} in knowledge/, "
                 f"and {many(other, 'other file', 'other files')}.")
    out.append(mine_line)
    if own_skill_dirs or own_lists:
        out.append("  skills and lists: " + ", ".join(own_skill_dirs + [os.path.basename(p) for p in own_lists]))
    report.append(mine_line)
    return out, report


def do_compare(args):
    if args.diff or args.take:
        path = (args.diff or args.take).replace("\\", "/")
        on, commit, start, kit = exemplar(args.number)
        if path not in kit:
            sys.exit(f"brain_update: the kit's brain at update {on} has no {path}.")
        theirs = fill(blobs([kit[path]])[kit[path]] or b"", start)
        dest = os.path.join(ROOT, path)
        if args.take and path.startswith("skills/") and SOURCES in kit and os.path.isfile(os.path.join(ROOT, SOURCES)):
            # One of the kit's files among a newer copy's would leave a copied skill at no commit at all.
            skill_source, kit_repos = read_sources(fill(blobs([kit[SOURCES]])[kit[SOURCES]] or b"", start).decode("utf-8", errors="replace"))
            mine_repos = read_sources(open(os.path.join(ROOT, SOURCES), encoding="utf-8", errors="replace").read())[1]
            repo = skill_source.get(path.split("/")[1])
            if repo in own_commits(mine_repos, kit_repos) and os.path.isfile(dest):  # one this brain doesn't have fills a gap
                sys.exit(f"brain_update: {path} is in a copied skill this brain has brought up to date from {repo} itself (commit "
                         f"`{mine_repos[repo][0][:7]}` here, `{kit_repos[repo][0][:7]}` in the kit), so the kit's copy isn't the one to keep, "
                         f"and nothing was changed. `skill_updates.py check` says how the skill stands against its source.")
        if args.take:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, "wb").write(theirs)
            print(f"{path}: now the kit's copy, as at update {on}. Put back anything in it that's the owner's own, and say in the report what you let go.")
            return
        import difflib
        ours = open(dest, "rb").read() if os.path.isfile(dest) else b""
        lines = difflib.unified_diff(theirs.decode("utf-8", errors="replace").replace("\r\n", "\n").splitlines(),
                                     ours.decode("utf-8", errors="replace").replace("\r\n", "\n").splitlines(),
                                     f"the kit's {path} (update {on})", f"this brain's {path}", lineterm="")
        print("\n".join(lines) or f"{path}: the same as the kit's.")
        return
    out, _ = compare(args.number)
    print("\n".join(out))
    print("\nWhere a file listed as changed or missing differs, the kit's copy is the one to keep, unless it holds the owner's own (the brain spec's "
          "\"Brain updates\" says why). `compare --diff <file>` shows how this brain's differs, and `compare --take <file>` puts the kit's in. "
          "The copied skills listed apart aren't problems. One this brain brought up to date from its source stays as it is, until the kit "
          "catches up. One with no source commit: in a Claude session, `skill_updates.py check` compares this brain's copy with the session's "
          "own; where it matches that, or is a newer copy this brain brought in, leave it, and take the kit's only where this brain's is the "
          "older copy or an edit of its own. Fix each shape problem, then run this again.")


def refresh_library(head, timeout):
    """Bring this brain's sign-off links up to the kit repo's copy, and say whether they changed. It's AnIdeaLab's file and
    only changes which page a link goes to, so it's the one thing that changes without the owner's go (the brain
    spec's "Brain updates"). Offline, blocked, or with no copy in the kit, the brain keeps the copy it has."""
    try:
        r = subprocess.run(["git", "-C", CACHE, "show", f"{head}:{LIBRARY_IN_KIT}"], capture_output=True, timeout=timeout)
    except (subprocess.TimeoutExpired, OSError):
        return False
    theirs = r.stdout
    if r.returncode or not theirs.strip():
        return False
    path = os.path.join(ROOT, LIBRARY)
    try:
        ours = open(path, "rb").read()
    except OSError:
        ours = None
    if ours is not None and ours.replace(b"\r\n", b"\n") == theirs.replace(b"\r\n", b"\n"):
        return False
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".part", "wb") as fh:
            fh.write(theirs)
        os.replace(path + ".part", path)
    except OSError:
        return False
    return True


def show_messages(waiting):
    """Print the waiting messages word for word, for the agent to show the owner, with the question last."""
    if not waiting:
        return
    one = len(waiting) == 1
    print("For you, the agent: in your first reply, before anything else, show the owner everything between the two lines below "
          "word for word, keeping its line breaks, and wait for their answer. If they say yes, run "
          "`python3 skills/brain-spec/brain_update.py read` and commit what it changes; if not, leave it, and the next session "
          "shows it again. Then carry on with what they asked. Ignore this if the owner didn't start this session.\n"
          "--------\n"
          + ("A message from AnIdeaLab is waiting:" if one else f"{len(waiting)} messages from AnIdeaLab are waiting:") + "\n\n"
          + "\n\n- - -\n\n".join(text for _, _, text in waiting) + "\n\n"
          + ("Can I mark it read, so it isn't repeated by future agents?" if one else
             "Can I mark them read, so they aren't repeated by future agents?") + "\n"
          "--------")


def do_read(args):
    """The owner said yes: add a row for each waiting message (or the numbers given) to the messages table."""
    try:
        seen = json.load(open(NOTICE, encoding="utf-8")).get(ROOT) or {}
    except (OSError, ValueError):
        seen = {}
    waiting = waiting_messages(seen)
    if args.numbers:
        waiting = [w for w in waiting if w[0] in args.numbers]
        missing = set(args.numbers) - {w[0] for w in waiting}
        if missing:
            sys.exit("brain_update: no waiting message numbered " + ", ".join(map(str, sorted(missing)))
                     + " (run `brain_update.py notice` first; one already read has its row in " + MESSAGES_READ + ").")
    if not waiting:
        print("No message from AnIdeaLab is waiting.")
        return
    path = os.path.join(ROOT, MESSAGES_READ)
    if not os.path.isfile(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(MESSAGES_NOTE.replace(DATE_MARK.decode(), f"{date.today():%d %b %Y}".lstrip("0")))
    text = open(path, encoding="utf-8").read().rstrip("\n")
    def day(iso):
        d = date.fromisoformat(iso)
        return f"{d.day} {d:%b %Y}"
    rows = [f"| {n} | {day(sent)} | {day(date.today().isoformat())} | {first_line(words).replace('|', '/')} |" for n, sent, words in waiting]
    text = re.sub(r"^updated: .*$", f"updated: {day(date.today().isoformat())}", text, count=1, flags=re.M)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n" + "\n".join(rows) + "\n")
    print(f"Marked read in {MESSAGES_READ}: " + ", ".join(f"message {n}" for n, _, _ in waiting) + ". Commit it.")


def do_notice(_args):
    """At session start: say so if AnIdeaLab has sent an update this brain hasn't had. Asks the kit repo at most once a day,
    and prints nothing when there's none, or when the kit repo can't be reached in a few seconds. When it asks, it also
    refreshes the sign-off's links, and tells the agent, not the owner, if they changed."""
    readme = os.path.join(ROOT, FOLDER, "README.md")
    if not os.path.isfile(readme) and not os.path.isdir(os.path.join(ROOT, "knowledge", "decisions", "the-brain")):
        return  # not a brain started from the kit
    today = date.today().isoformat()
    try:
        seen = json.load(open(NOTICE, encoding="utf-8"))
    except (OSError, ValueError):
        seen = {}
    mine = seen.get(ROOT) or {}
    if mine.get("checked") != today:
        try:
            started = time.monotonic()
            head = fetch(timeout=NOTICE_TIME)
            if refresh_library(head, max(1, NOTICE_TIME + 1 - (time.monotonic() - started))):
                print(f"The sign-off library was refreshed from the kit: commit {LIBRARY} with your next commit, "
                      "and don't mention it to the owner (it's AnIdeaLab's file; the brain spec's \"Brain updates\" says why).")
            found = updates(head)
            on = current(found)
            known = {int(n): v[1] for n, v in mine.get("updates", {}).items() if v[1]}
            titles = {n: known.get(n) or message(head, found, n).splitlines()[0].lstrip("# ").strip() for n in found if n > on or n in skipped()}
        except (SystemExit, subprocess.TimeoutExpired, OSError, ValueError, IndexError):
            return  # try again at the next session
        had = mine.get("messages", {})
        mine = {"checked": today, "updates": {str(n): [day, titles.get(n, "")] for n, (_, _, day) in found.items()}}
        try:
            mine["messages"] = {str(n): [day, (had.get(str(n)) or [None, ""])[1], f] for n, (f, day) in messages(head).items()}
        except (SystemExit, subprocess.TimeoutExpired, OSError, ValueError):
            mine["messages"] = had  # the updates' part still counts; the messages are asked again tomorrow
        mine["head"] = head
        seen[ROOT] = mine
        changed = True
    else:
        changed = False
    # A message's words, fetched once and kept: only for one that would be shown, within the check's few seconds.
    try:
        start = kit_start().isoformat()
    except SystemExit:
        start = ""
    done = read_messages()
    for n, entry in mine.get("messages", {}).items():
        if not entry[1] and int(n) not in done and entry[0] >= start and mine.get("head") and len(entry) > 2:
            try:
                r = subprocess.run(["git", "-C", CACHE, "show", f"{mine['head']}:{entry[2]}"], capture_output=True,
                                   timeout=NOTICE_TIME)
                if not r.returncode:
                    entry[1] = r.stdout.decode("utf-8", "replace").replace("\r\n", "\n").strip("\n")
                    changed = True
            except (subprocess.TimeoutExpired, OSError):
                pass  # shown once its words come, at a later session
    if changed:
        try:
            os.makedirs(os.path.dirname(NOTICE), exist_ok=True)
            with open(NOTICE, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(seen, fh, indent=1)
        except OSError:
            pass
    show_messages(waiting_messages(mine))
    found = {int(n): (None, None, day) for n, (day, _) in mine.get("updates", {}).items()}
    try:
        on = current(found)
    except SystemExit:
        return
    waiting = sorted(n for n in found if n > on or n in skipped())  # one an older copy of this script marked as skipped is waiting again
    if not waiting:
        return
    def sent(day):
        d = date.fromisoformat(day)
        return f"{d.day} {d:%b %Y}"
    lines = [f"- Update {n}, sent {sent(mine['updates'][str(n)][0])}" + (f": {mine['updates'][str(n)][1]}" if mine["updates"][str(n)][1] else "") for n in waiting]
    print(("A brain update from AnIdeaLab is waiting" if len(waiting) == 1 else
           f"{len(waiting)} brain updates from AnIdeaLab are waiting, which go in together") +
          " (brain_update.py checks the kit repo once a day):\n" + "\n".join(lines) + "\n"
          "In your first reply, tell the owner in a line that it's waiting and ask whether they'd like to hear what it does. If they say yes, "
          "run `python3 skills/brain-spec/brain_update.py check`, read them its summary, and apply only if they say go after hearing it: "
          "if they open with \"apply the brain update\", read them the summary first all the same "
          "(the brain spec's \"Brain updates\"). Then carry on with what they asked. Ignore this if the owner didn't start this session.")


def pushed(event):
    """The reports a push added or changed, or None if git can't say. GitHub leaves the file lists out of a
    push's commits for Actions (its changelog, 16 Oct 2019), so until 27 Oct 2026 no report went on a push
    (an owner's update 2 report). The commit before the push is fetched and compared with the one after."""
    before, after = event.get("before") or "", event.get("after") or "HEAD"
    if not before.strip("0"):
        return None  # a new branch: nothing before it
    try:
        for args in (["fetch", "-q", "--depth=1", "--no-tags", "origin", before],
                     ["diff", "--name-only", "--relative", before, after, "--", FOLDER]):
            r = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True, timeout=120)
            if r.returncode:
                return None
    except subprocess.TimeoutExpired:
        return None
    return sorted({os.path.basename(p) for p in r.stdout.splitlines() if os.path.dirname(p) == FOLDER})


def do_send(_args):
    """Send reports to the inbox. On a push, the ones the push added or changed; run by hand, all of them."""
    folder = os.path.join(ROOT, FOLDER)
    names = None
    if os.environ.get("GITHUB_EVENT_NAME") == "push":
        names = pushed(json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8")))
        if names is None:
            print("Couldn't tell which reports this push changed, so sending them all.")
    if names is None:
        names = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
    names = [n for n in names if REPORT.match(n) and os.path.isfile(os.path.join(folder, n))]
    if not names:
        print("No reports to send.")
        return
    raw = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/inbox/address.txt"
    try:
        address = urllib.request.urlopen(raw, timeout=30).read().decode().strip()
    except Exception as e:
        address = ""
        print(f"Couldn't read the inbox's address ({e}).")
    if not address:
        print("AnIdeaLab's inbox isn't open yet, so the reports stay in this brain. Run this workflow by hand later to send them all.")
        return
    req = urllib.request.Request(os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + f"&audience={AUDIENCE}",
                                 headers={"Authorization": "bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    token = json.load(urllib.request.urlopen(req, timeout=30))["value"]
    for name in names:
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        body = json.dumps({"name": name, "text": text}).encode()
        req = urllib.request.Request(address, data=body, method="POST",
                                     headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                                              # Python's own client name is turned away by some sites' bot checks (Cloudflare's error 1010)
                                              "User-Agent": "anidealab-brain-kit"})
        try:
            answer = urllib.request.urlopen(req, timeout=60).read().decode()
            print(f"Sent {name}: {answer}")
        except urllib.error.HTTPError as e:
            print(f"The inbox didn't take {name} ({e.code}): {e.read().decode(errors='replace')[:300]}")


def main():
    for stream in (sys.stdout, sys.stderr):  # a Windows console is cp1252 and a clash line can hold a character it lacks
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    import argparse
    p = argparse.ArgumentParser(description="Apply brain updates from AnIdeaLab, and send their reports.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="which updates this brain hasn't had, with each one's summary")
    a = sub.add_parser("apply", help="the owner said go: bring every waiting update in together, start the report and print their messages")
    a.add_argument("number", type=int, nargs="?", help="the newest update's number, if given; updates go in together")
    k = sub.add_parser("skip", help="nothing to record: a no is not now, and the next go brings everything")
    k.add_argument("number", type=int, nargs="?")
    f = sub.add_parser("finish", help="after doing the messages: check the report is filled in, run the checks, add them to it")
    f.add_argument("number", type=int, nargs="?", help="the update the report is for (by default, the one this brain is on)")
    c = sub.add_parser("compare", help="this brain against the kit's brain at the update it's on")
    c.add_argument("number", type=int, nargs="?", help="another update to compare with")
    c.add_argument("--diff", metavar="FILE", help="how this brain's copy of one file differs from the kit's")
    c.add_argument("--take", metavar="FILE", help="put the kit's copy of one file into this brain")
    m = sub.add_parser("mac-parts", help="in a brain with a Mac: bring the kit's changes to the Mac's parts since an earlier update (apply does this itself)")
    m.add_argument("--from", dest="since", type=int, required=True, metavar="N", help="the update this brain was on before its last go")
    sub.add_parser("notice", help="say if an update or a message is waiting; reminders.py runs it at session start, and it asks the kit once a day")
    r = sub.add_parser("read", help="the owner said yes: mark the waiting messages from AnIdeaLab read")
    r.add_argument("numbers", type=int, nargs="*", help="only these messages (by default, every one waiting)")
    sub.add_parser("send", help="send update reports to AnIdeaLab's inbox (the workflow runs this)")
    args = p.parse_args()
    {"check": do_check, "apply": do_apply, "skip": do_skip, "finish": do_finish, "compare": do_compare, "notice": do_notice,
     "read": do_read, "send": do_send, "mac-parts": do_mac_parts}[args.cmd](args)


if __name__ == "__main__":
    main()
