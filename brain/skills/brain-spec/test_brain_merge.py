#!/usr/bin/env python3
"""A small test of how brain_update.py's `apply` merges a file where the brain and an update changed the same place:
a note keeps both sides, the core's "## The owner's own" section sits out the merge and comes back whole, and
.claude/settings.json is merged key by key, so an update never drops the owner's own rows, rules or settings.

Run it from anywhere: python3 skills/brain-spec/test_brain_merge.py
It needs git but no network, and never touches the brain.
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brain_update as bu  # noqa: E402

ROUTINES = """# Routines

## Running now
| Routine | When |
|---|---|
| Daily check | Daily |

## The owner's own
| Routine | When |
|---|---|
"""


class KeepBothTest(unittest.TestCase):
    def test_owner_rows_stay_in_their_table(self):
        """The kit adds a section right under the owner's empty table, where the brain added its rows."""
        mine = ROUTINES + "| Morning run | Daily 06:00 |\n| Sunday review | Sundays |\n"
        theirs = ROUTINES + "\n## Reminders\n- How they show up.\n"
        new, hunks = bu.merge3(mine.encode(), ROUTINES.encode(), theirs.encode(), keep="both")
        text = new.decode()
        self.assertEqual(len(hunks), 1)
        self.assertIn("|---|---|\n| Morning run | Daily 06:00 |\n| Sunday review | Sundays |\n\n## Reminders\n", text)

    def test_kit_reword_keeps_brain_rows_after(self):
        """The kit rewords a placeholder the brain had replaced with its own lines: the kit's words, then the brain's."""
        base = "# Job sizes\n\n*Nothing yet.*\n"
        mine = "# Job sizes\n\n- 1 Dec: a bot, said medium, was small.\n- 2 Dec: a bed, said small, was medium.\n"
        theirs = "# Job sizes\n\n*Only the newest five lines are kept here.*\n\n*Nothing yet.*\n"
        new, hunks = bu.merge3(mine.encode(), base.encode(), theirs.encode(), keep="both")
        text = new.decode()
        self.assertEqual(len(hunks), 1)
        self.assertLess(text.index("*Only the newest"), text.index("- 1 Dec"))
        self.assertIn("- 2 Dec: a bed", text)

    def test_kit_old_words_go(self):
        """Where the brain kept the kit's old line and the kit changed it, only the kit's new line stays, and no clash is listed."""
        base = "# Note\n\nOld kit line.\nSecond.\n"
        mine = "# Note\n\nOld kit line.\nSecond, the brain's.\n"
        theirs = "# Note\n\nNew kit line.\nSecond, the kit's.\n"
        new, hunks = bu.merge3(mine.encode(), base.encode(), theirs.encode(), keep="both")
        self.assertNotIn(b"Old kit line", new)
        self.assertIn(b"New kit line", new)
        self.assertIn(b"Second, the brain's.", new)
        self.assertEqual(len(hunks), 1)
        new, hunks = bu.merge3(b"# Note\n\nOld kit line.\n", b"# Note\n\nOld kit line.\n", b"# Note\n\nNew kit line.\n", keep="both")
        self.assertEqual((new, hunks), (b"# Note\n\nNew kit line.\n", []))

    def test_table_header_stays_with_rows(self):
        """The kit moves a table; the brain's rows keep their header where they are, so they aren't left headless."""
        base = "# Log\n\n## Open\n| Date | What |\n|---|---|\n\n## Solved\n| Date | Fix |\n|---|---|\n"
        mine = "# Log\n\n## Open\n| Date | What |\n|---|---|\n| 1 Dec | stuck |\n\n## Solved\n| Date | Fix |\n|---|---|\n| 2 Dec | fixed |\n"
        theirs = "# Log\n\n## Solved\n| Date | Fix |\n|---|---|\n\n## Open\n| Date | What |\n|---|---|\n"
        new, _ = bu.merge3(mine.encode(), base.encode(), theirs.encode(), keep="both")
        text = new.decode()
        self.assertIn("## Open\n| Date | What |\n|---|---|\n| 1 Dec | stuck |", text)
        self.assertIn("|---|---|\n| 2 Dec | fixed |", text)

    def test_git_list_the_update_adds(self):
        """A .gitattributes the update adds, where the brain has its own: merged against nothing, the brain's lines after the kit's."""
        new, hunks = bu.merge3(b"*.psd binary\n* text=auto eol=lf\n", b"", b"* text=auto eol=lf\n*.png binary\n", keep="both")
        self.assertEqual(new, b"* text=auto eol=lf\n*.png binary\n*.psd binary\n")
        self.assertEqual(len(hunks), 1)

    def test_code_keeps_update_lines(self):
        base, mine, theirs = b"a = 1\nb = 2\n", b"a = 1\nb = 3\n", b"a = 1\nb = 4\n"
        new, hunks = bu.merge3(mine, base, theirs)
        self.assertEqual(new, theirs)
        self.assertEqual(len(hunks), 1)


    def test_windows_line_endings_no_false_clash(self):
        """A shelf page saved CRLF in a Windows checkout, its index spliced into the kit's LF copies (with_own): the kit's
        change below the index merges with no clash, and the note comes out LF, as the brain's .gitattributes saves it."""
        index = "<!-- index:start -->\n- [a](a.md): a note.\n<!-- index:end -->\n"
        tail = "\nOne.\nTwo.\nThree.\nFour.\n"
        base = "# Shelf\n\nWhat it holds.\n\n" + index + "\nOld kit line.\n" + tail
        theirs = "# Shelf\n\nWhat it holds.\n\n" + index + "\nNew kit line.\n" + tail
        mine = ("# Shelf\n\nWhat it holds.\n\n" + index + "\nOld kit line.\n" + tail + "\nThe owner's line.\n").replace("\n", "\r\n")
        spliced = lambda kit: kit.replace(index, index.replace("\n", "\r\n"))  # what with_own gives the kit's copies
        new, hunks = bu.merge3(mine.encode(), spliced(base).encode(), spliced(theirs).encode(), keep="both")
        self.assertEqual(hunks, [])
        self.assertEqual(new, ("# Shelf\n\nWhat it holds.\n\n" + index + "\nNew kit line.\n" + tail + "\nThe owner's line.\n").encode())

    def test_kit_crlf_file_stays_crlf(self):
        base, theirs = b"@echo off\r\necho one\r\n", b"@echo off\r\necho two\r\n"
        new, hunks = bu.merge3(base, base, theirs)
        self.assertEqual((new, hunks), (theirs, []))

    def test_front_matter_stays_front_matter(self):
        """Both changed the card's `updated:` line: the newer date stays in the card, and nothing of it lands in the body."""
        base = "---\nabout: \"Decisions.\"\nupdated: {d}\n---\n# Decisions\n\nWhat's here.\n"
        mine = base.format(d="27 Nov 2026").replace("What's here.", "What's here.\n\nThe owner's line.")
        theirs = base.format(d="1 Dec 2026").replace("about: \"Decisions.\"", "about: \"The decisions.\"").replace("What's here.", "What's here, newer.")
        new, _ = bu.merge3(mine.encode(), base.format(d="31 Oct 2026").encode(), theirs.encode(), keep="both")
        text = new.decode()
        head, body = text.split("\n---\n", 1)
        self.assertIn("updated: 1 Dec 2026", head)
        self.assertIn('about: "The decisions."', head)
        self.assertNotIn("updated:", body)
        self.assertIn("The owner's line.", body)
        mine = mine.replace("27 Nov 2026", "17 Dec 2026")
        new, _ = bu.merge3(mine.encode(), base.format(d="31 Oct 2026").encode(), theirs.encode(), keep="both")
        self.assertEqual(new.decode().count("updated:"), 1)
        self.assertIn("updated: 17 Dec 2026\n---\n", new.decode())


class TopicLinesTest(unittest.TestCase):
    def test_a_link_inside_another_line_isnt_a_place(self):
        media = "# Media\n\n- [squarezero](../squarezero/SKILL.md): video prompts.\n"
        video = "# Video\n\n- [hyperframes](../hyperframes/SKILL.md): video by code, with [squarezero](../squarezero/SKILL.md).\n" \
                "- [impeccable](../impeccable/SKILL.md), [taste](../taste/SKILL.md): interfaces.\n"
        own = {"squarezero", "hyperframes", "impeccable"}
        self.assertEqual([s for s, _ in bu.topic_lines(video, own)], ["hyperframes", "impeccable", "taste"])
        self.assertEqual([s for s, _ in bu.topic_lines(media, own)], ["squarezero"])


class OpeningTest(unittest.TestCase):
    def test_check_prints_the_note_above_the_summary(self):
        text = "# Brain update 16 from AnIdeaLab: x\n\nSent 1 Jan 2027.\n\nA note from AnIdeaLab.\n\nTo the agent: step 1 first.\n\n" \
               "## Summary for the owner\n- One.\n\n## What changed\n"
        self.assertEqual(bu.opening(text), "A note from AnIdeaLab.\n\nTo the agent: step 1 first.")
        self.assertEqual(bu.summary(text), "- One.")
        self.assertEqual(bu.opening("# Update\n\nSent 1 Jan.\n\n## Summary for the owner\n- One.\n"), "")


class OwnerSectionTest(unittest.TestCase):
    def test_lifted_and_put_back(self):
        core = b"# The core\n\n## Asking\n- Commit to main.\n\n## The owner's own\nWhere these differ from the lines above, these win.\n- Push to main.\n"
        rest, section = bu.owner_part(core)
        self.assertEqual(rest, b"# The core\n\n## Asking\n- Commit to main.\n\n")
        self.assertTrue(section.startswith(b"## The owner's own\n") and section.endswith(b"- Push to main.\n"))
        self.assertEqual(bu.owner_part(b"# The core\n"), (b"# The core\n", b""))

    def test_section_before_another_heading(self):
        core = "# C\n\n## The owner’s own\n- Mine.\n\n## Later\n- Kit.\n".encode()
        rest, section = bu.owner_part(core)
        self.assertEqual(rest, b"# C\n\n## Later\n- Kit.\n")
        self.assertIn(b"- Mine.", section)


class SettingsTest(unittest.TestCase):
    def merge(self, mine, base, theirs):
        return json.loads(bu.merge_settings(*(json.dumps(x).encode() for x in (mine, base, theirs))))

    def test_owner_entries_kept(self):
        hook = lambda cmd: {"type": "command", "command": cmd}
        base = {"autoMemoryEnabled": False, "hooks": {"SessionStart": [{"matcher": "startup", "hooks": [hook("reminders")]}]},
                "permissions": {"allow": ["Bash(git:*)"]}}
        mine = {"env": {"OWNER_FLAG": "1"}, "autoMemoryEnabled": False,
                "hooks": {"SessionStart": [{"matcher": "startup", "hooks": [hook("reminders"), hook("own-hook")]}]},
                "permissions": {"allow": ["Bash(git:*)", "Bash(npm:*)"]}}
        theirs = {"env": {"KIT_FLAG": "1"}, "autoMemoryEnabled": False, "enableArtifact": False,
                  "hooks": {"SessionStart": [{"matcher": "startup", "hooks": [hook("reminders v2")]}]},
                  "permissions": {"allow": ["Bash(git:*)"]}}
        out = self.merge(mine, base, theirs)
        self.assertEqual(out["env"], {"KIT_FLAG": "1", "OWNER_FLAG": "1"})
        self.assertFalse(out["enableArtifact"])
        self.assertEqual(out["permissions"]["allow"], ["Bash(git:*)", "Bash(npm:*)"])
        self.assertEqual(out["hooks"]["SessionStart"], [{"matcher": "startup", "hooks": [hook("reminders v2"), hook("own-hook")]}])

    def test_kit_removal_and_owner_value(self):
        out = self.merge({"old": 1, "timeout": 30}, {"old": 1, "timeout": 10}, {"timeout": 10})
        self.assertEqual(out, {"timeout": 30})  # the kit took "old" out; the owner's value stays where the kit's didn't change

    def test_not_json(self):
        self.assertIsNone(bu.merge_settings(b"{ broken", b"{}", b"{}"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
