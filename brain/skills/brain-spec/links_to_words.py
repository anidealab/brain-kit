#!/usr/bin/env python3
"""Turn live notes' links to retired notes into words, since nothing current links into a history/ folder.

A link [text](path) becomes: text (`file-name`, in history). Run it just before move.py with the same map,
so the links to what's going to history/ are words by the time it's there. With no map it does the links
that point into a history/ folder already, which `library.py check` lists.

Left alone: notes in a history/ folder or on their way to one, an index between its markers, code blocks,
and links to a history/ folder's own README.md. The sentence around a link isn't touched, so read the diff.

Usage, from anywhere: python3 skills/brain-spec/links_to_words.py [MAP] [--write]
Without --write it only lists the notes it would change. MAP is move.py's: old<TAB>new, one move a line.
"""
import os
import re
import sys

from move import ROOT, mover, read_map, split_fences, tracked

LINK = re.compile(r"(?<!!)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)\)")
INDEX = re.compile(r"(<!-- index:start -->.*?<!-- index:end -->)", re.S)


def retired(path):
    return "history" in path.split("/")[:-1] and os.path.basename(path) != "README.md"


def to_words(note, text, new_path):
    """The note's text with its links to retired notes as words, and how many there were."""
    count = 0

    def fix(m):
        nonlocal count
        words, target = m.groups()
        path = target.partition("#")[0]
        if not path or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
            return m.group(0)
        file = os.path.normpath(os.path.join(os.path.dirname(note), path)).replace(os.sep, "/")
        if not retired(new_path(file)):
            return m.group(0)
        count += 1
        name = re.sub(r"\.md$", "", os.path.basename(file))
        if words.strip("`") in (name, name + ".md"):
            return f"`{name}` (in history)"
        return f"{words} (`{name}`, in history)"

    out = []
    for piece, fenced in split_fences(text):
        parts = [piece] if fenced else INDEX.split(piece)
        out += [p if fenced or p.startswith("<!-- index:start") else LINK.sub(fix, p) for p in parts]
    return "".join(out), count


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) > 1:
        sys.exit(__doc__)
    new_path = mover(*read_map(args[0])) if args else mover({}, [])
    total = 0
    for note in tracked():
        full = os.path.join(ROOT, note)
        if not note.endswith(".md") or "history" in new_path(note).split("/")[:-1] or not os.path.isfile(full):
            continue
        with open(full, encoding="utf-8", newline="") as fh:
            text = fh.read()
        new, count = to_words(note, text, new_path)
        if count:
            total += count
            print(f"{count:4} {note}")
            if "--write" in argv:
                with open(full, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new)
    print(f"{total} links {'turned into words' if '--write' in argv else 'to turn into words: run again with --write'}.")


if __name__ == "__main__":
    main(sys.argv)
