#!/usr/bin/env python3
"""Let an agent watch a video by reading images and text.

An agent can't play a video, so this turns one into pictures and text any agent can read.
For one video file it writes, into one folder:

    sheet.jpg          a contact sheet: a grid of frames across the whole clip, each stamped
                       with its time (sheet-1.jpg, sheet-2.jpg... for long videos)
    scenes/            one frame just after each scene change, named by its time
    at/                frames at times you ask for (--at)
    transcript.txt     what is said, with times (and transcript.srt), if Whisper is installed
    index.json         the facts, the scene changes, motion and loudness per second, the transcript
    index.md           all of that in one page: read this first, then look at the images

Usage:
    python3 skills/watch-video/watch_video.py clip.mp4                    # -> clip.watch/ beside it
    python3 skills/watch-video/watch_video.py clip.mp4 -o out/ --grid 6x4
    python3 skills/watch-video/watch_video.py clip.mp4 --range 40 55      # a denser look at one part
    python3 skills/watch-video/watch_video.py clip.mp4 --at 12.5 13 13.5  # single frames
    python3 skills/watch-video/watch_video.py clip.mp4 --no-transcript

Needs ffmpeg and ffprobe on PATH and nothing else from outside Python's standard library.
Transcripts need faster-whisper (pip install faster-whisper) or openai-whisper; without
either, everything else is still written. Both run on the CPU, or on an NVIDIA GPU when
one is set up.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FONT_FILES = [  # first one that exists stamps the times; otherwise ffmpeg's own font lookup
    "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
MOTION_FPS = 5        # frames a second sampled for motion and scene changes
MIN_SCENE_GAP = 0.5   # seconds; scene changes closer than this count once


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"{Path(str(cmd[0])).name} failed: {r.stderr.strip()[-400:]}")
    return r.stdout


def probe(path):
    d = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,width,height,r_frame_rate:format=duration,size",
                        "-of", "json", path]))
    video = next((s for s in d["streams"] if s.get("codec_type") == "video"), None)
    if not video:
        sys.exit(f"{path} has no video stream.")
    num, den = video.get("r_frame_rate", "0/1").split("/")
    return {"duration": float(d["format"].get("duration", 0)),
            "width": video.get("width"), "height": video.get("height"),
            "fps": round(float(num) / float(den), 3) if float(den) else None,
            "has_audio": any(s.get("codec_type") == "audio" for s in d["streams"]),
            "size_mb": round(int(d["format"].get("size", 0)) / 1e6, 1)}


def stamp(t):
    m, s = divmod(t, 60)
    return f"{int(m)}m{s:04.1f}s"


def clock(t):
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:04.1f}"


def font_option():
    for f in FONT_FILES:
        if os.path.isfile(f):
            return "fontfile='" + f.replace("\\", "/").replace(":", "\\:") + "':"
    return ""


def grab(video, t, out, width, label=True):
    """One frame at time t, scaled to width, with its time stamped in the corner."""
    vf = f"scale={width}:-2"
    if label:
        vf += (f",drawtext={font_option()}text='{clock(t).replace(':', chr(92) + ':')}':"
               "x=8:y=8:fontsize=h/12:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=6")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", video,
           "-frames:v", "1", "-vf", vf, "-q:v", "3", out]
    try:
        run(cmd)
    except RuntimeError:
        if not label:
            raise
        grab(video, t, out, width, label=False)  # no usable font: frame without the stamp


def contact_sheets(video, start, end, cols, rows, width, out_dir, sheets):
    """Grids of evenly spaced frames from start to end; returns [(file, [times])]."""
    per = cols * rows
    span = (end - start) / sheets
    made = []
    with tempfile.TemporaryDirectory() as tmp:
        for k in range(sheets):
            a = start + k * span
            times = [a + (i + 0.5) * span / per for i in range(per)]
            for i, t in enumerate(times):
                grab(video, t, Path(tmp) / f"f{k:02d}_{i:03d}.jpg", max(160, width // cols))
            name = "sheet.jpg" if sheets == 1 else f"sheet-{k + 1}.jpg"
            run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "1", "-i",
                 Path(tmp) / f"f{k:02d}_%03d.jpg", "-vf",
                 f"tile={cols}x{rows}:padding=4:margin=4:color=black", "-frames:v", "1",
                 "-q:v", "3", out_dir / name])
            made.append((name, [round(t, 2) for t in times]))
    return made


def motion_and_cuts(video, start, end, work):
    """Scene-change scores at MOTION_FPS: returns [(time, score)]. Busy frames score higher."""
    run(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", video,
         "-vf", f"fps={MOTION_FPS},scale=160:-2,select='gte(scene,0)',"
                "metadata=print:key=lavfi.scene_score:file=scores.txt",
         "-an", "-f", "null", "-"], cwd=work)
    out, t = [], None
    for line in open(Path(work) / "scores.txt", encoding="utf-8"):
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1)) + start
        elif line.startswith("lavfi.scene_score=") and t is not None:
            out.append((t, float(line.split("=")[1])))
    return out


def loudness(video, start, end, work):
    """Momentary loudness (LUFS) every 100 ms: returns [(time, lufs)]."""
    run(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", video,
         "-vn", "-af", "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M:file=loud.txt",
         "-f", "null", "-"], cwd=work)
    out, t = [], None
    for line in open(Path(work) / "loud.txt", encoding="utf-8"):
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1)) + start
        elif line.startswith("lavfi.r128.M=") and t is not None:
            v = float(line.split("=")[1])
            out.append((t, v if v > -120 else -120.0))
    return out


def pick_cuts(scores, threshold, limit):
    cuts = []
    for t, s in scores:
        if s < threshold:
            continue
        if cuts and t - cuts[-1][0] < MIN_SCENE_GAP:
            if s > cuts[-1][1]:
                cuts[-1] = (t, s)
            continue
        cuts.append((t, s))
    if len(cuts) > limit:  # keep the strongest, back in time order
        cuts = sorted(sorted(cuts, key=lambda c: -c[1])[:limit])
    return cuts


def audio_16k(video):
    """The soundtrack as 16 kHz mono float32 samples, decoded by ffmpeg (Whisper's input)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vn", "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


CUDA_DLL_DIRS = []  # kept, since a directory added on Windows goes when its handle is closed


def find_cuda_libraries():
    """On Windows, let faster-whisper find NVIDIA's cuBLAS and cuDNN from their pip packages.

    CTranslate2 (faster-whisper's engine) loads cublas64_12.dll and cuDNN's DLLs by name only
    once the GPU starts work, so they must be on the PATH. pip puts them in
    site-packages/nvidia/<library>/bin, which isn't, and without them a GPU run dies with
    "Library cublas64_12.dll is not found or cannot be loaded" (a Windows PC, 6 Nov 2026).
    Install them beside faster-whisper with: pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
    """
    if os.name != "nt":
        return
    import glob
    import site
    import sysconfig
    roots = {sysconfig.get_paths()["purelib"], sysconfig.get_paths()["platlib"], *site.getsitepackages()}
    for d in sorted({d for r in roots for d in glob.glob(os.path.join(r, "nvidia", "*", "bin"))}):
        if d not in os.environ.get("PATH", "").split(os.pathsep):
            os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
            CUDA_DLL_DIRS.append(os.add_dll_directory(d))


def transcribe(video, model_name, language):
    """[(start, end, text)] from faster-whisper or openai-whisper, or None if neither is installed."""
    find_cuda_libraries()
    try:
        import ctranslate2
        from faster_whisper import WhisperModel
        gpu = ctranslate2.get_cuda_device_count() > 0
        log(f"Transcribing with faster-whisper ({model_name}, {'GPU' if gpu else 'CPU'})...")
        model = WhisperModel(model_name, device="cuda" if gpu else "cpu",
                             compute_type="float16" if gpu else "int8")
        segs, _ = model.transcribe(audio_16k(video), language=language, vad_filter=True)
        return [(s.start, s.end, s.text.strip()) for s in segs]
    except ImportError:
        pass
    try:
        import whisper
        log(f"Transcribing with openai-whisper ({model_name})...")
        r = whisper.load_model(model_name).transcribe(audio_16k(video), language=language)
        return [(s["start"], s["end"], s["text"].strip()) for s in r["segments"]]
    except ImportError:
        log("No transcript: install faster-whisper (pip install faster-whisper) for one.")
        return None


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def per_bucket(samples, start, end, size, how):
    n = max(1, math.ceil((end - start) / size))
    buckets = [[] for _ in range(n)]
    for t, v in samples:
        i = int((t - start) // size)
        if 0 <= i < n:
            buckets[i].append(v)
    return [how(b) if b else None for b in buckets]


def write_index(out_dir, video, facts, start, end, sheets, cuts, scores, loud, segments, at):
    size = max(1, math.ceil((end - start) / 60))  # at most about 60 rows
    cut_times = {t for t, _, _ in cuts}
    # Cuts are listed on their own, so they don't count as motion and don't flatten the scale.
    motion = per_bucket([(t, s) for t, s in scores if t not in cut_times], start, end, size,
                        lambda v: sum(v) / len(v))
    level = per_bucket(loud, start, end, size, max) if loud else []
    top = max([m for m in motion if m] or [1e-9])
    data = {"video": str(video), **facts, "range": [round(start, 2), round(end, 2)],
            "sheets": [{"file": f, "times": ts} for f, ts in sheets],
            "scenes": [{"time": round(t, 2), "score": round(s, 3), "file": f"scenes/{f}"} for t, s, f in cuts],
            "at": [{"time": t, "file": f"at/{f}"} for t, f in at],
            "per_second": {"bucket_s": size,
                           "motion": [round(m, 4) if m is not None else None for m in motion],
                           "loudness_lufs": [round(v, 1) if v is not None else None for v in level]},
            "transcript": [{"start": round(a, 2), "end": round(b, 2), "text": x} for a, b, x in segments or []]}
    (out_dir / "index.json").write_text(json.dumps(data, indent=1), encoding="utf-8")

    lines = [f"# Watching {Path(video).name}", "",
             f"- {facts['duration']:.1f} s, {facts['width']}x{facts['height']}, {facts['fps']} fps, "
             f"{facts['size_mb']} MB, {'with' if facts['has_audio'] else 'no'} sound.",
             f"- Looked at {clock(start)} to {clock(end)}."]
    for f, ts in sheets:
        lines.append(f"- Contact sheet `{f}`: {len(ts)} frames, {clock(ts[0])} to {clock(ts[-1])}, "
                     "left to right, top to bottom, each stamped with its time.")
    if cuts:
        lines.append(f"- {len(cuts)} scene changes, a frame just after each in `scenes/`.")
    if at:
        lines.append(f"- Frames you asked for in `at/`: {', '.join(clock(t) for t, _ in at)}.")
    if segments is None:
        lines.append("- No transcript (Whisper isn't installed, or it was turned off).")
    elif not segments and facts["has_audio"]:
        lines.append("- Transcript: nothing said.")
    elif segments:
        lines.append(f"- Transcript in `transcript.txt` and `transcript.srt`, {len(segments)} lines.")
    lines += ["", f"## Timeline, {size} s a row",
              "Motion is how much the picture changes from frame to frame, scaled to the busiest row "
              "(cuts are in their own column). Loudness is the loudest moment in the row, in LUFS "
              "(about -14 is loud music or speech, -60 is near silence).", "",
              "| Time | Motion | Loudness | Scene change | Said |", "|---|---|---|---|---|"]
    for i, m in enumerate(motion):
        a = start + i * size
        bar = "#" * round(10 * (m or 0) / top)
        lv = "" if i >= len(level) or level[i] is None else "silent" if level[i] < -70 else f"{level[i]:.0f}"
        cut = ", ".join(clock(t) for t, _, _ in cuts if a <= t < a + size)
        said = " ".join(x for s, _, x in segments or [] if a <= s < a + size)
        lines.append(f"| {clock(a)} | {bar} | {lv} | {cut} | {said} |")
    (out_dir / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    ap.add_argument("-o", "--out", help="output folder (default: <video name>.watch beside the video)")
    ap.add_argument("--grid", default="4x4", help="contact sheet columns x rows (default 4x4)")
    ap.add_argument("--width", type=int, default=1600, help="contact sheet width in pixels (default 1600)")
    ap.add_argument("--sheets", type=int, help="how many sheets (default: one per 5 minutes)")
    ap.add_argument("--range", nargs=2, type=float, metavar=("START", "END"), help="look at this part only, in seconds")
    ap.add_argument("--at", nargs="+", type=float, default=[], help="also grab frames at these times, in seconds")
    ap.add_argument("--scene", type=float, default=0.3, help="scene-change threshold, 0 to 1 (default 0.3)")
    ap.add_argument("--max-scenes", type=int, default=24)
    ap.add_argument("--no-transcript", action="store_true")
    ap.add_argument("--model", default="small", help="Whisper model: tiny, base, small, medium, large-v3 (default small)")
    ap.add_argument("--language", help="spoken language code, such as en (default: Whisper guesses)")
    a = ap.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} isn't on PATH.")
    video = Path(a.video).resolve()
    if not video.is_file():
        sys.exit(f"No file at {video}.")
    facts = probe(video)
    start, end = (a.range if a.range else (0.0, facts["duration"]))
    end = min(end, facts["duration"])
    if end <= start:
        sys.exit("The range is empty.")
    cols, rows = (int(x) for x in a.grid.lower().split("x"))
    out_dir = Path(a.out) if a.out else video.with_name(video.stem + ".watch")
    out_dir.mkdir(parents=True, exist_ok=True)

    log(f"Contact sheet of {clock(start)} to {clock(end)}...")
    sheets = contact_sheets(video, start, end, cols, rows, a.width, out_dir,
                            a.sheets or max(1, math.ceil((end - start) / 300)))
    with tempfile.TemporaryDirectory() as work:
        log("Motion and scene changes...")
        scores = motion_and_cuts(video, start, end, work)
        loud = loudness(video, start, end, work) if facts["has_audio"] else []
    cuts = []
    if (out_dir / "scenes").is_dir():
        shutil.rmtree(out_dir / "scenes")
    picked = pick_cuts(scores, a.scene, a.max_scenes)
    if picked:
        (out_dir / "scenes").mkdir()
    for i, (t, s) in enumerate(picked, 1):
        name = f"scene-{i:02d}-{stamp(t)}.jpg"
        grab(video, min(t + 0.05, end - 0.05), out_dir / "scenes" / name, 960)
        cuts.append((t, s, name))
    at = []
    if a.at:
        (out_dir / "at").mkdir(exist_ok=True)
        for t in a.at:
            name = f"at-{stamp(t)}.jpg"
            grab(video, t, out_dir / "at" / name, facts["width"] or 1280)
            at.append((t, name))
    segments = None
    if facts["has_audio"] and not a.no_transcript:
        segments = transcribe(video, a.model, a.language)
        if segments is not None:
            segments = [(s, e, x) for s, e, x in segments if e >= start and s <= end]
            (out_dir / "transcript.txt").write_text(
                "".join(f"[{clock(s)}] {x}\n" for s, _, x in segments), encoding="utf-8")
            (out_dir / "transcript.srt").write_text(
                "".join(f"{i}\n{srt_time(s)} --> {srt_time(e)}\n{x}\n\n"
                        for i, (s, e, x) in enumerate(segments, 1)), encoding="utf-8")
    elif not facts["has_audio"]:
        segments = []
    write_index(out_dir, video, facts, start, end, sheets, cuts, scores, loud, segments, at)
    print(out_dir / "index.md")


if __name__ == "__main__":
    main()
