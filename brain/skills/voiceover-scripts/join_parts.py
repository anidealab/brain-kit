"""Join voiced parts (from voice_parts.py) into one track, with the pauses you choose (the voiceover-scripts skill).
usage: python3 join_parts.py <parts file> <folder with id.mp3> <out.mp3> [gap for every part, s] [id=gap ...]
A gap is the silence AFTER that part, and every one is yours to set: 0.2 for all of them, 01=1.2 for a held beat after
part 01, 04=0 to run straight on. START_GAP below is only a starting point, used where you give nothing: a first join to
listen to, so you can hear which pauses the story wants. It isn't a house pace.
Needs ffmpeg. Each part's own lead-in and tail silence is trimmed first (ElevenLabs pads each call with about 0.6 s at
the end). The trim leaves about 0.1 s in all, so a real pause is about 0.1 s longer than its gap. KEEP_PAD=1 skips it.
It also drops a stray sound at a part's very end after a pause (ElevenLabs, given the next line as context, sometimes
starts its first sound, like the "s" of "Six", and the file cuts off mid-hiss).
Also writes <out>.times.json: each part's start and end in the joined track, for shots and captions."""
import array, json, math, os, pathlib, subprocess, sys, tempfile

START_GAP = 0.15  # a starting point only (it was 0.35, which with the voice's own pauses came out slow)
pf, folder, out = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
gaps = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[4:] if "=" in a}
given = [float(a) for a in sys.argv[4:] if "=" not in a]
dflt = given[0] if given else START_GAP
ids = [l.split("|", 1)[0] for l in open(pf) if l.strip()]
if set(gaps) - set(ids): print("no such part, so its gap is unused:", ", ".join(sorted(set(gaps) - set(ids))))
tmp = pathlib.Path(tempfile.mkdtemp())
def run(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)
def stray_tail(w, sr=16000, win=320):
    """If the part ends with a short burst (under 0.3 s) after at least 0.25 s of near-silence, the time to cut at."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(w), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout
    x = array.array("h", raw[: len(raw) // 2 * 2])
    db = [20 * math.log10(math.sqrt(sum(v * v for v in x[i:i + win]) / max(1, len(x[i:i + win]))) / 32768 + 1e-9) for i in range(0, len(x), win)]
    loud = [d > -50 for d in db]
    if not any(loud): return None
    end = max(i for i, l in enumerate(loud) if l); i = end
    while i >= 0 and loud[i]: i -= 1
    burst = (end - i) * win / sr; j = i
    while j >= 0 and not loud[j]: j -= 1
    quiet = (i - j) * win / sr
    if j >= 0 and burst < 0.3 and quiet >= 0.25: return (j + 1) * win / sr + 0.05
    return None
seq, times, t = [], {}, 0.0
for k in ids:
    w = tmp / f"{k}.wav"
    trim = [] if os.environ.get("KEEP_PAD") else ["-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse"]
    run("-i", str(folder / f"{k}.mp3"), *trim, "-ac", "1", "-ar", "44100", str(w))
    cut = None if os.environ.get("KEEP_PAD") else stray_tail(w)
    if cut:
        w2 = tmp / f"{k}-cut.wav"; run("-i", str(w), "-t", f"{cut:.3f}", str(w2)); w = w2; print(f"{k}: stray sound at the end dropped (cut at {cut:.2f} s)")
    d = dur(w); times[k] = [round(t, 3), round(t + d, 3)]; seq.append(w); t += d
    g = gaps.get(k, dflt)
    if g > 0:
        gw = tmp / f"gap-{k}.wav"; run("-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(g), str(gw)); seq.append(gw); t += g
lst = tmp / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in seq))
run("-f", "concat", "-safe", "0", "-i", str(lst), "-b:a", "192k", out)
pathlib.Path(out + ".times.json").write_text(json.dumps(times, indent=1))
quiet = sum(max(0, gaps.get(k, dflt)) for k in ids)
print(f"joined {len(ids)} parts, {t:.2f} s ({t - quiet:.2f} s of voice, {quiet:.2f} s of gaps) -> {out}")
if not given and set(ids) - set(gaps): print(f"gaps you didn't set are {START_GAP} s, a starting point only: listen, then set your own")
