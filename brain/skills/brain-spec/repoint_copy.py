"""Re-point the relative Markdown links in a raw copy, so they resolve from the copy's folder as they did from the original's.

A raw copy saved word for word to a `history/` folder one level down keeps links written for the
original's folder, and every one of them breaks. Run this on the copy once it's saved; only link
targets change, never the words.

Usage: python3 skills/brain-spec/repoint_copy.py <original path> <copy path>
"""
import os, re, sys
orig, copy = sys.argv[1], sys.argv[2]
od, cd = os.path.dirname(orig), os.path.dirname(copy)
s = open(copy, encoding='utf-8', newline='').read()
def fix(m):
    text, target = m.group(1), m.group(2)
    if re.match(r'^(https?:|mailto:|#|/)', target): return m.group(0)
    path, _, frag = target.partition('#')
    if not path: return m.group(0)
    new = os.path.relpath(os.path.normpath(os.path.join(od, path)), cd).replace(os.sep, "/")  # Windows gives backslashes
    return f'[{text}]({new}{"#"+frag if frag else ""})'
s2 = re.sub(r'\[([^\]]*)\]\(([^)\s]+)\)', fix, s)
open(copy, 'w', encoding='utf-8', newline='').write(s2)
