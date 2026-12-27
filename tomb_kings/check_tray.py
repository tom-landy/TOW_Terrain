"""Checks every tray against the bases that go in it, and the layouts against the skirmish rules.
python3 check_tray.py [tray ...] [ground ...]"""
import sys
import numpy as np
import trimesh
import manifold3d as m3
from sand import BASE, STYLES, sand_height
from make_bases import base, man
from make_tray import FLOOR, TRAYS, ground, path, tray, halves

kinds, styles = [a for a in sys.argv[1:] if a in TRAYS], [a for a in sys.argv[1:] if a in STYLES]
for style in styles or STYLES:
    for kind in kinds or TRAYS:
        t, file = TRAYS[kind], trimesh.load(path(kind, style))
        if kind == "spaced":                                             # put the halves back together
            a, b = halves(tray(kind, style))
            solid, overlap = a + b, (a ^ b).volume()
            assert abs(solid.volume() - file.volume) < 1, "the file is out of date"
        else:
            solid, overlap = man(file.vertices, file.faces), 0
        hit, step = 0.0, 0.0
        for r, f, x0, y0 in t.spots:
            b = base(r, f, style).translate([x0 + BASE / 2, y0 + BASE / 2, FLOOR + .02])
            hit = max(hit, (solid ^ b).volume())                       # must be nothing: the base drops in
            s = np.linspace(.3, BASE - .3, 120)
            for u, v, ox, oy in ((s, 0 * s + .1, 0, -.25), (s, 0 * s + BASE - .1, 0, .25), (0 * s + .1, s, -.25, 0), (0 * s + BASE - .1, s, .25, 0)):
                inside = sand_height(u + (f - 1) * BASE, v + (r - 1) * BASE, style)
                step = max(step, np.abs(inside - ground(t, x0 + u + ox, y0 + v + oy, style)).max())
        ok = file.is_watertight and file.body_count == (2 if kind == "spaced" else 1)
        print("%-6s %-9s %s solid %s  clash with bases %.3f  halves overlap %.3f mm3  worst step at a base %.2f mm" % (kind, style, file.extents.round(1), ok, hit, overlap, step), flush=True)


def seen(at, i):
    """Share of the 90 degrees in front that model i sees past its own unit, from its front and side edges, and whether that takes in dead ahead."""
    h, (x, y) = BASE / 2, at[i]
    e = np.linspace(-h, h, 101)
    pts = np.r_[np.c_[x + e, 0 * e + y - h], np.c_[0 * e + x - h, y + e], np.c_[0 * e + x + h, y + e]]
    out = []
    for a in np.radians(np.arange(-45, 46)):
        d, clear = (np.sin(a), -np.cos(a)), np.ones(len(pts), bool)
        for j, c in enumerate(at):
            if j == i:
                continue
            lo, hi = np.zeros(len(pts)), np.full(len(pts), 1e9)
            for k in (0, 1):
                if abs(d[k]) < 1e-9:
                    hi = np.where(np.abs(pts[:, k] - c[k]) < h + 1e-6, hi, -1)
                else:
                    p, q = (c[k] - h + 1e-6 - pts[:, k]) / d[k], (c[k] + h - 1e-6 - pts[:, k]) / d[k]
                    lo, hi = np.maximum(lo, np.minimum(p, q)), np.minimum(hi, np.maximum(p, q))
            clear &= ~(hi > lo)
        out.append(clear.any())
    return 100 * np.mean(out), out[45]


for kind in kinds or TRAYS:
    t = TRAYS[kind]
    at = [(x + BASE / 2, y + BASE / 2) for _, _, x, y in t.spots]
    gap = lambda a, b: np.hypot(*[max(abs(a[k] - b[k]) - BASE, 0) for k in (0, 1)])
    near = [min(gap(a, b) for b in at if b != a) for a in at]
    view = [seen(at, i) for i in range(len(at))]
    print("%-6s %.1f x %.1f mm, nearest neighbour at most %.1f mm (the rule is 25.4), all see dead ahead %s, front 90 degrees seen by row:" % (kind, t.sx, t.sy, max(near), all(v[1] for v in view)),
          *["%.0f-%.0f%%" % (min(k), max(k)) for k in [[v[0] for v in view[r * t.files:(r + 1) * t.files]] for r in range(t.ranks)]])
