#!/usr/bin/env python3
"""A small test of library.py: build, find and check a throwaway knowledge/ tree.

Run it from anywhere: python3 skills/brain-spec/test_library.py
It makes the tree in a temporary folder and never touches the brain itself.
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library  # noqa: E402

SHELF = """---
about: "{about}"
updated: 19 Oct 2026
---
# {title}

<!-- index:start -->
<!-- index:end -->
"""


def note(about, **fields):
    lines = ["---", f'about: "{about}"']
    lines += [f"{k}: {v}" for k, v in fields.items()]
    if "updated" not in fields:
        lines.append("updated: 19 Oct 2026")
    return "\n".join(lines + ["---", "# A note", ""])


class LibraryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = self.tmp.name
        files = {
            "CLAUDE.md": "# The core\n",
            "knowledge/README.md": SHELF.format(about="The library.", title="Knowledge"),
            "knowledge/tasks/README.md": SHELF.format(about="What's in flight.", title="Tasks"),
            "knowledge/tasks/send-pack.md": note("The owner sends the pack.", tags="[plumbing]", status="open",
                                                 holder="owner", due="23 Oct 2026"),
            "knowledge/tasks/build-site.md": note("Build the site.", tags="[bakery]", status="doing",
                                                  holder="https://claude.ai/code/session_x"),
            "knowledge/tasks/old-job.md": note("An old job.", status="done", holder="open"),
            "knowledge/tasks/bad-holder.md": note("Nobody knows.", status="open", holder="bob"),
            "knowledge/tasks/desktop-job.md": note("A desktop chat's job.", status="doing",
                                                   holder="local_01234567-89ab-4cde-8f01-23456789abcd (desktop app)"),
            "knowledge/tasks/desktop-link.md": note("The same, by its link.", status="doing",
                                                    holder="claude://claude.ai/chat/local_01234567-89ab-4cde-8f01-23456789abcd"),
            "knowledge/tasks/build-site/README.md": SHELF.format(about="The site task's files.", title="Its files"),
            "knowledge/tasks/build-site/colours.md": note("The colours picked, beside the task: no status, so no holder."),
            "knowledge/ventures/README.md": SHELF.format(about="Things with a goal.", title="Ventures"),
            "knowledge/ventures/bakery/README.md": SHELF.format(about="The store.", title="Bakery"),
            "knowledge/ventures/bakery/order-flow.md": note("How an order flows.", tags="[bakery, money]"),
            "knowledge/ventures/plumbing.md": note("The plumbing venture."),
            "knowledge/ventures/lab/README.md": SHELF.format(about="The lab.", title="Lab"),
            "knowledge/ventures/lab/robot/README.md": SHELF.format(about="A project in the lab.", title="Robot"),
            "knowledge/ventures/lab/history/README.md": SHELF.format(about="Old notes.", title="History"),
            "knowledge/ventures/lab/history/first-plan.md": note("An old plan. " * 30, status="done (all live)", tags="[nowhere-now]"),
            "knowledge/tasks/build-robot.md": note("Build the robot.", tags="[lab, robot]", status="open",
                                                   holder="open"),
            "knowledge/areas/README.md": SHELF.format(about="Ongoing things.", title="Areas"),
            "knowledge/areas/money.md": note("The money picture."),
            "knowledge/decisions/README.md": SHELF.format(about="What the owner decided.", title="Decisions"),
            "knowledge/decisions/2026-10-17-older.md": note("An older one.", status="current"),
            "knowledge/decisions/2026-10-18-newer.md": note("A newer one.", status="current", tags="[nowhere]"),
            "knowledge/decisions/2026-10-01-gone.md": note("Replaced.", status="superseded"),
            "knowledge/ideas/README.md": SHELF.format(about="Not started yet.", title="Ideas"),
            "knowledge/ideas/no-card.md": "# No card here\n",
            "knowledge/ideas/odd.md": note("A strange status.", status="current"),
            "knowledge/people/notes.txt": "not a note, and its folder has no README\n",
            "knowledge/ventures/bakery/media/photos/cake.jpg": "a folder of files needs no README\n",
            "knowledge/ventures/lab/drafts/plan.md": note("A note, so its folder needs a README."),
            "skills/README.md": "# Skills\n## The main ones\n- [brain-spec](brain-spec/SKILL.md): the spec.\n"
                                "## The lists by topic\n- [Work](lists/work.md): everything.\n",
            "skills/lists/work.md": "# Work\n## The brain's own\n- [brain-spec](../brain-spec/SKILL.md): the spec.\n"
                                    "- [other](../other/SKILL.md), [long](../long/SKILL.md): two more.\n"
                                    "Not a line: [plain](../plain/SKILL.md).\n"
                                    "## Copied\nFrom [a/b](https://github.com/a/b), commit `abc1234`, copied 1 Oct 2026.\n"
                                    "- [copied](../copied/SKILL.md): kept as it came. [tidy](../tidy/SKILL.md), [ghost](../ghost/SKILL.md).\n",
            "skills/lists/robot.md": "# Robot\n- [brain-spec](../brain-spec/SKILL.md): the spec.\n",
            "skills/lists/sources.md": "# Where they came from\nSee [brain-spec](../brain-spec/SKILL.md).\n## a/b\n"
                                       "From [a/b](https://github.com/a/b), commit `abc1234`, copied 1 Oct 2026.\n\n"
                                       "- [copied](../copied/SKILL.md)\n- [tidy](../tidy/SKILL.md)\n- [ghost](../ghost/SKILL.md)\n",
            "skills/brain-spec/SKILL.md": "# Spec\nLessons from using this skill in the brain: [LESSONS.md](LESSONS.md).\n"
                                          "[a task](../../knowledge/tasks/send-pack.md)\n",
            "skills/brain-spec/LESSONS.md": "# Lessons: brain-spec\n*Newest at the top.*\n\n- **19 Oct 2026:** two.\n"
                                            "- **18 Oct 2026:** one.\n",
            "skills/other/SKILL.md": "[a task](../../knowledge/tasks/send-pack.md) "
                                     "[a decision](../../knowledge/decisions/2026-10-17-older.md)\n"
                                     "```\n[an example](LESSONS.md)\n```\n",
            "skills/other/LESSONS.md": "- **21 Oct 2026:** one.\n",
            "skills/mine/SKILL.md": "---\nname: mine\ndescription: \"The owner's own.\"\nmetadata:\n  owner-made: true\n---\n"
                                    "[a task](../../knowledge/tasks/send-pack.md)\n",
            "skills/long/SKILL.md": "# Long\n" + "A step.\n" * 520,
            "skills/copied/SKILL.md": "# Copied\nSee [LESSONS.md](LESSONS.md).\n## In this brain\n",
            "skills/copied/LESSONS.md": "- a lesson.\n" * 3,
            "skills/tidy/SKILL.md": "# Tidy\nSteps.\n## In this brain\n"
                                    "Lessons from using this skill in the brain: [LESSONS.md](LESSONS.md).\n",
            "skills/tidy/LESSONS.md": "- **21 Oct 2026:** one.\n",
            "skills/ghost/SKILL.md": "# Ghost\n## In this brain\n[LESSONS.md](LESSONS.md)\n",
            "skills/plain/SKILL.md": "# Plain, with no lessons\n",
        }
        for rel, text in files.items():
            path = os.path.join(root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        self.lib = library.Library(root)

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, rel):
        with open(os.path.join(self.tmp.name, rel), encoding="utf-8") as fh:
            return fh.read()

    def test_card(self):
        card = library.read_card(os.path.join(self.tmp.name, "knowledge/ventures/bakery/order-flow.md"))
        self.assertEqual(card["about"], "How an order flows.")
        self.assertEqual(card["tags"], ["bakery", "money"])
        self.assertIsNone(library.read_card(os.path.join(self.tmp.name, "knowledge/ideas/no-card.md")))
        self.assertEqual(library.to_date("19 Oct 2026").isoformat(), "2026-10-19")

    def test_build(self):
        changed = library.build(self.lib, quiet=True)
        self.assertIn("knowledge/tasks/README.md", changed)
        tasks = self.read("knowledge/tasks/README.md")
        self.assertIn("### Waiting on the owner\n- [send-pack](send-pack.md): The owner sends the pack. Due 23 Oct 2026. [plumbing]", tasks)
        self.assertIn("### Doing\n- [build-site](build-site.md)", tasks)
        self.assertNotIn("old-job", tasks)
        self.assertIn("Finished, and not listed: 1.", tasks)
        top = self.read("knowledge/README.md")
        self.assertIn("- [tasks/](tasks/README.md): What's in flight.", top)
        ventures = self.read("knowledge/ventures/README.md")
        self.assertLess(ventures.index("bakery/"), ventures.index("plumbing"))
        decisions = self.read("knowledge/decisions/README.md")
        self.assertLess(decisions.index("2026-10-18-newer"), decisions.index("2026-10-17-older"))
        self.assertNotIn("2026-10-01-gone", decisions)
        self.assertEqual(library.build(self.lib, quiet=True), [], "a second build changes nothing")

    def test_find(self):
        self.assertEqual(library.find(self.lib, holder="owner"),
                         ["knowledge/tasks/send-pack.md: The owner sends the pack."])
        bakery = library.find(self.lib, tag="bakery")
        self.assertIn("knowledge/ventures/bakery/README.md: The store.", bakery)
        self.assertIn("knowledge/tasks/build-site.md: Build the site.", bakery)
        self.assertEqual(library.find(self.lib, shelf="tasks", text="old job"), [])
        self.assertEqual(len(library.find(self.lib, shelf="knowledge/tasks", text="old job", show_all=True)), 1)
        self.assertEqual(len(library.find(self.lib, status="superseded")), 1)

    def test_check(self):
        problems = "\n".join(library.check(self.lib))
        self.assertIn("knowledge/people/: no README.md", problems)
        self.assertIn("knowledge/ventures/lab/drafts/: no README.md", problems)
        self.assertNotIn("bakery/media/", problems, "a folder holding only files needs no README")
        self.assertIn("knowledge/ideas/no-card.md: no card", problems)
        self.assertIn('knowledge/ideas/odd.md: status "current"', problems)
        self.assertIn('the tag "nowhere"', problems)
        self.assertIn('knowledge/tasks/bad-holder.md: holder "bob"', problems)
        for fine in ("desktop-job.md", "desktop-link.md", "colours.md", "history/first-plan.md"):
            self.assertNotIn(fine, problems, "a desktop chat's id or link, a task's own file, a retired card")
        self.assertIn("skills/other/SKILL.md: a skill links into the notes (../../knowledge/tasks/send-pack.md)", problems)
        self.assertNotIn("skills/brain-spec", problems)
        self.assertNotIn("skills/mine/SKILL.md: a skill links", problems, "the owner's own skill, marked, may link notes")
        self.assertNotIn("2026-10-17-older.md)", problems)
        self.assertNotIn("bakery", problems)
        self.assertNotIn("money", problems)
        self.assertNotIn('the tag "robot"', problems)
        self.assertNotIn("history", self.lib.known_tags())
        self.assertIn("skills/long/SKILL.md: 521 lines, over 500", problems)
        self.assertIn("skills/other/LESSONS.md: skills/other/SKILL.md doesn't link it", problems,
                      "a link in a code block doesn't count")
        self.assertIn("skills/copied/SKILL.md: a copied skill links LESSONS.md outside", problems)
        self.assertIn("skills/ghost/SKILL.md: links LESSONS.md, but there isn't one", problems)
        self.assertIn("skills/plain: no line in a topic list", problems, "a link outside a list item isn't a line")
        self.assertIn("skills/lists/work.md: a source's \"From\" line", problems)
        self.assertIn("skills/lists/robot.md: named like a venture or project folder", problems)
        self.assertNotIn("skills/lists/work.md: named like", problems)
        for fine in ("skills/tidy", "skills/plain/", "skills/copied/SKILL.md: 2", "skills/lists/sources.md:", "skills/other:"):
            self.assertNotIn(fine, problems)

    def test_lessons(self):
        self.assertEqual(library.own_skills(self.lib), ["brain-spec", "long", "mine", "other", "plain"], "every skill sources.md doesn't name")
        self.assertEqual(library.copied_skills(self.lib), {"copied", "tidy", "ghost"})
        self.assertEqual(library.lessons(self.lib), [  # every skill's, copied too
            "skills/brain-spec/LESSONS.md: 2 lessons",
            "skills/copied/LESSONS.md: 3 lessons",
            "skills/other/LESSONS.md: 1 lesson",
            "skills/tidy/LESSONS.md: 1 lesson",
        ])

    def test_handoffs(self):
        files = {
            "knowledge/handoffs/README.md": SHELF.format(about="Where work stands.", title="Hand-offs"),
            "knowledge/handoffs/history/README.md": SHELF.format(about="Old hand-offs.", title="History"),
            "knowledge/handoffs/history/2026-10-30-first.md": note("The first session.", kind="session", status="done"),
            "knowledge/handoffs/2026-10-31-second.md": note("The second session.", kind="session", status="picked-up",
                                                            before="2026-10-30-first.md", tags="[bakery]"),
            "knowledge/handoffs/2026-11-01-third.md": note("The third session.", kind="session", status="open",
                                                           before="2026-10-31-second"),
            "knowledge/handoffs/2026-11-01-brief.md": note("A brief.", kind="brief", status="open"),
            "knowledge/handoffs/2026-11-01-report.md": note("A report.", kind="report", status="done",
                                                            before="2026-11-01-brief.md"),
            "knowledge/handoffs/2026-11-01-odd.md": note("An odd one.", kind="letter", before="2026-09-01-lost.md"),
        }
        for rel, text in files.items():
            path = os.path.join(self.tmp.name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        library.build(self.lib, quiet=True)
        board = self.read("knowledge/handoffs/README.md")
        self.assertIn("### Open\n- [2026-11-01-third](2026-11-01-third.md): The third session. *(session)*\n"
                      "- [2026-11-01-brief](2026-11-01-brief.md): A brief. *(brief)*", board, "open ones first, newest first")
        self.assertIn("### Picked up\n- [2026-10-31-second](2026-10-31-second.md): The second session. *(session)* [bakery]", board)
        self.assertIn("- [2026-11-01-odd](2026-11-01-odd.md)\n", board, "a hand-off with no status still shows, by name only")
        self.assertNotIn("An odd one.", board)
        self.assertNotIn("2026-11-01-report", board)
        self.assertIn("Finished, and not listed: 1.", board)
        self.assertIn("- [history/](history/README.md): Old hand-offs.", board)
        problems = "\n".join(library.check(self.lib))
        self.assertIn('knowledge/handoffs/2026-11-01-odd.md: kind "letter" should be session, brief or report', problems)
        self.assertIn("knowledge/handoffs/2026-11-01-odd.md: no status", problems)
        self.assertIn('knowledge/handoffs/2026-11-01-odd.md: before "2026-09-01-lost.md" isn\'t a hand-off', problems)
        for fine in ("2026-10-31-second", "2026-11-01-third", "2026-11-01-brief", "2026-11-01-report", "history/2026-10-30"):
            self.assertNotIn(fine, problems)

    def test_board_stays_short(self):
        def write(rel, text):
            with open(os.path.join(self.tmp.name, rel), "w", encoding="utf-8") as fh:
                fh.write(text)
        write("knowledge/tasks/old-ask.md", note("The owner picks a colour.", status="open", holder="owner", updated="1 Sep 2026"))
        library.build(self.lib, quiet=True)
        tasks = self.read("knowledge/tasks/README.md")
        self.assertIn("### Waiting on the owner, untouched for a month", tasks)
        self.assertIn("- [old-ask](old-ask.md)\n", tasks, "an old owner's task is listed by name only")
        self.assertNotIn("The owner picks a colour.", tasks)
        self.assertIn("[send-pack](send-pack.md): The owner sends the pack.", tasks, "one with a date coming stays in full")

    def test_board_lines_are_cut(self):
        long = ("The shop's redesign, every page in the new design with card-to-page moves, live since 22 Nov; "
                "the phone look is done and the answers are in, with four new questions and a lot more besides that. "
                "Read before design work on the shop's pages.")
        short = library.board_about(long)
        self.assertLess(len(short), len(long))
        self.assertTrue(short.endswith("Read before design work on the shop's pages."), "the closing Read before stays")
        self.assertTrue(short.startswith("The shop's redesign, every page"))
        self.assertEqual(library.board_about("A short one. Read first."), "A short one. Read first.")
        with open(os.path.join(self.tmp.name, "knowledge/tasks/long-one.md"), "w", encoding="utf-8") as fh:
            fh.write(note(long, status="open", holder="open") + "x" * (library.BIG_TASK + 1))
        library.build(self.lib, quiet=True)
        self.assertIn(f"- [long-one](long-one.md): {short}", self.read("knowledge/tasks/README.md"))
        self.assertIn("knowledge/tasks/long-one.md: the note is", "\n".join(library.check(self.lib)))

    def test_slipped(self):
        def write(rel, text):
            path = os.path.join(self.tmp.name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        write("knowledge/tasks/build-site.md", note("Build the site.", status="doing", holder="open")
              + "## Where it stands\n" + "Still going.\n" * 400
              + "## Decisions\n- Owner: \"no subscriptions\".\n- Owner: [blue](../decisions/bakery/answers.md).\n"
              + "- Agent's call: plain CSS.\n## Progress\n" + "- a day.\n" * 21)
        write("knowledge/tasks/old-job.md", note("An old job.", status="done", holder="open") + "## Watch-outs\n- one.\n- two.\n")
        write("knowledge/decisions/2026-10-18-newer.md", note("A newer one.", status="current")
              + "This replaces [the older](2026-10-17-older.md).\n")
        write("knowledge/decisions/2026-10-19-long-one.md", note("A long one.", status="current") + "A take's notes.\n" * 800)
        write("knowledge/areas/money.md", note("The money picture.") + "See [gone](../decisions/2026-10-01-gone.md).\n")
        write("knowledge/ideas/shop.md", note("A shop.", status="graduated") + "x" * 3000)
        write("knowledge/ventures/plumbing.md", note("The plumbing venture, until 1 Jan 2020."))
        write("knowledge/ventures/bakery/till.py", "print(1)\n")
        write("Untitled.md", "")
        lists = {title: lines for title, _, lines in library.slipped(self.lib, date(2026, 10, 1), ["knowledge/tasks/old-job.md"])}
        big = lists["Status swollen or stacked"]
        self.assertTrue(any('"Where it stands"' in l for l in big) and any("21 Progress lines" in l for l in big), big)
        self.assertEqual(lists["The owner's answers left in tasks"],
                         ["knowledge/tasks/build-site.md: 1 of 2 decision lines link nothing on the decisions shelf"])
        self.assertEqual(lists["Watch-outs in tasks finished since then"], ["knowledge/tasks/old-job.md: 2 watch-outs"])
        self.assertEqual(lists["Current decisions that say they replace another current one"],
                         ["knowledge/decisions/2026-10-18-newer.md -> knowledge/decisions/2026-10-17-older.md"])
        self.assertEqual(lists["Decision notes past 6 KB"], ["knowledge/decisions/2026-10-19-long-one.md: 13 KB"])
        self.assertEqual(lists["Superseded decisions on live shelves"], ["knowledge/decisions/: 1 superseded"])
        self.assertEqual(lists["Notes citing a superseded decision"],
                         ["knowledge/areas/money.md cites knowledge/decisions/2026-10-01-gone.md"])
        self.assertEqual(lists["Graduated ideas still a full plan"], ["knowledge/ideas/shop.md: 3 KB"])
        self.assertTrue(any("send-pack.md: due" in l for l in lists["Notes whose date has passed"]))
        self.assertTrue(any("plumbing.md" in l for l in lists["Notes whose date has passed"]))
        self.assertEqual(lists["Code files in knowledge/"], ["knowledge/ventures/bakery/: till.py"])
        self.assertIn("Untitled.md", lists["Stray files"])

    def test_ignored_folders(self):
        import shutil
        import subprocess
        if not shutil.which("git"):
            self.skipTest("no git here")
        subprocess.run(["git", "init", "-q", self.tmp.name], check=True, capture_output=True)
        for rel, text in ((".gitignore", "my-site/\n"), ("my-site/Untitled.md", ""), ("my-site/notes.md", "[old](history/a.md)\n"),
                          ("loose/Untitled.md", ""), ("loose/notes.md", "[old](history/a.md)\n")):
            path = os.path.join(self.tmp.name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        lists = {title: lines for title, _, lines in library.slipped(self.lib, date(2026, 10, 1))}
        self.assertEqual(lists["Stray files"], ["loose/: not one of the brain's top-level parts", "loose/Untitled.md"])
        self.assertEqual([l.split(":")[0] for l in library.history_links(self.lib)], ["loose/notes.md"], "a folder git ignores isn't the brain's")

    def test_one_way_decisions(self):
        def write(rel, text):
            with open(os.path.join(self.tmp.name, rel), "w", encoding="utf-8") as fh:
                fh.write(text)
        older = "knowledge/decisions/2026-10-17-older.md"
        newer = "knowledge/decisions/2026-10-18-newer.md"
        write(newer, note("A newer one.", status="current") + "It narrows [the older](2026-10-17-older.md).\n")
        write("knowledge/decisions/2026-10-01-gone.md", note("Replaced.", status="superseded") + "[newer](2026-10-18-newer.md)\n")
        self.assertEqual(library.one_way_decisions(self.lib), [(newer, older)])
        write(os.path.join("skills", "brain-spec", "checked_links.txt"), f"# read by the audit\n{newer} -> {older}  # only a reference\n")
        self.assertEqual(library.one_way_decisions(self.lib), [], "a checked pair isn't reported again")
        os.remove(os.path.join(self.tmp.name, "skills", "brain-spec", "checked_links.txt"))
        write(older, note("An older one.", status="current") + "Narrowed by [the newer](2026-10-18-newer.md).\n")
        self.assertEqual(library.one_way_decisions(self.lib), [], "a link back answers it")

    def git(self, *args, day=None, cwd=None):
        """git in the throwaway tree, with a commit's date if `day` is given."""
        if not shutil.which("git"):
            self.skipTest("no git here")
        env = dict(os.environ, GIT_AUTHOR_DATE=f"{day}T12:00:00Z", GIT_COMMITTER_DATE=f"{day}T12:00:00Z") if day else None
        subprocess.run(["git", "-c", "user.name=A test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false", *args],
                       cwd=cwd or self.tmp.name, env=env, check=True, capture_output=True)

    def test_audit_follows_a_moved_note(self):
        root, git = self.tmp.name, self.git

        def write(rel, text):
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
                fh.write(text)
        body = "".join(f"Step {i} of the site, and what it took.\n" for i in range(40))
        site = dict(tags="[bakery]", holder="open")
        write("knowledge/tasks/build-site.md", note("Build the site.", status="doing", **site) + body)
        git("init", "-q")
        git("add", "-A")
        git("commit", "-q", "-m", "start", day="2026-10-18")
        write("knowledge/tasks/build-site.md", note("Build the site.", status="done", **site) + body + "And it's live.\n" * 30)
        git("commit", "-qam", "finished", day="2026-10-25")
        os.makedirs(os.path.join(root, "knowledge", "tasks", "history"))
        git("mv", "knowledge/tasks/build-site.md", "knowledge/tasks/history/build-site.md")
        git("commit", "-qm", "moved", day="2026-10-27")
        moved = "knowledge/tasks/history/build-site.md"
        changed, finished, _ = library.audit(self.lib, date(2026, 10, 20))
        self.assertEqual([c.split(":")[0] for c in changed], [moved], "its changes before the move count")
        self.assertEqual([f.split(":")[0] for f in finished], [moved], "finished, then moved")
        self.assertEqual(library.audit(self.lib, date(2026, 10, 26))[1], [], "finished before the day asked about")

    def test_audit_in_a_shallow_clone(self):
        root, git = self.tmp.name, self.git

        def grow(rel, day):
            with open(os.path.join(root, rel), "a", encoding="utf-8") as fh:
                fh.write("A new line.\n" * 30)
            git("add", "-A")
            git("commit", "-q", "-m", "more", day=day)

        git("init", "-q")
        git("add", "-A")
        git("commit", "-q", "-m", "start", day="2026-10-18")
        grow("knowledge/areas/money.md", "2026-10-25")
        grow("knowledge/ventures/plumbing.md", "2026-10-28")
        changed, _, note_ = library.audit(self.lib, date(2026, 10, 20))
        self.assertEqual(sorted(c.split(":")[0] for c in changed), ["knowledge/areas/money.md", "knowledge/ventures/plumbing.md"])
        self.assertIsNone(note_)
        with tempfile.TemporaryDirectory() as other:  # a clone holding the last two commits: the first of them looks as if it added every file
            git("clone", "-q", "--depth", "2", pathlib.Path(root).as_uri(), "clone", cwd=other)
            changed, _, note_ = library.audit(library.Library(os.path.join(other, "clone")), date(2026, 10, 20))
            self.assertEqual([c.split(":")[0] for c in changed], ["knowledge/ventures/plumbing.md"], "only what its history holds")
            self.assertIn("This clone is shallow: its history starts on 25 Oct 2026", note_)


if __name__ == "__main__":
    unittest.main()
