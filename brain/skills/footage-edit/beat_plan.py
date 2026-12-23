#!/usr/bin/env python3
"""Plan an edit cut to music: a music bed made of pieces of one or more tracks, and shots whose
cuts land on chosen bars or beats, so a chosen moment (a landing, a door opening) hits a chosen beat
(the drop, a hook). make_edit.py's --cut-to-beat only shortens shots to the nearest beat; this
places them.

plan.json (paths relative to it; each track needs <name>.beats.json beside it, from beat_grid.py):
  {"fps": 50, "clip": "GX010123",
   "tracks": {"a": "song-a.mp3", "b": "song-b.mp3"},
   "bed": [["a", 0, 142.186], ["silence", 4.0], ["b", 160.98, 187.5], ["silence", 1.0]],
   "shots": [{"src": 1.2, "to_song": [0, 7.15], "note": "summit"},   # cut where bed piece 0 reaches 7.15 s of its track
             {"src": 41.0, "to_bar": 5},                                # or at the bed's 5th bar line
             {"src": 633.4, "to_silence_end": 1},                       # or where silence piece 1 ends
             {"src": 700.0, "to": 290.0},                               # or at a bed time
             {"land": 521.3, "on_song": [0, 43.886], "to_song": [0, 46.5]}],  # a landing on a hit
   "voice": {"src": 635.0, "len": 2.6, "shot": 2}}   # optional: lift a moment of the clip's own sound
"clip" is the clip every shot comes from; a shot from another one names its own, {"clip": "GX010124", "src": ...}.
A shot with "land" has no "src": it starts wherever puts that moment of the clip on the hit given
by "on_song" or "on" (bed seconds). Consecutive shots from one take become small jump-forwards; the
table prints each skip, and a negative skip (footage shown twice) means pick another hit.
Each shot starts at its source time and runs to its cut; every cut is snapped to a whole frame so
the joins never drift off the beat. End the bed with a second of silence so make_edit.py never
loops it, and end each piece at the track's decoded length or less (ffmpeg's, not the tag's: one
mp3 tagged 142.24 s decoded to 142.19 s).
Usage: python beat_plan.py plan.json edit.json
Writes edit.json's segments, prints the cut table, the voiceover timing, and the ffmpeg inputs and
-filter_complex that build the bed (map [bed] to a .wav beside edit.json, then "music": "bed.wav").
"""
import json
import sys
from pathlib import Path


def main():
    plan_path = Path(sys.argv[1])
    plan = json.loads(plan_path.read_text())
    base = plan_path.parent
    grids = {}
    for k, f in plan["tracks"].items():
        g = json.loads((base / Path(f).with_suffix(".beats.json")).read_text())
        grids[k] = g.get("grid", g)["downbeats_sec"]
    bars, t, pieces = [], 0.0, []
    for p in plan["bed"]:
        if p[0] == "silence":
            pieces.append(("silence", t, p[1], None, None))
            bars.append(t)
            t += p[1]
            continue
        k, a, b = p
        pieces.append((k, t, b - a, a, b))
        bars += [t + d - a for d in grids[k] if a - 1e-3 <= d < b - 1e-3]
        t += b - a
    bars.append(t)
    bars = sorted(set(round(x, 4) for x in bars))
    bed_len = t
    fps = plan["fps"]
    def at(spec):  # a bed time from [piece, track seconds]
        k, x = spec
        return pieces[k][1] + x - (pieces[k][3] or 0)

    segs, rows, f_prev = [], [], 0
    for i, s in enumerate(plan["shots"]):
        if "land" in s:  # start the shot so its landing plays on the hit
            hit = at(s["on_song"]) if "on_song" in s else s["on"]
            s = dict(s, src=s["land"] - (hit - f_prev / fps))
        if "to_song" in s:  # [piece number in the bed, seconds in that piece's track]
            end = at(s["to_song"])
        elif "to_silence_end" in s:
            k = s["to_silence_end"]
            end = pieces[k][1] + pieces[k][2]
        else:
            end = bars[s["to_bar"]] if "to_bar" in s else s["to"]
        f_end = round(end * fps)
        n = f_end - f_prev
        if n <= 0:
            sys.exit(f"shot {i} ({s.get('note')}) ends before it starts")
        length = n / fps
        clip = s.get("clip") or plan["clip"]
        segs.append({"clip": clip, "in": round(s["src"], 3), "out": round(s["src"] + length, 3)})
        rows.append((i, f_prev / fps, f_end / fps, s["src"], s["src"] + length, s.get("note", ""), clip))
        f_prev = f_end
    total = f_prev / fps
    Path(sys.argv[2]).write_text(json.dumps({"segments": segs}, indent=1))
    mm = lambda x: f"{int(x // 60)}:{x % 60:05.2f}"
    prev_out = prev_clip = None
    for i, e0, e1, s0, s1, note, clip in rows:
        b = min(range(len(bars)), key=lambda j: abs(bars[j] - e1))
        skip = f"  skip {s0 - prev_out:+.2f}s" if clip == prev_clip and abs(s0 - prev_out) < 3 else ""
        print(f"{i:2d} edit {mm(e0)}-{mm(e1)} {e1 - e0:6.2f}s  src {mm(s0)}-{mm(s1)}  bar {b:3d} ({bars[b] - e1:+.3f})  {note}{skip}")
        prev_out, prev_clip = s1, clip
    print(f"edit {total:.2f}s ({mm(total)}), bed {bed_len:.2f}s, {len(segs)} shots")
    short = [i for i, e0, e1, *_ in rows if e1 - e0 < 0.5]
    if short:  # make_edit leaves out shots under min_clip (0.5 s by default), which would knock every later cut off the beat
        print(f"WARNING: shots {short} are under 0.5 s: put \"min_clip\": 0 in the job's edit.json")
    v = plan.get("voice")
    if v:
        r = rows[v["shot"]]
        print(f"VOICE src={v['src']} len={v['len']} edit_start={r[1] + v['src'] - r[3]:.3f}")
    # the bed: input i = track i in plan["tracks"] order
    keys = list(plan["tracks"])
    parts, labels = [], []
    for j, (k, t0, d, a, b) in enumerate(pieces):
        if k == "silence":
            parts.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{d:.4f}[p{j}]")
        else:
            parts.append(f"[{keys.index(k)}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,aresample=44100,"
                         f"aformat=channel_layouts=stereo,afade=t=out:st={max(0, d - 0.012):.4f}:d=0.012[p{j}]")
        labels.append(f"[p{j}]")
    # a track used twice needs its input split; simplest is one -i per piece, so number inputs per piece
    inputs, fixed = [], []
    for j, (k, t0, d, a, b) in enumerate(pieces):
        if k == "silence":
            fixed.append(parts[j])
        else:
            fixed.append(parts[j].replace(f"[{keys.index(k)}:a]", f"[{len(inputs)}:a]", 1))
            inputs.append(plan["tracks"][k])
    graph = ";".join(fixed + ["".join(labels) + f"concat=n={len(pieces)}:v=0:a=1[bed]"])
    print("BED_INPUTS=" + json.dumps(inputs))
    print("BED_FILTER=" + graph)


if __name__ == "__main__":
    main()
