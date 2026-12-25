#!/usr/bin/env python3
"""Turn a job's raw clips into a finished edit (the footage-edit skill).

Under the video folder (--root, or env VIDEO_ROOT; default Video in the brain's folder on the owner's
computer when a runner job gives BRAIN_FOLDER, else Video in the current folder):
    Footage/<job>/raw/*.mp4   <- the raw clips; read only, kept as they are
    Footage/<job>/edit.json   <- optional: this job's options (any flag below, by its long name)
    Stabilised/<job>/         <- Gyroflow output
    Edits/<job>/              <- the edit, a vertical cut, stills, captions and done.json

Steps per job:
  1. Stabilise every clip with the Gyroflow command line, with Gyroflow's own settings or a preset
     (--preset: a name in gyroflow-presets/ or a .gyroflow file). A clip Gyroflow can't read (no gyro
     data) is used as it is; so is every clip when Gyroflow isn't there. --no-stabilise skips this.
  2. Cut: every clip in filename order, or the in and out points in edit.json's "segments",
     trimmed, joined with straight cuts or crossfades, optionally snapped to the beat of a
     music track, with a colour LUT if given.
  3. Sound: the clips' own sound, a music bed, a voiceover that ducks the music, mixed to a
     loudness target.
  4. Export a landscape edit, a 9:16 vertical cut (centred, following the subject, or from
     keyframes), captions burned into both if asked, and one still per shot.

With no options it makes a plain edit: whole clips, straight cuts, a short fade at each end, the
clips' own sound. Each job says what it wants, in its edit.json or in flags.

Usage:
    python make_edit.py "beach day"                           # one job, by name
    python make_edit.py --all                                 # every job with no done.json yet
    python make_edit.py <job> --no-stabilise --music track.mp3 --cut-to-beat --beat-every 2
    python make_edit.py <job> --trim 1 1 --transition 0.8 --clip-audio 0
    python make_edit.py <job> --voiceover vo.wav --music bed.mp3 --captions voiceover
    python make_edit.py <job> --vertical follow --lut look.cube --encoder x264

Needs ffmpeg and ffprobe on PATH. Optional: Gyroflow for stabilising (GYROFLOW points at it), numpy
for --vertical follow, librosa and soundfile for --cut-to-beat on a track with no beat grid, and
faster-whisper (or openai-whisper) for captions made from speech. No GPU is needed: NVENC is used
when an NVIDIA card has it, and x264 on the CPU otherwise.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent
BEATGRID = HERE / "beat_grid.py"

# ---- settings -------------------------------------------------------------
ROOT = os.environ.get("VIDEO_ROOT") or str(Path(os.environ.get("BRAIN_FOLDER") or ".") / "Video")
GYROFLOW = os.environ.get("GYROFLOW", "gyroflow")   # the Gyroflow program: a full path where it isn't on PATH
PRESETS = HERE / "gyroflow-presets"
# A name in gyroflow-presets/ or a path to a .gyroflow file; empty = Gyroflow's own defaults.
PRESET = os.environ.get("GYROFLOW_PRESET", "")
# Gyroflow renders on the GPU where there is one; GYROFLOW_GPU=0 makes it use the CPU (slower, same result).
GYRO_GPU = "false" if os.environ.get("GYROFLOW_GPU", "1") == "0" else "true"
GYRO_OUT = "{ 'codec': 'H.264/AVC', 'bitrate': 100, 'use_gpu': %s, 'audio': true }" % GYRO_GPU
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".m4v"}
DEFAULTS = {
    "trim": [0.0, 0.0],     # seconds cut from the start and end of each clip
    "min_clip": None,       # shots shorter than this are left out; default 0.5 for whole clips, and none of your own segments
    "transition": 0.0,      # crossfade seconds between shots; 0 = straight cut
    "fade": 0.5,            # fade in from and out to black (and the sound), seconds
    "fade_out": None,       # a different fade at the end, seconds; default the same as fade
    "end_hold": 0.0,        # seconds of black after the picture fades, with the music playing on and fading out
    "size": None,           # output WxH; default the first clip's
    "fps": None,            # default the first clip's, rounded
    "lut": None,            # a .cube colour LUT for every shot
    "clip_audio": None,     # level of the clips' own sound: 1 as recorded, 0 off; default 1, or 0.3 under music
    "music": None,          # a music bed, looped if short, faded out at the end
    "music_start": 0.0,     # seconds into the track where the edit starts
    "music_volume": 1.0,
    "beats": None,          # a beat grid JSON (beat_grid.py); default: <music>.beats.json, or made
    "cut_to_beat": False,   # snap every cut to the beat
    "beat_every": 1,        # cut only every Nth beat (4 = once a bar of four)
    "voiceover": None,      # speech laid over the edit; the music ducks under it
    "voiceover_start": 0.0,
    "captions": None,       # "voiceover", "clips" (the edit's own speech), or a path to an .srt
    "language": None,       # spoken language for captions, such as en
    "whisper_model": "small",  # tiny, base, small, medium or large-v3: bigger is better and slower
    "loudness": -14.0,      # integrated loudness target in LUFS (-14 suits social); null leaves it
    "vertical": "centre",   # "centre", "follow" (tracks the subject), "keys", or "none"
    "vertical_keys": None,  # for "keys": [[seconds, 0..1 across the frame], ...]
    "encoder": "auto",      # "auto" (NVENC if the GPU has it), "nvenc" or "x264"
    "crf": 18,              # quality: lower is better and bigger
    "stills": True,
    "segments": None,       # [{"clip": "GX010123", "in": 12.5, "out": 18.0}, ...] in order; default every clip
                            # a segment's "speed" (0.5 = half speed) plays it slower or faster, and
                            # "smooth": true makes the in-between frames (FFmpeg's minterpolate) instead of repeating them;
                            # "xfade" crossfades into this shot (seconds, in place of "transition" for that join), and
                            # "fade_in" / "fade_out" fade this shot from or to black (a dip to black mid-edit, an outro)
}
# ---------------------------------------------------------------------------


def run(cmd, cwd=None):
    print("  $", " ".join(str(c) for c in cmd)[:400], flush=True)
    subprocess.run([str(c) for c in cmd], check=True, cwd=cwd)


def ffmpeg_major():
    """FFmpeg's major version: 7 and on read an option from a file with "-/option file"; a git build counts as new."""
    out = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout
    m = re.match(r"ffmpeg version n?(\d+)\.", out)
    return int(m.group(1)) if m else 99


def probe(path):
    d = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:"
         "stream_side_data=rotation:stream_tags=rotate:format=duration",
         "-of", "json", str(path)], check=True, capture_output=True, text=True).stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    num, den = v["r_frame_rate"].split("/")
    w, h = int(v["width"]), int(v["height"])
    # An upright phone clip is stored sideways with a turn noted beside it; FFmpeg turns it when it plays.
    turn = next((x["rotation"] for x in v.get("side_data_list", []) if "rotation" in x), v.get("tags", {}).get("rotate", 0))
    if round(float(turn)) % 180:
        w, h = h, w
    return {"duration": float(d["format"]["duration"]), "width": w, "height": h,
            "fps": float(num) / float(den), "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def clips_in(folder):
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in VIDEO_EXT and not p.name.startswith("."))


def preset_path(preset):
    if not preset:
        return None
    named = PRESETS / f"{preset}.gyroflow"
    path = named if named.is_file() else Path(preset)
    if not path.is_file():
        sys.exit(f"No Gyroflow preset {preset!r}. Named ones: "
                 + ", ".join(sorted(p.stem for p in PRESETS.glob("*.gyroflow"))))
    return path


def stabilise(raw, stab, preset):
    stab.mkdir(parents=True, exist_ok=True)
    out = []
    for clip in clips_in(raw):
        target = stab / f"{clip.stem}_stab.mp4"
        if not target.exists():
            cmd = [GYROFLOW, clip, "-f", "-t", "_stab", "-p", GYRO_OUT]
            if preset:
                cmd += ["--preset", preset]
            try:
                run(cmd)
            except (subprocess.CalledProcessError, FileNotFoundError) as e:
                print(f"  Gyroflow couldn't run ({e})")
            # Gyroflow writes beside the source clip; move it straight out so raw/ keeps only the originals.
            made = list(raw.glob(f"{clip.stem}_stab.*"))
            if made:
                shutil.move(str(made[0]), target)
        if target.exists():
            out.append(target)
        else:
            print(f"  using {clip.name} unstabilised (no gyro data? An Avata needs RockSteady off)")
            out.append(clip)
    return out


# ---- options ----------------------------------------------------------------
def options(job_dir, cli):
    """Defaults, then the job's edit.json, then flags given on the command line."""
    o = dict(DEFAULTS)
    f = job_dir / "edit.json"
    if f.is_file():
        o.update(json.loads(f.read_text(encoding="utf-8")))
        print(f"  options from {f}")
    o.update({k: v for k, v in cli.items() if v is not None})
    keys = ["music", "voiceover", "lut", "beats"] + (["captions"] if o["captions"] not in (None, "voiceover", "clips") else [])
    for key in keys:  # a path in edit.json can be relative to the job folder
        if o.get(key):
            p = Path(o[key]) if Path(o[key]).is_absolute() or not (job_dir / o[key]).exists() else job_dir / o[key]
            if not p.exists():
                sys.exit(f"No file for {key}: {p}")
            o[key] = str(p.resolve())
    if o["clip_audio"] is None:
        o["clip_audio"] = 0.3 if o["music"] or o["voiceover"] else 1.0
    return o


def pick_encoder(choice):
    if choice in ("nvenc", "x264"):
        return choice
    test = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1",
                           "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True)
    return "nvenc" if test.returncode == 0 else "x264"


def venc(o):
    if o["encoder"] == "nvenc":  # the GPU's encoder: much faster, a little bigger at the same look
        return ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", str(o["crf"] + 1),
                "-b:v", "0", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    return ["-c:v", "libx264", "-preset", "slow", "-crf", str(o["crf"]), "-pix_fmt", "yuv420p",
            "-movflags", "+faststart"]


# ---- shots ------------------------------------------------------------------
def shots(clips, o):
    """[(clip, in, length, speed)] in order, from edit.json's segments or every clip, trimmed.
    length is the shot's time in the edit: its source time divided by its speed."""
    out, levels, fx = [], [], []
    if o["segments"]:
        for s in o["segments"]:
            match = [c for c in clips if c.stem == s["clip"] or c.name == s["clip"]
                     or c.stem.startswith(Path(s["clip"]).stem + "_stab")]
            if not match:
                sys.exit(f"Segment clip {s['clip']!r} isn't in this job.")
            dur = probe(match[0])["duration"]
            a, b = float(s.get("in", 0)), min(float(s.get("out", dur)), dur)
            sp = float(s.get("speed", 1.0))
            out.append((match[0], a, (b - a) / sp, sp if not s.get("smooth") else -sp))
            levels.append(s.get("audio"))  # this shot's own sound, in place of clip_audio (a shout carrying a break in the music)
            fx.append({k: float(s[k]) for k in ("xfade", "fade_in", "fade_out") if s.get(k) is not None})
    else:
        t0, t1 = o["trim"]
        for c in clips:
            out.append((c, t0, probe(c)["duration"] - t0 - t1, 1.0))
    low = o["min_clip"] if o["min_clip"] is not None else (0.001 if o["segments"] else 0.5)
    kept = [s for s in out if s[2] >= low]
    o["_shot_audio"] = ([lv for s, lv in zip(out, levels) if s[2] >= low]
                        if any(lv is not None for lv in levels) else None)
    o["_shot_fx"] = ([f for s, f in zip(out, fx) if s[2] >= low]
                     if any(fx) else None)
    for c, _, d, _ in out:
        if d < low:
            print(f"  leaving out {c.name}: only {d:.1f}s")
    if not kept:
        sys.exit("No usable shots.")
    return kept


def beat_grid(o, work):
    """Beat times in edit time (seconds after the edit starts), from a grid file or the track."""
    src = o["beats"]
    if not src:
        beside = Path(o["music"]).with_suffix(".beats.json")
        if beside.is_file():
            src = str(beside)
        else:
            src = str(work / "music.audiomap.json")
            if not Path(src).is_file():
                print("  finding the beat with beat_grid.py (needs librosa and soundfile)")
                run([sys.executable, BEATGRID, o["music"], "-o", src])
    grid = json.loads(Path(src).read_text(encoding="utf-8"))
    grid = grid.get("grid", grid)
    every = max(1, int(o["beat_every"]))
    if every % 4 == 0 and len(grid.get("downbeats_sec") or []) > 1:
        beats, every = sorted(grid["downbeats_sec"]), every // 4  # whole bars: count from the bar lines
    else:
        beats = sorted(grid["beats_sec"])
    if len(beats) < 2:
        sys.exit(f"No beat grid in {src}.")
    step = (beats[-1] - beats[0]) / (len(beats) - 1)
    while beats[-1] < o["music_start"] + 3600:  # a looped or short track: carry the grid on
        beats.append(beats[-1] + step)
    return [b - o["music_start"] for b in beats if b >= o["music_start"] - 1e-6], every, src


def fit_to_beats(shots_, beats, every, c, min_clip):
    """Shorten each shot so every cut lands on a beat. With a crossfade the new shot is fully in on the beat."""
    grid = [b for i, b in enumerate(beats) if i % every == 0 and b > 0.05]
    fitted, t = [], 0.0
    for k, (clip, a, avail, sp) in enumerate(shots_):
        extra = c if k else 0.0  # a shot after the first also covers the crossfade before its beat
        cands = [g for g in grid if g - t >= min_clip and g - t + extra <= avail + 1e-6]
        if not cands:
            print(f"  leaving out {clip.name} at {a:.1f}s: too short to reach the next beat")
            continue
        g = cands[-1]  # the latest beat this shot can reach: keeps as much of each pick as possible
        fitted.append((clip, a, g - t + extra, sp))
        t = g
    if not fitted:
        sys.exit("No shot reaches a beat; use longer shots or --beat-every 1.")
    return fitted, t


# ---- picture and sound ------------------------------------------------------
def build(shots_, o, size, fps, out_path, has_audio, work):
    W, H = size
    c, fade = o["transition"], o["fade"]
    fout = fade if o.get("fade_out") is None else o["fade_out"]
    hold = o.get("end_hold") or 0.0
    inputs, vparts, aparts = [], [], []
    if o["lut"]:  # copied beside the job's work files, so the filter needs no path escaping
        shutil.copy(o["lut"], work / "look.cube")
    levels = o.get("_shot_audio")
    if levels and len(levels) != len(shots_):  # --cut-to-beat changed the shots: one level for all
        print("  per-shot audio levels left out: the shots changed")
        levels = None
    vols = [o["clip_audio"] if not levels or levels[i] is None else float(levels[i]) for i in range(len(shots_))]
    fx = o.get("_shot_fx")
    if fx and len(fx) != len(shots_):
        print("  per-shot crossfades and fades left out: the shots changed")
        fx = None
    fx = fx or [{} for _ in shots_]
    for i, (clip, a, d, sp) in enumerate(shots_):
        fi, fo = fx[i].get("fade_in", 0), fx[i].get("fade_out", 0)
        vfade = (f",fade=t=in:st=0:d={fi}" if fi else "") + (f",fade=t=out:st={max(0, d - fo):.4f}:d={fo}" if fo else "")
        afade = (f",afade=t=in:st=0:d={fi}" if fi else "") + (f",afade=t=out:st={max(0, d - fo):.4f}:d={fo}" if fo else "")
        smooth, sp = sp < 0, abs(sp)  # a negative speed asks for made in-between frames
        # a tenth of a second of spare source, so a slowed shot still fills its length after the retime
        # (a 0.485x shot once came out 3 frames short, an 80 ms hitch); the trim below cuts it to length
        inputs += ["-ss", f"{a:.3f}", "-t", f"{d * sp + 0.1:.3f}", "-i", Path(clip).resolve()]
        look = ",lut3d=file=look.cube" if o["lut"] else ""
        retime = "" if sp == 1 else f"setpts=(PTS-STARTPTS)/{sp:.6f},"
        rate = (f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" if smooth and sp < 1
                else f"fps={fps}")
        vparts.append(f"[{i}:v]{retime}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
                      f"{rate}{look},format=yuv420p,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=0.1,"
                      f"trim=duration={d:.4f}{vfade},settb=AVTB[v{i}]")
        if has_audio[i] and vols[i] > 0:
            tempo = "" if sp == 1 else "".join(f"atempo={x:.6f}," for x in tempos(sp))
            aparts.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS,"
                          f"{tempo}apad,atrim=0:{d:.3f},volume={vols[i]}{afade}[a{i}]")
        else:
            aparts.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[a{i}]")
    n = len(shots_)
    chain = []
    xs = [0.0] + [fx[i].get("xfade", c) for i in range(1, n)]  # the crossfade into each shot; 0 = a straight cut
    if n > 1 and any(xs):
        # runs of straight cuts are joined with concat, and the runs crossfade into each other
        runs = [[0]]
        for i in range(1, n):
            if xs[i] > 0:
                runs.append([i])
            else:
                runs[-1].append(i)
        parts = []
        for r, ids in enumerate(runs):
            if len(ids) == 1:
                parts.append((f"v{ids[0]}", f"a{ids[0]}", shots_[ids[0]][2]))
            else:
                chain.append("".join(f"[v{i}][a{i}]" for i in ids) + f"concat=n={len(ids)}:v=1:a=1[rv{r}][ra{r}]")
                parts.append((f"rv{r}", f"ra{r}", sum(shots_[i][2] for i in ids)))
        lv, la, total = parts[0]
        for r in range(1, len(runs)):
            x, (v2, a2, length) = xs[runs[r][0]], parts[r]
            off = total - x
            chain.append(f"[{lv}][{v2}]xfade=transition=fade:duration={x}:offset={off:.3f}[xv{r}]")
            chain.append(f"[{la}][{a2}]acrossfade=d={x}[xa{r}]")
            lv, la, total = f"xv{r}", f"xa{r}", off + length
    else:
        total = sum(d for _, _, d, _ in shots_)
        chain.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]")
        lv, la = "cv", "ca"
    fades = [f"fade=t=in:st=0:d={fade}"] if fade > 0 else []
    fades += [f"fade=t=out:st={max(0, total - fout):.3f}:d={fout}"] if fout > 0 else []
    fades += [f"tpad=stop_mode=add:stop_duration={hold:.3f}:color=black"] if hold > 0 else []
    chain.append(f"[{lv}]{','.join(fades) or 'null'}[vout]")
    if hold > 0:  # the clips' sound ends with the picture; the music plays on into the black
        cut = f"afade=t=out:st={max(0, total - fout):.3f}:d={fout}," if fout > 0 else ""
        chain.append(f"[{la}]{cut}apad=whole_dur={total + hold:.3f}[lah]")
        la = "lah"
    total += hold

    mix = [la] if any(v > 0 and h for v, h in zip(vols, has_audio)) else []
    k = n
    if o["music"]:
        inputs += ["-stream_loop", "-1", "-ss", f"{o['music_start']:.3f}", "-i", Path(o["music"]).resolve()]
        tail = max(fout, 1.5, hold)
        chain.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},"
                     f"asetpts=PTS-STARTPTS,volume={o['music_volume']},"
                     f"afade=t=out:st={max(0, total - tail):.3f}:d={tail}[music]")
        k += 1
    if o["voiceover"]:
        inputs += ["-i", Path(o["voiceover"]).resolve()]
        delay = int(o["voiceover_start"] * 1000)
        chain.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={delay}|{delay},"
                     f"apad,atrim=0:{total:.3f},asplit=2[vo][vokey]")
        k += 1
        if o["music"]:  # duck the music under the voice
            chain.append("[music][vokey]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350[duck]")
            mix.append("duck")
        else:
            chain.append("[vokey]anullsink")
        mix.append("vo")
    elif o["music"]:
        mix.append("music")
    if mix:
        ends = (f",afade=t=in:st=0:d={min(fade, 0.3)}" if fade > 0 else "") + (
            f",afade=t=out:st={max(0, total - fout):.3f}:d={fout}" if fout > 0 and not hold else "")
        chain.append("".join(f"[{m}]" for m in mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first"
                     f"{ends}[aout]")
        if la not in mix:  # the clips' sound is off or silent: close its end of the graph
            chain.append(f"[{la}]anullsink")
        amap = ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
    else:
        chain.append(f"[{la}]anullsink")
        amap = ["-an"]
    graph = ";".join(vparts + aparts + chain)
    (work / "graph.txt").write_text(graph.replace(";", ";\n"), encoding="utf-8")  # kept for reading when it fails
    graph_arg = ["-filter_complex", graph]
    if len(graph) > 8000:  # Windows caps a command line at 32,767 characters (76 shots went over): read it from a file
        (work / "graph-run.txt").write_text(graph, encoding="utf-8")
        graph_arg = ["-/filter_complex", "graph-run.txt"] if ffmpeg_major() >= 7 else ["-filter_complex_script", "graph-run.txt"]
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, *graph_arg,
         "-map", "[vout]", *amap, *venc(o), "-t", f"{total:.3f}", Path(out_path).resolve()], cwd=work)
    return total


def tempos(sp):
    """atempo factors whose product is sp, each within the 0.5 to 2 that one atempo filter takes."""
    out = []
    while sp < 0.5:
        out.append(0.5)
        sp /= 0.5
    while sp > 2.0:
        out.append(2.0)
        sp /= 2.0
    return out + [sp]


def normalise(path, target, work):
    """Bring the whole mix to a loudness target with one measured gain, and keep peaks under -1 dB.

    Measuring first and then turning the whole thing up or down keeps the mix as it was; a
    one-pass loudnorm misses on short edits with quiet stretches.
    """
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    try:
        measured = float(json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])["input_i"])
    except (ValueError, KeyError):
        return
    if measured < -70:  # silence
        return
    gain = target - measured
    tmp = work / "loud.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-map", "0", "-c:v", "copy",
         "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:latency=1,aresample=48000", "-c:a", "aac", "-b:a", "192k", tmp])
    shutil.move(str(tmp), path)
    print(f"  loudness {measured:.1f} -> {target:.1f} LUFS")


# ---- vertical ---------------------------------------------------------------
def follow_track(src, total, fps):
    """Where the subject is across the frame, 0 (left) to 1 (right), at each output frame.

    Each sampled frame scores what stands out (spectral-residual saliency) and what moves
    against the frame before; the column where that interest sits is the subject. The path
    is smoothed over a second and its speed capped, so the crop glides rather than jitters.
    """
    import numpy as np
    w, h, rate = 96, 54, 10
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(src), "-vf",
                          f"fps={rate},scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32) / 255
    if len(frames) < 2:
        return None

    def blur(a, r=2):
        for axis in (0, 1):
            k = np.ones(2 * r + 1) / (2 * r + 1)
            a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, "valid"), axis, a)
        return a

    xs, prev = [], None
    cols = np.arange(w)
    for f in frames:
        spec = np.fft.fft2(f)
        logamp = np.log(np.abs(spec) + 1e-6)
        sal = np.abs(np.fft.ifft2(np.exp(logamp - blur(logamp, 1) + 1j * np.angle(spec)))) ** 2
        sal = blur(sal) / (sal.max() + 1e-9)
        moving = blur(np.abs(f - prev)) if prev is not None else np.zeros_like(f)
        moving = moving / (moving.max() + 1e-9) if moving.max() > 0.02 else moving * 0
        profile = (0.6 * sal + 0.4 * moving).sum(axis=0)
        # Texture everywhere (snow, grass, water) lifts every column alike: take that level away,
        # so only what stands out above it pulls the crop. Nothing standing out: hold the last place.
        profile = np.maximum(profile - np.median(profile), 0) ** 2
        if profile.sum() > 1e-6:
            xs.append(float((profile * cols).sum() / profile.sum()) / (w - 1))
        else:
            xs.append(xs[-1] if xs else 0.5)
        prev = f
    xs = np.array(xs)
    k = rate  # a one-second moving average
    xs = np.convolve(np.pad(xs, k // 2, mode="edge"), np.ones(k) / k, "valid")[: len(frames)]
    cap = 0.35 / rate  # at most about a third of the frame a second
    for i in range(1, len(xs)):
        xs[i] = xs[i - 1] + np.clip(xs[i] - xs[i - 1], -cap, cap)
    t_out = np.arange(int(total * fps)) / fps
    return np.interp(t_out, np.arange(len(xs)) / rate, xs)


def keys_track(keys, total, fps):
    keys = sorted((float(t), float(x)) for t, x in keys)
    out, n = [], int(total * fps)
    for i in range(n):
        t = i / fps
        if t <= keys[0][0]:
            out.append(keys[0][1])
        elif t >= keys[-1][0]:
            out.append(keys[-1][1])
        else:
            j = next(j for j in range(1, len(keys)) if keys[j][0] >= t)
            (t0, x0), (t1, x1) = keys[j - 1], keys[j]
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)  # ease between keys
            out.append(x0 + (x1 - x0) * u)
    return out


def vertical(src, out_path, o, size, fps, total, work):
    W, H = size
    cw = min(W, int(H * 9 / 16) // 2 * 2)
    track = None
    if o["vertical"] == "follow":
        try:
            track = follow_track(src, total, fps)
        except ImportError:
            print("  --vertical follow needs numpy (pip install numpy); centring instead")
    elif o["vertical"] == "keys":
        if not o["vertical_keys"]:
            sys.exit("--vertical keys needs vertical_keys in edit.json, like [[0, 0.5], [4.2, 0.3]].")
        track = keys_track(o["vertical_keys"], total, fps)
    if track is None:
        vf = f"crop={cw}:{H}:(iw-{cw})/2:0,scale=1080:1920:flags=lanczos"
    else:
        xs = [int(round(min(max(x * W - cw / 2, 0), W - cw))) for x in track]
        cmds = [f"{i / fps:.4f} crop x {x};" for i, x in enumerate(xs) if i == 0 or x != xs[i - 1]]
        (work / "crop.cmd").write_text("\n".join(cmds) + "\n", encoding="utf-8")
        vf = f"sendcmd=f=crop.cmd,crop={cw}:{H}:{xs[0]}:0,scale=1080:1920:flags=lanczos"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", Path(src).resolve(), "-vf", vf, "-map", "0:v", "-map", "0:a?",
         "-c:a", "copy", *venc(o), Path(out_path).resolve()], cwd=work)


# ---- captions ---------------------------------------------------------------
def caption_lines(segments, max_chars):
    """Split speech into short caption lines, timed by their share of each segment."""
    out = []
    for a, b, text in segments:
        words, line, lines = text.split(), [], []
        for w in words:
            if line and len(" ".join(line + [w])) > max_chars:
                lines.append(" ".join(line))
                line = []
            line.append(w)
        if line:
            lines.append(" ".join(line))
        chars = sum(len(x) for x in lines) or 1
        t = a
        for x in lines:
            d = (b - a) * len(x) / chars
            out.append((t, t + d, x))
            t += d
    return out


def srt(lines):
    def ts(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "".join(f"{i}\n{ts(a)} --> {ts(b)}\n{x}\n\n" for i, (a, b, x) in enumerate(lines, 1))


def read_srt(path):
    import re
    out = []
    for block in Path(path).read_text(encoding="utf-8-sig").strip().split("\n\n"):
        rows = block.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+) --> (\d+):(\d+):(\d+)[,.](\d+)", rows[1] if len(rows) > 1 else "")
        if m:
            v = [int(x) for x in m.groups()]
            out.append((v[0] * 3600 + v[1] * 60 + v[2] + v[3] / 1000,
                        v[4] * 3600 + v[5] * 60 + v[6] + v[7] / 1000, " ".join(rows[2:])))
    return out


def speech(o, main):
    """Speech segments in edit time, for captions."""
    if o["captions"] not in ("voiceover", "clips"):
        return read_srt(o["captions"])
    sys.path.insert(0, str(SKILLS / "watch-video"))
    from watch_video import transcribe  # the same Whisper path the watch-video skill uses
    src, shift = (o["voiceover"], o["voiceover_start"]) if o["captions"] == "voiceover" else (main, 0.0)
    segs = transcribe(Path(src), o["whisper_model"], o["language"])
    if segs is None:
        sys.exit("Captions from speech need faster-whisper (pip install faster-whisper).")
    return [(a + shift, b + shift, x) for a, b, x in segs]


def burn(src, lines, out_path, o, vertical_cut, work):
    name = "captions-vertical.srt" if vertical_cut else "captions.srt"
    (work / name).write_text(srt(lines), encoding="utf-8")
    style = ("FontName=Arial,Bold=1,Fontsize=16,Outline=2,Shadow=0,BorderStyle=1,Alignment=2,MarginV=80"
             if vertical_cut else
             "FontName=Arial,Bold=1,Fontsize=22,Outline=2,Shadow=0,BorderStyle=1,Alignment=2,MarginV=28")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", Path(src).resolve(),
         "-vf", f"subtitles={name}:force_style='{style}'", "-c:a", "copy", *venc(o),
         Path(out_path).resolve()], cwd=work)


# ---- the job ----------------------------------------------------------------
def stills(shots_, folder):
    folder.mkdir(exist_ok=True)
    for i, (c, a, d, sp) in enumerate(shots_, 1):
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a + d * abs(sp) / 2:.2f}", "-i", c,
             "-frames:v", "1", "-q:v", "2", folder / f"still-{i:02d}.jpg"])


def process(root, name, cli, stab_mode, preset):
    job_dir = root / "Footage" / name
    raw, stab, out = job_dir / "raw", root / "Stabilised" / name, root / "Edits" / name
    print(f"== {name}")
    o = options(job_dir, cli)
    o["encoder"] = pick_encoder(o["encoder"])
    if stab_mode == "already":
        clips = clips_in(stab)
    elif not raw.is_dir():
        sys.exit(f"No raw folder at {raw}.")
    elif stab_mode == "none":
        clips = clips_in(raw)
    else:
        clips = stabilise(raw, stab, preset)
    if not clips:
        sys.exit(f"No clips found for {name}.")
    out.mkdir(parents=True, exist_ok=True)
    work = out / ".work"
    work.mkdir(exist_ok=True)

    first = probe(clips[0])
    size = tuple(int(x) for x in o["size"].lower().split("x")) if o["size"] else (first["width"], first["height"])
    fps = o["fps"] or round(first["fps"])
    picked = shots(clips, o)
    beats_from = None
    if o["cut_to_beat"]:
        if not o["music"] and not o["beats"]:
            sys.exit("--cut-to-beat needs --music (or --beats).")
        beats, every, beats_from = beat_grid(o, work)
        picked, _ = fit_to_beats(picked, beats, every, o["transition"],
                                 0.5 if o["min_clip"] is None else o["min_clip"])
    has_audio = [probe(c)["audio"] for c, _, _, _ in picked]

    main = out / f"{name} - edit.mp4"
    plain = work / "edit-plain.mp4"
    total = build(picked, o, size, fps, plain, has_audio, work)
    if o["loudness"] is not None:
        normalise(plain, o["loudness"], work)
    vert = out / f"{name} - vertical.mp4"
    vplain = work / "vertical-plain.mp4"
    if o["vertical"] != "none":
        vertical(plain, vplain, o, size, fps, total, work)
    if o["captions"]:
        lines = speech(o, plain)
        burn(plain, caption_lines(lines, 42), main, o, False, work)
        if o["vertical"] != "none":
            burn(vplain, caption_lines(lines, 22), vert, o, True, work)
        (out / "captions.srt").write_text(srt(caption_lines(lines, 42)), encoding="utf-8")
    else:
        shutil.move(str(plain), main)
        if o["vertical"] != "none":
            shutil.move(str(vplain), vert)
    if o["stills"]:
        stills(picked, out / "stills")
    shutil.rmtree(work, ignore_errors=True)
    lv = o.get("_shot_audio") if o.get("_shot_audio") and len(o["_shot_audio"]) == len(picked) else [None] * len(picked)
    fx = o.get("_shot_fx") if o.get("_shot_fx") and len(o["_shot_fx"]) == len(picked) else [{}] * len(picked)
    done = {"shots": [{"clip": c.name, "in": round(a, 3), "length": round(d, 3), **({"speed": abs(sp)} if sp != 1 else {}),
                       **({"audio": lv[i]} if lv[i] is not None else {}), **fx[i]} for i, (c, a, d, sp) in enumerate(picked)],
            "length_s": round(total, 2), "size": f"{size[0]}x{size[1]}", "fps": fps,
            "encoder": o["encoder"], "beats": beats_from,
            "options": {k: v for k, v in o.items() if k not in ("segments",) and not k.startswith("_") and v != DEFAULTS.get(k)}}
    (out / "done.json").write_text(json.dumps(done, indent=2, default=str), encoding="utf-8")
    print(f"   {len(picked)} shots -> {main} ({total:.1f}s)")


def main():
    ap = argparse.ArgumentParser(description="Raw clips to a finished edit; see the module docstring.")
    ap.add_argument("job", nargs="?", help="the job's name, as in Footage/<job>")
    ap.add_argument("--all", action="store_true", help="every job in Footage with no finished edit yet")
    ap.add_argument("--root", default=ROOT, help=f"the video folder holding Footage, Stabilised and Edits (default {ROOT}, or env VIDEO_ROOT)")
    st = ap.add_mutually_exclusive_group()
    st.add_argument("--no-stabilise", action="store_true", help="use the raw clips as they are")
    st.add_argument("--skip-gyroflow", action="store_true", help="the clips are already in Stabilised/<job>")
    ap.add_argument("--preset", default=PRESET,
                    help="Gyroflow preset name in gyroflow-presets/ or a .gyroflow path (default: Gyroflow's own settings)")
    ap.add_argument("--trim", nargs=2, type=float, metavar=("START", "END"))
    ap.add_argument("--min-clip", type=float)
    ap.add_argument("--transition", type=float, help="crossfade seconds; 0 = straight cuts")
    ap.add_argument("--fade", type=float)
    ap.add_argument("--fade-out", type=float, help="a different fade at the end")
    ap.add_argument("--end-hold", type=float, help="seconds of black at the end, with the music playing on")
    ap.add_argument("--size", help="output size, like 1920x1080")
    ap.add_argument("--fps", type=int)
    ap.add_argument("--lut", help="a .cube colour LUT")
    ap.add_argument("--clip-audio", type=float, help="the clips' own sound: 1 as recorded, 0 off")
    ap.add_argument("--music")
    ap.add_argument("--music-start", type=float)
    ap.add_argument("--music-volume", type=float)
    ap.add_argument("--beats", help="a beat grid JSON")
    ap.add_argument("--cut-to-beat", action="store_true", default=None)
    ap.add_argument("--beat-every", type=int)
    ap.add_argument("--voiceover")
    ap.add_argument("--voiceover-start", type=float)
    ap.add_argument("--captions", help="voiceover, clips, or an .srt file")
    ap.add_argument("--language")
    ap.add_argument("--whisper-model")
    ap.add_argument("--loudness", type=float, help="LUFS target (default -14)")
    ap.add_argument("--vertical", choices=["centre", "follow", "keys", "none"])
    ap.add_argument("--encoder", choices=["auto", "nvenc", "x264"])
    ap.add_argument("--crf", type=int)
    ap.add_argument("--no-stills", dest="stills", action="store_false", default=None)
    a = ap.parse_args()
    cli = {k: v for k, v in vars(a).items() if k in DEFAULTS}
    if a.trim:
        cli["trim"] = list(a.trim)
    root = Path(a.root)
    stab_mode = "none" if a.no_stabilise else "already" if a.skip_gyroflow else "gyroflow"
    preset = preset_path(a.preset) if stab_mode == "gyroflow" else None
    if a.all:
        for job in sorted((root / "Footage").iterdir()):
            if (job / "raw").is_dir() and not (root / "Edits" / job.name / "done.json").exists():
                process(root, job.name, cli, stab_mode, preset)
    elif a.job:
        process(root, Path(a.job).name, cli, stab_mode, preset)
    else:
        ap.error("give a job name, or --all")


if __name__ == "__main__":
    main()
