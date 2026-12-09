#!/usr/bin/env python3
"""When code leaves the brain for a repo of its own (the brain spec's "Moving code out"): every relative
Markdown link into the old folder becomes a link to the same file in the new repo, on GitHub. Run from the brain's
root after the folder is deleted (git rm) and any notes in it are moved with move.py. Links in code blocks are left.

Usage: python3 skills/brain-spec/move_out.py OLD_FOLDER OWNER/REPO LAST_COMMIT_WITH_IT [--dry-run]
Example: python3 skills/brain-spec/move_out.py skills/my-tool/code me/my-tool 1a2b3c4d"""
import os, re, subprocess, sys

DRY = '--dry-run' in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if len(args) != 3:
    sys.exit(__doc__)
OLD = args[0].rstrip('/')
URL = 'https://github.com/' + args[1]
SRC = args[2]  # the last brain commit with the folder in it, to tell its folders from its files
kit_files = set(subprocess.run(['git', 'ls-tree', '-r', '--name-only', SRC, OLD + '/'], capture_output=True, text=True).stdout.split())
kit_dirs = {os.path.dirname(f) for f in kit_files}
for d in list(kit_dirs):
    while d.startswith(OLD):
        kit_dirs.add(d); d = os.path.dirname(d)

LINK = re.compile(r'(\]\()([^)\s]+)(\))')
changed = 0
for md in subprocess.run(['git', 'ls-files', '*.md'], capture_output=True, text=True).stdout.split():
    if not os.path.exists(md):
        continue
    s = open(md, encoding='utf-8', newline='').read()
    base = os.path.dirname(md)
    in_code = False
    out = []
    for line in s.split('\n'):
        if line.lstrip().startswith('```'):
            in_code = not in_code
        if not in_code:
            def fix(m):
                t = m.group(2)
                if re.match(r'^[a-z]+:', t) or t.startswith('#'):
                    return m.group(0)
                path, _, frag = t.partition('#')
                p = os.path.normpath(os.path.join(base, path)).replace(os.sep, '/')
                if p == OLD or p.startswith(OLD + '/'):
                    rest = p[len(OLD):].lstrip('/')
                    kind = 'tree' if (p in kit_dirs or not rest) else 'blob'
                    new = f'{URL}/{kind}/main/{rest}'.rstrip('/') + (('#' + frag) if frag else '')
                    return m.group(1) + new + m.group(3)
                return m.group(0)
            line = LINK.sub(fix, line)
        out.append(line)
    n = '\n'.join(out)
    if n != s:
        changed += 1
        print('links fixed:', md)
        if not DRY:
            open(md, 'w', encoding='utf-8', newline='').write(n)
print(changed, 'files')
