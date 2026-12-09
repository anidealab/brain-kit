#!/usr/bin/env python3
"""A small test of skill_updates.py: a copied skill its source took away is reported, the owner's "keep it frozen"
silences it, `map` keeps the mark, and `update` leaves a frozen skill alone.

Run it from anywhere: python3 skills/brain-spec/test_skill_updates.py
It makes a stand-in source repo and brain in a temporary folder, needs git but no network, and never touches the brain.
"""
import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skill_updates as su  # noqa: E402


def skill(name, desc, extra=""):
    return f"---\nname: {name}\ndescription: {desc}\n---\n\n# The skill\n{extra}"


class SkillUpdatesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        self.src, brain = os.path.join(t, "source"), os.path.join(t, "brain")
        self.git("init", "-q", "-b", "main", self.src, cwd=t)
        self.write(self.src, "skills/alpha/SKILL.md", skill("alpha", "Alpha does a thing."))
        self.write(self.src, "skills/beta/SKILL.md", skill("beta", "Beta does another."))
        self.write(self.src, "skills/gamma/SKILL.md", skill("gamma", "Gamma helps."))
        self.first = self.commit("Three skills")
        # The source folds beta into gamma as a guide, and changes alpha.
        os.remove(os.path.join(self.src, "skills/beta/SKILL.md"))
        self.write(self.src, "skills/gamma/guides/beta.md", "Beta, now part of gamma.\n")
        self.write(self.src, "skills/alpha/SKILL.md", skill("alpha", "Alpha does a thing.", "A new step.\n"))
        self.second = self.commit("Fold beta into gamma")
        # The brain's copies, at the first commit.
        for n, d in (("src-alpha", "Alpha does a thing."), ("src-beta", "Beta does another.")):
            self.write(brain, f"skills/{n}/SKILL.md", skill(n, d))
        self.sources = os.path.join(brain, "skills/lists/sources.md")
        self.write(brain, "skills/lists/sources.md",
                   "# Where the copied skills came from\n\n## o/r\n"
                   f"From [o/r](https://github.com/o/r), commit `{self.first[:7]}`, copied 1 Oct 2026. Licence: MIT.\n\n"
                   "- [src-alpha](../src-alpha/SKILL.md)\n- [src-beta](../src-beta/SKILL.md)\n")
        self.saved = {k: getattr(su, k) for k in ("SKILLS", "ROOT", "MANIFEST", "SOURCES", "clone", "newest", "check_local")}
        su.ROOT, su.SKILLS = brain, os.path.join(brain, "skills")
        su.MANIFEST, su.SOURCES = os.path.join(brain, "skills/sources/upstream.json"), self.sources
        os.makedirs(os.path.dirname(su.MANIFEST))
        head = lambda: self.git("rev-parse", "HEAD").strip()
        su.clone = lambda repo: (os.path.join(self.src, ".git"), head())
        su.newest = lambda repo: head()
        su.check_local = lambda: None

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(su, k, v)
        self.tmp.cleanup()

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.src, capture_output=True, text=True, check=True).stdout

    def write(self, top, rel, text):
        os.makedirs(os.path.dirname(os.path.join(top, rel)), exist_ok=True)
        open(os.path.join(top, rel), "w", encoding="utf-8", newline="\n").write(text)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD").strip()

    def run_cmd(self, fn, **kw):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = fn(argparse.Namespace(**{"source": None, "verbose": False, "offline": False, "all": False,
                                          "dry_run": False, **kw}))
        return rc, out.getvalue()

    def test_gone_reported_frozen_silences_map_keeps_update_skips(self):
        self.run_cmd(su.do_map)
        rc, out = self.run_cmd(su.do_check)
        self.assertEqual(rc, 1)
        self.assertIn("gone     src-beta", out)
        self.assertIn("likely folded into skills/gamma", out)
        self.assertIn(f"removed in {self.second[:7]}", out)
        self.assertIn("changed  src-alpha", out)

        # After `update` moves the commit on, beta is "not found" in the map, and still reported.
        self.run_cmd(su.do_update, all=True)
        self.assertIn(f"commit `{self.second[:7]}`", open(self.sources, encoding="utf-8").read())
        self.assertIn("A new step.", open(os.path.join(su.SKILLS, "src-alpha/SKILL.md"), encoding="utf-8").read())
        self.assertEqual(json.load(open(su.MANIFEST))["sources"][0]["not_found"], ["src-beta"])
        rc, out = self.run_cmd(su.do_check)
        self.assertIn("gone     src-beta", out)
        self.assertIn("not found at the commit sources.md records", out)
        rc, out = self.run_cmd(su.do_check, offline=True)  # what the build reads: no network
        self.assertEqual(rc, 1)
        self.assertIn("gone     src-beta", out)

        # The owner says keep it: frozen, it goes quiet, and stays so through `map`.
        with contextlib.redirect_stdout(io.StringIO()):
            su.do_freeze(argparse.Namespace(cmd="freeze", name="src-beta", commit=self.first))
        self.assertIn(f"- [src-beta](../src-beta/SKILL.md): frozen at `{self.first[:7]}`, ",
                      open(self.sources, encoding="utf-8").read())
        rc, out = self.run_cmd(su.do_check)
        self.assertEqual(rc, 0)
        self.assertNotIn("gone ", out)
        self.assertIn("1 frozen at the owner's word: src-beta.", out)
        self.run_cmd(su.do_map)
        self.assertIn("frozen at", open(self.sources, encoding="utf-8").read())
        self.assertEqual(json.load(open(su.MANIFEST))["sources"][0]["not_found"], [])
        self.assertEqual(self.run_cmd(su.do_check)[0], 0)

        # Unfrozen, it's a question again.
        with contextlib.redirect_stdout(io.StringIO()):
            su.do_freeze(argparse.Namespace(cmd="unfreeze", name="src-beta"))
        self.assertNotIn("frozen", open(self.sources, encoding="utf-8").read())
        self.run_cmd(su.do_map)
        self.assertEqual(self.run_cmd(su.do_check)[0], 1)

    def test_update_skips_a_frozen_skill(self):
        self.run_cmd(su.do_map)
        with contextlib.redirect_stdout(io.StringIO()):
            su.do_freeze(argparse.Namespace(cmd="freeze", name="src-alpha", commit=None))
        self.run_cmd(su.do_update, all=True)
        self.assertNotIn("A new step.", open(os.path.join(su.SKILLS, "src-alpha/SKILL.md"), encoding="utf-8").read())
        self.assertIn(f"src-alpha](../src-alpha/SKILL.md): frozen at `{self.first[:7]}`",
                      open(self.sources, encoding="utf-8").read())


if __name__ == "__main__":
    unittest.main()
