#!/usr/bin/env python3
"""Measure a film's camera moves shot by shot: exact cuts, dense frame grids and a motion curve.

For studying a reference film's camera (camera-study.md): a frame every second or two shows
what's in a shot, not how the camera moves; that takes a frame every quarter second or closer.
watch_video.py finds scenes every 0.2 s; this works on every frame.

    words   Whisper's word times for the whole film -> words.json (needs faster-whisper)
    cuts    every frame's change from the one before -> frames.csv, shots.csv (frame-exact cuts, each
            called a hard cut, a cut through black or soft: a dissolve, flash or quick move),
            and labelled contact sheets of every shot (first, middle and last frame), to pick from
    dense   for each picked shot, a folder that stands alone: frame grids (24 frames a sheet, each
            stamped with its time) every 0.1 s (grid-01s-NN.jpg), every frame of its first and
            last second (grid-start-NN.jpg, grid-end-NN.jpg), every frame of a quick or short
            shot (grid-frames-NN.jpg); the camera's motion between frames measured from the
            footage (motion.csv, motion.png); and shot.json (times, the words over it with word
            times, the grids and what each covers, a summary of the motion per axis)

Usage:
    python3 camera_motion.py words film.mp4 -o work/words.json
    python3 camera_motion.py cuts film.mp4 -o work/
    python3 camera_motion.py dense film.mp4 --shots picks.csv -o out/ [--words words.json]

picks.csv has a header and at least: shot,start,end (seconds); other columns (the cut in and
out, say) are copied into each shot's shot.json, so a shot's folder stands alone. Needs OpenCV and numpy (pip install opencv-python-headless numpy); the plot needs
matplotlib, and is skipped without it.

How the motion is measured: corner features are tracked from each frame to the next (Lucas-
Kanade optical flow) and a similarity transform (shift, scale, rotation) is fitted with RANSAC.
The camera's pan is the image's shift the other way, in frame widths; its tilt the same in frame
heights (positive = up); zoom is the scale change (positive = the picture grows: a push in or a
zoom in); roll is the rotation in degrees. "parallax" is how badly one flat transform explains
the points (residual over flow): near 0 for a pan, tilt or lens zoom, which move everything
together; higher when the camera itself travels (a push, truck, orbit or crane), where near
things slide past far ones. Moving figures in the set raise it too, and the inlier share
drops, so read it with the frames.
"""
import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

import cv2
import numpy as np

W_ANALYSE = 640       # width frames are measured at
THUMB_W = 400         # width of a grid tile
GRID_COLS = 4
GRID_ROWS = 6         # tiles per grid sheet = cols x rows (24, so each stays readable)


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def clock(t):
    m, s = divmod(max(t, 0), 60)
    return f"{int(m)}:{s:04.1f}"


def open_video(path):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        sys.exit(f"can't open {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    return cap, fps, n


# ---------------------------------------------------------------- cuts

def cmd_cuts(a):
    cap, fps, n = open_video(a.video)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    prev_small = prev_hist = None
    rows = []
    thumbs = {}
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        small = cv2.resize(fr, (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32)
        hsv = cv2.cvtColor(cv2.resize(fr, (160, 90)), cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 4, 4], [0, 180, 0, 256, 0, 256])
        cv2.normalize(hist, hist)
        if prev_small is None:
            diff, hd = 0.0, 0.0
        else:
            diff = float(np.mean(np.abs(small - prev_small))) / 255.0
            hd = 1.0 - float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL))
        rows.append((i, i / fps, diff, hd, float(small.mean()) / 255.0))
        thumbs[i] = cv2.resize(fr, (THUMB_W, int(THUMB_W * fr.shape[0] / fr.shape[1])), interpolation=cv2.INTER_AREA)
        prev_small, prev_hist = small, hist
        i += 1
        if i % 5000 == 0:
            log(f"  {i} frames")
    cap.release()
    diffs = np.array([r[2] for r in rows]); hds = np.array([r[3] for r in rows])
    # a cut: a spike well above the local level, in pixels and colour together
    cuts = [0]
    for k in range(1, len(rows)):
        lo, hi = max(1, k - 12), min(len(rows), k + 13)
        local = np.median(np.r_[diffs[lo:k], diffs[k + 1:hi]]) if hi - lo > 2 else 0
        score = diffs[k] - local
        if (score > a.threshold and diffs[k] > 2.5 * local + 0.01) or (hds[k] > 0.5 and score > a.threshold / 2):
            if k - cuts[-1] >= a.min_frames:
                cuts.append(k)
    with open(out / "frames.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["frame", "t", "pixel_diff", "hist_diff", "luma"])
        for r in rows:
            w.writerow([r[0], f"{r[1]:.3f}", f"{r[2]:.4f}", f"{r[3]:.4f}", f"{r[4]:.3f}"])
    luma = np.array([r[4] for r in rows])

    def kind(k):
        """How the cut at frame k happens: hard, through black, or soft (a dissolve or blur)."""
        if k <= 0 or k >= len(rows):
            return "start" if k <= 0 else "end"
        if min(luma[max(0, k - 3):k + 3]) < 0.04:
            return "through black"
        around = np.r_[diffs[max(1, k - 4):k], diffs[k + 1:k + 5]]
        if len(around) and np.median(around) > 0.4 * diffs[k]:
            return "soft (dissolve, flash or fast move): check the frames"
        return "hard cut"
    shots = []
    for j, s in enumerate(cuts):
        e = cuts[j + 1] if j + 1 < len(cuts) else len(rows)
        shots.append((j + 1, s, e - 1, s / fps, e / fps))
    with open(out / "shots.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["cand", "first_frame", "last_frame", "start", "end", "length", "cut_in", "cut_out"])
        for c, fa, fb, s, e in shots:
            w.writerow([c, fa, fb, f"{s:.3f}", f"{e:.3f}", f"{e - s:.3f}", kind(fa), kind(fb + 1)])
    # labelled sheets: one row per shot, its first, middle and last frame
    per = a.per_sheet
    for p in range(0, len(shots), per):
        tiles = []
        for c, fa, fb, s, e in shots[p:p + per]:
            row = []
            for k in (fa, (fa + fb) // 2, fb):  # noqa
                im = thumbs[k].copy()
                label = f"#{c} {clock(s)}-{clock(e)} ({e - s:.1f}s)" if k == fa else clock(k / fps)
                stamp(im, label)
                row.append(im)
            tiles.append(np.hstack(row))
        sheet = np.vstack(tiles)
        cv2.imwrite(str(out / f"cands-{p // per + 1:02d}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
    log(f"{len(rows)} frames at {fps:.3f} fps, {len(shots)} shots -> {out}")


def stamp(im, text, scale=0.5):
    cv2.putText(im, text, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(im, text, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), 1, cv2.LINE_AA)


# ---------------------------------------------------------------- words

def cmd_words(a):
    """Whisper's word times for the whole film -> words.json ([{start, end, word}])."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from watch_video import audio_16k, find_cuda_libraries
    find_cuda_libraries()
    import ctranslate2
    from faster_whisper import WhisperModel
    gpu = ctranslate2.get_cuda_device_count() > 0
    log(f"Word times with faster-whisper ({a.model}, {'GPU' if gpu else 'CPU'})...")
    model = WhisperModel(a.model, device="cuda" if gpu else "cpu", compute_type="float16" if gpu else "int8")
    segs, _ = model.transcribe(audio_16k(a.video), language=a.language, vad_filter=True, word_timestamps=True)
    words = [dict(start=round(w.start, 3), end=round(w.end, 3), word=w.word) for sg in segs for w in (sg.words or [])]
    Path(a.out).write_text(json.dumps(words, indent=0), encoding="utf-8")
    log(f"{len(words)} words -> {a.out}")


# ---------------------------------------------------------------- dense

def read_shot(cap, fps, f0, f1):
    cap.set(cv2.CAP_PROP_POS_FRAMES, f0)
    frames = []
    for k in range(f0, f1 + 1):
        ok, fr = cap.read()
        if not ok:
            break
        frames.append((k, fr))
    return frames


def measure(frames, fps):
    rows = []
    prev = None
    for k, fr in frames:
        h, w = fr.shape[:2]
        g = cv2.cvtColor(cv2.resize(fr, (W_ANALYSE, int(W_ANALYSE * h / w))), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            rows.append(step(prev, g, k, fps))
        prev = g
    for r in rows:   # unreliable steps count as no move, so totals and speeds aren't thrown by them
        if not r["ok"]:
            r.update(pan=0.0, tilt=0.0, zoom=0.0, roll=0.0)
    return rows


def step(a, b, k, fps):
    H, W = a.shape
    row = dict(frame=k, t=k / fps, pan=0.0, tilt=0.0, zoom=0.0, roll=0.0, flow=0.0,
               residual=0.0, parallax=0.0, inliers=0.0, points=0, ok=0)
    p0 = cv2.goodFeaturesToTrack(a, maxCorners=400, qualityLevel=0.01, minDistance=8, blockSize=7)
    if p0 is None or len(p0) < 12:
        return row
    p1, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None, winSize=(21, 21), maxLevel=3)
    # keep points tracked both ways
    p0r, st2, _ = cv2.calcOpticalFlowPyrLK(b, a, p1, None, winSize=(21, 21), maxLevel=3)
    good = (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm((p0 - p0r).reshape(-1, 2), axis=1) < 1.0)
    q0, q1 = p0.reshape(-1, 2)[good], p1.reshape(-1, 2)[good]
    row["points"] = int(len(q0))
    if len(q0) < 12:
        return row
    # fit about the frame's centre, so scale and rotation don't leak into the shift
    c = np.array([W / 2, H / 2], np.float32)
    M, inl = cv2.estimateAffinePartial2D(q0 - c, q1 - c, method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if M is None:
        return row
    s = math.hypot(M[0, 0], M[1, 0]); ang = math.degrees(math.atan2(M[1, 0], M[0, 0]))
    tx, ty = M[0, 2], M[1, 2]
    pred = (q0 - c) @ M[:, :2].T + M[:, 2]
    res = np.linalg.norm(pred - (q1 - c), axis=1)
    flow = np.linalg.norm(q1 - q0, axis=1)
    row.update(pan=-tx / W, tilt=ty / H, zoom=s - 1.0, roll=ang,
               flow=float(np.median(flow)) / W, residual=float(np.median(res)) / W,
               inliers=float(inl.mean()) if inl is not None else 0.0, ok=1)
    # not believable: few points fit, or a jump no camera makes in one frame (motion blur, a dissolve, a flash)
    if row["inliers"] < 0.35 or len(q0) < 25 or abs(s - 1) > 0.08 or abs(ang) > 3:
        row["ok"] = 0
    # parallax: spread of the residual against how much is moving (only when something moves)
    moving = float(np.median(flow))
    row["parallax"] = float(np.percentile(res, 75) / (moving + 0.5)) if moving > 0.3 else 0.0
    return row


def smooth(x, n=3):
    if len(x) < n:
        return np.asarray(x, float)
    k = np.ones(n) / n
    return np.convolve(np.pad(np.asarray(x, float), (n // 2, n // 2), mode="edge"), k, mode="valid")


def summarise(rows, fps, length):
    """Per axis: total, mean and peak speed (and when), at rest at the start and end; notes."""
    if not rows:
        return {"note": "no frames measured"}
    t = np.array([r["t"] for r in rows]); t = t - t[0] + 1 / fps
    ok = np.array([r["ok"] for r in rows]); inl = np.array([r["inliers"] for r in rows])
    par = np.array([r["parallax"] for r in rows])
    axes = {}
    n = len(rows); edge = max(1, int(round(0.2 * fps)))       # the first and last 0.2 s
    rest_level = {"pan": 0.01, "tilt": 0.01, "zoom": 0.01, "roll": 0.3}   # a second, below = at rest
    units = {"pan": "frame widths (+ = camera pans or trucks right)",
             "tilt": "frame heights (+ = camera tilts or cranes up)",
             "zoom": "scale factor over the shot (>1 = picture grows: push or zoom in)",
             "roll": "degrees (+ = picture turns clockwise)"}
    for ax in ("pan", "tilt", "zoom", "roll"):
        v = np.array([r[ax] for r in rows]) * fps              # per second
        sv = smooth(v, 5)
        k = int(np.argmax(np.abs(sv)))
        total = float(np.prod(1 + np.array([r["zoom"] for r in rows]))) if ax == "zoom" else float(sum(r[ax] for r in rows))
        axes[ax] = dict(
            unit=units[ax],
            total=round(total, 4),
            mean_speed_per_s=round(float(np.mean(v)), 4),
            peak_speed_per_s=round(float(sv[k]), 4),
            peak_at_s=round(float(t[k]), 2),
            at_rest_start=bool(np.mean(np.abs(v[:edge])) < rest_level[ax]),
            at_rest_end=bool(np.mean(np.abs(v[-edge:])) < rest_level[ax]),
        )
    spd = smooth(np.hypot([r["pan"] for r in rows], [r["tilt"] for r in rows]) * fps
                 + np.abs([r["zoom"] for r in rows]) * fps, 5)
    third = max(1, n // 5)
    first, last = float(spd[:third].mean()), float(spd[-third:].mean())
    mid = float(spd[third:n - third].mean()) if n > 2 * third else float(spd.mean())
    notes = []
    share = float(ok.mean())
    if share < 0.8:
        notes.append(f"tracking failed on {100 * (1 - share):.0f}% of frame steps (too dark, too flat, a dissolve or fast blur): trust the frames over the numbers")
    bad = [float(x) for x, o in zip(t, ok) if not o]
    if bad:
        spans, a_ = [], bad[0]
        for x, y in zip(bad, bad[1:] + [None]):
            if y is None or y - x > 1.5 / fps:
                spans.append(f"{a_:.2f}-{x:.2f} s" if x > a_ else f"{a_:.2f} s"); a_ = y
        notes.append("not measured (counted as no move) at " + ", ".join(spans[:8]) + (" ..." if len(spans) > 8 else "")
                     + " into the shot: blur, a transition, or too little to track there")
    mi = float(inl[ok == 1].mean()) if ok.any() else 0.0
    if ok.any() and mi < 0.6:
        notes.append(f"only {100 * mi:.0f}% of tracked points fit one camera move: big parallax (the camera travels) or things moving in the set")
    mp = float(np.median(par[par > 0])) if (par > 0).any() else 0.0
    if mp > 0.35:
        notes.append(f"parallax hint {mp:.2f}: near and far move differently, so likely a real camera move (push, truck, orbit, crane), not a lens zoom or pan")
    return dict(
        dominant=dominant(axes["pan"]["total"], axes["tilt"]["total"], axes["zoom"]["total"], axes["roll"]["total"], length),
        axes=axes,
        combined_speed_per_s=dict(first_fifth=round(first, 4), middle=round(mid, 4), last_fifth=round(last, 4),
                                  eases_in=bool(mid > 0.004 and first < 0.6 * mid),
                                  eases_out=bool(mid > 0.004 and last < 0.6 * mid)),
        tracking=dict(measured_share=round(share, 2), mean_inlier_share=round(mi, 2), median_parallax_hint=round(mp, 3)),
        notes=notes,
    )


def dominant(pan, tilt, scale, roll, length):
    parts = []
    if abs(scale - 1) > 0.03:
        parts.append(("push/zoom in" if scale > 1 else "pull/zoom out", abs(scale - 1)))
    if abs(pan) > 0.04:
        parts.append(("pan/truck right" if pan > 0 else "pan/truck left", abs(pan)))
    if abs(tilt) > 0.04:
        parts.append(("tilt/crane up" if tilt > 0 else "tilt/crane down", abs(tilt)))
    if abs(roll) > 1.5:
        parts.append((f"roll {'clockwise' if roll > 0 else 'anticlockwise'}", abs(roll) / 30))
    if not parts:
        return "near locked (under 3% scale, 4% frame shift)"
    parts.sort(key=lambda p: -p[1])
    return ", ".join(p[0] for p in parts)


def plot(rows, fps, title, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    t = np.array([r["t"] for r in rows]); t = t - t[0] + 1 / fps
    pan = np.cumsum([r["pan"] for r in rows]); tilt = np.cumsum([r["tilt"] for r in rows])
    scale = np.cumprod([1 + r["zoom"] for r in rows]) - 1
    roll = np.cumsum([r["roll"] for r in rows])
    spd = smooth(np.hypot([r["pan"] for r in rows], [r["tilt"] for r in rows]) * fps, 3)
    zsp = smooth(np.array([r["zoom"] for r in rows]) * fps, 3)
    par = [r["parallax"] for r in rows]
    fig, ax = plt.subplots(3, 1, figsize=(6, 5.2), sharex=True)
    ax[0].plot(t, pan, label="pan (widths, + right)"); ax[0].plot(t, tilt, label="tilt (heights, + up)")
    ax[0].plot(t, scale, label="scale - 1 (+ in)"); ax[0].plot(t, roll / 100, label="roll / 100 (deg)", ls=":")
    ax[0].set_title(title, fontsize=9); ax[0].legend(fontsize=6, loc="best"); ax[0].set_ylabel("so far", fontsize=7)
    ax[1].plot(t, spd, label="pan+tilt speed (widths/s)"); ax[1].plot(t, zsp, label="zoom speed (/s)")
    ax[1].legend(fontsize=6); ax[1].set_ylabel("speed", fontsize=7)
    ax[2].plot(t, par, label="parallax hint", color="grey"); ax[2].plot(t, [r["inliers"] for r in rows], label="inlier share", color="green", lw=0.8)
    ax[2].legend(fontsize=6); ax[2].set_xlabel("seconds into shot", fontsize=7)
    for a_ in ax:
        a_.tick_params(labelsize=6); a_.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def grid(frames, fps, t0, path, note="", cols=GRID_COLS, rows_=GRID_ROWS):
    """frames: list of (frame index, image). Writes sheets of at most cols x rows tiles, each
    stamped with its film time and its time into the shot; returns what each sheet covers."""
    sheets = []
    per = cols * rows_
    n_sheets = max(1, math.ceil(len(frames) / per))
    size = math.ceil(len(frames) / n_sheets)          # even sheets: 26 frames -> 13 + 13, not 24 + 2
    for p in range(0, len(frames), size):
        chunk = frames[p:p + size]
        tiles = []
        for k, fr in chunk:
            im = cv2.resize(fr, (THUMB_W, int(THUMB_W * fr.shape[0] / fr.shape[1])), interpolation=cv2.INTER_AREA)
            stamp(im, f"{clock(k / fps)}  +{k / fps - t0:.2f}s", 0.55)
            tiles.append(im)
        h, w = tiles[0].shape[:2]
        while len(tiles) % cols:
            tiles.append(np.zeros((h, w, 3), np.uint8))
        sheet = np.vstack([np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)])
        part = p // size + 1
        name = path.parent / (path.stem + f"-{part:02d}" + path.suffix)
        bar = np.zeros((22, sheet.shape[1], 3), np.uint8)
        stamp(bar, f"{note}  (sheet {part}, left to right, top to bottom; film time, then time into shot)", 0.45)
        cv2.imwrite(str(name), np.vstack([bar, sheet]), [cv2.IMWRITE_JPEG_QUALITY, 84])
        sheets.append(dict(file=name.name, frames=len(chunk),
                           from_s=round(chunk[0][0] / fps, 3), to_s=round(chunk[-1][0] / fps, 3),
                           from_in_shot_s=round(chunk[0][0] / fps - t0, 3), to_in_shot_s=round(chunk[-1][0] / fps - t0, 3)))
    return sheets


def read_words(path):
    """A list of {start, end, word} (Whisper word times), or an .srt's segments as words-free lines."""
    if not path:
        return []
    if str(path).endswith(".json"):
        return json.loads(Path(path).read_text(encoding="utf-8"))
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    segs = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        tl = next((l for l in lines if "-->" in l), None)
        if not tl:
            continue
        a_, b_ = [x.strip() for x in tl.split("-->")]
        def sec(x):
            h, m, s_ = x.replace(",", ".").split(":")
            return int(h) * 3600 + int(m) * 60 + float(s_)
        segs.append(dict(start=sec(a_), end=sec(b_), word=" ".join(lines[lines.index(tl) + 1:]).strip()))
    return segs


def text_of(words):
    return re.sub(r"\s+", " ", "".join(w["word"] if w["word"].startswith(" ") else " " + w["word"] for w in words)).strip()


def cmd_dense(a):
    cap, fps, n = open_video(a.video)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    words = read_words(a.words)
    with open(a.shots, newline="") as f:
        picks = list(csv.DictReader(f))
    for p in picks:
        sid = int(p["shot"])
        s, e = float(p["start"]), float(p["end"])
        f0, f1 = int(round(s * fps)), int(round(e * fps)) - 1
        d = out / f"shot-{sid:03d}"; d.mkdir(exist_ok=True)
        frames = read_shot(cap, fps, f0, f1)
        if not frames:
            log(f"shot {sid}: no frames"); continue
        s = frames[0][0] / fps; e = (frames[-1][0] + 1) / fps
        rows = measure(frames, fps)
        summ = summarise(rows, fps, e - s)
        with open(d / "motion.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["frame", "t", "t_in_shot", "pan_widths", "tilt_heights", "zoom", "roll_deg",
                        "cum_pan", "cum_tilt", "cum_scale", "cum_roll", "flow_widths", "residual_widths",
                        "parallax", "inliers", "points", "ok"])
            cp = ct = cr = 0.0; cs = 1.0
            for r in rows:
                cp += r["pan"]; ct += r["tilt"]; cs *= 1 + r["zoom"]; cr += r["roll"]
                w.writerow([r["frame"], f"{r['t']:.3f}", f"{r['t'] - s:.3f}", f"{r['pan']:.5f}", f"{r['tilt']:.5f}",
                            f"{r['zoom']:.5f}", f"{r['roll']:.4f}", f"{cp:.4f}", f"{ct:.4f}", f"{cs:.4f}", f"{cr:.3f}",
                            f"{r['flow']:.5f}", f"{r['residual']:.5f}", f"{r['parallax']:.3f}",
                            f"{r['inliers']:.2f}", r["points"], r["ok"]])
        plot(rows, fps, f"shot {sid}  {clock(s)}-{clock(e)}  {summ.get('dominant', '')}", d / "motion.png")
        # every 0.1 s: the nearest frame to each tenth of a second
        want = sorted({min(len(frames) - 1, int(round(x * fps))) for x in np.arange(0, e - s - 0.5 / fps, 0.1)})
        g01 = grid([frames[i] for i in want], fps, s, d / "grid-01s.jpg", note=f"shot {sid}: a frame every 0.1 s")
        one = min(int(round(fps)), GRID_COLS * GRID_ROWS)   # about a second, one sheet
        if len(frames) > 2 * one:
            gends = (grid(frames[:one], fps, s, d / "grid-start.jpg", note=f"shot {sid}: every frame, first {one / fps:.2f} s")
                     + grid(frames[-one:], fps, s, d / "grid-end.jpg", note=f"shot {sid}: every frame, last {one / fps:.2f} s"))
        else:
            gends = []
        ax = summ.get("axes", {})
        peak = max([abs(ax.get(k, {}).get("peak_speed_per_s", 0)) for k in ("pan", "tilt", "zoom")] + [0])
        quick = peak > a.quick or (e - s) <= 2.5
        gfr = grid(frames, fps, s, d / "grid-frames.jpg", note=f"shot {sid}: every frame") if quick else []
        over = [w_ for w_ in words if w_["end"] > s and w_["start"] < e]
        before = [w_ for w_ in words if s - a.context <= w_["start"] and w_["end"] <= s]
        after = [w_ for w_ in words if e <= w_["start"] and w_["end"] <= e + a.context]
        extra = {k: v for k, v in p.items() if k not in ("shot", "start", "end")}
        info = dict(
            id=f"shot-{sid:03d}", shot=sid, start_s=round(s, 3), end_s=round(e, 3), length_s=round(e - s, 3),
            start_clock=clock(s), end_clock=clock(e), fps=round(fps, 3), frames=len(frames),
            words=text_of(over),
            word_times=[dict(word=w_["word"].strip(), start_s=round(w_["start"], 2), end_s=round(w_["end"], 2),
                             in_shot_s=round(w_["start"] - s, 2)) for w_ in over],
            words_before=text_of(before), words_after=text_of(after),
            **extra,
            grids=dict(every_0_1s=g01, every_frame_start_and_end=gends, every_frame=gfr),
            motion_files=dict(csv="motion.csv", plot="motion.png"),
            motion=summ,
        )
        (d / "shot.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
        log(f"shot {sid}: {clock(s)} {e - s:.1f}s {summ.get('dominant', '')}")
    cap.release()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cuts"); c.add_argument("video"); c.add_argument("-o", "--out", required=True)
    c.add_argument("--threshold", type=float, default=0.06, help="pixel-change spike that counts as a cut (0-1)")
    c.add_argument("--min-frames", type=int, default=4, help="shortest shot, in frames")
    c.add_argument("--per-sheet", type=int, default=12, help="shots per labelled sheet")
    d = sub.add_parser("dense"); d.add_argument("video"); d.add_argument("--shots", required=True)
    d.add_argument("-o", "--out", required=True)
    d.add_argument("--words", help="words.json (Whisper word times: start, end, word) or a transcript .srt")
    d.add_argument("--context", type=float, default=6.0, help="seconds of words before and after to include")
    d.add_argument("--quick", type=float, default=0.25, help="pan/tilt or zoom speed a second above which every frame is gridded")
    wd = sub.add_parser("words"); wd.add_argument("video"); wd.add_argument("-o", "--out", required=True)
    wd.add_argument("--model", default="small"); wd.add_argument("--language", help="such as en (default: Whisper guesses)")
    a = ap.parse_args()
    {"cuts": cmd_cuts, "dense": cmd_dense, "words": cmd_words}[a.cmd](a)


if __name__ == "__main__":
    main()
