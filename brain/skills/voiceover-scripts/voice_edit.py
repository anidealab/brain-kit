"""Re-time an approved, joined voice take without re-voicing it (the voiceover-scripts skill): held beats where the
picture needs time, and a line swapped for a new read, with every character time kept right.
For when the picture outgrows an approved take's timing: small fixes only (a longer pause, one re-voiced line).

usage: python voice_edit.py <take folder> <track.mp3> <edits file> <out folder>
  <take folder>: the take's times.json (each part's [start, end] in the track, from join_parts.py) and <id>.json per part
                 (voice_parts.py's {"text", "alignment"}, character times local to the part)
  <track.mp3>:   the joined track those times are for
  -> <out folder>/times.json, <id>.json per part (same formats, the new times) and track.mp3 (192k)
Edits file, one a line, applied in order (# starts a comment); words are matched within the part, case and punctuation
ignored, word#2 for the second "word" in it:
  beat <part> <word>[#n] +0.6     add 0.6 s of silence in the pause after the word (its middle)
  beat <part> <word>[#n] =0.55    make that pause 0.55 s (letter to letter), adding or taking silence
                                  (after a part's last word, the pause runs to the next part's first word: a join gap)
  swap <part> <from>[#n] <to>[#n] <clip.mp3> <clip.json>
                                  put a newly voiced read (voice_parts.py's mp3 and json) in place of the words from
                                  <from> to <to>; the clip is cut at its first letter and where its last word's sound
                                  ends, so a stray start of the next line is dropped; set the pauses round it with beat ... =
Pauses are measured in the sound (the longest stretch under -42 dB between the two words), not from the alignment,
whose times are only near it; every cut falls in that silence.
Needs ffmpeg and numpy."""
import json, pathlib, re, subprocess, sys
import numpy as np

SR = 44100

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def save(a, p):
    pcm = (np.clip(a, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "192k", str(p)], input=pcm, check=True)

def key(w): return re.sub(r"[^a-z0-9]", "", w.lower())

def quiet(a, t0, t1, db=-42.0, win=0.01):
    """The longest stretch under db in a[t0:t1] (seconds) as (start, end); the alignment's times are only near the
    sound, so every cut is made in the real silence. With no silence there, the quietest 10 ms."""
    n = int(win * SR); i0, i1 = max(0, int(t0 * SR)), min(len(a), int(t1 * SR))
    seg = a[i0:i1][: (i1 - i0) // n * n].reshape(-1, n)
    lv = 20 * np.log10(np.sqrt((seg ** 2).mean(1)) + 1e-9)
    best, cur = (0, 0), None
    for j, v in enumerate(list(lv) + [0]):
        if v < db and cur is None: cur = j
        if (v >= db or j == len(lv)) and cur is not None:
            if j - cur > best[1] - best[0]: best = (cur, j)
            cur = None
    if best[1] == best[0]:
        j = int(lv.argmin()); best = (j, j + 1)
    return (i0 + best[0] * n) / SR, (i0 + best[1] * n) / SR

def fade(a, i, n=int(0.006 * SR)):
    """Smooth a join at sample i (a short fade out and in round it)."""
    i = int(i)
    lo, hi = max(0, i - n), min(len(a), i + n)
    if i > lo: a[lo:i] *= np.linspace(1, 0, i - lo, dtype=np.float32)
    if hi > i: a[i:hi] *= np.linspace(0, 1, hi - i, dtype=np.float32)

take, track, edits, out = (pathlib.Path(x) for x in sys.argv[1:5])
times = json.loads((take / "times.json").read_text())
ids = list(times)
audio = load(track)
# every character on one clock (track seconds), plus each part's start and end
C = []  # [part, char, s, e]
mark = {k: list(v) for k, v in times.items()}
for k in ids:
    al = json.loads((take / f"{k}.json").read_text())["alignment"]
    a0 = times[k][0]
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        C.append([k, c, a0 + s, a0 + e])

def words(k):
    """The part's words: (key, first char index, last char index, letter start, letter end)."""
    idx = [i for i, x in enumerate(C) if x[0] == k]
    out, run = [], []
    for i in idx + [None]:
        if i is None or C[i][1].isspace():
            if run:
                lets = [j for j in run if C[j][1].isalnum()] or run
                out.append((key("".join(C[j][1] for j in run)), run[0], run[-1], C[lets[0]][2], C[lets[-1]][3]))
            run = []
        else:
            run.append(i)
    return out

def find(k, spec):
    w, n = (spec.split("#") + ["1"])[:2]
    hits = [x for x in words(k) if x[0] == key(w)]
    if len(hits) < int(n): sys.exit(f"no {spec} in part {k}: {[x[0] for x in words(k)]}")
    return hits[int(n) - 1]

def after(k, spec):
    """(this word, the next word, part or next part's) for the pause after a word."""
    ws = words(k); w = find(k, spec); i = ws.index(w)
    if i + 1 < len(ws): return w, ws[i + 1]
    j = ids.index(k) + 1
    if j == len(ids): sys.exit(f"{spec} ends the take: no pause after it")
    return w, words(ids[j])[0]

def gap(k, spec):
    """The real silence after a word: (start, end), found between the word's last letter and the next word's first."""
    w, nx = after(k, spec)
    lo = (w[3] + w[4]) / 2
    hi = (nx[3] + C[nx[2]][3]) / 2
    return quiet(audio, lo, hi)

def shift(t0, d, inside_to=None):
    """Times after t0 move by d; with inside_to, times inside (t0, inside_to) land on t0 (a cut)."""
    for x in C:
        for m in (2, 3):
            if inside_to is not None and t0 < x[m] < inside_to: x[m] = t0
            elif x[m] > t0: x[m] += d
    for k in mark:
        for m in (0, 1):
            if inside_to is not None and t0 < mark[k][m] < inside_to: mark[k][m] = t0
            elif mark[k][m] > t0: mark[k][m] += d

for line in (l.split("#!")[0].strip() for l in edits.read_text().splitlines()):
    if not line or line.startswith("#"): continue
    f = line.split()
    if f[0] == "beat":
        k, spec, amt = f[1], f[2], f[3]
        q0, q1 = gap(k, spec)
        pause = q1 - q0; mid = (q0 + q1) / 2
        d = float(amt[1:]) if amt[0] == "+" else float(amt.lstrip("=")) - pause
        i = int(round(mid * SR))
        if d > 0:
            audio = np.concatenate([audio[:i], np.zeros(int(round(d * SR)), np.float32), audio[i:]])
            fade(audio, i); fade(audio, i + int(round(d * SR)))
            shift(mid, d)
        elif d < 0:
            d = max(d, -(pause - 0.04)); h = -d / 2; a, b = int(round((mid - h) * SR)), int(round((mid + h) * SR))
            audio = np.concatenate([audio[:a], audio[b:]]); fade(audio, a)
            shift(mid - h, d, inside_to=mid + h)
        print(f"beat {k} after {spec}: pause {pause:.2f} -> {pause + d:.2f} s")
    elif f[0] == "swap":
        k, fs, ts, cmp3, cjs = f[1], f[2], f[3], pathlib.Path(f[4]), pathlib.Path(f[5])
        ws = words(k); w0, w1 = find(k, fs), find(k, ts); i0, i1 = ws.index(w0), ws.index(w1)
        j = ids.index(k)
        pw = ws[i0 - 1] if i0 > 0 else (words(ids[j - 1])[-1] if j > 0 else None)
        nw = ws[i1 + 1] if i1 + 1 < len(ws) else (words(ids[j + 1])[0] if j + 1 < len(ids) else None)
        a = sum(quiet(audio, (pw[3] + pw[4]) / 2, w0[3] + 0.05)) / 2 if pw else 0.0
        b = sum(quiet(audio, (w1[3] + w1[4]) / 2, (nw[3] + C[nw[2]][3]) / 2)) / 2 if nw else len(audio) / SR
        al = json.loads(cjs.read_text())["alignment"]
        cc = list(zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]))
        lets = [x for x in cc if x[0].isalnum()]
        full = load(cmp3)
        c0 = max(0.0, lets[0][1] - 0.02)
        c1 = quiet(full, (lets[-1][1] + lets[-1][2]) / 2 - 0.1, len(full) / SR)[0] + 0.12  # the speech's real end
        clip = full[int(c0 * SR): int(c1 * SR)].copy()
        fade(clip, 0); fade(clip, len(clip))
        ia, ib = int(round(a * SR)), int(round(b * SR))
        audio = np.concatenate([audio[:ia], clip, audio[ib:]]); fade(audio, ia); fade(audio, ia + len(clip))
        L = len(clip) / SR
        new = [[k, c, a + max(min(s, c1), c0) - c0, a + max(min(e, c1), c0) - c0] for c, s, e in cc]
        lo, hi = w0[1], w1[2]
        del C[lo: hi + 1]
        C[lo:lo] = new
        for x in C[lo + len(new):]:
            for m in (2, 3):
                if x[m] >= b: x[m] += L - (b - a)
        for kk in mark:
            for m in (0, 1):
                if mark[kk][m] >= b: mark[kk][m] += L - (b - a)
        if i0 == 0: mark[k][0] = new[0][2]  # the part now starts where its new first word does
        if i1 + 1 == len(ws): mark[k][1] = a + L
        print(f"swap {k} {fs}..{ts}: {b - a:.2f} s -> {L:.2f} s: {''.join(x[1] for x in new)!r}")
    else:
        sys.exit(f"unknown edit: {line}")

out.mkdir(parents=True, exist_ok=True)
nt = {}
for k in ids:
    xs = [x for x in C if x[0] == k]
    a0 = mark[k][0]
    nt[k] = [round(a0, 3), round(max(mark[k][1], a0), 3)]
    (out / f"{k}.json").write_text(json.dumps({"text": "".join(x[1] for x in xs), "alignment": {
        "characters": [x[1] for x in xs],
        "character_start_times_seconds": [round(x[2] - a0, 3) for x in xs],
        "character_end_times_seconds": [round(x[3] - a0, 3) for x in xs]}}))
(out / "times.json").write_text(json.dumps(nt, indent=1))
save(audio, out / "track.mp3")
print(f"{len(audio) / SR:.2f} s -> {out / 'track.mp3'}")
