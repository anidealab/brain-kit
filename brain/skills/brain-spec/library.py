#!/usr/bin/env python3
"""Build, search and check the knowledge library's indexes from the notes' cards.

Written for the brain restructure (19 Oct 2026). The design is in the brain-spec skill
(skills/brain-spec/SKILL.md); in short, every note in knowledge/ starts with a card:

    ---
    about: "One line: what's in the note and when you'd read it."
    tags: [bakery, money]
    status: current
    updated: 19 Oct 2026
    ---

Tasks also have `holder` (owner, open, or a session link), and may have `parent` and
`due`. Hand-offs have `kind` (session, brief or report), and may have `before`, the file
name of the hand-off before them. Every folder in knowledge/ is a shelf, and its README.md
is its index.

Usage: python3 skills/brain-spec/library.py COMMAND [options]
  build                     fill each README.md's list, between the index marks
  find [--shelf PATH] [--tag T] [--status S,S] [--holder H] [--text WORDS] [--all]
                            one line per matching note, as path: about
  check [--strict]          report problems; exit 1 with --strict if there are any
  audit --since DATE        notes changed a lot since their card was checked, tasks
                            finished since DATE, every old LESSONS.md, and
                            later decisions pointing at an earlier one that doesn't
                            point back, and what slipped through: swollen status,
                            answers and lessons left in tasks, replaced decisions still
                            standing or cited, old plans, code and media in knowledge/,
                            stray files and merged branches (for the weekly audit)
Any command takes --root PATH to work on another copy of the repo (the tests do).

It uses Python 3.8 or later and the standard library only, so it runs anywhere.
"""
import argparse
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))  # skills/brain-spec/ is two folders down
SCRIPT = "python3 skills/brain-spec/library.py"
START, END = "<!-- index:start -->", "<!-- index:end -->"
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
FINISHED = {"done", "dropped", "superseded", "graduated"}
STATUSES = {
    "tasks": {"open", "doing", "waiting", "done", "dropped"},
    "decisions": {"current", "partly-superseded", "superseded"},
    "ideas": {"raw", "researching", "parked", "graduated", "dropped"},
    "ventures": {"current", "parked", "done"},
    "handoffs": {"open", "picked-up", "done"},
}
HANDOFF_KINDS = ("session", "brief", "report")  # the handoff skill's one format, used three ways (1 Nov 2026)
HANDOFF_GROUPS = [("Open", "open"), ("Picked up", "picked-up")]  # the shelf's index is the coordinator's board
OTHER_STATUSES = {"current", "done"}
TAG_SHELVES = ("ventures", "areas", "subjects")
MACHINERY = {"brain-spec", "brain-audit", "getting-started", "guide-mode", "handoff", "my-pc", "add-a-key"}  # skills that run the brain's own machinery, so may link into notes
TASK_GROUPS = [("Waiting on the owner", None), ("Doing", "doing"), ("Waiting", "waiting"), ("Open", "open")]
MAX_ABOUT = 250
OLD_OWNER_TASK = 30   # days untouched before an owner's task is listed by name only on the board
BOARD_ABOUT = 140   # characters of a card's about shown on the tasks and hand-offs boards; the card keeps the whole line
BOARD_READ = 130    # its closing "Read before ..." sentence is kept after the cut, up to this long: it says when to open the note
READ_WHEN = (" Read before ", " Read when ", " Read to ", " Read first")
MAX_INDEX = 60   # entries in an index
MAX_CORE = 8 * 1024  # CLAUDE.md, which every agent reads first: 8 KB since 31 Oct 2026, the kit's own included
MAX_SKILLS_LIST = 8 * 1024  # skills/README.md, which agents read next: 8 KB since brain update 13, and the kit's own stays under 6 KB, leaving owners 2 KB; past it, move skills into topic lists
MAX_SKILL_LINES = 500  # Anthropic's skill-creator: "Keep SKILL.md under 500 lines"
# A session link, or a desktop chat's id (it may have no link), with an optional note in brackets after it.
HOLDER_SESSION = re.compile(r"^((https?|claude)://\S+|local_[0-9a-f-]{36}( \(.*\))?)$")
LESSONS_LINK = re.compile(r"\]\((?:\./)?LESSONS\.md\)")
IN_MATTS_BRAIN = re.compile(r"^#+ In this brain", re.M)  # skill_updates.py ignores this section of a copied skill
SOURCE_LINE = re.compile(r"From \[[^\]]+\]\(https://github\.com/[^)\s]+\), commit `[0-9a-f]{7,40}`")  # skill_updates.py reads these in sources.md
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"```.*?```", re.S)
DATED = re.compile(r"^(\d{4}-\d{2}-\d{2})-")
CHECKED_LINKS = "skills/brain-spec/checked_links.txt"  # one-way decision links an audit read and found to be plain references


# Cards ------------------------------------------------------------------------

def parse_value(raw):
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] == '"':
        return raw[1:-1].replace('\\"', '"')
    if raw.startswith("[") and raw.endswith("]"):
        return [v.strip().strip('"') for v in raw[1:-1].split(",") if v.strip()]
    return raw


def read_card(path):
    """The note's card as a dict, or None if it has none."""
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
    except (OSError, UnicodeDecodeError):
        return None
    if not lines or lines[0].strip() != "---":
        return None
    card = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return card
        m = re.match(r"^([A-Za-z][\w-]*):\s?(.*)$", line)
        if m:
            card[m.group(1)] = parse_value(m.group(2))
    return None  # no closing line


def to_date(text):
    """A date written the brain's way ("19 Oct 2026") or as 2026-10-19, or None."""
    if not isinstance(text, str):
        return None
    text = text.strip()
    m = re.match(r"^(\d{1,2})\s+([A-Za-z]{3})[A-Za-z]*\s+(\d{4})$", text)
    try:
        if m:
            return date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1)))
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None


def tags_of(card):
    tags = card.get("tags") or []
    return [tags] if isinstance(tags, str) else tags


# The library ------------------------------------------------------------------

class Library:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.know = os.path.join(self.root, "knowledge")

    def rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, "/")

    def shelves(self):
        """Every folder in knowledge/, the library's own folder first."""
        out = []
        for dirpath, dirnames, _ in os.walk(self.know):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
            out.append(dirpath)
        return out

    def notes_in(self, shelf):
        return sorted(os.path.join(shelf, f) for f in os.listdir(shelf)
                      if f.endswith(".md") and f != "README.md" and os.path.isfile(os.path.join(shelf, f)))

    def subshelves(self, shelf):
        return sorted(os.path.join(shelf, d) for d in os.listdir(shelf)
                      if os.path.isdir(os.path.join(shelf, d)) and not d.startswith("."))

    def files_only(self, folder):
        """A folder of files inside a shelf (a project's media/ or data/): no note in it or below it,
        so no index to give it a page and no README needed. A shelf itself always has one."""
        if os.path.dirname(os.path.abspath(folder)) == self.know or os.path.abspath(folder) == self.know:
            return False
        for _, dirnames, files in os.walk(folder):
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            if any(f.endswith(".md") for f in files):
                return False
        return True

    def top(self, path):
        """The working shelf a path is on (tasks, decisions...), or "" for the library itself."""
        parts = os.path.relpath(path, self.know).replace(os.sep, "/").split("/")
        return "" if parts[0] in (".", "README.md") else parts[0]

    def all_notes(self):
        """Every .md file in the library, READMEs included, with its card."""
        out = []
        for shelf in self.shelves():
            readme = os.path.join(shelf, "README.md")
            if os.path.exists(readme) and shelf != self.know:
                out.append((readme, read_card(readme) or {}))
            for n in self.notes_in(shelf):
                out.append((n, read_card(n) or {}))
        return out

    def known_tags(self):
        tags = set()
        for shelf in TAG_SHELVES:
            base = os.path.join(self.know, shelf)
            if not os.path.isdir(base):
                continue
            for name in os.listdir(base):
                if name in ("README.md", "history"):
                    continue
                if name.endswith(".md"):
                    tags.add(name[:-3])
                elif os.path.isdir(os.path.join(base, name)):
                    tags.add(name)
                    if shelf == "ventures":
                        # a project inside a venture (bakery/website/) is a tag too
                        for sub in os.listdir(os.path.join(base, name)):
                            if sub != "history" and os.path.isfile(os.path.join(base, name, sub, "README.md")):
                                tags.add(sub)
        return tags


# build ------------------------------------------------------------------------

def board_about(about):
    """A card's about cut down for a board: its opening, to BOARD_ABOUT, then its closing "Read before ..." sentence."""
    about = about.strip()
    if len(about) <= BOARD_ABOUT:
        return about
    i = max(about.rfind(w) for w in READ_WHEN)
    when = about[i + 1:] if i > 0 and len(about) - i <= BOARD_READ else ""
    head = about[:i].rstrip() if when else about
    if len(head) > BOARD_ABOUT:
        cut = head[:BOARD_ABOUT]
        end = max(cut.rfind(". "), cut.rfind("; "))
        if end >= BOARD_ABOUT // 2:      # a sentence ends in the second half: stop there
            head = cut[:end] + "."
        else:
            head = cut[:cut.rfind(" ")].rstrip(",;:(") + "..."
    return (head + " " + when).strip()


def line_for(lib, shelf, path, card, is_shelf=False):
    name = os.path.basename(os.path.dirname(path)) + "/" if is_shelf else os.path.basename(path)[:-3]
    link = os.path.relpath(path, shelf).replace(os.sep, "/")
    about = card.get("about") or "*(no card yet)*"
    extra = ""
    if lib.top(path) in ("tasks", "handoffs") and not is_shelf:
        about = board_about(about)  # the board stays short; the card keeps the whole line
    status = card.get("status", "")
    if lib.top(path) == "tasks" and not is_shelf:
        if card.get("due"):
            extra += f" Due {card['due']}."
    elif lib.top(path) == "handoffs" and not is_shelf:
        if card.get("kind"):
            extra += f" *({card['kind']})*"  # the board groups them by status
    elif status and status not in ("current",) and status not in FINISHED:
        extra += f" *({status})*"
    tags = tags_of(card)
    return f"- [{name}]({link}): {about}{extra}" + (f" [{', '.join(tags)}]" if tags else "")


def index_for(lib, shelf):
    lines = []
    subs = []
    for sub in lib.subshelves(shelf):
        readme = os.path.join(sub, "README.md")
        if not os.path.isfile(readme):
            continue  # a folder of files has no page to link; check flags a folder of notes with no README.md
        subs.append(line_for(lib, shelf, readme, read_card(readme) or {}, is_shelf=True))
    notes = [(n, read_card(n) or {}) for n in lib.notes_in(shelf)]
    live = [(n, c) for n, c in notes if c.get("status") not in FINISHED]
    finished = len(notes) - len(live)
    top = lib.top(os.path.join(shelf, "x"))
    if subs:
        lines += subs
    if top == "tasks":
        def old(c):  # an owner's task nobody has touched for a month, with no date coming
            u = to_date(c.get("updated"))
            return (c.get("holder") == "owner" and not c.get("due") and u is not None
                    and (date.today() - u).days > OLD_OWNER_TASK)
        for title, status in TASK_GROUPS:
            group = [(n, c) for n, c in live if (c.get("holder") == "owner") == (status is None)
                     and (status is None or c.get("status") == status) and not old(c)]
            group.sort(key=lambda nc: (to_date(nc[1].get("due")) or date.max, nc[0]))
            if group:
                lines += ["", f"### {title}"] + [line_for(lib, shelf, n, c) for n, c in group]
        stale = sorted(n for n, c in live if old(c))
        if stale:
            lines += ["", f"### Waiting on the owner, untouched for a month", "Names only; the tidy-up asks the owner to keep or drop them."]
            lines += [f"- [{os.path.basename(n)[:-3]}]({os.path.relpath(n, shelf).replace(os.sep, '/')})" for n in stale]
        if not live and not subs:
            lines.append("*No open tasks.*")
    elif top == "handoffs":
        named = [s for _, s in HANDOFF_GROUPS]
        groups = HANDOFF_GROUPS + [("Other", None)]
        for title, status in groups:
            group = [(n, c) for n, c in live if c.get("status") == status or (status is None and c.get("status") not in named)]
            group.sort(key=lambda nc: os.path.basename(nc[0]), reverse=True)
            if group and status is None:
                lines += ["", f"### {title}", "Names only: a status the shelf doesn't use, for the weekly tidy-up to sort out."]
                lines += [f"- [{os.path.basename(n)[:-3]}]({os.path.relpath(n, shelf).replace(os.sep, '/')})" for n, c in group]
            elif group:
                lines += ["", f"### {title}"] + [line_for(lib, shelf, n, c) for n, c in group]
        if not live and not subs:
            lines.append("*No open hand-offs.*")
    else:
        dated = [nc for nc in live if re.match(r"^\d{4}-\d{2}-\d{2}", os.path.basename(nc[0]))]
        live = sorted(dated, key=lambda nc: os.path.basename(nc[0]), reverse=True) + [nc for nc in live if nc not in dated]
        if live:
            if subs:
                lines.append("")
            lines += [line_for(lib, shelf, n, c) for n, c in live]
        if not live and not subs:
            lines.append("*Nothing here yet.*")
    if finished:
        rel = lib.rel(shelf)
        lines += ["", f"Finished, and not listed: {finished}. `{SCRIPT} find --shelf {rel} --all` lists them."]
    return "\n".join(lines).strip("\n")


def build(lib, quiet=False):
    changed = []
    for shelf in lib.shelves():
        readme = os.path.join(shelf, "README.md")
        if not os.path.exists(readme):
            continue
        with open(readme, encoding="utf-8") as fh:
            text = fh.read()
        if START not in text or END not in text or text.index(START) > text.index(END):
            continue
        head, rest = text.split(START, 1)
        _, tail = rest.split(END, 1)
        new = head + START + "\n" + index_for(lib, shelf) + "\n" + END + tail
        if new != text:
            with open(readme, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(new)
            changed.append(lib.rel(readme))
    if not quiet:
        print(f"Indexes rebuilt: {len(changed)}" + "".join(f"\n  {c}" for c in changed))
    return changed


# find -------------------------------------------------------------------------

def find(lib, shelf=None, tag=None, status=None, holder=None, text=None, show_all=False):
    base = lib.know
    if shelf:
        shelf = shelf.strip("/")
        if shelf.startswith("knowledge"):
            shelf = shelf[len("knowledge"):].strip("/")
        base = os.path.join(lib.know, shelf)
    statuses = set(status.split(",")) if status else None
    words = text.lower().split() if text else []
    hits = []
    for path, card in lib.all_notes():
        if not (path == base or path.startswith(base.rstrip(os.sep) + os.sep)):
            continue
        st = card.get("status", "")
        if statuses is not None and st not in statuses:
            continue
        if statuses is None and not show_all and st in FINISHED:
            continue
        if tag and tag not in tags_of(card) and not (
                os.path.basename(path) == "README.md" and os.path.basename(os.path.dirname(path)) == tag):
            continue
        if holder and card.get("holder") != holder:
            continue
        if words:
            hay = " ".join([lib.rel(path), str(card.get("about", "")), " ".join(tags_of(card))]).lower()
            if not all(w in hay for w in words):
                continue
        hits.append(f"{lib.rel(path)}: {card.get('about', '(no card)')}")
    return hits


# check ------------------------------------------------------------------------

def check(lib):
    problems = []
    if not os.path.isdir(lib.know):
        return ["there's no knowledge/ folder"]
    tags = lib.known_tags()
    for shelf in lib.shelves():
        readme = os.path.join(shelf, "README.md")
        if not os.path.exists(readme):
            if not lib.files_only(shelf):
                problems.append(f"{lib.rel(shelf)}/: no README.md")
            continue
        with open(readme, encoding="utf-8") as fh:
            text = fh.read()
        if START in text and END in text:
            block = text.split(START, 1)[1].split(END, 1)[0]
            n = sum(1 for line in block.split("\n") if line.startswith("- "))  # entries, not headings
            if n > MAX_INDEX:
                what = "close stale tasks" if lib.top(readme) == "tasks" else "give it sub-shelves"
                problems.append(f"{lib.rel(readme)}: the index lists {n} entries, past about {MAX_INDEX}; time to {what}")
    for path, card in lib.all_notes():
        rel = lib.rel(path)
        readme = os.path.basename(path) == "README.md"
        top = lib.top(path)
        if not card:
            problems.append(f"{rel}: no card")
            continue
        if not card.get("about"):
            problems.append(f"{rel}: no about line")
        if "history" in rel.split("/")[:-1]:  # a retired card stays as it came
            continue
        if len(card.get("about") or "") > MAX_ABOUT:
            problems.append(f"{rel}: the about line is {len(card['about'])} characters, over {MAX_ABOUT}")
        if "\\" in str(card.get("about", "")):
            problems.append(f"{rel}: the about line has a backslash, which YAML reads as an escape; reword it")
        if not card.get("updated"):
            problems.append(f"{rel}: no updated date")
        for key in ("updated", "due"):
            if card.get(key) and not to_date(card[key]):
                problems.append(f'{rel}: {key} "{card[key]}" isn\'t a date like 19 Oct 2026')
        st = card.get("status")
        allowed = STATUSES.get(top, OTHER_STATUSES) | ({"current"} if readme else set())
        if st and st not in allowed:
            problems.append(f'{rel}: status "{st}" isn\'t one the {top or "library"} shelf uses ({", ".join(sorted(allowed))})')
        for t in tags_of(card):
            if t not in tags:
                problems.append(f'{rel}: the tag "{t}" isn\'t the name of a venture, area or subject')
        if (top == "tasks" and not readme and st not in FINISHED
                and os.path.getsize(path) > BIG_TASK):
            problems.append(f"{rel}: the note is {os.path.getsize(path) / 1024:.1f} KB, over {BIG_TASK // 1024} KB; "
                            "move its old Progress and settled detail to history (the tasks shelf says how)")
        if top == "tasks" and not readme and st not in FINISHED and (st or os.path.dirname(rel) == "knowledge/tasks"):
            h = card.get("holder", "")
            if not (h in ("owner", "open") or HOLDER_SESSION.match(str(h))):
                problems.append(f'{rel}: holder "{h}" should be owner, open, a session link or a desktop chat\'s id')
        if top == "handoffs" and not readme:
            problems += handoff_card(lib, rel, card)
    core = os.path.join(lib.root, "CLAUDE.md")
    if os.path.exists(core) and os.path.getsize(core) > MAX_CORE:
        problems.append(f"CLAUDE.md: the core is {os.path.getsize(core) / 1024:.1f} KB, over {MAX_CORE // 1024} KB")
    skills_list = os.path.join(lib.root, "skills", "README.md")
    if os.path.exists(skills_list) and os.path.getsize(skills_list) > MAX_SKILLS_LIST:
        problems.append(f"skills/README.md: the skills list is {os.path.getsize(skills_list) / 1024:.1f} KB, over {MAX_SKILLS_LIST // 1024} KB; "
                        "move skills into topic lists in skills/lists/, linked from it")
    problems += skill_links(lib)
    problems += skill_shape(lib)
    problems += skill_lists(lib)
    problems += history_links(lib)
    return problems


def handoff_card(lib, rel, card):
    """A hand-off's card: its kind, a status, and the hand-off before it, if it names one, still there."""
    out = []
    if card.get("kind") not in HANDOFF_KINDS:
        out.append(f'{rel}: kind "{card.get("kind", "")}" should be {", ".join(HANDOFF_KINDS[:-1])} or {HANDOFF_KINDS[-1]}')
    if not card.get("status"):
        out.append(f"{rel}: no status ({', '.join(sorted(STATUSES['handoffs']))})")
    before = card.get("before")
    if before:
        name = os.path.basename(str(before))
        name = name if name.endswith(".md") else name + ".md"
        shelf = os.path.join(lib.know, "handoffs")
        if not any(os.path.isfile(os.path.join(shelf, d, name)) for d in ("", "history")):
            out.append(f'{rel}: before "{before}" isn\'t a hand-off on the shelf or in its history/')
    return out


OWNER_MADE = re.compile(r"^\s+owner-made:\s*[\"']?(?:true|yes)[\"']?\s*$", re.I | re.M)


def owner_made(folder):
    """True for the owner's own skill, marked in its front matter's metadata with owner-made: "true". It's
    never shared, so it may link the brain's notes, and check leaves those links alone."""
    try:
        with open(os.path.join(folder, "SKILL.md"), encoding="utf-8") as fh:
            text = fh.read().replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError):
        return False
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return bool(m and OWNER_MADE.search(m.group(1)))


def skill_links(lib):
    """Skills linking into knowledge/, apart from the machinery skills, the owner's own marked as theirs, and cited decisions."""
    out = []
    skills = os.path.join(lib.root, "skills")
    if not os.path.isdir(skills):
        return out
    for dirpath, _, files in os.walk(skills):
        name = os.path.relpath(dirpath, skills).split(os.sep)[0]
        if name in MACHINERY or name == "." or owner_made(os.path.join(skills, name)):  # the skills list itself is the brain's own
            continue
        for f in files:
            if not f.endswith(".md"):
                continue
            path = os.path.join(dirpath, f)
            try:
                with open(path, encoding="utf-8") as fh:
                    text = FENCE.sub("", fh.read())
            except UnicodeDecodeError:
                continue
            for target in LINK.findall(text):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                    continue
                dest = os.path.normpath(os.path.join(dirpath, target.split("#")[0]))
                inside = os.path.relpath(dest, lib.know)
                if inside.startswith("..") or inside.startswith("decisions"):
                    continue
                out.append(f"{lib.rel(path)}: a skill links into the notes ({target}); skills stay general, so name the note "
                           "in words (or, in the owner's own skill, mark it as theirs: the brain spec's \"A skill\")")
    return out


def copied_skills(lib):
    """The folders in skills/ that the lines of skills/lists/sources.md link: every copied skill, and the
    shared files they use. It's the record of what's copied (26 Oct 2026); before, the brain went by the
    headings in skills/README.md, which an owner's brain tripped over. A link in its prose doesn't count."""
    path = os.path.join(lib.root, "skills", "lists", "sources.md")
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        lines = [l for l in FENCE.sub("", fh.read()).split("\n") if l.lstrip().startswith("- ")]
    found = set()
    for target in [t for l in lines for t in LINK.findall(l)]:
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
            continue
        top = os.path.normpath(os.path.join("lists", target.split("#")[0])).split(os.sep)[0]
        if top not in (".", "..", "lists"):
            found.add(top)
    return found


def own_skills(lib):
    """The brain's own skills: every skill folder the record of copied skills doesn't name."""
    copied = copied_skills(lib)
    return [n for n in all_skills(lib) if n not in copied]


def skill_lists(lib):
    """Every skill, the brain's own and copied, has a line in a topic list in skills/lists/ (26 Oct 2026),
    and a source's "From" line with its commit is only in sources.md, where skill_updates.py reads it."""
    folder = os.path.join(lib.root, "skills", "lists")
    skills = all_skills(lib)
    if not skills:
        return []
    listed, out = set(), []
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not f.endswith(".md") or f == "sources.md":
            continue
        with open(os.path.join(folder, f), encoding="utf-8") as fh:
            text = FENCE.sub("", fh.read())
        for line in text.split("\n"):
            if line.lstrip().startswith("- "):
                listed |= set(re.findall(r"\]\(\.\./([a-z0-9-]+)/SKILL\.md\)", line))
        if SOURCE_LINE.search(text):
            out.append(f"skills/lists/{f}: a source's \"From\" line with its commit; it goes in skills/lists/sources.md, the record of copied skills")
    for name in skills:
        if name not in listed:
            out.append(f"skills/{name}: no line in a topic list in skills/lists/; add one (under \"The brain's own\" if it's the brain's own)")
    # A list is named for a kind of job or a tool, never a venture or project: projects end and the list goes stale with them.
    # A venture's folder and a project's folder inside it count, nothing deeper: a folder further in
    # (a project's media/ or code/) has a plain name that a list for that kind of job shares.
    shelf = os.path.join(lib.root, "knowledge", "ventures")
    projects = set()
    for dirpath, dirnames, _ in os.walk(shelf):
        dirnames[:] = [d for d in dirnames if d != "history"]
        projects |= set(dirnames)
        if dirpath != shelf:
            dirnames[:] = []  # a venture's own folders are taken; go no deeper
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if f.endswith(".md") and f[:-3] in projects:
            out.append(f"skills/lists/{f}: named like a venture or project folder; split it into lists by kind of job, "
                       "and link those from the venture's note (the brain spec's \"A skill\")")
    return out


def skill_text(lib, name, file="SKILL.md"):
    path = os.path.join(lib.root, "skills", name, file)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def all_skills(lib):
    """Every folder in skills/ with a SKILL.md, the brain's own and the copied ones."""
    skills = os.path.join(lib.root, "skills")
    if not os.path.isdir(skills):
        return []
    return sorted(n for n in os.listdir(skills) if os.path.isfile(os.path.join(skills, n, "SKILL.md")))


def count_lessons(text):
    return sum(1 for line in text.split("\n") if line.startswith("- "))


def skill_shape(lib):
    """The brain's own skills stay under MAX_SKILL_LINES, and an old LESSONS.md and its skill's link to it go together."""
    out, own = [], set(own_skills(lib))
    for name in all_skills(lib):
        text = skill_text(lib, name)
        lessons_md = skill_text(lib, name, "LESSONS.md")
        rel = f"skills/{name}/SKILL.md"
        lines = text.count("\n")
        if name in own and lines > MAX_SKILL_LINES:
            out.append(f"{rel}: {lines} lines, over {MAX_SKILL_LINES}; take lines out, or move detail into a file it links")
        plain = FENCE.sub("", text)
        link = LESSONS_LINK.search(plain)
        if lessons_md is None:
            if link:
                out.append(f"{rel}: links LESSONS.md, but there isn't one; drop the link")
            continue
        if not link:
            out.append(f"skills/{name}/LESSONS.md: {rel} doesn't link it, so nobody opens it; put what earns its place into the skill, and delete it")
        elif name not in own:
            section = IN_MATTS_BRAIN.search(plain)
            if not section or link.start() < section.start():
                out.append(f"{rel}: a copied skill links LESSONS.md outside an \"In this brain\" section at its end, so it shows as changed")
    return out


def lessons(lib):
    """Every skill with a LESSONS.md, copied or not. Lessons went there until brain update 21; now the skill itself is
    fixed, so the weekly audit works each file in once and deletes it."""
    rows = []
    for name in all_skills(lib):
        text = skill_text(lib, name, "LESSONS.md")
        if text is None:
            continue
        n = count_lessons(text)
        rows.append(f"skills/{name}/LESSONS.md: {n} lesson{'s' if n != 1 else ''}")
    return sorted(rows)


def history_links(lib):
    """Live notes linking to a retired note in a history/ folder.

    Retired notes keep their own links, and an index may list its history/ shelf, but
    nothing current should send an agent to a superseded note: say where it is in words.
    """
    out = []
    marks = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    skip = ignored(lib)
    for top in (lib.root,):
        for dirpath, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d not in (".git", ".obsidian", "history") and lib.rel(os.path.join(dirpath, d)) not in skip]
            for f in files:
                if not f.endswith(".md"):
                    continue
                path = os.path.join(dirpath, f)
                try:
                    with open(path, encoding="utf-8") as fh:
                        text = marks.sub("", FENCE.sub("", fh.read()))
                except UnicodeDecodeError:
                    continue
                for target in LINK.findall(text):
                    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                        continue
                    dest = os.path.relpath(os.path.normpath(os.path.join(dirpath, target.split("#")[0])), lib.root)
                    parts = dest.split(os.sep)
                    if "history" in parts[:-1] and parts[-1] != "README.md":
                        out.append(f"{lib.rel(path)}: links to a retired note ({target}); say where it is in words instead")
    return out


def one_way_decisions(lib):
    """Pairs (later, earlier) of current decisions where the later links to the earlier, not back.

    Added 25 Oct 2026, after the flat-copy test: agents stopped at the 22 Oct "no editing
    rules" note, which said nothing of the six effects the 24 Oct note took off the table.
    The 24 Oct note linked to the 22 Oct one, but not the other way. A later decision that
    changes, narrows or adds to an earlier one should be named in it, so an agent who finds
    the earlier one first isn't misled. Pairs read and found to be plain references are
    listed in checked_links.txt as `later -> earlier`, and not reported again.
    """
    checked = set()
    listed = os.path.join(lib.root, CHECKED_LINKS)
    if os.path.exists(listed):
        with open(listed, encoding="utf-8") as fh:
            for line in fh:
                line = line.split("#")[0].strip()
                if " -> " in line:
                    checked.add(tuple(part.strip() for part in line.split(" -> ", 1)))
    current = {}
    for path, card in lib.all_notes():
        name = os.path.basename(path)
        if lib.top(path) == "decisions" and card.get("status") == "current" and DATED.match(name):
            current[os.path.normpath(path)] = DATED.match(name).group(1)
    links = {}
    for path in current:
        with open(path, encoding="utf-8") as fh:
            text = FENCE.sub("", fh.read())
        links[path] = {os.path.normpath(os.path.join(os.path.dirname(path), t.split("#")[0]))
                       for t in LINK.findall(text) if not re.match(r"^[a-z][a-z0-9+.-]*:", t, re.I)}
    out = []
    for later, day in sorted(current.items()):
        for earlier in sorted(links[later]):
            if earlier in current and current[earlier] < day and later not in links[earlier]:
                pair = (lib.rel(later), lib.rel(earlier))
                if pair not in checked:
                    out.append(pair)
    return out


# audit ------------------------------------------------------------------------

def git(lib, *args):
    try:
        return subprocess.check_output(["git", "-C", lib.root, *args], stderr=subprocess.DEVNULL).decode("utf-8", "replace")
    except (OSError, subprocess.CalledProcessError):
        return ""


def ignored(lib):
    """The folders and files git ignores (another project's clone, private files kept beside the notes), as paths from
    the root: they aren't part of the brain, so its checks pass over them. Empty where git can't say."""
    out = git(lib, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory")
    return {p.rstrip("/") for p in out.split("\0") if p}


def shallow_edge(lib):
    """In a shallow clone (a cloud session's, say): (the commits its history stops at, the day of the newest of them).
    Each of those commits looks as if it added every file, so the audit leaves them out. (set(), None) in a whole clone."""
    if git(lib, "rev-parse", "--is-shallow-repository").strip() != "true":
        return set(), None
    path = git(lib, "rev-parse", "--git-path", "shallow").strip()
    try:
        with open(path if os.path.isabs(path) else os.path.join(lib.root, path), encoding="utf-8") as fh:
            edge = set(fh.read().split())
    except OSError:
        edge = set()
    days = [to_date(git(lib, "show", "-s", "--format=%cs", c).strip()) for c in edge]
    return edge, max([d for d in days if d], default=date.today())


def changes_by_note(lib, first, edge):
    """Every note's changes since the day `first`, from one read of the history: {path now: [(commit time, lines), ...]},
    and {an earlier path: the path it has now} for the notes moved since. Renames are followed from the newest commit
    back, so a moved note keeps its changes. One git call a note took over 20 minutes on a big brain; this takes
    seconds. The repo's own Actions, and the commits a shallow clone stops at, are left out."""
    log = git(lib, "-c", "core.quotepath=off", "-c", "diff.renameLimit=5000", "log", "--numstat", "-M",
              "--format=@%H %ct %an", f"--since={first.isoformat()}T00:00:00Z", "--", "knowledge")
    now, out, skip, when = {}, {}, False, 0  # now: a path as it was at this point in the history -> the path it has today
    for row in log.splitlines():
        if row.startswith("@"):
            commit, _, rest = row[1:].partition(" ")
            stamp, _, author = rest.partition(" ")
            when, skip = int(stamp), commit in edge or author.startswith("github-actions")
            continue
        parts = row.split("\t")
        if len(parts) != 3:
            continue
        old = new = parts[2]
        if " => " in new:
            m = re.match(r"(.*)\{(.*) => (.*)\}(.*)$", new)
            if m:
                old, new = ((m.group(1) + m.group(i) + m.group(4)).replace("//", "/") for i in (2, 3))
            else:
                old, new = new.split(" => ")
        today = now.get(new, new)
        if old != new:
            now[old] = today
        if not skip and parts[0].isdigit():
            out.setdefault(today, []).append((when, int(parts[0]) + int(parts[1])))
    return out, now


def finished_since(lib, since, edge):
    """The paths, as they were then, whose card's status became a finished one since `since`."""
    out, skip, path = set(), False, None
    for row in git(lib, "-c", "core.quotepath=off", "log", "-p", "-U0", "-M", "-G^status:", "--format=@%H",
                   f"--since={since.isoformat()}T00:00:00Z", "--", "knowledge").splitlines():
        if re.match(r"@[0-9a-f]{40,}$", row):
            skip = row[1:] in edge
        elif row.startswith("+++ "):
            path = row[6:]
        elif not skip and re.match(r"\+status:\s*(" + "|".join(FINISHED) + r")\s*$", row):
            out.add(path)
    return out


def audit(lib, since):
    """Notes changed by more than about 20 lines since their card's date, and tasks finished since `since`.
    In a shallow clone it counts what the clone's history holds, and also returns what it couldn't see:
    (changed, finished, a line to print or None)."""
    # A shallow clone's oldest commit adds every file, so every note would look changed (an audit once listed 151 instead of 2).
    edge, reach = shallow_edge(lib)
    notes = [(path, card, lib.rel(path), to_date(card.get("updated"))) for path, card in lib.all_notes()]
    changes, moved = changes_by_note(lib, min([c for _, _, _, c in notes if c] + [since]), edge)
    done = {moved.get(rel, rel) for rel in finished_since(lib, since, edge)}  # a task finished, then moved to history/, counts
    changed, finished, unseen = [], [], 0
    for path, card, rel, checked in notes:
        if checked:
            after = datetime(checked.year, checked.month, checked.day, tzinfo=timezone.utc).timestamp() + 86400
            lines = sum(n for when, n in changes.get(rel, []) if when >= after)
            if lines > 20:
                changed.append(f"{rel}: {lines} lines changed since its card was checked ({card.get('updated')})")
            elif reach and checked < reach:
                unseen += 1  # changes between its card's date and where this clone's history starts can't be counted
        if lib.top(path) == "tasks" and card.get("status") in FINISHED and rel in done:
            finished.append(f"{rel}: {card.get('status')}: {card.get('about', '')}")
    note = None
    if reach:
        day = f"{reach.day} {reach:%b %Y}"
        note = (f"This clone is shallow: its history starts on {day}, so changes before then aren't counted. "
                + (f"{unseen} note{'s' if unseen != 1 else ''} with a card checked before {day} may have changed more than shown"
                   if unseen else "Every note's card was checked since, so the list of changed notes is whole")
                + ("" if since >= reach else f", and a task finished before {day} isn't listed")
                + ". For the whole picture: `git fetch --unshallow origin main`, then run this again. The rest below doesn't need the history.")
    return changed, finished, note


# What slips (for the weekly tidy-up) -------------------------------------------
# Added after a health check of brains a few weeks old: status stacked in tasks, the owner's
# answers and research kept in tasks, lessons left in Watch-outs, replaced plans still current,
# and code and media in knowledge/. Each list is for the tidy-up's agent to read and judge;
# the brain spec's "Saving knowledge" says where each thing belongs.

BIG_TASK = 14 * 1024     # a task note past this is carrying more than its status
BIG_PART = 3 * 1024      # one status part (Where it stands, Next...) past this is stacked, not rewritten
MAX_PROGRESS = 10        # Progress lines before all but the last KEEP_PROGRESS go to history
KEEP_PROGRESS = 5        # moving at 10 down to 5 means a move every few stages, not every chat
BIG_IDEA = 2 * 1024      # a graduated idea past this is still a full plan
BIG_LOG = 10 * 1024      # a log or a running answers.md past this sheds its old entries to history
BIG_DECISION = 6 * 1024  # a decision note past this carries the work's log or long dictation, which the deep audit then has to read
STATUS_PARTS = ("Where it stands", "Next", "Waiting on", "Where everything is")
# Not .html (a page for the owner is an HTML file) or .ps1 (a command for the owner to paste)
CODE = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".css", ".sql", ".sh", ".bat", ".php", ".rb",
        ".go", ".rs", ".java", ".c", ".cpp", ".json", ".yml", ".yaml", ".toml", ".csv", ".ipynb"}
MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".mov", ".webm", ".mkv", ".mp3", ".wav",
         ".m4a", ".zip", ".7z", ".rar", ".glb", ".gltf", ".fbx", ".obj", ".psd", ".blend", ".bin", ".onnx", ".pt"}
TOP_LEVEL = {"CLAUDE.md", "README.md", "skills", "knowledge", ".github", ".obsidian", ".claude", ".git", ".gitignore",
             ".gitattributes", "LICENSE", "AGENTS.md"}
REPLACES = re.compile(r"\b(replaces|replaced|supersedes|superseded|overrides|overridden|overturns)\b", re.I)
A_DATE = re.compile(r"\b(\d{1,2} [A-Z][a-z]{2,8} \d{4})\b")
TIMED = re.compile(r"\b(until|till|by|before|ahead of|due|next)\s+(?:the\s+)?(\d{1,2} [A-Z][a-z]{2,8} \d{4})")
AGENTS_CALL = re.compile(r"agent'?s (own )?call|agent's own", re.I)


def sections(text):
    """{heading: body} for each `## ` part of a note."""
    out, name = {}, None
    for line in FENCE.sub("", text).split("\n"):
        m = re.match(r"^## +(.+?)\s*$", line)
        if m:
            name = m.group(1)
            out[name] = []
        elif name:
            out[name].append(line)
    return {k: "\n".join(v).strip("\n") for k, v in out.items()}


def bullets(body):
    return [l for l in body.split("\n") if re.match(r"^\s{0,1}[-*] ", l)]


def live(lib, path, card):
    return "history" not in lib.rel(path).split("/")[:-1] and card.get("status") not in FINISHED


def kb(n):
    return f"{n / 1024:.0f} KB"


def slipped(lib, since, finished=()):
    """The lists of what slipped through, as [(title, what to do, [lines])], for the weekly tidy-up.
    `finished` is the rel paths of tasks finished since `since` (from audit())."""
    today = date.today()
    big, answers, bulky, decided, watch, clash, cites, graduated, dated, stray = ([] for _ in range(10))
    retired = {}  # superseded decisions still on a live shelf, by folder
    current = {}
    texts = {}
    checked = set()
    listed = os.path.join(lib.root, CHECKED_LINKS)
    if os.path.exists(listed):
        with open(listed, encoding="utf-8") as fh:
            for line in fh:
                line = line.split("#")[0].strip()
                if " -> " in line:
                    checked.add(tuple(part.strip() for part in line.split(" -> ", 1)))
    for path, card in lib.all_notes():
        rel = lib.rel(path)
        try:
            with open(path, encoding="utf-8") as fh:
                texts[rel] = fh.read()
        except (OSError, UnicodeDecodeError):
            continue
        if lib.top(path) == "decisions" and card.get("status") in ("current", "partly-superseded"):
            current[os.path.normpath(path)] = card
    superseded = {os.path.normpath(p) for p, c in lib.all_notes() if lib.top(p) == "decisions" and c.get("status") == "superseded"}
    for path, card in lib.all_notes():
        rel = lib.rel(path)
        text = texts.get(rel)
        if text is None:
            continue
        top, name, size = lib.top(path), os.path.basename(path), len(text.encode("utf-8"))
        if name == "README.md" and top == "tasks":
            continue  # the shelf's page and index, not a task
        parts = sections(text)
        if rel in finished and top == "tasks":
            n = len(bullets(parts.get("Watch-outs", "")))
            if n:
                watch.append(f"{rel}: {n} watch-out{'s' if n != 1 else ''}")
        in_history = "history" in rel.split("/")[:-1]
        if top == "ideas" and card.get("status") == "graduated" and size > BIG_IDEA and not in_history:
            graduated.append(f"{rel}: {kb(size)}")  # graduated counts as finished, but an old plan still reads as current
        if top == "decisions" and card.get("status") == "superseded" and not in_history and name != "README.md":
            retired[os.path.dirname(rel) + "/"] = retired.get(os.path.dirname(rel) + "/", 0) + 1
        if not live(lib, path, card):
            continue
        # Status stacked or swollen
        if top == "tasks" and size > BIG_TASK:
            big.append(f"{rel}: {kb(size)} in all")
        for part in STATUS_PARTS if top == "tasks" else ("Where it stands",):
            body = parts.get(part, "")
            if len(body.encode("utf-8")) > BIG_PART:
                big.append(f"{rel}: its \"{part}\" is {kb(len(body.encode('utf-8')))}")
        progress = len(bullets(parts.get("Progress", "")))
        if progress > MAX_PROGRESS:
            big.append(f"{rel}: {progress} Progress lines")
        if (name == "answers.md" or "log" in name) and size > BIG_LOG:
            answers.append(f"{rel}: {kb(size)}")
        elif top == "decisions" and name != "README.md" and size > BIG_DECISION:
            bulky.append(f"{rel}: {kb(size)}")
        # The owner's answers left in a task
        if top == "tasks":
            lines = [b for b in bullets(parts.get("Decisions", "")) if not AGENTS_CALL.search(b)]
            loose = [b for b in lines if "decisions/" not in b]
            if loose:
                decided.append(f"{rel}: {len(loose)} of {len(lines)} decision line{'s' if len(lines) != 1 else ''} link nothing on the decisions shelf")
        # Replaced decisions still standing, or still cited
        links = {os.path.normpath(os.path.join(os.path.dirname(path), t.split("#")[0]))
                 for t in LINK.findall(FENCE.sub("", text)) if not re.match(r"^[a-z][a-z0-9+.-]*:", t, re.I)}
        if os.path.normpath(path) in current:
            for line in FENCE.sub("", text).split("\n"):
                if REPLACES.search(line):
                    for t in LINK.findall(line):
                        dest = os.path.normpath(os.path.join(os.path.dirname(path), t.split("#")[0]))
                        pair = f"{rel} -> {lib.rel(dest)}"
                        if (dest in current and dest != os.path.normpath(path) and current[dest].get("status") == "current"
                                and pair not in clash and (rel, lib.rel(dest)) not in checked):
                            clash.append(pair)
        elif top != "decisions" and not DATED.match(name):  # a dated note is a record of its day
            for dest in sorted(links & superseded):
                cites.append(f"{rel} cites {lib.rel(dest)}")
        # Old plans and dates still reading as current
        due = to_date(card.get("due"))
        if top == "decisions":
            pass  # a decision's dates are when it was made
        elif due and due < today:
            dated.append(f"{rel}: due {card.get('due')}")
        else:
            for m in TIMED.finditer(card.get("about", "") or ""):
                d = to_date(m.group(2))
                if d and d < today:
                    dated.append(f"{rel}: its card says \"{m.group(1)} {m.group(2)}\"")
                    break
    # Code and media in knowledge/, and anything else at the top level
    added = set(git(lib, "log", "--diff-filter=A", "--name-only", "--format=", f"--since={since.isoformat()}T00:00:00Z", "--", "knowledge").split())
    code, media = {}, {}
    for dirpath, dirnames, files in os.walk(lib.know):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d != "history"]
        for f in files:
            full = os.path.join(dirpath, f)
            rel, ext = lib.rel(full), os.path.splitext(f)[1].lower()
            if ext in CODE:
                code.setdefault(lib.rel(dirpath) + "/", []).append(f)
            elif (ext in MEDIA or os.path.getsize(full) > 1024 * 1024) and rel in added:
                media.setdefault(lib.rel(dirpath) + "/", []).append(os.path.getsize(full))
    media = [f"{d}: {len(ns)} file{'s' if len(ns) != 1 else ''}, {sum(ns) / 1048576:.1f} MB" for d, ns in sorted(media.items())]
    code = [f"{d}: {', '.join(sorted(fs)) if len(fs) <= 3 else f'{len(fs)} code files'}" for d, fs in sorted(code.items())]
    skip = ignored(lib)
    for f in sorted(os.listdir(lib.root)):
        if f not in TOP_LEVEL and f not in skip:
            stray.append(f"{f}{'/' if os.path.isdir(os.path.join(lib.root, f)) else ''}: not one of the brain's top-level parts")
    for dirpath, dirnames, files in os.walk(lib.root):
        dirnames[:] = [d for d in dirnames if d != ".git" and lib.rel(os.path.join(dirpath, d)) not in skip]
        for f in files:
            if f.startswith("Untitled"):
                stray.append(lib.rel(os.path.join(dirpath, f)))
    # Session branches already merged into main
    branches = []
    if git(lib, "rev-parse", "--is-shallow-repository").strip() == "true":
        branches.append("This clone is shallow, so merged branches can't be told: `git fetch --unshallow origin main` first.")
    else:
        for ref in git(lib, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/").split():
            b = ref.split("/", 1)[1] if "/" in ref else ref
            if b in ("main", "HEAD", "origin") or ref == "origin":
                continue
            last = to_date(git(lib, "log", "-1", "--format=%cs", ref).strip())
            if last and (today - last).days < 2:
                continue  # its session may still be going
            if subprocess.call(["git", "-C", lib.root, "merge-base", "--is-ancestor", ref, "origin/main"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                branches.append(b)
    return [
        ("Status swollen or stacked", f"rewrite the status in place; move research out to its own note; past {MAX_PROGRESS} Progress lines, first put what's still true in them into the status, Watch-outs or Decisions, then move all but the last {KEEP_PROGRESS} to the project's history/ with a pointer line at the top of Progress", big),
        ("Logs and answers.md past 10 KB", "move old or replaced entries to the shelf's history/, saying where", answers),
        ("Decision notes past 6 KB", "a few a week: move the agents' working notes to the project's shelf, linked; clean the owner's quotes, the raw to history/words-YYYY-MM.md", bulky),
        ("Superseded decisions on live shelves", "move them to the folder's history/ with move.py and reword live links; merge a chain or two into one current note",
         [f"{d}: {n} superseded" for d, n in sorted(retired.items())]),
        ("The owner's answers left in tasks", "move each to the project's decisions answers.md (or a note of its own), and link it from the task", decided),
        ("Watch-outs in tasks finished since then", "one about how to do a kind of job goes into that skill; the rest stays", watch),
        ("Current decisions that say they replace another current one", f"mark the older superseded or partly-superseded and fix what cites it; a pair that's only a reference goes in {CHECKED_LINKS}", clash),
        ("Notes citing a superseded decision", "point them at the decision that replaced it, or reword", cites),
        ("Graduated ideas still a full plan", "move the detail to its project, cut the idea to a pointer", graduated),
        ("Notes whose date has passed", "update, close or mark done", dated),
        ("Code files in knowledge/", "move to the project's own repo (brain spec: a project with code gets its own repo), or the PC", code),
        ("Big or media files added to knowledge/ since then", "move to the project's repo or the PC, unless it's a note's raw original", media),
        ("Stray files", "move into a shelf, or delete if empty", stray),
        ("Branches already merged into main, untouched for two days", "delete them: `git push origin --delete <branch>`", branches),
    ]


# The command line -------------------------------------------------------------

def main(argv=None):
    p = argparse.ArgumentParser(description="Build, search and check the knowledge library.")
    p.add_argument("--root", default=REPO, help="the repo to work on (default: this one)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    f = sub.add_parser("find")
    f.add_argument("--shelf")
    f.add_argument("--tag")
    f.add_argument("--status")
    f.add_argument("--holder")
    f.add_argument("--text")
    f.add_argument("--all", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("--strict", action="store_true")
    a = sub.add_parser("audit")
    a.add_argument("--since", required=True)
    args = p.parse_args(argv)
    lib = Library(args.root)

    if args.cmd == "build":
        build(lib)
    elif args.cmd == "find":
        hits = find(lib, args.shelf, args.tag, args.status, args.holder, args.text, args.all)
        print("\n".join(hits) if hits else "Nothing matches.")
    elif args.cmd == "check":
        problems = check(lib)
        print(f"Library check: {len(problems)} problem{'s' if len(problems) != 1 else ''}.")
        for pr in problems:
            print("  " + pr)
        return 1 if problems and args.strict else 0
    elif args.cmd == "audit":
        since = to_date(args.since)
        if not since:
            sys.exit(f'--since "{args.since}" isn\'t a date like 17 Oct 2026')
        changed, finished, note = audit(lib, since)
        if note:
            print(note)
        print(f"Notes changed a lot since their card was checked: {len(changed)}")
        for c_ in changed:
            print("  " + c_)
        print(f"Tasks finished since {since.day} {since:%b %Y}: {len(finished)}")
        for f_ in finished:
            print("  " + f_)
        waiting = lessons(lib)
        print(f"Old LESSONS.md files: {len(waiting)}" + (" (put what earns its place into the skill, then delete the file and its link)" if waiting else ""))
        for w in waiting:
            print("  " + w)
        pairs = one_way_decisions(lib)
        print(f"Later decisions linking to an earlier one that doesn't link back: {len(pairs)}")
        for later, earlier in pairs:
            print(f"  {later} -> {earlier}")
        if pairs:
            print(f"  If the later one changes or adds to the earlier, say so in the earlier; if it only refers to it, add the pair to {CHECKED_LINKS}.")
        print("\nWhat slipped through (read each, and judge):")
        for title, todo, lines in slipped(lib, since, [f_.split(":", 1)[0] for f_ in finished]):
            print(f"{title}: {len(lines)}" + (f" ({todo})" if lines else ""))
            for line in lines:
                print("  " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
