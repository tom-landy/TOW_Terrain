"""Draws the pictures for the site.  python3 make_previews.py [name ...]

Each one is 2400 px wide in preview/, with a 900 px copy in preview/small/ for small screens.
Run make_bases.py, make_filler.py and make_tray.py first. forest.jpg is a screenshot of the site.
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
from make_bases import OUT, base, number, tri
from make_filler import FILLERS, style_of
from make_tray import FLOOR, TRAYS, tray
from sand import BASE, STYLES, accent, relief, sand_height, turf

HERE = os.path.dirname(os.path.abspath(__file__))
WIDE, SMALL = 2400, 900
CLAY, BASES, GREY = "#d8c49a", "#cbb083", "#8090a0"
TRAY_SHOTS = {                              # tray, ground, camera, looking at, lens
    "tray_mixed": ("10", "mixed", (45, -125, 120), (98, 32, 14), 44),
    "tray_track": ("10", "track", (45, -125, 120), (98, 32, 14), 44),
    "tray_empty": ("10", "mixed", (103, -75, 170), (103, 32, 0), 50),
    "tray_spaced": ("spaced", "lane", (60, -150, 140), (122, 32, 14), 47),
    "tray_12": ("12", "meadow", (45, -125, 145), (100, 48, 12), 47)}
SOIL = {"paving": (196, 182, 156), "mud": (150, 118, 88), "rock": (176, 128, 84), "forest": (112, 84, 56), "path": (112, 84, 56),
        "track": (136, 104, 72), "field": (128, 92, 62), "street": (150, 146, 138), "lane": (136, 104, 72), "meadow": (136, 104, 72),
        "stream": (136, 110, 80), "farmyard": (118, 88, 60), "flags": (136, 104, 72), "burnt": (104, 98, 92), "bones": (206, 172, 120),
        "ruins": (206, 172, 120)}
SECOND = {"meadow": (170, 168, 160), "stream": (96, 140, 150), "farmyard": (214, 182, 100), "flags": (168, 164, 154),
          "burnt": (176, 96, 70), "bones": (240, 232, 210), "ruins": (196, 182, 156)}
GROUNDS = {("sand_" if s not in SOIL else "ground_") + s: s for s in STYLES}


def person(x, y, z):
    """A plain 30 mm figure, for judging size."""
    parts = [trimesh.creation.cylinder(r, segment=[a, b], sections=48) for a, b, r in (
        ((-2.2, 0, 0), (-1.6, 0, 13), 1.5), ((2.2, 0, 0), (1.6, 0, 13), 1.5), ((0, 0, 14), (0, 0, 22), 3),
        ((-4, 0, 22), (-5, 0, 13), 1.1), ((4, 0, 22), (5, 0, 13), 1.1))]
    parts.append(trimesh.creation.icosphere(subdivisions=4, radius=2.8).apply_translation([0, 0, 27.2]))
    return trimesh.util.concatenate(parts).apply_translation([x, y, z - .2])


def flat(style, r, f, x, y, z=0):
    return tri(base(r, (f - 1) % 6 + 1, style)).apply_translation([x + BASE / 2, y + BASE / 2, z])


def level(style, r, f):
    return float(sand_height((f - .5) * BASE, (r - .5) * BASE, style))


def save(im, name):
    for size, folder in ((WIDE, ""), (SMALL, "small/")):
        im.resize((size, round(im.height * size / im.width)), Image.LANCZOS).save(f"{HERE}/preview/{folder}{name}.jpg", quality=86, optimize=True, progressive=True)


PX, TILE = 2400, 100                        # ground pictures are worked out at this width, a square at a time


def ground_tile(job):
    name, i, j = job
    style, g = GROUNDS[name], 150 / PX
    x, y = np.meshgrid((np.arange(i - 1, i + TILE + 1)) * g, 125 - np.arange(j - 1, j + TILE + 1) * g)       # one extra all round, for the slopes
    h = sand_height(x, y, style)
    x, y = x[1:-1, 1:-1], y[1:-1, 1:-1]
    m, grass, second = relief(x, y, style)[1][..., None], turf(x, y, style)[..., None], accent(x, y, style)[..., None]
    gy, gx = (h[2:, 1:-1] - h[:-2, 1:-1]) / (2 * g), (h[1:-1, 2:] - h[1:-1, :-2]) / (2 * g)
    light = np.clip((gx * .45 + gy * -.75 + .6) / np.sqrt(gx ** 2 + gy ** 2 + 1), 0, 1)[..., None]
    soil = np.array(SOIL.get(style, (0, 0, 0))) * (1 - grass) + np.array([124, 132, 66]) * grass
    colour = np.array([235, 200, 145]) * (1 - m) + (soil * (1 - second) + np.array(SECOND.get(style, (0, 0, 0))) * second) * m
    a = (np.clip(light * 1.25, 0, 1) * colour).astype("u1")
    a[(np.abs((x + .06) % 25) < .12) | (np.abs((y + .06) % 25) < .12)] = [70, 50, 30]      # joins between bases
    return i, j, a


def ground(name, pool):
    """The ground seen from above, lit from the back left."""
    out = np.zeros((PX * 5 // 6, PX, 3), "u1")
    for i, j, a in pool.imap_unordered(ground_tile, [(name, i, j) for j in range(0, PX * 5 // 6, TILE) for i in range(0, PX, TILE)], 9):
        out[j:j + TILE, i:i + TILE] = a
    save(Image.fromarray(out), name)


def scene(name, put):
    """put(mesh, colour) adds a part. Returns the camera for the shot."""
    if name in TRAY_SHOTS:
        kind, style, cam, at, fov = TRAY_SHOTS[name]
        put(tri(tray(kind, style)), CLAY)
        if name != "tray_empty":
            for r, f, x, y in TRAYS[kind].spots:
                put(flat(style, r, f, x, y, FLOOR), BASES)
                put(person(x + BASE / 2, y + BASE / 2, FLOOR + level(style, r, f)), GREY)
        return dict(w=900, h=600, cam=cam, at=at, fov=fov, light=(-90, -110, 95))
    if name.startswith("bases"):
        out = (14, 15, 16, 20, 21, 22) if name != "bases" else ()
        for r in range(1, 6):
            for f in range(1, 7):
                if number(r, f) not in out:
                    put(flat("mixed", r, f, (f - 1) * BASE, (r - 1) * BASE), CLAY)
        if out:
            put(trimesh.load(f"{OUT}/{FILLERS['coffins'][0]}.stl").apply_translation([25, 50, 0]), CLAY)
            return dict(w=900, h=540, cam=(20, -105, 100), at=(75, 62, 8), fov=42, light=(-110, -90, 90))
        return dict(w=900, h=540, cam=(20, -95, 105), at=(75, 55, 0), fov=42, light=(-120, -60, 60))
    fn, files, ranks, f0, r0, _h, _s, _d, *more = FILLERS[name]
    style, free = style_of(name), list(more[0].get("free", ()) if more else ())
    m = trimesh.load(f"{OUT}/{fn}.stl")
    x, y, z = m.extents
    put(m, CLAY)
    for i, k in [(-1, k) for k in range(ranks)] + free:                # a file of bases beside it, and a few people
        put(flat(style, r0 + k, f0 + i, 25 * i, 25 * k), BASES)
        if (i, k) == (-1, 0) or (i, k) in free:
            put(person(25 * i + 12.5, 25 * k + 12.5, level(style, r0 + k, f0 + i)), GREY)
    at = (x / 2 - 8, y / 2, z * (.47 if z > 90 else .42))
    away = 60 + (x + y) / 4 + (max(z - 60, 0) * (1 if z > 90 else .67))
    fov = 50 if x < 30 else 44 if x < 60 else 48 if x < 90 else 52
    side = (6 if name == "cottage" else 20) if free else -30             # so nobody is hidden behind the turned ones
    return dict(w=900, h=720, cam=(at[0] + side, at[1] - away - 18, 36 + at[2]), at=at, fov=fov, light=(-90, -110, 95))


def shot(name):
    with tempfile.TemporaryDirectory() as tmp:
        parts = {}
        shot_ = scene(name, lambda m, colour: parts.setdefault(colour, []).append(m))
        files = []
        for i, (colour, meshes) in enumerate(parts.items()):
            trimesh.util.concatenate(meshes).export(f"{tmp}/{i}.stl")
            files.append([f"{tmp}/{i}.stl", 0, 0, 0, colour])
        json.dump([dict(shot_, out=f"{tmp}/out.png", scale=3, parts=files)], open(f"{tmp}/jobs.json", "w"), default=float)
        subprocess.run(["node", f"{HERE}/../web/render.js", f"{tmp}/jobs.json"], check=True)
        save(Image.open(f"{tmp}/out.png").convert("RGB"), name)


if __name__ == "__main__":
    os.makedirs(HERE + "/preview/small", exist_ok=True)
    every = [n for n in FILLERS if n not in ("scarab_right", "well_right")] + list(TRAY_SHOTS) + ["bases", "bases_with_filler"] + list(GROUNDS)
    names = sys.argv[1:] or every
    with Pool(3) as pool:
        list(pool.imap_unordered(shot, [n for n in names if n not in GROUNDS], 1))
    with Pool() as pool:
        for n in names:
            if n in GROUNDS:
                ground(n, pool)
    print(len(names), "pictures")
