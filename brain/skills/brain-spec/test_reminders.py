#!/usr/bin/env python3
"""A small test of reminders.py: a tidy-up that keeps being missed is asked about more firmly, and a skipped week
keeps it quiet without starting the count again.

Run it from anywhere: python3 skills/brain-spec/test_reminders.py
"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reminders as rem  # noqa: E402

HEAD = "| Routine | Owner | Kind | When | What runs | Where it runs | Log |\n|---|---|---|---|---|---|---|\n"


class StepUpTest(unittest.TestCase):
    def said(self, when, log, now):
        """What reminders.py prints for one tidy-up row, with this log, at this time."""
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "routines.md"), "w", encoding="utf-8") as fh:
                fh.write(HEAD + f"| Tidy-up | The brain | Reminder | {when} | the brain-audit skill | A session | [log](audit-log.md) |\n")
            with open(os.path.join(d, "audit-log.md"), "w", encoding="utf-8") as fh:
                fh.write("# Log\n\n" + "\n\n".join("## " + h for h in log) + "\n")
            out = io.StringIO()
            with mock.patch.multiple(rem, ROUTINES=os.path.join(d, "routines.md"), ROUTINES_DIR=d, ROOT=d, ZONE=rem.UTC, ZONE_NAME="UTC"), \
                    contextlib.redirect_stdout(out):
                rem.main(["reminders.py", "--now", now])
        text = out.getvalue()
        return "firmest" if "MISSED, firmest wording: " in text and "weeks" in text.split("MISSED, firmest")[1][:40] else \
            "firmer" if "MISSED, firmer wording: " in text else "friendly" if "Reminders due" in text else "quiet"

    def test_weekly(self):  # 2 Jan 2027 is a Saturday
        when = "Saturdays 09:00, from 1 Nov 2026"
        ran = ["2 Jan 2027: tidied"]
        self.assertEqual(self.said(when, ran, "2027-01-08T12:00Z"), "quiet")
        self.assertEqual(self.said(when, ran, "2027-01-10T12:00Z"), "friendly")
        self.assertEqual(self.said(when, ran, "2027-01-17T12:00Z"), "firmer")
        self.assertEqual(self.said(when, ran, "2027-01-24T12:00Z"), "firmest")

    def test_a_skip_is_quiet_but_still_counts(self):
        when = "Saturdays 09:00, from 1 Nov 2026"
        log = ["16 Jan 2027: skipped (the owner)", "9 Jan 2027: skipped", "2 Jan 2027: tidied"]
        self.assertEqual(self.said(when, log, "2027-01-20T12:00Z"), "quiet")
        self.assertEqual(self.said(when, log, "2027-01-24T12:00Z"), "firmest")

    def test_never_run_counts_from_its_from_date(self):
        self.assertEqual(self.said("Saturdays 09:00, from 1 Jan 2027", [], "2027-01-03T12:00Z"), "friendly")
        self.assertEqual(self.said("Saturdays 09:00, from 1 Jan 2027", [], "2027-01-24T12:00Z"), "firmest")
        self.assertEqual(self.said("Saturdays 09:00", [], "2027-01-24T12:00Z"), "friendly")

    def test_monthly(self):  # first Saturdays: 5 Dec, 2 Jan, 6 Feb
        when = "First Saturday of each month, 10:00, from 1 Nov 2026"
        ran = ["6 Dec 2026: done"]
        self.assertEqual(self.said(when, ran, "2027-01-01T12:00Z"), "quiet")
        self.assertEqual(self.said(when, ran, "2027-01-10T12:00Z"), "friendly")
        self.assertEqual(self.said(when, ran, "2027-01-17T12:00Z"), "firmer")
        self.assertEqual(self.said(when, ran, "2027-01-31T12:00Z"), "firmest")
        self.assertEqual(self.said(when, ran, "2027-02-08T12:00Z"), "firmest")  # the next one due doesn't reset it


if __name__ == "__main__":
    unittest.main()
