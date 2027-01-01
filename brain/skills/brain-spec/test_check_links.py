#!/usr/bin/env python3
"""A small test of check_links.py: the anchors it works out for headings match GitHub's, and links written as
examples aren't read. The headings are of the kinds it once called missing.

Run it from anywhere: python3 skills/brain-spec/test_check_links.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_links as cl  # noqa: E402


class CheckLinksTest(unittest.TestCase):
    def test_heading_anchors(self):
        for heading, anchor in {
            "Before you push": "before-you-push",
            "A small look: the `/menu`": "a-small-look-the-menu",
            "From `opening-hours.md`": "from-opening-hoursmd",
            'The dark look: `card(style: "dark")` (tried 22 Nov 2026, not picked)':
                "the-dark-look-cardstyle-dark-tried-22-nov-2026-not-picked",
            "How it fits, in order (from `src/`)": "how-it-fits-in-order-from-src",
            "The owner's **own** words": "the-owners-own-words",
            "The _worst_ of my_file_name": "the-worst-of-my_file_name",
            "See [the `core`](CLAUDE.md) & more": "see-the-core--more",
            "Type `<name>`, not <b>this</b>": "type-name-not-this",
            "Café: the menu": "café-the-menu",
        }.items():
            self.assertEqual(cl.slug(heading), anchor, heading)

    def test_anchors_in_a_note(self):
        found = cl.anchors_in("# One `two`\n## Same\n## Same\n```\n# Not a heading\n```\n"
                              '<a id="mine"></a> and an example, `<a id="yours">`.\n')
        self.assertEqual(found, {"one-two", "same", "same-1", "mine"})

    def test_examples_are_not_links(self):
        text = "[a](a.md), [`b`](b.md#c), `[an example](gone.md)`\n```\n[another](gone.md)\n```\n"
        self.assertEqual(cl.links_in(text), ["a.md", "b.md#c"])

    def test_history_notes_are_records(self):
        self.assertTrue(cl.record("knowledge/handoffs/history/2026-11-06-a-brief.md"))
        self.assertFalse(cl.record("knowledge/systems/keys-history.md"))

    def test_links_elsewhere(self):
        for target in ("https://example.com/a.md", "mailto:a@example.com", "/terms", "/tutorials#computer"):
            self.assertTrue(cl.ELSEWHERE.match(target), target)
        for target in ("a.md", "../b/c.md#d", "/knowledge/README.md", "#here"):
            self.assertFalse(cl.ELSEWHERE.match(target), target)


if __name__ == "__main__":
    unittest.main()
