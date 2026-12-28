"""Skirmish movement trays.  python3 make_tray.py [tray ...] [ground ...]

    10    5 wide, 2 deep, bases 1 to 5 and 7 to 11
    spaced  the same bases further apart, so the back row sees everything in front. Printed as two halves
    12    4 wide, 3 deep, bases 1 to 4, 7 to 10 and 13 to 16

The bases come from any set, and the ground on the tray carries on from their edges. Each row
stands behind the gaps in the row in front, because skirmishers block each other's line of sight.
"""
import os
import sys
import numpy as np
import manifold3d as m3
from sand import BASE, STYLES, dune, relief
from make_bases import GAP, OUT, box, digit, heightfield, number, tri

RIM = 3.0
FLOOR = 1.4
FIT = 0.5           # clearance on each side of a base at the floor. 0.2 was too tight in a real print
FIT_TOP = 0.9       # and from SLOPE mm up, so a base lifted by its model can tip without wedging
SLOPE = 4.0
PUSH_D = 12.0       # hole for pushing a base out from below
JOIN = 0.12         # clearance between the halves of the spaced tray


class Tray:
    def __init__(self, files, side, row, shifts, step=.35, fine=.02):
        """side and row are the gaps between bases in mm, shifts is how far each row moves sideways."""
        self.files, self.ranks, self.side, self.row = files, len(shifts), side, row
        self.step, self.fine = step, fine
        self.sx = files * BASE + (files - 1) * side + max(shifts) + 2 * RIM
        self.sy = self.ranks * BASE + (self.ranks - 1) * row + 2 * RIM
        self.spots = [(r, f, RIM + (f - 1) * (BASE + side) + s, RIM + (r - 1) * (BASE + row))
                      for r, s in enumerate(shifts, 1) for f in range(1, files + 1)]


TRAYS = {"10": Tray(5, 14.0, 12.0, (0, 19.5)),
         "spaced": Tray(5, 25.0, 12.0, (0, 25.0), .4, .05),
         "12": Tray(4, 25.0, 12.0, (0, 28.0, 3.0), .4, .05)}     # leaves the third row a 3 mm line dead ahead


def path(kind, style):
    return f"{OUT}/tray/skirmish_tray_{'' if kind == '10' else kind + '_'}{style}.stl"


def blend(t, X, Y, value):
    """value(x, y) on the unit's ground. Next to a base it matches that base, and in between it blends."""
    top, total = 0.0, 0.0
    for r, f, x0, y0 in t.spots:
        u, v = X - x0, Y - y0
        d = np.hypot(np.maximum(np.abs(u - BASE / 2) - BASE / 2, 0), np.maximum(np.abs(v - BASE / 2) - BASE / 2, 0))
        w = 1 / (d + .02) ** 3
        near = d < 45                       # further than this it makes no difference
        got = np.zeros(np.shape(X))
        got[near] = value(u[near] + (f - 1) * BASE, v[near] + (r - 1) * BASE)
        top = top + np.where(near, w * got, 0)
        total = total + np.where(near, w, 0)
    return top / total


def ground(t, X, Y, style):
    """Height above the floor."""
    return blend(t, X, Y, lambda x, y: dune(x, y) + relief(x, y, style)[0])


def pocket(r, f, x0, y0):
    """The hole a base drops into, with its number in the floor."""
    square = lambda fit, z, h: box(x0 + GAP / 2 - fit, y0 + GAP / 2 - fit, x0 + BASE - GAP / 2 + fit, y0 + BASE - GAP / 2 + fit, z, z + h)
    cut = m3.Manifold.batch_hull([square(FIT, FLOOR, .01), square(FIT_TOP, FLOOR + SLOPE, 40)])
    c = (x0 + BASE / 2, y0 + BASE / 2)
    cut += m3.Manifold.cylinder(10, PUSH_D / 2, quality=64).translate([c[0], c[1], -1])
    s = str(number(r, f))
    left = -(len(s) * 4.4 - 1.4) / 2
    text = [b for i, ch in enumerate(s) for b in digit(ch, left + 4.4 * i, 0, 3.0, 4.6, .8)]
    return cut + m3.Manifold.batch_boolean(text, m3.OpType.Add).translate([c[0], c[1] - 11.6, FLOOR + .4])


def tray(kind="10", style="mixed"):
    t = TRAYS[kind]
    xs, ys = (np.linspace(0, s, int(round(s / t.step)) + 1) for s in (t.sx, t.sy))
    X, Y = np.meshgrid(xs, ys)
    z = FLOOR + ground(t, X, Y, style)
    rim = np.minimum(np.minimum(X, t.sx - X), np.minimum(Y, t.sy - Y))
    z = z - 1.2 * (1 - np.sqrt(np.clip(1 - np.clip(1 - rim / 1.2, 0, 1) ** 2, 0, 1)))       # rounded outer edge
    m = heightfield(xs, ys, z).simplify(t.fine)
    return m - m3.Manifold.batch_boolean([pocket(*s) for s in t.spots], m3.OpType.Add)


def halves(m):
    """The spaced tray cut between the bases, with a dovetail in each row. Both pieces still in place."""
    t = TRAYS["spaced"]
    pitch = BASE + t.side
    front, back = RIM + 3 * pitch - t.side / 2, RIM + 2 * pitch - t.side / 2 + t.side      # middle of a gap in each row
    turn = RIM + BASE + t.row / 2
    left = m3.CrossSection([[(-9, -9), (front, -9), (front, turn), (back, turn), (back, t.sy + 9), (-9, t.sy + 9)]])
    for x, y, way in ((front, RIM + BASE / 2, 1), (back, t.sy - RIM - BASE / 2, -1)):
        key = m3.CrossSection([[(x - .5 * way, y - 3.5), (x + 5 * way, y - 5.5), (x + 5 * way, y + 5.5), (x - .5 * way, y + 3.5)][::way]])
        left = left + key if way > 0 else left - key
    wall = lambda c: m3.Manifold.extrude(c, 60).translate([0, 0, -5])
    return m ^ wall(left), m - wall(left.offset(JOIN, m3.JoinType.Miter))


def plate(m):
    """Both halves of the spaced tray on one bed, one behind the other."""
    a, b = halves(m)
    x = b.bounding_box()[0]
    return a, b.translate([-x, TRAYS["spaced"].sy + 8, 0])


if __name__ == "__main__":
    os.makedirs(OUT + "/tray", exist_ok=True)
    kinds, styles = [a for a in sys.argv[1:] if a in TRAYS], [a for a in sys.argv[1:] if a in STYLES]
    for style in styles or STYLES:
        for kind in kinds or TRAYS:
            m = tray(kind, style)
            parts = [tri(p) for p in (plate(m) if kind == "spaced" else (m,))]
            whole = parts[0] if len(parts) == 1 else parts[0] + parts[1]
            whole.export(path(kind, style))
            if style == "mixed" and kind == "10":                # one pocket, to test the fit first
                _, _, x0, y0 = TRAYS[kind].spots[0]
                bit = m ^ box(x0 - 2.5, y0 - 2.5, x0 + BASE + 2.5, y0 + BASE + 2.5, -1, 60)
                tri(bit.translate([-x0 + 2.5, -y0 + 2.5, 0])).export(f"{OUT}/tray/test_pocket_base_1.stl")
            print(kind, style, whole.extents.round(1), "faces", len(whole.faces), "%.0f cm3" % (whole.volume / 1000), flush=True)
