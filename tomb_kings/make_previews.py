"""Draws the pictures for the site.  python3 make_previews.py [name ...]

Each one is 2400 px wide in preview/, with a 900 px copy in preview/small/ for small screens.
Run make_bases.py, make_filler.py and make_tray.py first. The drawing is done by render.py, which needs
Blender's Python package: pip install bpy. If that's in another Python, set BPY to its path.
"""
import json
import os
import subprocess
import sys
import tempfile
from multiprocessing import Pool
import numpy as np
import trimesh
from PIL import Image
import paint
from make_bases import GAP, OUT, number, tri
from make_filler import FILLERS, style_of
from make_tray import FLOOR, TRAYS, blend, tray
from person import person
from sand import BASE, FILES, STYLES, sand_height

HERE = os.path.dirname(os.path.abspath(__file__))
WIDE, SMALL = 2400, 900
FROM, LIGHT = (-.36, -1, .5), (-105, -38, 62)       # where the camera and the sun are, seen from the piece
TRAY_SHOTS = {"tray_mixed": ("10", "mixed"), "tray_track": ("10", "track"), "tray_empty": ("10", "mixed"),
              "tray_spaced": ("spaced", "lane"), "tray_12": ("12", "meadow")}
GROUNDS = {("sand_" if s not in paint.BARE else "ground_") + s: s for s in STYLES}
UNITS = {"bases": ("mixed", ()), "bases_with_filler": ("mixed", ("coffins",)),
         "forest": ("forest", ("tree_14", "tree_17", "tree_21", "tree_25", "tree_29"))}


def sheet(style, r, f, x, y, z=0, files=1, ranks=1, step=.09):
    """Bases as a fine grid with sides, so the colours stay sharp. x, y is the front left corner."""
    e = GAP / 2
    u, v = (np.concatenate([k * BASE + np.linspace(e, BASE - e, round(BASE / step)) for k in range(n)]) for n in (files, ranks))
    u, v = (np.r_[a[0], a[0], a, a[-1], a[-1]] for a in (u, v))              # two outer rings make the sides
    U, V = np.meshgrid(u, v)
    X, Y = U + (f - 1) * BASE, V + (r - 1) * BASE
    Z = sand_height(X, Y, style)
    Z[[0, -1]] = 0
    Z[:, [0, -1]] = 0
    n = len(u)
    a = (np.arange(len(v) - 1)[:, None] * n + np.arange(n - 1)).ravel()
    col, wet = paint.ground_at(style, X, Y)
    for k in (0, 1, -1, -2):
        col[k], col[:, k], wet[k], wet[:, k] = paint.rgb(paint.RIM), paint.rgb(paint.RIM), 0, 0
    return dict(v=np.stack([U + x, V + y, Z + z], -1).reshape(-1, 3), f=np.stack([a, a + 1, a + n + 1, a + n], 1),
                col=col.reshape(-1, 3), wet=np.ravel(wet), kind="sand")


def filler(name, x=0, y=0):
    m = trimesh.load(f"{OUT}/{FILLERS[name][0]}.stl")
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, .9, max_iter=12)
    m = trimesh.Trimesh(v, f)
    v, f, col = paint.split_sides(np.asarray(m.vertices), np.asarray(m.faces), paint.filler_colours(name, m.vertices))
    return dict(v=v + [x, y, 0], f=f, col=col, wet=np.zeros(len(v)), kind="paint")


def tray_part(kind, style):
    t, m = TRAYS[kind], tri(tray(kind, style))
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 1.2, max_iter=14)
    m = trimesh.Trimesh(v, f)
    x, y = m.vertices[:, 0], m.vertices[:, 1]
    known = {}                              # each base's share is worked out once and used for all four layers

    def layer(k):
        turn = iter(range(len(t.spots)))

        def value(a, b):
            i = next(turn)
            if i not in known:
                known[i] = np.column_stack(paint.ground_at(style, a, b))
            return known[i][:, k]
        return blend(t, x, y, value)
    col, wet = np.stack([layer(k) for k in range(3)], 1), layer(3)
    n = len(x)
    v, f, col = paint.split_sides(np.asarray(m.vertices), np.asarray(m.faces), col)
    return dict(v=v, f=f, col=col, wet=np.r_[wet, np.zeros(len(v) - n)], kind="sand")


BODY, POOL = person(), None


def figure(style, r, f, x, y, z=0):
    at = [x + BASE / 2, y + BASE / 2, z + float(sand_height((f - .5) * BASE, (r - .5) * BASE, style)) - .15]
    return dict(v=BODY.vertices + at, f=BODY.faces, kind="figure")


def scene(name):
    """The parts of a picture, and how to take it."""
    if name in GROUNDS:                     # straight down on a whole unit
        parts = POOL.starmap(sheet, [(GROUNDS[name], r, f, (f - 1) * BASE, (r - 1) * BASE, 0, 1, 1, .1) for r in range(1, 6) for f in range(1, 7)], 1)
        return parts, {"w": WIDE, "h": WIDE * 5 // 6, "above": 150, "light": (-75, 85, 48)}
    if name in TRAY_SHOTS:
        kind, style = TRAY_SHOTS[name]
        parts = [tray_part(kind, style)]
        if name != "tray_empty":
            for r, f, x, y in TRAYS[kind].spots:
                parts.append(figure(style, r, f, x, y, FLOOR))
            parts += POOL.starmap(sheet, [(style, r, f, x, y, FLOOR) for r, f, x, y in TRAYS[kind].spots], 1)
        return parts, {"w": WIDE, "h": WIDE * 2 // 3, "from": (-.5, -1, .8), "light": LIGHT}
    if name in UNITS:
        style, names = UNITS[name]
        parts, full = [], set()
        for n in names:
            _fn, files, ranks, f0, r0, *_ = FILLERS[n]
            parts.append(filler(n, (f0 - 1) * BASE, (r0 - 1) * BASE))
            full |= {(r0 + k, f0 + i) for i in range(files) for k in range(ranks)}
        for r in range(1, 6):
            for f in range(1, 7):
                if (r, f) not in full:
                    parts.append(sheet(style, r, f, (f - 1) * BASE, (r - 1) * BASE))
                    if name == "forest":
                        parts.append(figure(style, r, f, (f - 1) * BASE, (r - 1) * BASE))
        return parts, {"w": WIDE, "h": WIDE * 3 // 5, "from": (-.45, -1, .62), "light": LIGHT}
    _fn, files, ranks, f0, r0, _h, _s, _d, *more = FILLERS[name]
    style, free = style_of(name), list(more[0].get("free", ()) if more else ())
    parts = [filler(name)]
    for i, k in [(-1, k) for k in range(ranks)] + free:         # a file of bases beside it, and a few people for size
        f = (f0 + i - 1) % FILES + 1
        parts.append(sheet(style, r0 + k, f, 25 * i, 25 * k))
        if (i, k) == (-1, 0) or (i, k) in free:
            parts.append(figure(style, r0 + k, f, 25 * i, 25 * k))
    return parts, {"w": WIDE, "h": WIDE * 4 // 5, "from": ((.05 if name == "cottage" else .2) if free else FROM[0], *FROM[1:]), "light": LIGHT}


def shot(name):
    with tempfile.TemporaryDirectory() as tmp:
        parts, job = scene(name)
        job["parts"] = []
        for i, p in enumerate(parts):
            job["parts"].append(f"{tmp}/{i}.npz")
            np.savez(job["parts"][-1], **p)
        json.dump(dict(job, out=f"{tmp}/out.png"), open(f"{tmp}/job.json", "w"))
        run = subprocess.run([os.environ.get("BPY", sys.executable), f"{HERE}/render.py", f"{tmp}/job.json"], capture_output=True, text=True)
        if not os.path.exists(f"{tmp}/out.png"):
            raise RuntimeError(name + run.stdout[-1500:] + run.stderr[-3000:])
        im = Image.open(f"{tmp}/out.png").convert("RGB")
        for size, folder in ((WIDE, ""), (SMALL, "small/")):
            im.resize((size, round(im.height * size / im.width)), Image.LANCZOS).save(f"{HERE}/preview/{folder}{name}.jpg", quality=86, optimize=True, progressive=True)
    print(name, flush=True)


if __name__ == "__main__":
    os.makedirs(HERE + "/preview/small", exist_ok=True)
    every = [n for n in FILLERS if n not in ("scarab_right", "well_right")] + list(TRAY_SHOTS) + list(UNITS) + list(GROUNDS)
    with Pool() as POOL:
        for n in sys.argv[1:] or every:
            shot(n)                         # Blender uses every core by itself
