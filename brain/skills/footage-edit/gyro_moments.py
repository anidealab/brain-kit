#!/usr/bin/env python3
"""Find the moments in a clip from the camera's own motion data: landings, airtime, spins and swings.

Action cameras and drones write their gyro into the file (DJI's Osmo Action and Avata, GoPro,
Insta360, Sony), which shows moments that frames and sound alone miss. Tested on a DJI Osmo Action
5 Pro snowboard run (it writes orientation 1,000 times a second and no accelerometer):
  - a landing is a sharp spike in the camera's vibration (the angular rate's 20-200 Hz part),
    within about 30 ms of the board-scrape sound;
  - airtime is quiet between the take-off's pop and the landing's spike, but a smooth glide is quiet
    too, so check a candidate on a --range sheet (watch-video) or in the sound;
  - a spin is about 350 degrees of turning in 2.5 s; a 180 doesn't show on a head or chest camera,
    because the rider keeps facing downhill.
With an accelerometer (GoPro, Insta360), airtime is also near-weightless, which is surer.

Swings (--swings): every quick look or turn of the camera left or right, and up or down where that's
clear, for timing a swing of the view to a moment in the music (now and then, not on every one). Each
swing has its start, peak and end, which way the view sweeps, its angle, its peak rate, how sharp it is
(a whip or a slow pan), and whether it looks like a head look or the whole body turning (a carve turns
for longer and rolls the horizon).
  - Turning is measured about the rider's up axis (the main axis riding turns about; a head camera
    tilts, so it isn't the camera's own); the camera's axes in DJI's quaternions are x right, y up and
    z back out of the lens. Checked against the picture on the test run: a right turn turns right, a
    left swing turns left, and the picture slides the matching way.
  - A view sweeping right to left (the head turning left) slides the scene left to right across the
    frame. --picture measures that slide in the video itself (phase correlation of small grey frames)
    and checks every swing against it; if the picture says the gyro's sign is the other way round
    (another camera), it flips it and says so.

Reads the file with telemetry-parser (Gyroflow's, MIT or Apache 2.0: pip install telemetry-parser),
or a .npz of quaternions (columns t ms, w, x, y, z) saved earlier. Needs numpy and scipy, and FFmpeg
for --match and --picture.

Usage:
  python gyro_moments.py ORIGINAL.MP4                        # times in the original's own seconds
  python gyro_moments.py ORIGINAL.MP4 --match STABILISED.mp4 # times in a trimmed copy (matched on the sound)
  python gyro_moments.py ORIGINAL.MP4 --offset 25.64 --range 490 680
  python gyro_moments.py quat.npz -o swings --swings --picture ORIGINAL.MP4 --picture-range 546 700 --also "jump=330"
Writes <clip>.gyro/ beside the clip (or -o): moments.md (read first), moments.json, and motion.npz.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import butter, find_peaks, sosfiltfilt

RATE = 1000  # Hz the motion is resampled to
# the camera's own up and lens direction, in the frame the gyro is read in (DJI quaternions: x right,
# y up, z back), checked against the picture on an Osmo Action 5 Pro
CAM_UP, CAM_FORWARD = np.array([0.0, 1.0, 0.0]), np.array([0.0, 0.0, -1.0])


def load(path):
    """(t seconds, angular rate deg/s in the camera's frame, accel in g or None)."""
    if str(path).endswith(".npz"):
        return from_quats(np.load(path)["q"])
    import telemetry_parser
    tp = telemetry_parser.Parser(str(path))
    print(f"  {tp.camera} {tp.model}")
    imu = [d for d in tp.normalized_imu() if d.get("gyro")]
    if imu:
        t = np.array([d["timestamp_ms"] for d in imu]) / 1000
        g = np.array([d["gyro"] for d in imu], float)
        a = np.array([d.get("accl") or [np.nan] * 3 for d in imu], float)
        if np.isnan(a).all():
            a = None
        else:
            a /= 9.81 if np.nanmedian(np.linalg.norm(a, axis=1)) > 4 else 1.0
        return resample(t, g, a)
    qs = [(q["t"], q["v"]["w"], q["v"]["x"], q["v"]["y"], q["v"]["z"])
          for e in tp.telemetry() for q in e.get("Quaternion", {}).get("Data", [])]
    if not qs:
        sys.exit("No gyro or orientation data in this file.")
    return from_quats(np.array(qs, float))


def from_quats(q):
    q = q[np.argsort(q[:, 0])]
    t, Q = q[:, 0] / 1000, q[:, 1:5] / np.linalg.norm(q[:, 1:5], axis=1, keepdims=True)
    Q *= np.concatenate([[1], np.cumprod(np.sign(np.sum(Q[1:] * Q[:-1], axis=1)))])[:, None]
    w1, x1, y1, z1 = (Q[:-1] * [1, -1, -1, -1]).T  # the inverse of each orientation...
    w2, x2, y2, z2 = Q[1:].T                       # ...times the next is the turn between them
    d = np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                  w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2], -1)
    g = 2 * d / np.diff(t)[:, None] * 180 / np.pi
    return resample((t[:-1] + t[1:]) / 2, g, None)


def resample(t, g, a):
    tt = np.arange(t[0], t[-1], 1 / RATE)
    g = np.stack([np.interp(tt, t, g[:, i]) for i in range(3)], -1)
    a = None if a is None else np.stack([np.interp(tt, t, a[:, i]) for i in range(3)], -1)
    return tt, g, a


def pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-ac", "1", "-ar", "4000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def offset_by_sound(orig, trimmed):
    """Seconds into the original where a trimmed copy starts, by matching 30 s of their sound."""
    o, s = pcm(orig), pcm(trimmed)
    mid = max(0, len(s) // 2 - 60000)
    c = s[mid:mid + 120000] - s[mid:mid + 120000].mean()
    n = 1 << int(np.ceil(np.log2(len(o) + len(c))))
    x = np.fft.irfft(np.fft.rfft(o - o.mean(), n) * np.conj(np.fft.rfft(c, n)), n)[:len(o)]
    return (int(np.argmax(x)) - mid) / 4000


def rider_axes(g):
    """The rider's up, forward and right in the camera's frame. Up is the main axis of the slow turning
    (under 1 Hz: turns and looks, not the bounce and nods, which swamped it at 8 Hz on part of a run),
    signed to point the camera's way up; forward is the lens's direction levelled against it."""
    slow = sosfiltfilt(butter(2, 1, fs=RATE, output="sos"), g, axis=0)
    ride = np.linalg.norm(slow, axis=1) > 10
    if ride.sum() > 100:
        up = np.linalg.eigh(np.cov(slow[ride].T))[1][:, -1]
        up = up if up @ CAM_UP >= 0 else -up
    else:
        up = CAM_UP.copy()
    if abs(up @ CAM_UP) < 0.3:
        print("  warning: the turning axis isn't near the camera's up; check the swings' directions with --picture")
    fwd = CAM_FORWARD - (CAM_FORWARD @ up) * up
    fwd = fwd / np.linalg.norm(fwd) if np.linalg.norm(fwd) > 1e-3 else CAM_FORWARD.copy()
    return up, fwd, np.cross(fwd, up)


def analyse(t, g, a, off, lo, hi, up):
    vib = np.linalg.norm(sosfiltfilt(butter(4, [20, 200], btype="band", fs=RATE, output="sos"), g, axis=0), axis=1)
    smooth = sosfiltfilt(butter(2, 8, fs=RATE, output="sos"), g, axis=0)
    yaw = smooth @ up  # turning about the rider's up axis: + is left, - is right
    m = (t >= lo + off) & (t <= hi + off)
    tt, vib, yaw, rate = t[m] - off, vib[m], yaw[m], np.linalg.norm(smooth[m], axis=1)
    env = np.convolve(vib, np.ones(20) / 20, mode="same")
    impacts = []
    pk, _ = find_peaks(env, height=8, distance=int(0.25 * RATE))
    for p in pk:
        seg = env[max(0, p - 150):p + 1]
        on = tt[max(0, p - 150) + int(np.argmax(seg >= env[p] / 2))]
        impacts.append({"t": round(float(on), 3), "peak": round(float(tt[p]), 3), "strength": round(float(env[p]), 1)})
    # airtime: quiet for 0.25 to 2 s, riding before, ending in a spike
    B = int(0.02 * RATE)
    nb = len(vib) // B
    vb = median_filter(vib[:nb * B].reshape(nb, B).mean(1), size=5)
    air, i = [], 0
    weightless = None
    if a is not None:
        ab = np.linalg.norm(a[m][:nb * B], axis=1).reshape(nb, B).mean(1)
        weightless = ab < 0.4
    while i < nb:
        quiet = (weightless[i] if weightless is not None else vb[i] < 3.0)
        if not quiet:
            i += 1
            continue
        j = i
        while j < nb and (weightless[j] if weightless is not None else vb[j] < 3.0):
            j += 1
        dur = (j - i) * 0.02
        before, after = vb[max(0, i - 50):max(0, i - 5)], vb[j:j + 8]
        if 0.25 <= dur <= 2.0 and len(before) and before.mean() >= 1.5 and len(after) and after.max() >= 9:
            air.append({"takeoff": round(float(tt[i * B]), 3), "lands": round(float(tt[min(j * B, len(tt) - 1)]), 3),
                        "air": round(dur, 2), "impact": round(float(after.max()), 1)})
        i = j + 1
    spins = []
    c = np.cumsum(yaw) / RATE
    n = int(2.5 * RATE)
    if len(c) > n:
        net = c[n:] - c[:-n]
        pk, _ = find_peaks(np.abs(net), height=150, distance=2 * RATE)
        spins = [{"from": round(float(tt[p]), 2), "to": round(float(tt[p + n]), 2), "degrees": round(float(net[p]))} for p in pk]
    per_s = []
    for s0 in np.arange(np.floor(tt[0]), tt[-1], 1.0):
        k = (tt >= s0) & (tt < s0 + 1)
        if k.any():
            per_s.append({"t": float(s0), "vibration": round(float(np.median(vib[k])), 2),
                          "turning": round(float(np.median(rate[k])))})
    return {"impacts": impacts, "airtime": air, "spins": spins, "per_second": per_s, "up_axis": up.round(3).tolist()}


# ---- swings -------------------------------------------------------------------------------------

def sweeps(w, min_rate):
    """(start, peak, end) indexes of each stretch where w keeps one sign around a peak over min_rate;
    a stretch ends where the rate falls under a fifth of its peak (or 10 deg/s)."""
    pk, _ = find_peaks(np.abs(w), height=min_rate, distance=int(0.15 * RATE))
    out = []
    for p in pk:
        s, lim = np.sign(w[p]), max(0.2 * abs(w[p]), 10.0)
        a = p
        while a > 0 and s * w[a - 1] >= lim:
            a -= 1
        b = p
        while b < len(w) - 1 and s * w[b + 1] >= lim:
            b += 1
        if out and a <= out[-1][2]:  # the same sweep as the last peak: keep the higher peak
            a0, p0, b0 = out[-1]
            out[-1] = (min(a, a0), p if abs(w[p]) > abs(w[p0]) else p0, max(b, b0))
        else:
            out.append((a, p, b))
    return out


def picture_motion(video, start, end, width=320):
    """How far the picture slides between frames: (mid-times in the video's seconds, dx, dy) in pixels a
    frame, + is the scene moving right or down. Phase correlation of small grey frames."""
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                           "stream=width,height,r_frame_rate", "-of", "json", str(video)],
                          capture_output=True, text=True, check=True).stdout
    st = json.loads(info)["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    W, H = width, int(round(width * st["height"] / st["width"] / 2)) * 2
    k0 = int(np.ceil(max(0.0, start) * fps))
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0.0, (k0 - 0.4) / fps):.4f}", "-i", str(video),
           "-t", f"{max(0.0, end - k0 / fps):.4f}", "-map", "0:v:0", "-an",
           "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"]
    win = np.outer(np.hanning(H), np.hanning(W)).astype(np.float32)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    prev, res = None, []
    while True:
        buf = proc.stdout.read(W * H)
        if len(buf) < W * H:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.float32)
        F = np.fft.rfft2((f - f.mean()) * win)
        if prev is not None:
            X = F * np.conj(prev)
            r = np.fft.irfft2(X / (np.abs(X) + 1e-9), s=(H, W))
            i, j = np.unravel_index(int(np.argmax(r)), r.shape)

            def fine(c, m, n):  # a parabola through the peak and its neighbours, for part-pixel shifts
                d = c - 2 * m + n
                return 0.5 * (c - n) / d if d < 0 else 0.0
            dy = i + fine(r[i - 1, j], r[i, j], r[(i + 1) % H, j])
            dx = j + fine(r[i, j - 1], r[i, j], r[i, (j + 1) % W])
            res.append((dx - W if dx > W / 2 else dx, dy - H if dy > H / 2 else dy))
        prev = F
    proc.wait()
    res = np.array(res, float).reshape(-1, 2)
    mid = (k0 + np.arange(len(res)) + 0.5) / fps
    return mid, res[:, 0], res[:, 1], fps


def check_picture(t, pan, tilt, video, at, lo, hi, width=320):
    """Measures the picture's slide over lo to hi (clip seconds) and compares it with the gyro's turning
    each frame. Returns a summary, and the frames' times (clip seconds), dx and dy."""
    mid, dx, dy, fps = picture_motion(video, lo - at, hi - at, width)
    tf = mid + at
    cp, ct = np.cumsum(pan) / RATE, np.cumsum(tilt) / RATE

    def per_frame(c, lag):  # degrees turned during each frame pair
        return np.interp(tf + lag + 0.5 / fps, t, c) - np.interp(tf + lag - 0.5 / fps, t, c)

    def corr(a, b):
        return float(np.corrcoef(a, b)[0, 1]) if len(a) > 10 and a.std() > 0 and b.std() > 0 else 0.0
    lags = np.arange(-0.2, 0.2001, 0.01)
    cx = [corr(dx, per_frame(cp, L)) for L in lags]
    best = int(np.argmax(np.abs(cx)))
    deg = per_frame(cp, lags[best])
    big = np.abs(deg) > 0.5
    scale = float(np.median(dx[big] / deg[big])) if big.sum() > 10 else 0.0
    s = {"video": Path(video).name, "starts_at": at, "from": round(float(lo), 2), "to": round(float(hi), 2),
         "frames": int(len(dx)), "pan_corr": round(cx[best], 3), "pan_corr_at_0": round(cx[len(lags) // 2], 3),
         "lag_ms": round(float(lags[best]) * 1000), "px_per_degree": round(scale, 2),
         "tilt_corr": round(corr(dy, per_frame(ct, lags[best])), 3), "width_px": width}
    return s, tf, dx, dy


def find_swings(t, g, axes, off, lo, hi, min_rate=45.0, min_angle=15.0, signs=(1, 1), pic=None):
    """Each quick look or turn left or right, and clear looks up or down, as a list (see the docstring)."""
    up, fwd, right = axes
    sm = sosfiltfilt(butter(2, 6, fs=RATE, output="sos"), g, axis=0)
    m = (t >= lo + off) & (t <= hi + off)
    tt = t[m]
    rates = {"pan": signs[0] * (sm[m] @ up), "tilt": signs[1] * (sm[m] @ right)}
    turned = {k: np.cumsum(v) / RATE for k, v in rates.items()}
    rolled = np.cumsum(sm[m] @ fwd) / RATE  # the horizon's roll (a lean)
    out = []
    for axis, w in rates.items():
        other = turned["tilt" if axis == "pan" else "pan"]
        for a, p, b in sweeps(w, min_rate):
            deg, cross = turned[axis][b] - turned[axis][a], other[b] - other[a]
            if abs(deg) < min_angle or (axis == "tilt" and (abs(deg) < 20 or abs(deg) < 2 * abs(cross))):
                continue
            dur, roll = tt[b] - tt[a], float(np.ptp(rolled[a:b + 1]))
            peak = abs(float(w[p]))
            if axis == "pan" and abs(deg) >= 150:
                kind = "spin"
            elif axis == "pan" and (dur >= 1.2 or (roll >= 15 and roll >= 0.5 * abs(deg))):
                kind = "body turn"  # a carve or slash: turns for longer, or rolls the horizon with it
            elif dur < 1.2 and roll < max(10.0, 0.3 * abs(deg)):
                kind = "head look"
            else:
                kind = "either"
            sharp = "whip" if peak >= 180 else "quick" if peak >= 90 else "slow"
            turns = ("left" if deg > 0 else "right") if axis == "pan" else ("up" if deg > 0 else "down")
            who = "head turns" if kind == "head look" else "turns"
            if axis == "pan":
                view = f"view sweeps {'right to left' if deg > 0 else 'left to right'} ({who} {turns})"
            else:
                view = f"view tilts {turns} ({'head looks' if kind == 'head look' else 'looks'} {turns})"
            s = {"start": round(float(tt[a] - off), 3), "peak": round(float(tt[p] - off), 3), "end": round(float(tt[b] - off), 3),
                 "axis": axis, "turns": turns, "view": view, "degrees": round(float(deg)), "peak_rate": round(peak),
                 "seconds": round(float(dur), 2), "rise": round(float(tt[p] - tt[a]), 2), "sharpness": sharp,
                 "kind": kind, "roll": round(roll), "other_axis_degrees": round(float(cross))}
            if pic is not None:  # the picture's slide over the swing: + right or down
                tf, dx, dy = pic
                k = (tf >= tt[a]) & (tf <= tt[b])
                if k.sum() >= 2:
                    px = float((dx if axis == "pan" else dy)[k].sum())
                    s["picture_px"] = round(px, 1)
                    s["picture_agrees"] = bool(np.sign(px) == np.sign(deg))
            out.append(s)
    return sorted(out, key=lambda s: s["start"])


def mm(x):
    return f"{int(x // 60)}:{x % 60:05.2f}"


def swing_lines(sw, check, also):
    lines = ["", "## Swings: quick looks and turns (--swings)",
             "Turning about the rider's up axis, from the gyro smoothed at 6 Hz. A view sweeping right to left "
             "(the head or body turning left) slides the scene left to right across the frame. Angle is the turn "
             "from start to end; how sharp: a whip peaks at 180 deg/s or more, quick at 90 or more, slow under 90. "
             "Kind: a head look is under 1.2 s with the horizon steady; a body turn (a carve or slash) lasts 1.2 s or "
             "more or rolls the horizon with it; a spin is 150 degrees or more; either is in between. "
             "Not every swing suits an ad lib: pick the few that read well."]
    if check:
        c = check
        lines += ["", f"Checked against the picture of {c['video']} from {c['from']:.2f} to {c['to']:.2f} ({c['frames']} frames): "
                  f"the scene's sideways slide against the camera's left-right turning, correlation {c['pan_corr']:+.2f} "
                  f"(best {c['lag_ms']:+d} ms apart, {c['px_per_degree']} px a degree at {c['width_px']} px wide); "
                  f"its up-down slide against the tilt, {c['tilt_corr']:+.2f}."
                  + (f" {c['agree']} of {c['checked']} swings there slide the picture the way listed." if c.get("checked") else "")
                  + (" The picture said the gyro's left and right were the other way round, so they're flipped." if c.get("pan_flipped") else "")
                  + (" The picture said up and down were the other way round, so they're flipped." if c.get("tilt_flipped") else "")]
    top = sorted((s for s in sw if s["kind"] != "spin"), key=lambda s: -s["peak_rate"])[:15]
    if top:
        lines += ["", "The sharpest, spins left out (peak, peak rate, which way): "
                  + "; ".join(f"{s['peak']:.2f} {s['peak_rate']} deg/s {s['turns']}" for s in top) + "."]
    labels = [lab for lab, _ in also]
    lines += ["", "| Start | Peak | End | " + "".join(f"In {lab} | " for lab in labels) + "Direction | Angle | Peak rate | How sharp | Kind |",
              "|---|---|---|" + "---|" * len(labels) + "---|---|---|---|---|"]
    for s in sw:
        extra = "".join(f"{s['start'] + d:.2f} to {s['end'] + d:.2f} | " for _, d in also)
        pic = "" if "picture_agrees" not in s else (" (picture agrees)" if s["picture_agrees"] else " (picture disagrees)")
        lines.append(f"| {s['start']:.2f} | {s['peak']:.2f} ({mm(s['peak'])}) | {s['end']:.2f} | {extra}{s['view']}{pic} | "
                     f"{abs(s['degrees'])} deg | {s['peak_rate']} deg/s | {s['sharpness']}, {s['seconds']:.2f} s | {s['kind']} |")
    return lines


def main():
    ap = argparse.ArgumentParser(description="Landings, airtime, spins and swings from a clip's gyro; see the docstring.")
    ap.add_argument("clip")
    ap.add_argument("-o", "--out")
    ap.add_argument("--match", help="a trimmed or stabilised copy: report times in its seconds")
    ap.add_argument("--offset", type=float, default=0.0, help="seconds to take off every time (a trimmed copy's start)")
    ap.add_argument("--range", nargs=2, type=float, metavar=("START", "END"), default=(-1e9, 1e9))
    ap.add_argument("--min-impact", type=float, default=12.0, help="the weakest impact listed in moments.md")
    ap.add_argument("--swings", action="store_true", help="also list the camera's swings (quick looks and turns)")
    ap.add_argument("--min-rate", type=float, default=45.0, help="the slowest swing's peak, deg/s")
    ap.add_argument("--min-angle", type=float, default=15.0, help="the smallest swing, degrees")
    ap.add_argument("--picture", help="a video of the clip (the original, or a copy) to check the swings against")
    ap.add_argument("--picture-at", type=float, help="seconds into the clip where the --picture video starts "
                                                     "(default 0 for the clip itself, else matched on the sound)")
    ap.add_argument("--picture-range", nargs=2, type=float, metavar=("START", "END"),
                    help="the stretch to check, in the reported times (default --range, which can take a while)")
    ap.add_argument("--also", action="append", default=[], metavar="LABEL=SECONDS",
                    help="also give the swings' times in a copy that starts SECONDS into the clip")
    a = ap.parse_args()
    a.swings = a.swings or bool(a.picture)
    clip = Path(a.clip)
    out = Path(a.out) if a.out else clip.with_suffix(".gyro")
    out.mkdir(parents=True, exist_ok=True)
    off = offset_by_sound(clip, a.match) if a.match else a.offset
    if a.match:
        print(f"  {Path(a.match).name} starts {off:.3f} s into {clip.name}")
    t, g, acc = load(clip)
    np.savez_compressed(out / "motion.npz", t=t, gyro=g.astype(np.float32),
                        **({} if acc is None else {"accel": acc.astype(np.float32)}))
    axes = rider_axes(g)
    signs, check, pic = [1, 1], None, None
    if a.picture:
        same = Path(a.picture).resolve() == clip.resolve()
        at = a.picture_at if a.picture_at is not None else 0.0 if same or clip.suffix == ".npz" else offset_by_sound(clip, a.picture)
        lo, hi = a.picture_range or a.range
        lo, hi = max(lo + off, t[0], at), min(hi + off, t[-1])
        sm = sosfiltfilt(butter(2, 6, fs=RATE, output="sos"), g, axis=0)
        # the picture slides with the camera's own axes (a turn about the rider's up also rolls it)
        check, tf, dx, dy = check_picture(t, sm @ CAM_UP, sm @ np.cross(CAM_FORWARD, CAM_UP), a.picture, at, lo, hi)
        # flip a sign only when the picture clearly disagrees (another camera's axes)
        if check["pan_corr"] < -0.3:
            signs[0], check["pan_flipped"] = -1, True
        if check["tilt_corr"] < -0.3:
            signs[1], check["tilt_flipped"] = -1, True
        pic = (tf, dx, dy)
        print(f"  picture: pan correlation {check['pan_corr']:+.2f} at {check['lag_ms']:+d} ms, "
              f"tilt {check['tilt_corr']:+.2f}, {check['px_per_degree']} px a degree, {check['frames']} frames")
    r = analyse(t, g, acc, off, *a.range, axes[0] * signs[0])
    r.update({"clip": clip.name, "offset": off, "accelerometer": acc is not None})
    also = [(s.split("=")[0], off - float(s.split("=")[1])) for s in a.also]  # reported time + d = the copy's
    if a.swings:
        sw = find_swings(t, g, axes, off, *a.range, a.min_rate, a.min_angle, signs, pic)
        if check:
            seen = [s for s in sw if "picture_agrees" in s]
            check.update({"checked": len(seen), "agree": sum(s["picture_agrees"] for s in seen)})
        for s in sw:
            for lab, d in also:
                s.setdefault("also", {})[lab] = {"start": round(s["start"] + d, 3), "peak": round(s["peak"] + d, 3),
                                                 "end": round(s["end"] + d, 3)}
        r.update({"swings": sw, "picture_check": check,
                  "axes": {"up": axes[0].round(3).tolist(), "forward": axes[1].round(3).tolist(), "right": axes[2].round(3).tolist()}})
    (out / "moments.json").write_text(json.dumps(r, indent=1))
    lines = [f"# Moments from the gyro: {clip.name}", "",
             (f"Times are seconds in the copy that starts {off:.3f} s into the clip. " if off else "Times are the clip's own seconds. ")
             + "Check each on a --range sheet before cutting to it.", "",
             "## Landings and other impacts (onset, peak, strength)"]
    lines += [f"- {mm(x['t'])} ({x['t']:.2f}, peak {x['peak']:.2f}): {x['strength']}" for x in r["impacts"] if x["strength"] >= a.min_impact]
    lines += ["", "## Airtime candidates (take-off to landing)"]
    lines += [f"- {mm(x['takeoff'])} to {mm(x['lands'])} ({x['takeoff']:.2f} to {x['lands']:.2f}, {x['air']} s, impact {x['impact']})" for x in r["airtime"]]
    lines += ["", "## Spins (net turning in 2.5 s; + is left, - right)"]
    lines += [f"- {mm(x['from'])} to {mm(x['to'])}: {x['degrees']:+d} degrees" for x in r["spins"]]
    if a.swings:
        lines += swing_lines(r["swings"], check, also)
    lines += ["", "## Each second (vibration: riding is 1 to 3, still under 0.5; turning in deg/s)"]
    lines += [f"- {mm(x['t'])}: vibration {x['vibration']}, turning {x['turning']}" for x in r["per_second"]]
    (out / "moments.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  {len(r['impacts'])} impacts, {len(r['airtime'])} airtime candidates, {len(r['spins'])} spins"
          + (f", {len(r['swings'])} swings" if a.swings else "") + f" -> {out}")


if __name__ == "__main__":
    main()
