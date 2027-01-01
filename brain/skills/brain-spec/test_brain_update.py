#!/usr/bin/env python3
"""A small test of brain_update.py: `apply` takes the kit's copy of a source the kit has added since the brain's last
update, over a copy the brain made of it itself, and still leaves a source the brain moved on itself; the report's file
lists stay short however many files an update brings; `compare` lists a copied skill whose folder is gone as missing; and
`apply` fetches the kit's files in one go from a partial cache, and changes nothing when they don't all come.

Run it from anywhere: python3 skills/brain-spec/test_brain_update.py
It makes a stand-in kit repo and brain in a temporary folder, needs git but no network, and never touches the brain.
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
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brain_update as bu  # noqa: E402

OLD_A, NEW_A, MOVED_A = "a" * 40, "b" * 40, "c" * 40  # o/a: the kit's commit before and after, and the brain's own
HF_KIT, HF_OWN = "d" * 40, "e" * 40  # o/hf: the kit's commit, new in update 2, and the brain's own earlier copy


def skill(name, text):
    return f"---\nname: {name}\ndescription: {name} does a thing.\n---\n\n# {name}\n{text}\n"


def source(repo, commit, skills):
    return (f"## {repo}\nFrom [{repo}](https://github.com/{repo}), commit `{commit[:7]}`, copied 1 Dec 2026. Licence: MIT.\n\n"
            + "".join(f"- [{s}](../{s}/SKILL.md)\n" for s in skills) + "\n")


def sources(*parts):
    return "# Where the copied skills came from\n\nOne heading per source.\n\n" + "".join(parts)


def upstream(*entries):
    return json.dumps({"made": "2026-12-01", "how": "map", "sources": [
        {"repo": repo, "commit": commit, "copied": "1 Dec 2026", "lists": ["skills/lists/sources.md"],
         "skills": {s: f"skills/{s}" for s in skills}, "not_found": []} for repo, commit, skills in entries]}, indent=1) + "\n"


class BrainUpdateTest(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore", ResourceWarning)  # the script's quick reads and writes leave files to be closed by Python
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        self.kit, self.brain = os.path.join(t, "kit"), os.path.join(t, "brain")
        subprocess.run(["git", "init", "-q", "-b", "main", self.kit], check=True)
        # Update 1: one copied source, o/a.
        self.write(self.kit, "brain/skills/a-one/SKILL.md", skill("a-one", "First."))
        self.write(self.kit, "brain/skills/lists/sources.md", sources(source("o/a", OLD_A, ["a-one"])))
        self.write(self.kit, "brain/skills/sources/upstream.json", upstream(("o/a", OLD_A, ["a-one"])))
        self.write(self.kit, "brain/notes.md", "# Notes\n")
        self.write(self.kit, "brain/skills/old-name/SKILL.md", skill("old-name", "Renamed in update 2."))
        self.write(self.kit, "updates/0001-first.md", "# Brain update 1 from AnIdeaLab: first\n\nSent.\n")
        self.first = self.commit("Update 1")
        # Update 2: o/a moved on, a new source o/hf with two skills, and 50 new files.
        self.write(self.kit, "brain/skills/a-one/SKILL.md", skill("a-one", "Second."))
        self.write(self.kit, "brain/skills/hf-one/SKILL.md", skill("hf-one", "The kit's copy."))
        self.write(self.kit, "brain/skills/hf-one/rules/a.md", "A rule.\n")
        self.write(self.kit, "brain/skills/hf-two/SKILL.md", skill("hf-two", "The kit's copy."))
        self.write(self.kit, "brain/skills/lists/sources.md",
                   sources(source("o/a", NEW_A, ["a-one"]), source("o/hf", HF_KIT, ["hf-one", "hf-two"])))
        self.write(self.kit, "brain/skills/sources/upstream.json",
                   upstream(("o/a", NEW_A, ["a-one"]), ("o/hf", HF_KIT, ["hf-one", "hf-two"])))
        self.git(self.kit, "rm", "-q", "brain/skills/old-name/SKILL.md")
        for i in range(50):
            self.write(self.kit, f"brain/knowledge/extra/n{i:02d}.md", f"# Note {i}\n")
        self.write(self.kit, "updates/0002-second.md", "# Brain update 2 from AnIdeaLab: second\n\nSent.\n")
        self.head = self.commit("Update 2")
        # The brain, at update 1, with o/a moved on itself and its own earlier copy of o/hf (with a skill the kit hasn't).
        for rel in self.git(self.kit, "ls-tree", "-r", "--name-only", self.first, "brain/").splitlines():
            self.write(self.brain, rel[len("brain/"):], self.git(self.kit, "show", f"{self.first}:{rel}"))
        self.write(self.brain, "knowledge/decisions/the-brain/2026-11-01-starting-rules.md", "# Starting rules\n")
        self.write(self.brain, f"{bu.FOLDER}/README.md", "# Brain updates\n\n**On kit update:** 1 (applied 2 Nov 2026)\n")
        self.write(self.brain, "skills/a-one/SKILL.md", skill("a-one", "The brain's own newer copy."))
        self.write(self.brain, "skills/hf-one/SKILL.md", skill("hf-one", "The brain's older copy.") +
                   "\n## In this brain\nThe owner's lesson.\n")
        self.write(self.brain, "skills/hf-one/LESSONS.md", "# Lessons\n\n- One.\n")
        self.write(self.brain, "skills/hf-one/preset.json", "{}\n")
        self.write(self.brain, "skills/hf-old/SKILL.md", skill("hf-old", "Retired upstream."))
        self.write(self.brain, "skills/lists/sources.md",
                   sources(source("o/a", MOVED_A, ["a-one"]), source("o/hf", HF_OWN, ["hf-one", "hf-old"])))
        self.write(self.brain, "skills/sources/upstream.json",
                   upstream(("o/a", MOVED_A, ["a-one"]), ("o/hf", HF_OWN, ["hf-one", "hf-old"])))
        subprocess.run(["git", "init", "-q", "-b", "main", self.brain], check=True)
        self.git(self.brain, "add", "-A")
        self.git(self.brain, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "brain")
        self.saved = {k: getattr(bu, k) for k in ("ROOT", "CACHE", "fetch", "git")}
        bu.ROOT, bu.CACHE = self.brain, self.kit
        kit_git = self.saved["git"]
        bu.git = lambda *args, repo=None, **kw: kit_git(*args, repo=repo or self.kit, **kw)  # its default is the real cache
        bu.fetch = lambda timeout=None: self.head

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(bu, k, v)
        bu.FETCHED.clear()
        self.tmp.cleanup()

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout

    def write(self, root, rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8", newline="\n").write(text)

    def read(self, rel):
        return open(os.path.join(self.brain, rel), encoding="utf-8").read()

    def commit(self, message):
        self.git(self.kit, "add", "-A")
        self.git(self.kit, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", message)
        return self.git(self.kit, "rev-parse", "HEAD").strip()

    def apply(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bu.do_apply(argparse.Namespace(number=None))
        return out.getvalue()

    def test_source_new_to_the_kit_comes_in(self):
        out = self.apply()
        # The kit's copy of each skill, the brain's "In this brain" section and LESSONS.md kept, its own file left.
        self.assertIn("The kit's copy.", self.read("skills/hf-two/SKILL.md"))
        one = self.read("skills/hf-one/SKILL.md")
        self.assertIn("The kit's copy.", one)
        self.assertNotIn("older copy", one)
        self.assertTrue(one.rstrip().endswith("## In this brain\nThe owner's lesson."))
        self.assertEqual(self.read("skills/hf-one/LESSONS.md"), "# Lessons\n\n- One.\n")
        self.assertEqual(self.read("skills/hf-one/rules/a.md"), "A rule.\n")
        self.assertTrue(os.path.isfile(os.path.join(self.brain, "skills/hf-one/preset.json")))
        # The kit's record of the source, once, with the brain's line for the skill the kit hasn't kept.
        record = self.read("skills/lists/sources.md")
        self.assertEqual(record.count("From [o/hf]"), 1)
        skills, repos = bu.read_sources(record)
        self.assertEqual(repos["o/hf"][0], HF_KIT[:7])
        self.assertEqual((skills["hf-one"], skills["hf-two"], skills["hf-old"]), ("o/hf", "o/hf", None))
        entries = [s for s in json.loads(self.read(bu.MAP))["sources"] if s["repo"] == "o/hf"]
        self.assertEqual([e["commit"] for e in entries], [HF_KIT])
        # The source the brain moved on itself is still left whole, with its own "From" line.
        self.assertIn("The brain's own newer copy.", self.read("skills/a-one/SKILL.md"))
        self.assertEqual(repos["o/a"][0], MOVED_A[:7])
        # And the output says what it did.
        self.assertIn("o/hf (this brain's own copy at `eeeeeee`, the kit's at `ddddddd`)", out)
        self.assertIn("`skills/hf-one/preset.json`", out)
        self.assertIn("hf-old", out)
        self.assertIn("a-one: this brain has brought o/a up to date itself", out)
        self.assertNotIn("had changes of this brain's own", out)

    def test_source_the_kit_dropped_goes_even_if_refreshed(self):
        # Update 3 takes o/a out of the record: a-one goes, though the brain had moved o/a on itself.
        self.write(self.kit, "brain/skills/lists/sources.md", sources(source("o/hf", HF_KIT, ["hf-one", "hf-two"])))
        self.write(self.kit, "brain/skills/sources/upstream.json", upstream(("o/hf", HF_KIT, ["hf-one", "hf-two"])))
        self.git(self.kit, "rm", "-q", "brain/skills/a-one/SKILL.md")
        self.write(self.kit, "updates/0003-third.md", "# Brain update 3 from AnIdeaLab: third\n\nSent.\n")
        self.head = self.commit("Update 3")
        out = self.apply()
        self.assertFalse(os.path.exists(os.path.join(self.brain, "skills/a-one")))
        self.assertNotIn("o/a", self.read("skills/lists/sources.md"))
        self.assertNotIn("o/a", self.read("skills/sources/upstream.json"))
        self.assertIn("a-one: 1 file not as the kit gave it.", out)
        self.assertNotIn("has brought o/a up to date itself", out)

    def test_folder_the_update_empties_goes(self):
        self.apply()
        self.assertFalse(os.path.exists(os.path.join(self.brain, "skills/old-name")))
        self.assertTrue(os.path.isdir(os.path.join(self.brain, "skills")))

    def test_mac_line_moved_back_under_my_pc(self):
        pc = "- [my-pc](my-pc/SKILL.md): the PC.\n"
        mac = "- [my-mac](my-mac/SKILL.md): the Mac.\n"
        self.write(self.brain, "skills/README.md", "# Skills\n\n" + pc + mac + "- [find-skills](find-skills/SKILL.md): find.\n")
        self.git(self.brain, "add", "-A")
        self.git(self.brain, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "mac")
        self.write(self.brain, "skills/README.md", "# Skills\n\n" + pc + "- [copy-skills](copy-skills/SKILL.md): copy.\n" + mac)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            bu.mac_lines()
        self.assertEqual(self.read("skills/README.md"), "# Skills\n\n" + pc + mac + "- [copy-skills](copy-skills/SKILL.md): copy.\n")
        self.assertIn("back right under it", out.getvalue())

    def test_report_lists_are_capped(self):
        self.apply()
        report = self.read(f"{bu.FOLDER}/0002-report.md")
        line = next(l for l in report.splitlines() if l.startswith("- **New files"))
        self.assertIn(" and ", line)
        self.assertRegex(line, r"and \d+ more$")
        self.assertEqual(line.count("`"), 2 * 40)
        self.assertIn("o/hf", report)

    def test_compare_lists_a_missing_folder_as_missing(self):
        self.apply()
        self.write(self.brain, f"{bu.FOLDER}/README.md", "# Brain updates\n\n**On kit update:** 2 (applied 2 Nov 2026)\n")
        # A brain whose own "From" line for o/hf stayed (an older apply's fault), with one of its skills never written.
        record = self.read("skills/lists/sources.md").replace(f"commit `{HF_KIT[:7]}`", f"commit `{HF_OWN[:7]}`")
        self.write(self.brain, "skills/lists/sources.md", record)
        os.remove(os.path.join(self.brain, "skills/hf-two/SKILL.md"))
        os.rmdir(os.path.join(self.brain, "skills/hf-two"))
        self.git(self.brain, "add", "-A")
        shown, _ = bu.compare()
        missing = next(l for l in shown if l.startswith("  missing:"))
        self.assertIn("`skills/hf-two/SKILL.md`", missing)
        self.assertFalse(any("hf-two (" in l for l in shown if "brought up to date" in l))

    def partial_cache(self):
        """A partial clone of the stand-in kit, as a brain's cache is: names only until asked."""
        self.git(self.kit, "config", "uploadpack.allowFilter", "true")
        self.git(self.kit, "config", "uploadpack.allowAnySHA1InWant", "true")
        cache = os.path.join(self.tmp.name, "cache.git")
        self.git(self.tmp.name, "clone", "-q", "--bare", "--filter=blob:none", "file://" + self.kit.replace(os.sep, "/"), cache)
        bu.CACHE = cache
        kit_git = self.saved["git"]
        bu.git = lambda *args, repo=None, **kw: kit_git(*args, repo=repo or cache, **kw)
        return cache

    def test_apply_fetches_in_one_go(self):
        self.partial_cache()
        out = self.apply()
        self.assertIn("The kit's copy.", self.read("skills/hf-two/SKILL.md"))
        self.assertIn("Brain update 2 from AnIdeaLab", out)  # the message came in the same go

    def test_apply_changes_nothing_when_files_dont_come(self):
        cache = self.partial_cache()
        self.git(cache, "remote", "set-url", "origin", "file://" + os.path.join(self.tmp.name, "gone").replace(os.sep, "/"))
        before = {rel: self.read(rel) for rel in ("skills/hf-one/SKILL.md", "skills/lists/sources.md", f"{bu.FOLDER}/README.md")}
        with self.assertRaises(SystemExit) as stop, contextlib.redirect_stdout(io.StringIO()):
            bu.do_apply(argparse.Namespace(number=None))
        self.assertIn("nothing in this brain was changed", str(stop.exception))
        self.assertEqual({rel: self.read(rel) for rel in before}, before)
        self.assertEqual(self.git(self.brain, "status", "--porcelain"), "")
        self.assertFalse(os.path.exists(os.path.join(self.brain, "skills/hf-two")))


if __name__ == "__main__":
    unittest.main()
