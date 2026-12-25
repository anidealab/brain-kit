"""Shorten the long silences inside voiced parts, leaving the voice's own speed alone (the voiceover-scripts skill).
The model leaves its own pause between sentences (Eleven v4: 0.4 to 0.6 s), which join_parts.py can't touch. On one
90 s read, capping them at 0.27 s took 7 s off. The cap is yours to pick, by ear. Run it before join_parts.py.
usage: python3 shorten_pauses.py <folder with id.mp3> <out folder> <longest pause, s> [id=longest ...]
If an id.words.json (word times from ElevenLabs' scribe_v2) sits beside the mp3, it's written out too, with the times moved to match.
Needs ffmpeg. Silence is anything under -42 dB; the start and end of a part are left as they are."""
import array, json, math, pathlib, subprocess, sys
src, dst, cap = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), float(sys.argv[3])
own = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[4:]}
dst.mkdir(exist_ok=True); SR = 44100; W = 441; saved = 0
for f in sorted(src.glob("*.mp3")):
    c = own.get(f.stem, cap)
    x = array.array("h", subprocess.run(["ffmpeg","-v","error","-i",str(f),"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True,check=True).stdout)
    q = [20*math.log10(math.sqrt(sum(v*v for v in x[i:i+W])/W)/32768+1e-9) < -42 for i in range(0, len(x)-W, W)]
    cuts, i = [], 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if i and j < len(q) and (j-i)*W/SR > c + .03:   # inside the part only
                a = i*W + int(c*SR*.55); b = j*W - int(c*SR*.45); cuts.append((a, b))
            i = j
        else: i += 1
    y, p = array.array("h"), 0
    for a, b in cuts:
        s = x[p:a]; n = 220
        for k in range(min(n, len(s))): s[-1-k] = int(s[-1-k]*k/n)
        y += s; p = b
    y += x[p:]
    subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(SR),"-ac","1","-i","-","-b:a","192k",str(dst/f.name)],input=y.tobytes(),check=True)
    wj = f.with_suffix(".words.json")
    if wj.exists():
        m = lambda t: t - sum(max(0, min(t, b/SR)-a/SR) for a, b in cuts)
        ws = [dict(text=w["text"], start=round(m(w["start"]),3), end=round(m(w["end"]),3)) for w in json.load(open(wj))["words"] if w["type"]=="word"]
        (dst/wj.name).write_text(json.dumps(ws))
    s = sum(b-a for a, b in cuts)/SR; saved += s; print(f.stem, len(cuts), "cuts", round(s, 2), "s")
print("saved", round(saved, 2))
