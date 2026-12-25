#!/usr/bin/env python3
"""A gentle colour grade as a 33-point .cube LUT, for make_edit.py's --lut (or edit.json's "lut").

Each control leaves black and white where they are, so bright highlights (snow, sky) don't clip. With
none set it changes nothing: choose them for your footage, and judge on stills:
  gamma       above 1 darkens the mids, bringing back texture in bright areas; below 1 lifts them (default 1)
  contrast    a soft S-curve on brightness, 0 (none) to 1 (default 0)
  saturation  above 1 brings colour up in the mids, easing off near white so white stays white (default 1)
  cool        pushes shadows a little blue, 0 for none
Check a grade on stills first: ffmpeg -i still.jpg -vf lut3d=file=look.cube graded.jpg
One example, for bright snow that looked a little flat: --gamma 1.2 --contrast 0.1 --saturation 1.18
Usage: python grade_lut.py look.cube [--gamma 1] [--contrast 0] [--saturation 1] [--cool 0]
Needs numpy.
"""
import argparse

import numpy as np


def main():
    ap = argparse.ArgumentParser(description="A gentle colour grade as a .cube LUT; see the docstring.")
    ap.add_argument("out")
    ap.add_argument("--gamma", type=float, default=1.0)
    ap.add_argument("--contrast", type=float, default=0.0)
    ap.add_argument("--saturation", type=float, default=1.0)
    ap.add_argument("--cool", type=float, default=0.0)
    a = ap.parse_args()
    n = 33
    x = np.linspace(0, 1, n)
    b, g, r = np.meshgrid(x, x, x, indexing="ij")    # .cube order: red changes fastest
    rgb = np.stack([r, g, b], -1).reshape(-1, 3)
    y = rgb @ np.array([0.2126, 0.7152, 0.0722])
    s = y * y * (3 - 2 * y)                           # smoothstep: an S-curve fixed at 0 and 1
    y2 = ((1 - a.contrast) * y + a.contrast * s) ** a.gamma
    c = rgb * np.where(y > 1e-4, y2 / np.maximum(y, 1e-4), 1.0)[:, None]
    w = a.saturation - (a.saturation - 1) * np.clip((y2 - 0.6) / 0.4, 0, 1)
    c = y2[:, None] + (c - y2[:, None]) * w[:, None]
    c += a.cool * (1 - y2)[:, None] * np.array([-0.02, 0.0, 0.03])
    c = np.clip(c, 0, 1)
    with open(a.out, "w") as f:
        f.write(f'TITLE "grade gamma {a.gamma} contrast {a.contrast} saturation {a.saturation} cool {a.cool}"\n')
        f.write(f"LUT_3D_SIZE {n}\n")
        f.writelines(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n" for v in c)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
