"""Heavy hits in a track: onsets in the low end (kick, 808, bass), with their strength
relative to the track's own hits, and where each sits in the bar.

For landing a moment (a trick's landing, a door slamming) on a heavy hit of the music. A beat grid
can run tens of ms behind the real kicks (about 35 ms on one trap track), so land moments on these
hits, not on grid lines. The grid file is beat_grid.py's <track>.beats.json.

Usage: python track_hits.py track.mp3 track.beats.json START END   # prints hits; HEAVY marks the top quarter
Needs librosa and numpy."""
import json, sys
import numpy as np, librosa

def hits(path, grid_path, lo=25, hi=160, top=None):
    y, sr = librosa.load(path, sr=22050, mono=True)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=256)) ** 2
    f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low = librosa.power_to_db(S[(f >= lo) & (f <= hi)].sum(0) + 1e-10)
    flux = np.maximum(0, np.diff(low, prepend=low[0]))       # rises in low-end energy
    env = np.convolve(flux, np.ones(3) / 3, mode="same")
    peaks = librosa.util.peak_pick(env, pre_max=6, post_max=6, pre_avg=20, post_avg=20, delta=1.5, wait=8)
    times = librosa.frames_to_time(peaks, sr=sr, hop_length=256)
    level = np.array([low[p:p + 8].max() for p in peaks])     # how loud the low end gets just after
    strength = env[peaks] * 0.5 + (level - np.median(level)) * 0.5
    g = json.load(open(grid_path)); g = g.get("grid", g)
    beats, downs = np.array(g["beats_sec"]), np.array(g["downbeats_sec"])
    out = []
    for t, s, lv in zip(times, strength, level):
        bi = int(np.argmin(abs(beats - t))); off = t - beats[bi]
        bar = int(np.searchsorted(downs, t + 0.05) - 1)
        pos = (bi - int(np.argmin(abs(beats - downs[max(bar, 0)])))) % 4 + 1 if bar >= 0 else 0
        out.append({"t": round(float(t), 3), "s": round(float(s), 1), "lvl": round(float(lv), 1),
                    "bar": bar, "beat": pos, "off_beat_ms": round(off * 1000)})
    return out

if __name__ == "__main__":
    track, grid, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    hs = [h for h in hits(track, grid) if a <= h["t"] <= b]
    q = np.percentile([h["s"] for h in hs], 75)
    for h in hs:
        mark = "HEAVY" if h["s"] >= q else ""
        print(f'{h["t"]:8.3f}  s={h["s"]:5.1f} lvl={h["lvl"]:5.1f}  bar {h["bar"]:2d} beat {h["beat"]}  ({h["off_beat_ms"]:+4d} ms)  {mark}')
