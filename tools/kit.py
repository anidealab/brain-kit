#!/usr/bin/env python3
"""The kit's own build: check the kit after a change, and make its zip.

This repo is the kit. brain/ is the brain a new owner gets, with {KIT_DATE} and {KIT_ISO} where each brain has its own
start date; install.ps1 and install/ make a brain from it on the owner's PC, and install.sh and install/install-mac.sh
on a Mac, adding install/mac-brain/'s parts; updates/ holds the brain updates that brains made from it get. Change the
kit by changing those files here, then run:

    python3 tools/kit.py build           rebuild brain/'s indexes, copy sign-off-links.md into brain/, then make a brain
                                         from brain/ in a scratch folder and run its own checks and tests, and the kit's
                                         promises (below); then the same for a brain made as the Mac installer makes it
                                         (install/install-mac.sh in its check mode, with bash). Run it after every
                                         change, and fix what it reports.
    python3 tools/kit.py zip [folder]    the zip an owner can install from instead of the one command: the brain as a
                                         git bundle started today, the installer, the setup check and START-HERE.txt
    python3 tools/kit.py template <folder>   the template's files, for the no-install way to get a brain: brain/ as it
                                         is, placeholders and all, marked with the newest update, with template/'s
                                         first-run parts added. .github/workflows/template.yml publishes them to the
                                         template repo on each push to main; a brain made from it fills in its own
                                         start date (template/.github/first_run.py). The build checks that such a
                                         brain comes out the same as one the installers make.

The kit's promises: no one person's names, accounts or setup anywhere in the repo (the copied skills aside, kept as
they came), every date placeholder filled in a new brain, no copied skill gone at its source unless frozen, the core under 8 KB (the limit for any brain's core) and the skills list under 6 KB (it may be 8 KB in a brain, so each owner has
2 KB for their own lines), and as many skills as START-HERE.txt (and START-HERE-MAC.txt, for a Mac brain) says.

Python 3.8+ and git, nothing else, and bash for the Mac brain's check.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
BRAIN = os.path.join(REPO, "brain")
INSTALL = os.path.join(REPO, "install")
UPDATES = os.path.join(REPO, "updates")
LIBRARY = os.path.join(REPO, "sign-off-links.md")  # the copy brains refresh theirs from each day
BRAIN_LIBRARY = os.path.join("knowledge", "systems", "sign-off-links.md")  # the copy a new brain starts with
TEXT = {".md", ".py", ".ps1", ".yml", ".json", ".txt", ".css", ".js", ".mjs", ".sh", ".gitignore"}
CORE_MAX = 8 * 1024  # the kit's own core has the same limit as any brain's; owners' own lines share it
SKILLS_LIST_MAX = 6 * 1024  # the kit's own skills list; a brain's may be 8 KB, so each owner has 2 KB for their own lines
# A date no brain starts on, filled in for the checks and swapped back to the placeholders after.
SENTINEL = ("9 Sep 1999", "1999-09-09")
# The line in a brain's brain-updates note that brain_update.py and the installer read and write.
UPDATE_LINE = re.compile(r"(?m)^\*\*On kit update:\*\* [^\r\n]*")
UPDATE_FILE = re.compile(r"^(\d{4})-[a-z0-9-]+\.md$")
# One person's names, accounts and setup, which nothing in the kit may carry: it stands alone. The first name counts on
# its own; Matt Pocock, whose skills are copied in, doesn't. The build looks in every text file in the repo and in a new
# brain made from it, except the copied skills, kept as they came, and the pattern's own line here.
PERSONAL = re.compile(r"\bMatt\b(?!\s+Pocock)|matt-pc|matts-pc|big-brain|farm-brain|mjohnsonchung|D:\\AI-Brain-Link|AnIdeaLab-brain-friends-kit", re.I)
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
ONE_COMMAND = "irm https://raw.githubusercontent.com/AnIdeaLab/brain-kit/main/install.ps1 | iex"
# The Mac's one command, its installer, and the parts it adds to a brain made on a Mac (files as they go in a brain).
ONE_COMMAND_MAC = '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/AnIdeaLab/brain-kit/main/install.sh)"'
INSTALL_MAC = os.path.join(INSTALL, "install-mac.sh")
MAC_PARTS = os.path.join(INSTALL, "mac-brain")
# The parts a brain made from the template has on top of brain/ (files as they go in the brain): the script that
# starts it and the workflow that runs it.
TEMPLATE_PARTS = os.path.join(REPO, "template")
FIRST_RUN = os.path.join(".github", "first_run.py")
# START-HERE.txt is for the one command; the zip's copy has the line that unpacks the zip from Downloads instead.
ZIP_START = (
    "2. PASTE THIS LINE into the blue window and press Enter:\n\n" + ONE_COMMAND + "\n",
    "2. SAVE THE ZIP in your Downloads folder, as it came (no need to unzip it). Then PASTE THIS\n"
    "   LINE into the blue window and press Enter:\n\n"
    "$z = Get-ChildItem \"$HOME\\Downloads\" -Filter 'brain-kit-*.zip' | Sort-Object LastWriteTime | Select-Object -Last 1; "
    "Expand-Archive $z.FullName \"$env:TEMP\\brain-kit\" -Force; powershell -ExecutionPolicy Bypass -File "
    "(Get-ChildItem \"$env:TEMP\\brain-kit\" -Recurse -Filter install-windows.ps1 | Select-Object -Last 1).FullName\n")


def run(*cmd, cwd=None, check=True, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    if check and r.returncode:
        sys.exit(f"{' '.join(cmd)} failed:\n{r.stdout}{r.stderr}")
    return r


def fill(text, day, iso):
    return text.replace("{KIT_DATE}", day).replace("{KIT_ISO}", iso)


def copy_brain(dest, day, iso):
    """brain/ into dest, with the start date filled in, in names and in text files."""
    for dirpath, dirs, files in os.walk(BRAIN):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in files:
            src = os.path.join(dirpath, f)
            out = os.path.join(dest, fill(os.path.relpath(src, BRAIN), day, iso))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if os.path.splitext(f)[1] in TEXT or f == ".gitignore":
                open(out, "w", encoding="utf-8", newline="").write(fill(open(src, encoding="utf-8", newline="").read(), day, iso))
                shutil.copymode(src, out)
            else:
                shutil.copy2(src, out)


def unfill(text):
    day, iso = SENTINEL
    return text.replace(day, "{KIT_DATE}").replace(iso, "{KIT_ISO}")


def copied_skills(brain):
    """The folders in a brain's skills/ that the list lines of skills/lists/sources.md link, read as library.py reads
    them: the copied skills and the shared files they use, kept as they came. As paths from the brain's top."""
    path = os.path.join(brain, "skills", "lists", "sources.md")
    if not os.path.isfile(path):
        return ()
    text = re.sub(r"```.*?```", "", open(path, encoding="utf-8").read(), flags=re.S)
    tops = set()
    for line in text.split("\n"):
        if not line.lstrip().startswith("- "):
            continue
        for target in LINK.findall(line):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                continue
            top = os.path.normpath(os.path.join("lists", target.split("#")[0])).split(os.sep)[0]
            if top not in (".", "..", "lists"):
                tops.add(top)
    return tuple(f"skills/{top}/" for top in sorted(tops))


def outside_brain():
    """The repo's text files outside brain/, as paths from its top."""
    out = []
    for dirpath, dirs, files in os.walk(REPO):
        dirs[:] = sorted(d for d in dirs if d not in (".git", "__pycache__", "node_modules") and not (dirpath == REPO and d == "brain"))
        for f in sorted(files):
            if os.path.splitext(f)[1] in TEXT or f == ".gitignore" or "." not in f:
                out.append(os.path.relpath(os.path.join(dirpath, f), REPO).replace(os.sep, "/"))
    return out


def names_someone(text, rel):
    """Whether a file's text has PERSONAL in it, leaving out the line here that defines it."""
    if rel == "tools/kit.py":
        text = "\n".join(line for line in text.split("\n") if not line.startswith("PERSONAL = "))
    return bool(PERSONAL.search(text))


def skill_count():
    skills = os.path.join(BRAIN, "skills")
    return len([d for d in os.listdir(skills) if os.path.isfile(os.path.join(skills, d, "SKILL.md"))])


def check(brain):
    """A brain's own checks and tests, run on a new brain made from brain/, and the kit's promises. Returns the problems."""
    run(sys.executable, "skills/brain-spec/library.py", "build", cwd=brain)
    run("git", "init", "-q", "-b", "main", cwd=brain)
    run("git", "add", "-A", cwd=brain)
    lib = run(sys.executable, "skills/brain-spec/library.py", "check", "--strict", cwd=brain, check=False)
    links = run(sys.executable, "skills/brain-spec/check_links.py", cwd=brain, check=False)
    tests = run(sys.executable, "skills/brain-spec/test_library.py", cwd=brain, check=False)
    link_tests = run(sys.executable, "skills/brain-spec/test_check_links.py", cwd=brain, check=False)
    reminder_tests = run(sys.executable, "skills/brain-spec/test_reminders.py", cwd=brain, check=False)
    skill_tests = run(sys.executable, "skills/brain-spec/test_skill_updates.py", cwd=brain, check=False)
    update_tests = run(sys.executable, "skills/brain-spec/test_brain_update.py", cwd=brain, check=False)
    merge_tests = run(sys.executable, "skills/brain-spec/test_brain_merge.py", cwd=brain, check=False)
    # A copied skill its source took away, that the owner hasn't frozen, mustn't go out unnoticed. Offline: it reads
    # what skills/sources/upstream.json's map already knows (its "not_found") and the frozen marks in sources.md.
    gone = run(sys.executable, "skills/brain-spec/skill_updates.py", "check", "--offline", cwd=brain, check=False)
    problems = []
    if lib.returncode:
        problems.append("library check:\n" + lib.stdout)
    if links.returncode or "Notes nothing links to: 0" not in links.stdout:
        problems.append("link check:\n" + links.stdout)
    if tests.returncode:
        problems.append("library tests:\n" + tests.stdout + tests.stderr)
    if link_tests.returncode:
        problems.append("link check tests:\n" + link_tests.stdout + link_tests.stderr)
    if reminder_tests.returncode:
        problems.append("reminder tests:\n" + reminder_tests.stdout + reminder_tests.stderr)
    if skill_tests.returncode:
        problems.append("skill_updates tests:\n" + skill_tests.stdout + skill_tests.stderr)
    if update_tests.returncode:
        problems.append("brain_update tests:\n" + update_tests.stdout + update_tests.stderr)
    if merge_tests.returncode:
        problems.append("brain_update merge tests:\n" + merge_tests.stdout + merge_tests.stderr)
    if gone.returncode:
        problems.append("a copied skill is gone at its source, and nobody has said what to do with it: delete it, replace "
                        "it with what the source has now, or keep it frozen (`skill_updates.py freeze <name>`), then run "
                        "`skill_updates.py map` from brain/:\n" + gone.stdout + gone.stderr)
    count = skill_count()
    start = open(os.path.join(INSTALL, "START-HERE.txt"), encoding="utf-8").read()
    if f"{count} skills" not in start:
        problems.append(f"the kit has {count} skills, but install/START-HERE.txt doesn't say \"{count} skills\"")
    files = run("git", "ls-files", cwd=brain).stdout.splitlines()
    kept = copied_skills(brain)
    personal, unfilled = [], []
    for rel in files:
        if os.path.splitext(rel)[1] not in TEXT:
            continue
        text = open(os.path.join(brain, rel), encoding="utf-8", errors="replace").read()
        if not rel.startswith(kept) and names_someone(text, rel):
            personal.append("brain/" + unfill(rel))
        if "{KIT_" in text:
            unfilled.append(rel)
    for rel in outside_brain():
        if names_someone(open(os.path.join(REPO, rel), encoding="utf-8", errors="replace").read(), rel):
            personal.append(rel)
    if personal:
        problems.append("one person's own names, accounts or setup are in: " + ", ".join(personal))
    if unfilled:
        problems.append("a {KIT_...} placeholder isn't filled in a new brain, in: " + ", ".join(unfilled))
    if os.path.getsize(os.path.join(brain, "CLAUDE.md")) > CORE_MAX:
        problems.append("the core is over 8 KB, the limit for any brain's core")
    if os.path.getsize(os.path.join(brain, "skills", "README.md")) > SKILLS_LIST_MAX:
        problems.append("the skills list is over 6 KB, leaving owners less than their 2 KB of the 8 KB")
    return problems


def mac_check(notes):
    """A brain made as the Mac installer makes it: install/install-mac.sh in its check mode, which adds
    install/mac-brain/'s files and adapts a few of brain/'s lines (it stops if one of those lines isn't there any
    more), then the same checks as check(), and START-HERE-MAC.txt's skill count and command. Returns the problems,
    or None if there's no bash here to run it."""
    bash = shutil.which("bash")
    if not bash or os.name == "nt":
        notes.append("no bash here, so the brain the Mac installer makes wasn't checked: run the build where there's bash")
        return None
    problems = []
    both = sorted(os.path.relpath(os.path.join(dirpath, f), MAC_PARTS).replace(os.sep, "/")
                  for dirpath, _, files in os.walk(MAC_PARTS) for f in files
                  if os.path.exists(os.path.join(BRAIN, os.path.relpath(os.path.join(dirpath, f), MAC_PARTS))))
    if both:
        notes.append("brain/ has these Mac parts now, so a Mac brain gets brain/'s copies and install/mac-brain/'s can go: " + ", ".join(both))
    parts = os.path.join(MAC_PARTS, "skills")
    added = [d for d in os.listdir(parts) if os.path.isfile(os.path.join(parts, d, "SKILL.md"))
             and not os.path.isfile(os.path.join(BRAIN, "skills", d, "SKILL.md"))] if os.path.isdir(parts) else []
    start = open(os.path.join(INSTALL, "START-HERE-MAC.txt"), encoding="utf-8").read()
    if f"{skill_count() + len(added)} skills" not in start:
        problems.append(f"a Mac brain has {skill_count() + len(added)} skills, but install/START-HERE-MAC.txt doesn't say \"{skill_count() + len(added)} skills\"")
    if ONE_COMMAND_MAC not in start:
        problems.append("install/START-HERE-MAC.txt doesn't have the Mac's one command: " + ONE_COMMAND_MAC)
    work = tempfile.mkdtemp()
    try:
        env = {k: v for k, v in os.environ.items() if not k.startswith("BRAIN_KIT_")}
        env["BRAIN_KIT_CHECK"] = work
        r = subprocess.run([bash, INSTALL_MAC], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if r.returncode:
            out = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr).strip()
            return problems + ["the Mac installer couldn't make a brain (install/install-mac.sh, in its check mode); "
                               "if it says a line isn't there, change that line's Mac version in mac_brain there to match:\n" + out[-2000:]]
        problems += [f"in a brain made by the Mac installer, {p}" for p in check(os.path.join(work, "my-brain-ail"))]
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return problems


def scan_check():
    """The computer scan (set-up/index-computer.py) in every mode, on a made-up home folder of plain-text files, with
    the brain's own intake.py. It broke unseen from 23 to 27 Dec 2026, when intake.py's survey changed under it."""
    scan = os.path.join(REPO, "set-up", "index-computer.py")
    intake = os.path.join(BRAIN, "skills", "file-intake", "intake.py")
    home = tempfile.mkdtemp()
    problems = []

    def put(rel, text, days=1):
        path = os.path.join(home, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        when = time.time() - days * 86400
        os.utime(path, (when, when))
    try:
        put("Documents/plan.txt", "The plan for the garden, with a word or two in it.")
        put("Documents/passwords.txt", "nothing")
        put("Documents/numbers.csv", "1,2,3,4,5\n" * 500)
        put("Documents/old/lease.txt", "The lease, from years ago.", 900)
        put("Documents/table.txt", "| a | " + " " * 3000 + " |\n" + "Words in a padded table. " * 20)
        for i in range(250):
            put(f"Documents/Kit/Drums/{i}.wav", "")
        put("Documents/Kit/Drums/about.txt", "Thanks for buying this kit.", 900)
        put("Documents/Kit/Keys/c.wav", "")
        put("Documents/Kit/Keys/chords.txt", "The chords, in words.")
        put("Documents/my passwords/list.txt", "nothing")
        put("Documents/Kit/Secret Code.txt", "Left out, but nothing to tell the owner about.")
        put("Documents/router.txt", "Password: hunter2\nPIN: 1234\n")
        plan = os.path.join(home, "plan-file")
        put("plan-file", "read: " + os.path.join(home, "Documents", "old") + "\nmonths: 60\n")
        work = os.path.join(home, "out")
        env = dict(os.environ, HOME=home, USERPROFILE=home)

        def run(*args):
            r = subprocess.run([sys.executable, scan, "--work", work, "--intake", intake, *args], env=env,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
            if r.returncode:
                problems.append(f"The computer scan failed ({' '.join(args) or 'full'}):\n{(r.stderr or r.stdout)[-800:]}")
                return {}
            rows = [ln.rstrip("\n").split("\t") for ln in open(os.path.join(work, "files.txt"), encoding="utf-8")]
            at = {n: i for i, n in enumerate(rows[0])}
            return {os.path.basename(r[at["path"]]): r[at["outcome"]] for r in rows[1:]}

        def want(mode, got, kept, out):
            if not got:
                return
            for f in kept:
                if got.get(f, "missing") != "":
                    problems.append(f"The computer scan ({mode}) should have kept {f}: {got.get(f, 'not listed')}")
            for f in out:
                if got.get(f, "skipped") != "skipped":
                    problems.append(f"The computer scan ({mode}) should have left out {f}.")
        want("full", run(), ["plan.txt", "lease.txt", "table.txt", "chords.txt"], ["passwords.txt", "numbers.csv", "about.txt", "list.txt", "router.txt"])
        told = os.path.join(work, "passwords-found.txt")
        if not os.path.exists(told) or len(open(told, encoding="utf-8").read().split("\n")) != 4:
            problems.append("The computer scan should have told the owner about the three places that look like passwords.")
        if any("hunter2" in open(os.path.join(d, f), encoding="utf-8").read() for d, _, fs in os.walk(work) for f in fs):
            problems.append("The computer scan kept a password's text.")
        run("--more")
        put("Documents/Old job/review.txt", "Not for reading.")
        put("Old job/contract.txt", "Not for reading either.")
        got = run("--skip", "old JOB", "--skip", os.path.join(home, "Documents", "plan.txt"), "--skip", "Misspelt")
        want("skip", got, ["lease.txt"], ["plan.txt"])
        if {"review.txt", "contract.txt", "plan.txt"} & set(got):
            problems.append("The computer scan listed something it was asked to leave out.")
        if got and "nothing was left out for: `Misspelt`" not in open(os.path.join(work, "index.md"), encoding="utf-8").read():
            problems.append("The computer scan should say when a name to leave out wasn't found.")
        want("map", run("--map"), ["plan.txt"], ["lease.txt", "passwords.txt", "list.txt"])
        want("plan", run("--plan", plan), ["lease.txt"], ["plan.txt"])
    finally:
        shutil.rmtree(home, ignore_errors=True)
    return problems


def build():
    """Rebuild brain/'s indexes and its copy of the sign-off's links, then check the kit, and a brain made on a Mac."""
    notes = []
    library = os.path.join(BRAIN, BRAIN_LIBRARY)
    if open(LIBRARY, encoding="utf-8").read() != open(library, encoding="utf-8").read():
        shutil.copy2(LIBRARY, library)
        notes.append(f"copied sign-off-links.md to brain/{BRAIN_LIBRARY}")
    work = tempfile.mkdtemp()
    try:
        scratch = os.path.join(work, "brain")
        copy_brain(scratch, *SENTINEL)
        problems = check(scratch)
        # The indexes the build wrote, with the placeholders back, into brain/.
        for dirpath, _, files in os.walk(scratch):
            if "README.md" not in files or os.sep + ".git" in dirpath:
                continue
            built = unfill(open(os.path.join(dirpath, "README.md"), encoding="utf-8", newline="").read())
            rel = unfill(os.path.relpath(os.path.join(dirpath, "README.md"), scratch))
            mine = os.path.join(BRAIN, rel)
            if os.path.isfile(mine) and open(mine, encoding="utf-8", newline="").read() != built:
                open(mine, "w", encoding="utf-8", newline="").write(built)
                notes.append(f"rebuilt brain/{rel}")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    problems += template_check()
    problems += scan_check()
    mac = mac_check(notes)
    problems += mac or []
    for n in notes:
        print(n)
    if problems:
        sys.exit("The kit didn't pass its checks.\n\n" + "\n\n".join(problems))
    print(f"The kit passed its checks ({skill_count()} skills)" + (", and so did a brain made on a Mac." if mac is not None else "."))


def make_template(out):
    """The template's files in out: brain/ as it is, with its placeholders, marked with the newest update (its
    date a placeholder too), and template/'s parts on top. Nothing of out's own is kept, except a .git folder."""
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(out):
        if name != ".git":
            path = os.path.join(out, name)
            shutil.rmtree(path) if os.path.isdir(path) and not os.path.islink(path) else os.remove(path)
    for top in (BRAIN, TEMPLATE_PARTS):
        for dirpath, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for f in files:
                src = os.path.join(dirpath, f)
                dest = os.path.join(out, os.path.relpath(src, top))
                if top == TEMPLATE_PARTS and os.path.exists(dest):
                    sys.exit(f"brain/ has {os.path.relpath(src, top)} too, so template/'s copy would replace it: take one out.")
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copy2(src, dest)
    n = newest_update()
    if n:
        path = os.path.join(out, "knowledge", "systems", "brain-updates", "README.md")
        text = open(path, encoding="utf-8", newline="").read()
        text, found = UPDATE_LINE.subn(f"**On kit update:** {n} (in the kit this brain started from, made on {{KIT_DATE}})", text, count=1)
        if not found:
            sys.exit("The \"**On kit update:**\" line isn't in brain/knowledge/systems/brain-updates/README.md any more; "
                     "change make_template and zip_kit here, and New-BrainRepo in install/install-windows.ps1, to match.")
        open(path, "w", encoding="utf-8", newline="").write(text)


def tree(top):
    """Every file under top, but .git: its path, whether it's a program, and its bytes."""
    out = {}
    for dirpath, dirs, files in os.walk(top):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for f in files:
            path = os.path.join(dirpath, f)
            out[os.path.relpath(path, top).replace(os.sep, "/")] = (bool(os.stat(path).st_mode & 0o111), open(path, "rb").read())
    return out


def template_check():
    """A brain made from the template, started by its own first-run script, against one made the installers' way
    on the same day: the same files, bar the template's own parts and the setup report. Returns the problems."""
    day, iso = SENTINEL
    work = tempfile.mkdtemp()
    try:
        made, usual = os.path.join(work, "template"), os.path.join(work, "usual")
        make_template(made)
        r = subprocess.run([sys.executable, os.path.join(made, FIRST_RUN), "--date", iso], capture_output=True, text=True)
        if r.returncode:
            return ["the template's first-run script failed (template/.github/first_run.py):\n" + r.stdout + r.stderr]
        copy_brain(usual, day, iso)
        n = newest_update()
        if n:
            path = os.path.join(usual, "knowledge", "systems", "brain-updates", "README.md")
            text = open(path, encoding="utf-8", newline="").read()
            open(path, "w", encoding="utf-8", newline="").write(
                UPDATE_LINE.sub(f"**On kit update:** {n} (in the kit this brain started from, made on {day})", text, count=1))
        a, b = tree(made), tree(usual)
        own = {os.path.relpath(os.path.join(dirpath, f), TEMPLATE_PARTS).replace(os.sep, "/")
               for dirpath, _, files in os.walk(TEMPLATE_PARTS) for f in files}
        problems = []
        if FIRST_RUN.replace(os.sep, "/") in a:
            problems.append("the template's first-run script didn't delete itself")
        if ".github/README.md" in a:
            problems.append("the template's first-run script didn't delete the template's page for visitors (.github/README.md)")
        if "knowledge/systems/brain-updates/0000-report.md" not in a:
            problems.append("the template's first-run script didn't write the setup report")
        extra = sorted(set(a) - set(b) - own - {"knowledge/systems/brain-updates/0000-report.md"})
        missing = sorted(set(b) - set(a))
        differ = sorted(k for k in set(a) & set(b) if a[k] != b[k])
        for what, names in (("has files the installers' brain doesn't", extra), ("is missing", missing), ("differs in", differ)):
            if names:
                problems.append(f"a brain made from the template {what}: " + ", ".join(names[:20]))
        return problems
    finally:
        shutil.rmtree(work, ignore_errors=True)


def newest_update():
    """The newest brain update in updates/, or 0 if there's none yet."""
    found = [UPDATE_FILE.match(f) for f in os.listdir(UPDATES)] if os.path.isdir(UPDATES) else []
    return max((int(m.group(1)) for m in found if m), default=0)


def zip_kit(out):
    os.makedirs(out, exist_ok=True)
    now = datetime.now(timezone.utc)
    day, iso = f"{now.day} {now:%b %Y}", f"{now:%Y-%m-%d}"
    name = f"brain-kit-{iso}"
    work = tempfile.mkdtemp()
    try:
        brain = os.path.join(work, "brain")
        copy_brain(brain, day, iso)
        # The brain has every update in updates/, so its note says the newest, as the installer writes it.
        n = newest_update()
        if n:
            path = os.path.join(brain, "knowledge", "systems", "brain-updates", "README.md")
            text = open(path, encoding="utf-8", newline="").read()
            text, found = UPDATE_LINE.subn(f"**On kit update:** {n} (in the kit this brain started from, made on {day})", text, count=1)
            if not found:
                sys.exit("The \"**On kit update:**\" line isn't in brain/knowledge/systems/brain-updates/README.md any more; "
                         "change zip_kit here, and New-BrainRepo in install/install-windows.ps1, to match.")
            open(path, "w", encoding="utf-8", newline="").write(text)
        problems = check(brain)
        if problems:
            sys.exit("The kit didn't pass its checks, so there's no zip.\n\n" + "\n\n".join(problems))
        env = dict(os.environ, GIT_AUTHOR_NAME="AnIdeaLab brain kit", GIT_AUTHOR_EMAIL="brain-kit@anidealab.com",
                   GIT_COMMITTER_NAME="AnIdeaLab brain kit", GIT_COMMITTER_EMAIL="brain-kit@anidealab.com")
        run("git", "-C", brain, "commit", "-q", "-m", f"Started this brain from the AnIdeaLab brain kit, {day}", env=env)
        kit = os.path.join(work, name)
        os.makedirs(kit)
        run("git", "-C", brain, "bundle", "create", os.path.join(kit, f"{name}.bundle"), "main")
        test = os.path.join(work, "unpacked")
        run("git", "clone", "-q", "-b", "main", os.path.join(kit, f"{name}.bundle"), test)
        if run("git", "-C", test, "ls-files").stdout != run("git", "-C", brain, "ls-files").stdout:
            sys.exit("The bundle didn't unpack to the same files.")
        shutil.copy2(os.path.join(INSTALL, "install-windows.ps1"), kit)
        shutil.copy2(os.path.join(BRAIN, "skills", "my-pc", "check-setup.ps1"), kit)
        start = fill(open(os.path.join(INSTALL, "START-HERE.txt"), encoding="utf-8").read(), day, iso)
        if ZIP_START[0] not in start:
            sys.exit("install/START-HERE.txt's step 2 isn't the one command any more; change ZIP_START in tools/kit.py to match.")
        open(os.path.join(kit, "START-HERE.txt"), "w", encoding="utf-8", newline="\r\n").write(start.replace(*ZIP_START))
        zpath = os.path.join(out, f"{name}.zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(os.listdir(kit)):
                z.write(os.path.join(kit, f), f"{name}/{f}")
        print(f"{zpath} ({os.path.getsize(zpath) / 1e6:.1f} MB, {skill_count()} skills)")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    args = sys.argv[1:]
    if args[:1] == ["build"]:
        return build()
    if args[:1] == ["zip"]:
        return zip_kit(os.path.abspath(args[1] if len(args) > 1 else "."))
    if args[:1] == ["template"] and len(args) > 1:
        make_template(os.path.abspath(args[1]))
        return print(f"The template's files are in {os.path.abspath(args[1])} (update {newest_update()}, {skill_count()} skills).")
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
