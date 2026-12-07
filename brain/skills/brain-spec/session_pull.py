#!/usr/bin/env python3
"""Bring this copy of the brain up to date with main when a session starts.

A copy on a computer (the folder Obsidian opens, a session's worktree of it) is only as new as
its last fetch, so a session there could start on old notes. reminders.py calls this first, so
the session-start hook does it; any agent can run it by hand: python3 skills/brain-spec/session_pull.py

It only ever fast-forwards. It fetches origin's main, and if this copy has no commits of its own
ahead of it, moves it up to main. It never rebases, merges or stashes, so it can't leave a clash
behind: when this copy has its own commits, or a changed file is in the way, it says so in one
line and leaves the copy alone, and the agent runs `git pull --rebase origin main` itself, as the
core says to before starting and before pushing. It prints nothing when the copy is already up to
date. Set BRAIN_NO_PULL=1 to skip it. Standard library only.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BY_HAND = "git pull --rebase origin main"


def git(args, timeout=10):
    r = subprocess.run(["git", "-C", HERE] + args, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout.strip()


def count(span):
    code, out = git(["rev-list", "--count", span])
    return int(out) if code == 0 and out.isdigit() else None


def main():
    if os.environ.get("BRAIN_NO_PULL"):
        return
    try:
        code, _ = git(["rev-parse", "--is-inside-work-tree"])
        if code != 0:
            return
        code, _ = git(["fetch", "--quiet", "origin", "main"], timeout=30)
        if code != 0:
            print("Brain: couldn't reach GitHub to check main for new work; before you start: " + BY_HAND)
            return
        behind, ahead = count("HEAD..FETCH_HEAD"), count("FETCH_HEAD..HEAD")
        if behind is None or ahead is None or behind == 0:
            return
        commits = "1 new commit" if behind == 1 else "%d new commits" % behind
        if ahead:
            print("Brain: main has %s, not pulled: this copy has %d of its own. Before you push: %s"
                  % (commits, ahead, BY_HAND))
            return
        code, _ = git(["merge", "--ff-only", "--quiet", "FETCH_HEAD"], timeout=30)
        if code == 0:
            print("Brain: pulled %s from main; this copy is up to date." % commits)
        else:
            print("Brain: main has %s, not pulled: a changed file here is in the way. Before you start: %s"
                  % (commits, BY_HAND))
    except (OSError, subprocess.SubprocessError):
        print("Brain: the check of main for new work didn't finish; before you start: " + BY_HAND)


if __name__ == "__main__":
    main()
    sys.exit(0)
