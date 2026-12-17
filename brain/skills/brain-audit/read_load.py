#!/usr/bin/env python3
"""How much an agent reads before it starts a task, and which code repos' CLAUDE.md entries have grown long.

    python3 skills/brain-audit/read_load.py                          # live tasks, the biggest reads first
    python3 skills/brain-audit/read_load.py --repo ../anidealab-website --repo ../brain-kit
                                                                     # also each repo's CLAUDE.md, and its long entries
    python3 skills/brain-audit/read_load.py knowledge/tasks/<task>.md --repo ../anidealab-website
                                                                     # one task, note by note

From AnIdeaLab's own brain (12 Dec 2026), where starting one task meant reading about 50,000 words. This only
counts: the audit's step 14 and the handoff skill's "Tidy first" say what to do with the figure. The count is rough on purpose: the task note, every brain note it links (one
hop, whole, so a linked skill counts in full and the figure runs high), and the CLAUDE.md of any repo given with --repo whose name the task mentions. The notes every task reads
anyway (the core, the tasks shelf's README, guide mode, handoff, agent-tree) are counted once, as the base.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "skills", "brain-spec"))
import library  # noqa: E402  (read_card, the finished statuses)

BASE = ["CLAUDE.md", "knowledge/tasks/README.md", "skills/guide-mode/SKILL.md",
        "skills/handoff/SKILL.md", "skills/agent-tree/SKILL.md"]
FLAG = 40_000    # a task's own read past this is listed, and gets tidied first (AnIdeaLab's brain, 12 Dec 2026)
BIG = library.BIG_TASK  # a task note past this size (14 KB) is listed too: the other line the handoff skill's "Tidy first" names
ENTRY = 600      # one entry in a repo's CLAUDE.md past this many words is more than a pointer needs
LINK = re.compile(r"\]\(([^)\s#]+\.md)(?:#[^)\s]*)?\)")


def words(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return len(fh.read().split())
    except (OSError, UnicodeDecodeError):
        return 0


def links(path):
    """The brain notes a note links to, one hop, as paths from the repo's root; history notes and the base left out."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    out = []
    for target in LINK.findall(text):
        if target.startswith(("http:", "https:")):
            continue
        full = os.path.normpath(os.path.join(os.path.dirname(path), target))
        rel = os.path.relpath(full, ROOT).replace(os.sep, "/")  # as BASE has them, on Windows too
        if rel.startswith("..") or not os.path.isfile(full) or rel in BASE or rel in out or full == path:
            continue
        if "history" in rel.split("/")[:-1]:
            continue
        out.append(rel)
    return out


def entries(claude_md):
    """A repo CLAUDE.md's entries (top-level bullets and paragraphs) past ENTRY words: (words, first words)."""
    with open(claude_md, encoding="utf-8") as fh:
        text = fh.read()
    blocks = re.split(r"\n\s*\n|\n(?=[-*] )", text)
    long = [(len(b.split()), " ".join(b.split()[:12])) for b in blocks if len(b.split()) > ENTRY]
    return sorted(long, reverse=True)


def rel(path):
    """A path from the brain's root, with / on any computer."""
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def repo_name(repo):
    return os.path.basename(os.path.normpath(repo)).lower()


def live_tasks():
    shelf = os.path.join(ROOT, "knowledge", "tasks")
    for name in sorted(os.listdir(shelf)):
        path = os.path.join(shelf, name)
        if not name.endswith(".md") or name == "README.md" or not os.path.isfile(path):
            continue
        card = library.read_card(path) or {}
        if card.get("status") in library.FINISHED:
            continue
        yield path


def load(task, repos):
    """[(what, words)] for one task: the note, its links, the repos it names."""
    with open(task, encoding="utf-8") as fh:
        text = fh.read().lower()
    parts = [(rel(task), words(task))]
    parts += [(r, words(os.path.join(ROOT, r))) for r in links(task)]
    for repo in repos:
        claude_md = os.path.join(repo, "CLAUDE.md")
        if repo_name(repo) in text and os.path.isfile(claude_md):
            parts.append((f"{repo_name(repo)}/CLAUDE.md", words(claude_md)))
    return parts


def main(argv=None):
    p = argparse.ArgumentParser(description="Words read to start each live task, and long repo CLAUDE.md entries.")
    p.add_argument("task", nargs="?", help="one task note, shown note by note")
    p.add_argument("--repo", action="append", default=[], help="a local clone of a code repo (more than one is fine)")
    args = p.parse_args(argv)
    repos = [os.path.abspath(r) for r in args.repo]

    base = sum(words(os.path.join(ROOT, b)) for b in BASE)
    print(f"The base every task reads (the core, tasks README, guide mode, handoff, agent-tree): {base:,} words")

    if args.task:
        task = os.path.abspath(args.task)
        parts = load(task, repos)
        size = os.path.getsize(task)
        print(f"The note itself: {size / 1024:.1f} KB" + (f", past {BIG // 1024} KB: tidy it first" if size > BIG else ""))
        print(f"{sum(w for _, w in parts):,} words for this task beside the base:")
        for what, w in sorted(parts, key=lambda x: -x[1]):
            print(f"  {w:>7,}  {what}")
    else:
        rows = sorted(((sum(w for _, w in load(t, repos)), t) for t in live_tasks()), reverse=True)
        big = [r for r in rows if r[0] > FLAG]
        print(f"Live tasks whose own read is past {FLAG:,} words: {len(big)} (of {len(rows)})")
        for total, t in (big or rows[:5]):
            print(f"  {total:>7,}  {rel(t)}")
        heavy = sorted(((os.path.getsize(t), t) for _, t in rows if os.path.getsize(t) > BIG), reverse=True)
        print(f"Live task notes past {BIG // 1024} KB themselves: {len(heavy)}")
        for size, t in heavy:
            print(f"  {size / 1024:>6.1f} KB  {rel(t)}")
        both = {t for _, t in big} | {t for _, t in heavy}
        if both:
            print(f"Tasks past either line, to tidy first when next picked up: {len(both)}")

    for repo in repos:
        claude_md = os.path.join(repo, "CLAUDE.md")
        if not os.path.isfile(claude_md):
            print(f"{repo_name(repo)}: no CLAUDE.md")
            continue
        long = entries(claude_md)
        print(f"{repo_name(repo)}/CLAUDE.md: {words(claude_md):,} words; entries past {ENTRY} words: {len(long)}")
        for w, start in long:
            print(f"  {w:>6,}  {start}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
