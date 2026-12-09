#!/usr/bin/env python3
"""A music track's beat grid: every beat and every bar line, for make_edit.py's --cut-to-beat,
beat_plan.py and track_hits.py.

Writes <track>.beats.json beside the track (or -o):
  {"bpm": 124.0, "beats_sec": [...], "downbeats_sec": [...]}
Beats come from librosa's beat tracker. Bar lines assume four beats to a bar, starting on whichever
of the first four beats has the most low-end weight (kicks and bass usually fall on the one), so on a
song whose bar starts elsewhere, check them by ear and against track_hits.py's hits, and shift them
with --first-downbeat. A grid is a guide: a tracker can lock onto half or double the tempo, and its
beats can run tens of ms off the real kicks.

Usage: python beat_grid.py track.mp3 [-o grid.json] [--first-downbeat N]
Needs librosa and numpy (pip install librosa soundfile).
"""
import argparse
import json
from pathlib import Path

import librosa
import numpy as np


def grid(path, first=None):
    y, sr = librosa.load(str(path), sr=22050, mono=True)
    tempo, frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    beats = librosa.frames_to_time(frames, sr=sr)
    if first is None:
        S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512)) ** 2
        f = librosa.fft_frequencies(sr=sr, n_fft=2048)
        low = librosa.power_to_db(S[(f >= 25) & (f <= 160)].sum(0) + 1e-10)
        weight = [float(np.mean([low[min(fr, len(low) - 1)] for fr in frames[k::4]])) if len(frames) > k else -1e9
                  for k in range(4)]
        first = int(np.argmax(weight))
    bpm = float(np.atleast_1d(tempo)[0])
    return {"bpm": round(bpm, 2), "beats_sec": [round(float(b), 3) for b in beats],
            "downbeats_sec": [round(float(b), 3) for b in beats[first::4]]}


def main():
    ap = argparse.ArgumentParser(description="A track's beats and bar lines; see the docstring.")
    ap.add_argument("track")
    ap.add_argument("-o", help="where to write the grid (default <track>.beats.json)")
    ap.add_argument("--first-downbeat", type=int, choices=[0, 1, 2, 3],
                    help="which of the first four beats is the one (default: the heaviest)")
    a = ap.parse_args()
    g = grid(a.track, a.first_downbeat)
    out = Path(a.o) if a.o else Path(a.track).with_suffix(".beats.json")
    out.write_text(json.dumps(g, indent=1), encoding="utf-8")
    print(f"{len(g['beats_sec'])} beats, {len(g['downbeats_sec'])} bars, about {g['bpm']} BPM -> {out}")


if __name__ == "__main__":
    main()
