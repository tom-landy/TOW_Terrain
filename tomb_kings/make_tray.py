"""Skirmish movement tray for 10 models, 5 wide and 2 deep.  python3 make_tray.py [styles]

Takes bases 1 to 5 and 7 to 11 from any set. The back row sits behind the gaps in the front row,
and the ground on the tray carries on from the edges of the bases.
"""
import os
import sys
import numpy as np
import manifold3d as m3
from sand import BASE, STYLES, dune, relief
from make_bases import GAP, OUT, box, digit, heightfield, number, tri

SPACE = 14.0        # between bases side by side. The rules allow 25.4
ROW = 12.0          # between the front row and the back row
RIM = 3.0
FLOOR = 1.4
FIT = 0.2           # clearance on each side of a base
PUSH_D = 12.0       # hole for pushing a base out from below
STEP = 0.35
PITCH = BASE + SPACE
SHIFT = PITCH / 2
SX = 5 * BASE + 4 * SPACE + SHIFT + 2 * RIM
SY = 2 * BASE + ROW + 2 * RIM
SPOTS = [(r, f, RIM + (f - 1) * PITCH + (r - 1) * SHIFT, RIM + (r - 1) * (BASE + ROW)) for r in (1, 2) for f in range(1, 6)]


def blend(X, Y, value):
    """value(x, y) on the unit's ground. Next to a base it matches that base, and in between it blends."""
    top, total = 0.0, 0.0
    for r, f, x0, y0 in SPOTS:
        u, v = X - x0, Y - y0
        d = np.hypot(np.maximum(np.abs(u - BASE / 2) - BASE / 2, 0), np.maximum(np.abs(v - BASE / 2) - BASE / 2, 0))
        w = 1 / (d + .02) ** 3
        gx, gy = u + (f - 1) * BASE, v + (r - 1) * BASE
        top = top + w * value(gx, gy)
        total = total + w
    return top / total


def ground(X, Y, style):
    """Height above the floor."""
    return blend(X, Y, lambda x, y: dune(x, y) + relief(x, y, style)[0])


def pocket(r, f, x0, y0):
    """The hole a base drops into, with its number in the floor."""
    a = GAP / 2 - FIT
    cut = box(x0 + a, y0 + a, x0 + BASE - a, y0 + BASE - a, FLOOR, 40)
    c = (x0 + BASE / 2, y0 + BASE / 2)
    cut += m3.Manifold.cylinder(10, PUSH_D / 2, quality=64).translate([c[0], c[1], -1])
    s = str(number(r, f))
    left = -(len(s) * 4.4 - 1.4) / 2
    text = [b for i, ch in enumerate(s) for b in digit(ch, left + 4.4 * i, 0, 3.0, 4.6, .8)]
    return cut + m3.Manifold.batch_boolean(text, m3.OpType.Add).translate([c[0], c[1] - 11.6, FLOOR + .4])


def tray(style="mixed"):
    xs, ys = (np.linspace(0, s, int(round(s / STEP)) + 1) for s in (SX, SY))
    X, Y = np.meshgrid(xs, ys)
    z = FLOOR + ground(X, Y, style)
    rim = np.minimum(np.minimum(X, SX - X), np.minimum(Y, SY - Y))
    z = z - 1.2 * (1 - np.sqrt(np.clip(1 - np.clip(1 - rim / 1.2, 0, 1) ** 2, 0, 1)))       # rounded outer edge
    m = heightfield(xs, ys, z).simplify(0.02)
    return m - m3.Manifold.batch_boolean([pocket(*s) for s in SPOTS], m3.OpType.Add)


if __name__ == "__main__":
    os.makedirs(OUT + "/tray", exist_ok=True)
    for style in sys.argv[1:] or STYLES:
        m = tray(style)
        tri(m).export(f"{OUT}/tray/skirmish_tray_{style}.stl")
        if style == "mixed":                                     # one pocket, to test the fit first
            _, _, x0, y0 = SPOTS[0]
            bit = m ^ box(x0 - 2.5, y0 - 2.5, x0 + BASE + 2.5, y0 + BASE + 2.5, -1, 60)
            tri(bit.translate([-x0 + 2.5, -y0 + 2.5, 0])).export(f"{OUT}/tray/test_pocket_base_1.stl")
        t = tri(m)
        print(style, t.extents.round(1), "faces", len(t.faces), "tallest", round(float(t.vertices[:, 2].max()), 1), "watertight", t.is_watertight, "bodies", t.body_count, "%.0f cm3" % (t.volume / 1000), flush=True)
