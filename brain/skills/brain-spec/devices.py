#!/usr/bin/env python3
"""Which computer is this session on, and which of the brain's computers are on right now.

The brain's computers are the rows of the table in knowledge/systems/devices.md: the one whose
header has "Runner" and "Spot it". "Runner" is the label of the computer's GitHub Actions
self-hosted runner (a dash if it has none); "Spot it" holds, in backticks, the names that tell
this computer apart: its host name as Python's socket.gethostname() gives it (a Mac's ".local"
is ignored), or `cloud` for a cloud session (Claude Code on the web sets CLAUDE_CODE_REMOTE).

  python3 skills/brain-spec/devices.py here      which computer this is (the session-start
                                                 script prints it, in one line)
  python3 skills/brain-spec/devices.py status    which computers are on now: about a minute,
                                                 seconds when none is set up
                                                 (--ping: ping my-pc and my-mac anyway)
  python3 skills/brain-spec/devices.py list      the table as this script reads it

How "status" works, with no key of its own: it starts the "Which devices are on" workflow
(.github/workflows/devices.yml) once per runner, as a tiny job on that runner that prints what
the computer has. A computer that's on picks its job up within seconds. After --wait seconds
(60 by default) any job still queued is cancelled, so nothing is left waiting for a computer
that's off. A runner already running another job is reported as on and busy, with that job's
name, from the jobs GitHub lists as in progress. Outside GitHub it calls GitHub through the
gh command line; inside a GitHub Actions job (the workflow's "check" mode, for an agent with
only a run-workflow tool) through the job's own GITHUB_TOKEN. The self-hosted jobs cost no
Actions minutes; the check mode costs one or two of GitHub's minutes each time.

It checks runners only. A computer connected by a folder shared from the Claude app has none, so no
answer here ever means no computer is connected: list_computer_folders says that, and every such
answer says to look there.

Before pinging, it asks GitHub which runners the repo has (one quick call, with the owner's own gh
sign-in). A label no runner has can't answer, so it isn't pinged: a brain with no runner at all gets
its answer in a second or two instead of a minute, and a row whose runner is gone shows as not set up.
Where GitHub won't list them (a job's token, or a cloud session, whose proxy refuses the call),
it pings as before, unless nothing points to a computer at all: no row in devices.md with a runner,
and no installer's commit in git log. Then it says none is set up, at once. --ping pings anyway.
There, a computer that doesn't answer may be off or may never have been set up, and the check
says plainly that it can't tell which: it gives the last time that runner answered a ping (past
runs are readable where the runner list isn't) and how to make sure.

A runner that works but has no row (the owner ran an install command and no session recorded it)
would otherwise look like no runner at all. So "status" also pings the kit's own labels, my-pc and
my-mac, when no row has them, and any runner GitHub lists for the repo that no row has (the list
needs the owner's own gh sign-in; a job's token can't read it, so it's skipped there). One that
answers is reported as on but missing from devices.md, so the agent adds its row; one that doesn't
is cancelled and left out, unless GitHub listed it.

Each computer also says its clock's time zone (a Mac and Windows set it from where they are, when
"set time zone automatically" is on). Where its offset from UTC differs from the owner's time zone in
the core's owner table (or, in an older brain, routines.md), the check says so, so the agent asks the owner whether they're away
or have moved, rather than reading their reminders and "today" in the wrong time. "here", run at
the start of every session, does the same for the computer the session is on (not a cloud session,
whose clock is UTC wherever the owner is).

Standard library only, Python 3.9 or newer, so it runs on any computer the brain uses.
"""
import json
import os
import platform
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/brain-spec/ is two folders down
NOTE = os.path.join(ROOT, "knowledge", "systems", "devices.md")
NOTE_REL = "knowledge/systems/devices.md"
WORKFLOW = "devices.yml"
PING_TITLE = "Devices: ping {}"
NONE = {"", "-", "—", "–", "none", "n/a"}
KIT_LABELS = ["my-pc", "my-mac"]  # the labels the kit's installers give a PC's and a Mac's runner
ROUTINES = os.path.join(ROOT, "knowledge", "systems", "routines.md")
ZONE_LINE = re.compile(r"(?m)^\*\*Time zone:\*\*[ \t]*([A-Za-z][A-Za-z_]*(?:/[A-Za-z0-9_+-]+)+|UTC)\b")


# ---------- the table ----------

def plain(cell):
    """A cell's text without links, bold or code marks."""
    cell = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell)
    return re.sub(r"[*`_]", "", cell).strip()


def ticked(cell):
    """The names in backticks in a cell; the plain words if there are none."""
    names = re.findall(r"`([^`]+)`", cell)
    if not names and plain(cell).lower() not in NONE:
        names = [w for w in re.split(r"[,\s]+", plain(cell)) if w]
    return [n.strip() for n in names if n.strip().lower() not in NONE]


def read_devices(path=NOTE):
    """The rows of the devices table, as dicts with name, runners, spot and the row's other cells."""
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return None
    rows, header = [], None
    for line in lines:
        s = line.strip()
        if not s.startswith("|"):
            if header and rows:
                break  # the table has ended
            header = None if not s else header
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            low = [plain(c).lower() for c in cells]
            if "runner" in low and any(c.startswith("spot") for c in low):
                header = low
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue  # the |---|---| line
        row = dict(zip(header, cells))
        rows.append({
            "name": plain(cells[0]),
            "runners": ticked(row.get("runner", "")),
            "spot": [n.lower() for n in ticked(next((v for k, v in row.items() if k.startswith("spot")), ""))],
            "cells": row,
        })
    return rows


# ---------- here ----------

def short_host(name):
    return name.strip().lower().split(".")[0]


def os_words():
    system = platform.system()
    if system == "Darwin":
        return f"macOS {platform.mac_ver()[0] or platform.release()} ({platform.machine()})"
    if system == "Windows":
        return f"Windows {platform.release()} ({platform.version()}, {platform.machine()})"
    if system == "Linux":
        try:
            with open("/etc/os-release", encoding="utf-8") as f:
                m = re.search(r'^PRETTY_NAME="?([^"\n]*)', f.read(), re.M)
            if m:
                return f"{m.group(1)} ({platform.machine()})"
        except OSError:
            pass
        return f"Linux {platform.release()} ({platform.machine()})"
    return f"{system} {platform.release()}"


def session_words():
    """A few words on which Claude Code this session runs in, from CLAUDE_CODE_ENTRYPOINT.
    Empty when it isn't set or isn't one of these (another provider's tool, a plain shell).
    `claude-desktop` was read in the app on 9 Dec 2026; `cli` and `claude-vscode` are the
    values Claude Code gives a terminal and VS Code, not yet read in a session.
    A cloud session (`remote`) is already named by its own line."""
    return {"claude-desktop": ", in Claude's desktop app",
            "cli": ", in a terminal",
            "claude-vscode": ", in VS Code"}.get(os.environ.get("CLAUDE_CODE_ENTRYPOINT", ""), "")


def here(brief=False):
    rows = read_devices()
    host = socket.gethostname()
    cloud = os.environ.get("CLAUDE_CODE_REMOTE", "").lower() == "true"
    check = "python3 skills/brain-spec/devices.py status"
    if os.environ.get("GITHUB_ACTIONS") == "true":
        runner = os.environ.get("RUNNER_NAME", "?")
        return f"Device: a GitHub Actions job on the runner {runner} ({os_words()}, {host})."
    if rows is None:
        return (f"Device: {os_words()}, named {host}" + (", a cloud session" if cloud else "") +
                f". This brain has no {NOTE_REL} yet to say what that means.")
    key = "cloud" if cloud else short_host(host)
    match = next((r for r in rows if key in [short_host(s) for s in r["spot"]]), None)
    if match and cloud:
        return (f"Device: a cloud session ({os_words()}), not one of the brain's own computers: "
                f"for a job on one, list_computer_folders first (if it fails on trust, confirm_repository_trust, then "
                f"list again), else its runner. Only if neither answers: {check} (about a minute). "
                f"Every device, how to reach it and when it's on: {NOTE_REL}.")
    if match:
        line = (f"Device: you're on {match['name']} ({os_words()}, {host}){session_words()}, in {os.getcwd()}. "
                f"What it can do, and the brain's other computers: {NOTE_REL}.")
        line = line if brief else line + f" Which are on now: {check}."
        local = datetime.now().astimezone()
        clash = zone_check("This computer", local.tzname() or "its own time",
                           int(local.utcoffset().total_seconds() // 60))
        return line + (" " + clash if clash else "")
    if cloud:
        return (f"Device: a cloud session ({os_words()}), and {NOTE_REL} has no `cloud` row yet. "
                f"Add one (brain-spec, \"Devices\").")
    return (f"Device: this computer isn't in {NOTE_REL} yet: {os_words()}, named {host}, user "
            f"{os.environ.get('USER') or os.environ.get('USERNAME') or '?'}. Add its row (brain-spec, \"Devices\"), "
            f"asking the owner what it is if that isn't clear.")


# ---------- the owner's time zone ----------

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
    """(the owner's time zone's name, its UTC offset now in minutes), or (None, None): from the core's owner
    table, or else routines.md's Time zone line (a brain set up before the table)."""
    owner = core_owner(ROOT)
    name = owner["zone"] if owner and owner["zone"] else None
    try:
        if not name:
            with open(ROUTINES, encoding="utf-8") as f:
                name = ZONE_LINE.search(f.read()).group(1)
        from zoneinfo import ZoneInfo
        off = datetime.now(ZoneInfo(name)).utcoffset()
        return name, int(off.total_seconds() // 60)
    except Exception:  # not set, no time zone database, or not a zone's name
        return None, None


def offset_minutes(text):
    """Minutes from a UTC offset written +13:00 or +1300; None if there isn't one."""
    m = re.search(r"([+-])(\d\d):?(\d\d)\s*$", text or "")
    return None if not m else (1 if m.group(1) == "+" else -1) * (int(m.group(2)) * 60 + int(m.group(3)))


def zone_words(minutes):
    return "UTC" + ("+" if minutes >= 0 else "-") + f"{abs(minutes) // 60}" + (f":{abs(minutes) % 60:02d}" if minutes % 60 else "")


def zone_check(device, clock, minutes):
    """A sentence when a computer's clock is in another time zone from the owner's; None when they match."""
    if minutes is None:
        return None
    name, owner = owner_zone()
    if name is None:
        return (f"{device}'s clock is on {clock} ({zone_words(minutes)}), and the core's owner table has no time zone: "
                f"ask the owner, in a line, whether that's where they live, and fill the table in.")
    if minutes != owner:
        return (f"{device}'s clock is on {clock} ({zone_words(minutes)}), but the owner's time zone in the core is {name} "
                f"({zone_words(owner)}): ask them, in a line, whether they're away or have moved. If they've moved, change "
                f"the core's owner table; if they're away, use their time there for \"today\" while they are.")
    return None


# ---------- talking to GitHub ----------

def find_repo():
    if os.environ.get("GITHUB_REPOSITORY"):
        return os.environ["GITHUB_REPOSITORY"]
    try:
        url = subprocess.run(["git", "-C", ROOT, "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        url = ""
    m = re.search(r"(?:github\.com[:/]|/git/)([^/]+/[^/]+?)(?:\.git)?/?$", url)
    return m.group(1) if m else None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class GitHub:
    """GitHub's REST API, through GITHUB_TOKEN inside Actions, or the gh command line elsewhere."""

    def __init__(self, repo):
        self.repo = repo
        self.token = os.environ.get("GITHUB_TOKEN") if os.environ.get("GITHUB_ACTIONS") == "true" else None

    def call(self, method, path, body=None, raw=False):
        path = f"repos/{self.repo}/{path}"
        if self.token:
            return self._http(method, path, body, raw)
        cmd = ["gh", "api", "-X", method, path]
        if body is not None:
            cmd += ["--input", "-"]
        r = subprocess.run(cmd, input=json.dumps(body) if body is not None else None,
                           capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            raise RuntimeError(f"gh api {method} {path}: {(r.stderr or r.stdout).strip()[:300]}")
        if raw:
            return r.stdout
        return json.loads(r.stdout) if r.stdout.strip() else {}

    def job_log(self, run_id, job_id):
        """One job's log. A newer gh refuses to print it through `gh api` ("the response contains terminal
        escape sequences", 23 Dec 2026), and `gh run view --log` still does, with the job and step before each line."""
        try:
            return self.call("GET", f"actions/jobs/{job_id}/logs", raw=True)
        except RuntimeError as e:
            if self.token or "escape sequences" not in str(e):
                raise
        r = subprocess.run(["gh", "run", "view", str(run_id), "-R", self.repo, "--log"],
                           capture_output=True, encoding="utf-8", errors="replace", timeout=60)
        if r.returncode != 0:
            raise RuntimeError(f"gh run view {run_id} --log: {(r.stderr or r.stdout).strip()[:300]}")
        return "\n".join(line.split("\t", 2)[-1] for line in r.stdout.splitlines())

    def _http(self, method, path, body, raw):
        req = urllib.request.Request(
            f"https://api.github.com/{path}", method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "brain-devices"})
        opener = urllib.request.build_opener(NoRedirect)
        try:
            with opener.open(req, timeout=60) as resp:
                data = resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                # a job's log: a short-lived link to storage, fetched without the token
                with urllib.request.urlopen(e.headers["Location"], timeout=60) as resp:
                    return resp.read().decode("utf-8", "replace")
            raise RuntimeError(f"GitHub {method} {path}: {e.code} {e.read().decode('utf-8', 'replace')[:300]}")
        if raw:
            return data
        return json.loads(data) if data.strip() else {}


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")) if text else None


# ---------- status ----------

def jobs_now(gh):
    """{label: [(state, run title, started), ...]} for every job in progress or waiting, by runner label."""
    out = {}
    for state in ("in_progress", "queued"):
        runs = gh.call("GET", f"actions/runs?status={state}&per_page=30").get("workflow_runs", [])
        for run in runs:
            if run.get("name", "").startswith(PING_TITLE.format("")):
                continue  # an earlier check's ping
            for job in gh.call("GET", f"actions/runs/{run['id']}/jobs?per_page=30").get("jobs", []):
                if job.get("status") not in ("in_progress", "queued"):
                    continue
                for label in job.get("labels", []):
                    out.setdefault(label, []).append((job["status"], run.get("name", ""), job.get("started_at")))
    return out


def facts_from_log(text):
    """The DEVICE lines the ping job printed, outside the log's groups (which echo the script itself)."""
    facts, in_group = [], False
    for line in text.splitlines():
        line = re.sub(r"^﻿?\d{4}-\d\d-\d\dT[\d:.]+Z ", "", line)
        if line.startswith("##[group]"):
            in_group = True
        elif line.startswith("##[endgroup]"):
            in_group = False
        elif not in_group:
            m = re.match(r"\s*DEVICE (\w+): (.*)$", line)
            if m and m.group(2).strip():
                facts.append((m.group(1), m.group(2).strip()))
    return facts


def registered(gh):
    """{label: (runner name, online)} for the repo's self-hosted runners, or None where GitHub won't say."""
    try:
        runners = gh.call("GET", "actions/runners?per_page=100").get("runners", [])
    except RuntimeError:
        return None
    out = {}
    for r in runners:
        for label in r.get("labels", []):
            if label.get("type") == "custom":
                out[label["name"]] = (r.get("name", "?"), r.get("status") == "online")
    return out


def last_answer(gh, label, before):
    """Where GitHub won't list the runners: when this label last answered a ping, from the workflow's past
    runs (which a cloud session can read), so a runner that's set up but off doesn't read as never set up."""
    try:
        runs = gh.call("GET", f"actions/workflows/{WORKFLOW}/runs?status=success&per_page=100").get("workflow_runs", [])
    except RuntimeError as e:
        return f"(couldn't read its past pings either: {str(e)[:100]})"
    for run in runs:  # newest first
        created = when(run.get("created_at"))
        if run.get("name") == PING_TITLE.format(label) and created and created < before:
            return f"last answered a ping {created.strftime('%d %b %Y %H:%M')} UTC, so it's set up"
    return "no answer to a ping in this brain's last 100 checks: off for a long while, or never set up"


INSTALLER_COMMITS = ("runner is set up", "Added the Mac parts", "Setup report for AnIdeaLab")


def installer_commits():
    """True if git log has a commit an installer makes when it sets up a computer (or git can't say:
    it failed, or this is a shallow clone, as a cloud session's is, whose log stops short of them)."""
    try:
        out = subprocess.run(["git", "log", "--oneline", "-500"] + [f"--grep={g}" for g in INSTALLER_COMMITS],
                             capture_output=True, text=True, timeout=10, cwd=str(ROOT))
        if out.returncode != 0 or out.stdout.strip():
            return True
        shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"],
                                 capture_output=True, text=True, timeout=10, cwd=str(ROOT))
    except (OSError, subprocess.SubprocessError):
        return True
    return shallow.returncode != 0 or shallow.stdout.strip() == "true"


COMPUTER_NOTES = ("knowledge/systems/my-pc.md", "knowledge/systems/my-mac.md")
NOT_CHECKED = "*Not checked yet"  # a computer's note says so under "What's on the PC" until a first job fills it in


def note_filled():
    """True if a computer's note has its facts: a first job ran on it, so a runner was set up, even one set
    up by hand (setup-runner.ps1 run alone makes no commit, and the devices table may have no row for it)."""
    for rel in COMPUTER_NOTES:
        try:
            with open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            continue
        if "## What's on the " in text and NOT_CHECKED not in text:
            return True
    return False


FOLDERS = ("This checks runners only. A folder shared from the Claude app has none, so before saying no computer "
           "is connected, look with list_computer_folders (if it fails on trust, confirm_repository_trust, then "
           "list again).")


def status(wait=60, ref="main", ping=False):
    rows = read_devices()
    if rows is None:
        print(f"No {NOTE_REL} in this brain, so there are no computers to check.")
        return 1
    targets = [(r["name"], label) for r in rows for label in r["runners"]]
    # Computers with a row and no runner: connected by a folder shared from the Claude app, or a session on them.
    apps = [plain(r["name"]) for r in rows if not r["runners"] and "cloud" not in [s.lower() for s in r["spot"]]]
    app_line = (f"{', '.join(apps)}: no runner, so not checked here. " if apps else "") + FOLDERS
    repo = find_repo()
    if not repo:
        print("Couldn't tell which GitHub repo this brain is (no GITHUB_REPOSITORY, and git's origin isn't GitHub).")
        return 1
    gh = GitHub(repo)
    listed = {label for _, label in targets}
    known = registered(gh)
    unset = []
    if known is not None:
        # GitHub listed every runner the repo has, so a label none of them has can't take a ping:
        # say so at once rather than wait a minute for nothing (a brand-new brain has none at all).
        unset = [(n, l) for n, l in targets if l not in known]
        targets = [(n, l) for n, l in targets if l in known]
        # A second label on a runner that has its row (one saying what it has, like `gpu`) isn't another computer.
        placed = {known[l][0] for l in listed if l in known}
        extras = [l for l in known if l not in listed and known[l][0] not in placed]
    else:
        extras = [l for l in KIT_LABELS if l not in listed]
    targets += [(None, label) for label in extras]
    if known == {} and not unset:
        print(f"No runner is set up for this brain: GitHub lists none for {repo}, and {NOTE_REL} has no computer "
              f"with one. A cloud session is always on. {app_line}")
        return 0
    if (not listed and not known and not ping and not os.environ.get("GITHUB_ACTIONS")
            and not installer_commits() and (apps or not note_filled())):
        # A cloud session can't list runners (its proxy refuses), so without this a brand-new brain waits
        # a minute on pings nobody can answer. The installers commit when they set a computer up.
        print(f"No runner is set up for this brain: {NOTE_REL} has no computer with one, and git log has no "
              f"installer's commit ({', '.join(INSTALLER_COMMITS)}). {app_line} A cloud session is always on. "
              f"If they say they've run the install command, check again with: devices.py status --ping (up to a minute).")
        return 0
    busy = jobs_now(gh) if targets else {}
    started = datetime.now(timezone.utc).replace(microsecond=0)
    for _, label in targets:
        gh.call("POST", f"actions/workflows/{WORKFLOW}/dispatches", {"ref": ref, "inputs": {"label": label}})
    if targets:
        print(f"Pinging {', '.join(l for _, l in targets)}; waiting up to {wait} s for each to answer...", flush=True)
    found = {}
    deadline = time.time() + wait
    while targets:
        runs = gh.call("GET", f"actions/workflows/{WORKFLOW}/runs?event=workflow_dispatch&per_page=50").get("workflow_runs", [])
        for _, label in targets:
            for run in runs:  # newest first
                created = when(run.get("created_at"))
                if run.get("name") == PING_TITLE.format(label) and created and (created - started).total_seconds() > -15:
                    found[label] = run  # this check's ping, not an earlier one's
                    break
        done = [l for _, l in targets if l in found and found[l].get("status") == "completed"]
        if len(done) == len(targets) or time.time() > deadline:
            break
        time.sleep(5)

    lines = ["| Device | Runner | Now | What it reported |", "|---|---|---|---|"]
    missing, clashes, unsure = [], [], []
    for name, label in targets:
        run = found.get(label)
        if name is None:  # a runner with no row in devices.md
            answered = (run and run.get("status") in ("completed", "in_progress")) or \
                any(j[0] == "in_progress" for j in busy.get(label, []))
            if not answered:
                if run:
                    try:
                        gh.call("POST", f"actions/runs/{run['id']}/cancel")
                    except RuntimeError:
                        pass
                if not known or label not in known:
                    continue  # nothing there: leave it out
            missing.append(label)
            name = f"**Not in {NOTE_REL}**" + (f" (GitHub's runner {known[label][0]})" if known and label in known else "")
        jobs = busy.get(label, [])
        running = [j for j in jobs if j[0] == "in_progress"]
        waiting = [j for j in jobs if j[0] == "queued"]
        details = ""
        if run and run.get("status") == "completed" and run.get("conclusion") == "success":
            took = (when(run.get("updated_at")) - when(run.get("created_at"))).total_seconds()
            now = f"**on**, answered in {took:.0f} s"
            try:
                job = gh.call("GET", f"actions/runs/{run['id']}/jobs").get("jobs", [{}])[0]
                facts = facts_from_log(gh.job_log(run["id"], job["id"]))
                details = "; ".join(f"{k}: {v}" for k, v in facts)
                for k, v in facts:
                    if k == "timezone":
                        clash = zone_check(plain(name or label), v.split(",")[0], offset_minutes(v))
                        if clash:
                            clashes.append(clash)
            except (RuntimeError, IndexError, KeyError) as e:
                details = f"(couldn't read its log: {str(e)[:120]})"
        elif run and run.get("status") == "completed":
            now = f"answered, but its job ended {run.get('conclusion')}"
            details = run.get("html_url", "")
        elif run and run.get("status") == "in_progress":
            now = "**on**, its job started but hadn't finished"
            details = run.get("html_url", "")
        else:
            if run:
                try:
                    gh.call("POST", f"actions/runs/{run['id']}/cancel")
                except RuntimeError:
                    pass
            if known is None and not running:
                details = last_answer(gh, label, started)
                unsure.append(label)
            if running:
                title, since = running[0][1], running[0][2]
                now = f"**on, busy**: running \"{title[:80]}\"" + (f" since {since[11:16]} UTC" if since else "")
                if waiting:
                    now += f", {len(waiting)} more waiting"
            else:
                now = "**off or not answering**: asleep, off, logged out (a login runner), or its runner stopped"
                if waiting:
                    now += f"; {len(waiting)} job(s) waiting for it"
        lines.append(f"| {name} | `{label}` | {now} | {details.replace('|', '/')} |")
    for name, label in unset:
        lines.append(f"| {name} | `{label}` | **not set up**: GitHub lists no runner with this label for this brain "
                     f"(never installed, or removed) | |")
    if len(lines) == 2:
        print(f"No computer in {NOTE_REL} has a runner, and no runner labelled {' or '.join(KIT_LABELS)} answered, "
              f"so no runner is set up or on. {app_line} A cloud session is always on.")
        return 0
    stamp = datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC")
    out = f"Devices, {stamp} (from {NOTE_REL}):\n\n" + "\n".join(lines)
    out += "\n\n" + app_line
    if clashes:
        out += "\n\n" + "\n".join(clashes)
    if unsure:
        out += (f"\n\nGitHub wouldn't list this brain's runners from here (only the owner's own gh sign-in can read that list; "
                f"a cloud session's and a job's GitHub access can't), so for {', '.join(unsure)} this check can't tell off or "
                f"asleep from never set up or removed. Its last answer, in the table, says which is likelier: one that answered "
                f"before is set up and off now. To be sure, look at the last job that ran on that runner (the repo's Actions "
                f"page, or `gh run list --workflow pc-run.yml --limit 5`), or ask the owner to wake the computer and run this "
                f"again. Don't tell the owner a computer isn't set up from this alone.")
    if missing:
        out += (f"\n\n{', '.join(missing)}: a runner with no row in {NOTE_REL}, so it was set up and never recorded. "
                f"Add its row and its note's facts from what it reported (brain-spec, \"Devices\"), and bring the "
                f"setup's task on the tasks shelf up to date, before telling the owner anything about that computer.")
    print(out)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(out + "\n")
    return 0


def main(argv):
    args = argv[1:] or ["here"]
    cmd = args[0]
    if cmd == "here":
        print(here(brief="--brief" in args))
        return 0
    if cmd == "list":
        for r in read_devices() or []:
            print(f"{r['name']}: runner {', '.join(r['runners']) or '-'}; spot it by {', '.join(r['spot']) or '-'}")
        return 0
    if cmd == "status":
        wait = 60
        if "--wait" in args:
            wait = int(args[args.index("--wait") + 1])
        ref = args[args.index("--ref") + 1] if "--ref" in args else "main"
        try:
            return status(wait, ref, ping="--ping" in args)
        except RuntimeError as e:
            if "dispatches" in str(e) and "404" in str(e):
                # GitHub starts a workflow only once its file is on the repo's default branch
                print(f"GitHub has no {WORKFLOW} to start yet (404): it's new in this brain and isn't on main. "
                      f"Push to main, then run this check again.")
                return 1
            print(f"The check couldn't talk to GitHub: {e}\nInstead, start the workflow \"Which devices are on\" "
                  f"({WORKFLOW}) on main with the label left empty, and read its log.")
            return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
