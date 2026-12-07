"""Context for building from a video's moments: for each moment, a motion sheet and the words around it.

For remaking a reference video's pictures as assets of your own: a still and a one-line note lose what a
moment says and how it moves. Give a builder all three per moment: the still, its motion sheet and its words.

    python moment_context.py VIDEO TRANSCRIPT.srt MOMENTS.txt OUT_DIR [--before 4] [--after 6] [--words 10]

MOMENTS.txt: one moment a line, `NN seconds name` (e.g. `63 891.8 swarm-ball`); blank lines and # comments skipped.
Writes, per moment, OUT_DIR/NN-name.jpg (frames every 0.5 s from --before s before to --after s after, a 5-wide
grid read left to right, top to bottom; the moment is frame number before*2 + 1) and OUT_DIR/NN.txt (the
transcript from --words s before to --words s after, the line at the moment marked). Needs FFmpeg on PATH; the
transcript is the .srt watch_video.py writes. Leave out the .srt (pass -) for sheets only.
"""
import argparse, math, pathlib, re, subprocess


def sec(s):
    h, m, rest = s.strip().replace(',', '.').split(':')
    return int(h) * 3600 + int(m) * 60 + float(rest)


def cues(srt):
    out = []
    for block in re.split(r'\n\s*\n', open(srt, encoding='utf-8-sig').read().strip()):
        lines = block.strip().splitlines()
        for i, line in enumerate(lines):
            if '-->' in line:
                a, b = line.split('-->')
                out.append((sec(a), sec(b), ' '.join(lines[i + 1:])))
                break
    return out


def clock(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('srt'); ap.add_argument('moments'); ap.add_argument('out')
    ap.add_argument('--before', type=float, default=4); ap.add_argument('--after', type=float, default=6)
    ap.add_argument('--words', type=float, default=10); ap.add_argument('--width', type=int, default=384)
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    said = cues(a.srt) if a.srt != '-' else []
    frames = int((a.before + a.after) * 2)
    rows = math.ceil(frames / 5)
    for line in open(a.moments, encoding='utf-8'):
        line = line.split('#')[0].strip()
        if not line:
            continue
        n, t, name = line.split(None, 2)
        t = float(t)
        start = max(0.0, t - a.before)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.2f}', '-i', a.video, '-t', f'{a.before + a.after:.2f}',
                        '-vf', f'fps=2,scale={a.width}:-2,tile=5x{rows}', '-frames:v', '1', '-q:v', '4',
                        str(out / f'{n}-{name}.jpg')], check=True)
        if said:
            keep = [c for c in said if c[1] >= t - a.words and c[0] <= t + a.words]
            text = f"Moment {n} ({name}) at {clock(t)}. Said from {clock(max(0, t - a.words))} to {clock(t + a.words)}:\n"
            text += '\n'.join(f"[{clock(x)}-{clock(y)}]{' <- the moment' if x <= t <= y else ''} {s}" for x, y, s in keep)
            (out / f'{n}.txt').write_text(text + '\n', encoding='utf-8')
        print(n, name, 'done')


if __name__ == '__main__':
    main()
