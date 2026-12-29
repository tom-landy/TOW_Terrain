"""30 interlocking dune bases plus print plates.  python3 make_bases.py [styles]"""
import os
import sys
import numpy as np
import trimesh
import manifold3d as m3
from sand import BASE, FILES, RANKS, STYLES, sand_height

GAP = 0.15         # total clearance per base, so ranks do not creep wider
STEP = 0.3         # surface sampling
MAGNET_D, MAGNET_H = 5.2, 2.2   # for a 5 x 2 mm disc. MAGNET_D = 0 to omit
OUT = os.path.join(os.path.dirname(__file__), "stl")

SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
       "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def number(rank, file):
    """1 is front left as you face the unit; count right, then back a rank.

    The dunes repeat every 6 files, so files 7 and 8 are second copies of 1 and 2.
    """
    return (rank - 1) * FILES + (file - 1) % FILES + 1


def man(v, f):
    return m3.Manifold(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))


def tri(m):
    q = m.to_mesh()
    return trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)


def heightfield(xs, ys, z):
    """Closed solid between z=0 and the surface z[iy, ix]."""
    ny, nx = z.shape
    X, Y = np.meshgrid(xs, ys)
    top = np.c_[X.ravel(), Y.ravel(), z.ravel()]
    v = np.r_[top, np.c_[top[:, :2], np.zeros(len(top))]]
    i = np.arange(nx * ny).reshape(ny, nx)
    a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    t = np.r_[np.c_[a, b, c], np.c_[a, c, d]]
    n = nx * ny
    ring = np.r_[i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]
    nxt = np.roll(ring, -1)
    side = np.r_[np.c_[ring, ring + n, nxt + n], np.c_[ring, nxt + n, nxt]]
    return man(v, np.r_[t, t[:, ::-1] + n, side])


def box(x0, y0, x1, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def digit(ch, x, y, w=3.4, h=5.6, t=0.9):
    m = h / 2
    s = {"a": (0, h - t, w, h), "d": (0, 0, w, t), "g": (0, m - t / 2, w, m + t / 2),
         "f": (0, m - t / 2, t, h), "b": (w - t, m - t / 2, w, h),
         "e": (0, 0, t, m + t / 2), "c": (w - t, 0, w, m + t / 2)}
    return [box(x + s[k][0], y + s[k][1], x + s[k][2], y + s[k][3], -1, 0.5) for k in SEG[ch]]


def underside(n):
    """The base's number, readable from below, with an arrow to the unit's front."""
    s = str(n)
    x0 = -(len(s) * 4.8 - 1.4) / 2
    parts = [b for i, ch in enumerate(s) for b in digit(ch, x0 + 4.8 * i, 0)]
    # x mirrored so it reads correctly once the base is turned over
    text = m3.Manifold.batch_boolean(parts, m3.OpType.Add).mirror([1, 0, 0]).translate([0, 4.6, 0])
    arrow = m3.Manifold.extrude(m3.CrossSection([[(-2.2, -7), (0, -10), (2.2, -7)]]), 1.5).translate([0, 0, -1])
    cut = text + arrow
    if MAGNET_D:
        cut += m3.Manifold.cylinder(MAGNET_H + 1, MAGNET_D / 2, quality=48).translate([0, 0, -1])
    return cut


def base(rank, file, style="mixed"):
    x0, y0 = (file - 1) * BASE, (rank - 1) * BASE
    # hold samples inside this base's own cell so pads use the right centre
    n = int(round((BASE - GAP) / STEP)) + 1
    s = np.linspace(GAP / 2, BASE - GAP / 2, n)
    X, Y = np.meshgrid(x0 + s, y0 + s)
    m = heightfield(s - BASE / 2, s - BASE / 2, sand_height(X, Y, style))
    return m - underside(number(rank, file))


def on_edge(m):
    """Stand the base on its left side: ripples then print at XY resolution."""
    m = m.rotate([0, -90, 0])   # +x -> +z, +z -> -x
    b = m.bounding_box()
    return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])


def plate(ms, cols, path, gap=7.0):
    out, y = [], 0
    for i in range(0, len(ms), cols):
        x, deep = 0, BASE
        for m in ms[i:i + cols]:
            b = m.bounding_box()
            out.append(m.translate([x - b[0], y - b[1], 0]))
            x += b[3] - b[0] + gap
            deep = max(deep, b[4] - b[1])
        y += deep + gap
    trimesh.util.concatenate([tri(m) for m in out]).export(path)


def make(style):
    os.makedirs(f"{OUT}/bases/{style}", exist_ok=True)
    made = {}
    for r in range(1, RANKS + 1):
        for f in range(1, FILES + 1):
            n = number(r, f)
            made[n] = on_edge(base(r, f, style).simplify(0.015))
            tri(made[n]).export(f"{OUT}/bases/{style}/base_{n:02d}.stl")
    if style == "mixed":
        unit = lambda files, ranks: [made[number(r, f)] for r in ranks for f in files]
        plate(unit(range(1, 6), range(1, 5)), 5, OUT + "/plate_unit_of_20.stl")
        plate(unit(range(1, 7), range(1, 6)), 6, OUT + "/plate_unit_of_30.stl")
        plate(unit((7, 8), range(1, 6)), 5, OUT + "/plate_extra_10_for_unit_of_40.stl")


if __name__ == "__main__":
    for s in sys.argv[1:] or STYLES:
        make(s)
