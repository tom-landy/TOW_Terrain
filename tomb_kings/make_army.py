"""The print files for the army display, from the layout in army.py.  python3 make_army.py

Writes stl/army/: a zip for each tray with its bases, the scenery pieces, a test block, and one zip with everything.
Ranked blocks sit in one open pocket, single models in sloped ones. Needs preview/army.jpg and army_plan.jpg from army.py.
"""
import glob
import os
import shutil
import tempfile
import zipfile
from multiprocessing import Pool
import numpy as np
import manifold3d as m3
import trimesh
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
import army
from make_bases import GAP, box, heightfield, on_edge, plate, tri
from make_tray import FIT
from sand import BASE, _ease

FLOOR = 1.2         # thinnest tray floor
THIN = 1.5          # thinnest base. No magnet holes, they would need another 2 mm
FIT_TOP, SLOPE = .65, 1.5      # low pockets need less room at the top than the skirmish trays
PUSH_D = 8.0        # smaller holes than the skirmish trays, to keep a thin floor stiff
ROOM = 1.5          # spare on each side of a ranked block, so 3 mm across it
SIDE = .1           # taken off each side of a piece so they push together
FONT = FontProperties(family="DejaVu Sans", weight="bold")


def ground(X, Y, spot=None):
    z = army.lay(X, Y)[0] + army.UP
    if spot:                                            # flatter in the middle, where the model stands
        a, b, w, d, _ = spot
        cx, cy = a + w / 2, b + d / 2
        near = np.clip((.96 - np.maximum(np.abs(X - cx) / w, np.abs(Y - cy) / d) * 2) / .5, 0, 1) if w != BASE else np.clip((.96 - np.hypot(X - cx, Y - cy) / (w / 2)) / .6, 0, 1)
        t = _ease(near)
        z = z + .75 * t * ((z * t).sum() / t.sum() - z)
    return z


def surface(x0, y0, x1, y1, step, spot=None):
    xs, ys = (np.linspace(a, b, int(round((b - a) / step)) + 1) for a, b in ((x0, x1), (y0, y1)))
    return xs, ys, ground(*np.meshgrid(xs, ys), spot)


def words(s, size, depth):
    """Letters as a solid from 1 mm below 0 to depth above it, centred."""
    c = m3.CrossSection([p[:-1][::-1] for p in TextPath((0, 0), s, size=size, prop=FONT).to_polygons()])      # font outlines run the other way round
    a, b, a1, b1 = c.bounds()
    return m3.Manifold.extrude(c.translate([-(a + a1) / 2, -(b + b1) / 2]), depth + 1).translate([0, 0, -1])


# points to the front, for the underside. 12 mm long, its tip 10 mm in front of the middle
ARROW = m3.Manifold.extrude(m3.CrossSection([[(-1, 2), (-1, -5), (-3.6, -5), (0, -10), (3.6, -5), (1, -5), (1, 2)]]), 1.5).translate([0, 0, -1])


def front(s, x, y):
    """The tray's letter and which side is the front, cut into the underside at its front edge."""
    t = words(s + " FRONT", 8, .4).mirror([1, 0, 0])
    w = t.bounding_box()[3] + 7
    return m3.Manifold.batch_boolean([t] + [ARROW.scale([.75, .75, .8]).translate([k * w, 3, 0]) for k in (-1, 1)], m3.OpType.Add).translate([x, y, 0])


def floors(p):
    """Height of the pocket floor under each spot. A ranked block shares one."""
    low = []
    for s in p[6]:
        a, b, w, d, _ = s
        low.append(surface(a, b, a + w, b + d, .5, s)[2].min())
    if p[0] in RANKED:
        low = [min(low)] * len(low)
    z = [max(FLOOR, np.floor((h - THIN) * 5) / 5) for h in low]
    return z


RANKED = {b[0] for b in army.BLOCKS}
label = lambda p, i: p[0] if p[6][i][2] != BASE else p[0] + str((p[7][i] if len(p) > 7 else i) + (p[6][0][2] == BASE))


def base(p, i, floor):
    a, b, w, d, _ = s = p[6][i]
    g = GAP / 2
    xs, ys, z = surface(a + g, b + g, a + w - g, b + d - g, .3, s)
    m = heightfield(xs - a - w / 2, ys - b - d / 2, z - floor)
    big = w != BASE
    cut = words(label(p, i), 9 if big else 6.4, .5).mirror([1, 0, 0]).translate([0, 12 if big else 7.2, 0]) + ARROW
    return (m - cut).simplify(.04)


def tray(p, z):
    n, x, y, w, d, _, spots = p[:7]
    m = heightfield(*surface(x + SIDE, y + SIDE, x + w - SIDE, y + d - SIDE, .35)).simplify(.04)
    cut = [front(n, x + w / 2, y + 6.5)]
    if n in RANKED:
        a, b = min(s[0] for s in spots), min(s[1] for s in spots)
        a1, b1 = max(s[0] + s[2] for s in spots), max(s[1] + s[3] for s in spots)
        cut.append(box(a - ROOM, b - ROOM, a1 + ROOM, b1 + ROOM, z[0], 60))
    for i, (s, f) in enumerate(zip(spots, z)):
        a, b, sw, sd, _ = s
        if n not in RANKED:
            sq = lambda fit, lo, h: box(a + GAP / 2 - fit, b + GAP / 2 - fit, a + sw - GAP / 2 + fit, b + sd - GAP / 2 + fit, lo, lo + h)
            cut.append(m3.Manifold.batch_hull([sq(FIT, f, .01), sq(FIT_TOP, f + SLOPE, 40)]))
        cx, cy = a + sw / 2, b + sd / 2
        for dy in ((-35, 35) if sd > 90 else (0,)):
            cut.append(m3.Manifold.cylinder(60, PUSH_D / 2, quality=64).translate([cx, cy + dy, -1]))
        # the label is cut into the floor
        cut.append(words(label(p, i), 5 if sw == BASE else 9, 1.0).translate([cx, cy + (8.5 if sw == BASE else 0), f + .6]))
    return m - m3.Manifold.batch_boolean(cut, m3.OpType.Add)


def scenery(i, r):
    m = heightfield(*surface(r[0] + SIDE, r[1] + SIDE, r[2] - SIDE, r[3] - SIDE, .35)).simplify(.04)
    cut = words(f"S{i}", 11, .6).mirror([1, 0, 0]) + ARROW.translate([-15, 4, 0]) + ARROW.translate([15, 4, 0])
    return m - cut.translate([(r[0] + r[2]) / 2, (r[1] + r[3]) / 2, 0])


def flat(m):
    b = m.bounding_box()
    return m.translate([-b[0], -b[1], -b[2]])


def row(ms, gap=6.0):
    out, x = [], 0
    for m in ms:
        out.append(flat(m).translate([x, 0, 0]))
        x += flat(m).bounding_box()[3] + gap
    return trimesh.util.concatenate([tri(m) for m in out])


def solid(m, path, bodies=1):
    t = tri(m) if isinstance(m, m3.Manifold) else m
    assert t.is_watertight and t.body_count == bodies, (path, t.is_watertight, t.body_count)
    assert max(t.extents[:2]) <= 220, (path, t.extents)
    t.export(path)
    return t


def build(job):
    out, kind, i = job
    if kind == "scenery":
        r = army.rest()[i]
        t = solid(flat(scenery(i + 1, r)), f"{out}/scenery/S{i + 1}.stl")
        return f"S{i + 1} {t.extents.round(1)} {t.volume / 1000:.0f} cm3"
    p = army.pieces()[i]
    z, n, who = floors(p), p[0], p[5].lower().replace(" + ", "_").replace(" ", "_")
    if kind == "test":                                  # the front left corner of the spearmen
        use = [0, 1, 2, 6, 7, 8]
        q = (n, p[1], p[2], 83, 58, "", [p[6][k] for k in use], use)
        solid(flat(tray(q, z)), f"{out}/test_first/test_tray_3x2.stl")
        plate([on_edge(base(p, k, z[k])) for k in use], 6, f"{out}/test_first/test_bases_A1-3_A7-9.stl")
        return "test block"
    T = tray(p, z)
    B = [base(p, k, z[k]) for k in range(len(z))]
    at = [b.translate([s[0] + s[2] / 2, s[1] + s[3] / 2, f + .02]) for b, s, f in zip(B, p[6], z)]
    hit = max((T ^ b).volume() for b in at)
    twins = max([(at[k] ^ at[j]).volume() for k in range(len(at)) for j in range(k)] or [0])
    assert hit < 1e-3 and twins < 1e-3, (n, hit, twins)
    t = solid(flat(T), f"{out}/trays/{n}_{who}.stl")
    small, big = ([b for b, s in zip(B, p[6]) if (s[2] == BASE) == k] for k in (True, False))
    if small:
        plate([on_edge(b) for b in small], 12, f"{out}/bases/{n}_bases.stl")
    if big:
        solid(row(big), f"{out}/bases/{n}_{'machine' if small else 'chariot'}_base.stl")
    thick = [b.bounding_box()[5] for b in B]
    return f"{n} tray {t.extents.round(1)} {t.volume / 1000:.0f} cm3, {len(B)} bases {min(thick):.1f} to {max(thick):.1f} mm thick, floor {min(z):.1f} to {max(z):.1f}"


README = """ARMY DISPLAY, 72 x 35 cm. Version 2, thinner bases and trays

Version 1 bases don't fit version 2 trays, so don't mix them.

plan.jpg shows where every tray goes. The front of the display is the bottom of the plan.

PRINT THIS FIRST: test_first/
  test_tray_3x2.stl and test_bases_A1-3_A7-9.stl. Put the six bases in, then lift one out by its model.
  The bases are real ones from tray A, so keep them. The small tray is only for the test.

trays/     one for each unit, A to R. Print flat.
bases/     the bases for each tray. The 25 mm ones stand on edge: print them that way, with a 5 mm brim.
           The 60 x 120 mm ones print flat.
scenery/   S1 to S8. They only fill the gaps in the display, so leave them off the table in a game.

Everything fits a 220 x 220 mm bed. No supports.

Each 25 mm base has its tray letter and number underneath, and so does its place in the tray. The arrow
under a base points to the front of the tray. Each tray says FRONT underneath, along its front edge. There are no magnet holes, because the bases are too thin for them.
Number 1 is front left. Count to the right, then go back a row.
Trays C and D have spare places at the back right (C23 and C24, D17 to D20) for unit fillers later.
"""


def pack(path, files):
    """files: (name in the zip, file). Dates are fixed so the same files give the same zip."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, f in sorted(files):
            z.writestr(zipfile.ZipInfo(name), open(f, "rb").read(), zipfile.ZIP_DEFLATED, 9)


if __name__ == "__main__":
    army.check()
    dest, here = army.HERE + "/stl/army", army.HERE + "/preview/"
    os.makedirs(dest, exist_ok=True)
    with tempfile.TemporaryDirectory() as out:
        for k in ("trays", "bases", "scenery", "test_first"):
            os.makedirs(f"{out}/{k}")
        jobs = [(out, "test", 0)] + [(out, "tray", i) for i in range(len(army.pieces()))] + [(out, "scenery", i) for i in range(len(army.rest()))]
        with Pool() as pool:
            for r in pool.imap_unordered(build, jobs, 1):
                print(r, flush=True)
            open(out + "/README.txt", "w").write(README)
            shutil.copy(here + "army_plan.jpg", out + "/plan.jpg")
            shutil.copy(here + "army.jpg", out + "/picture.jpg")
            every = [(os.path.relpath(f, out), f) for f in glob.glob(out + "/**", recursive=True) if os.path.isfile(f)]
            packs = [(f"{dest}/army_display.zip", [("army_display_v2/" + n, f) for n, f in every]),
                     (f"{dest}/test_first.zip", [(os.path.basename(n), f) for n, f in every if n.startswith("test_first")])]
            for p in army.pieces():
                packs.append((f"{dest}/tray_{p[0]}.zip", [(os.path.basename(n), f) for n, f in every if os.path.basename(n).startswith(p[0] + "_")]))
            pool.starmap(pack, packs, 1)
        for f in glob.glob(out + "/scenery/*.stl"):
            shutil.copy(f, dest)
