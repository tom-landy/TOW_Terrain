"""Checks every tray against the bases that go in it, and the layout against the skirmish rules."""
import sys
import numpy as np
import trimesh
import manifold3d as m3
from sand import BASE, STYLES, sand_height
from make_bases import OUT, base, man, number
from make_tray import FLOOR, RIM, SPOTS, ground

for style in sys.argv[1:] or STYLES:
    t = trimesh.load(f"{OUT}/tray/skirmish_tray_{style}.stl")
    solid = man(t.vertices, t.faces)
    hit, step = 0.0, 0.0
    for r, f, x0, y0 in SPOTS:
        b = base(r, f, style).translate([x0 + BASE / 2, y0 + BASE / 2, FLOOR + .02])
        hit = max(hit, (solid ^ b).volume())                       # must be nothing: the base drops in
        s = np.linspace(.3, BASE - .3, 120)
        for u, v, ox, oy in ((s, 0 * s + .1, 0, -.25), (s, 0 * s + BASE - .1, 0, .25), (0 * s + .1, s, -.25, 0), (0 * s + BASE - .1, s, .25, 0)):
            inside = sand_height(u + (f - 1) * BASE, v + (r - 1) * BASE, style)
            step = max(step, np.abs(inside - ground(x0 + u + ox, y0 + v + oy, style)).max())
    print("%-9s %s solid %s  one piece %s  clash with bases %.3f mm3  worst step at a base %.2f mm" % (style, t.extents.round(1), t.is_watertight, t.body_count == 1, hit, step), flush=True)

at = [(x, y) for _, _, x, y in SPOTS]
gap = lambda a, b: np.hypot(*[max(abs(a[k] - b[k]) - BASE, 0) for k in (0, 1)])
near = [min(gap(a, b) for b in at if b != a) for a in at]
print("furthest any model is from its nearest neighbour: %.1f mm (the rule is 25.4)" % max(near))
