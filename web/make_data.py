"""Compact viewer data for the site: site/sand/, site/fillers/ and site/trays/."""
import json, os, sys
from multiprocessing import Pool
import numpy as np, trimesh, fast_simplification
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(R, "tomb_kings"))
from sand import BASE, FILES, RANKS, STYLES, sand_height, relief, turf, accent, VARIED
from make_bases import GAP
from make_filler import FILLERS, style_of
from sculpt import Grid
import make_tray as tray

N = 112                                  # samples per side, 16-bit heights in 1/1000 mm
s = np.linspace(GAP / 2, BASE - GAP / 2, N)
X, Y = np.meshgrid(s, s)
os.makedirs(os.path.join(R, "site/sand"), exist_ok=True)
for style in STYLES:
    h = [sand_height(X + f * BASE, Y + r * BASE, style) for r in range(RANKS) for f in range(FILES)]
    bare = [relief(X + f * BASE, Y + r * BASE, style)[1] for r in range(RANKS) for f in range(FILES)]
    with open(os.path.join(R, f"site/sand/{style}.bin"), "wb") as o:      # heights, then u8 bare ground and u8 grass
        np.round(np.array(h) * 1000).astype("<u2").tofile(o)
        np.round(np.array(bare) * 255).astype("u1").tofile(o)
        grass = [turf(X + f * BASE, Y + r * BASE, style) for r in range(RANKS) for f in range(FILES)]
        np.round(np.array(grass) * 255).astype("u1").tofile(o)
        if style in VARIED:                          # and u8 second colour
            np.round(np.array([accent(X + f * BASE, Y + r * BASE, style) for r in range(RANKS) for f in range(FILES)]) * 255).astype("u1").tofile(o)

os.makedirs(os.path.join(R, "site/fillers"), exist_ok=True)
info = {}
for name, (fn, files, ranks, file0, rank0, _h, _s, drift, *more) in FILLERS.items():
    m = trimesh.load(os.path.join(R, f"tomb_kings/stl/{fn}.stl"))
    v, f = m.vertices.astype("f4"), m.faces
    goal = 130000 if files * ranks > 1 else 50000
    if len(f) > goal:
        v, f = fast_simplification.simplify(v, f, target_count=goal)
    with open(os.path.join(R, f"site/fillers/{name}.bin"), "wb") as o:   # counts, u32 faces, u16 xyz in 1/600 mm, u8 stone, u8 bare ground, u8 grass
        np.array([len(v), len(f)], "<u4").tofile(o)
        f.astype("<u4").tofile(o)
        np.round(np.clip(v, 0, None) * 600).astype("<u2").tofile(o)
        g = Grid.__new__(Grid)          # only the sand level is needed, not the voxels
        g.sx, g.sy, g.ox, g.oy, g.drift = files * BASE, ranks * BASE, (file0 - 1) * BASE, (rank0 - 1) * BASE, drift
        g.style, g.free, g.turn, g.centre = style_of(name), (), 0, None
        g.files, g.ranks = files, ranks
        g.__dict__.update(more[0] if more else {})
        stone = v[:, 2] - g.surface(v[:, 0].astype(float), v[:, 1].astype(float))
        np.round(np.clip((stone - .15) / .5, 0, 1) * 255).astype("u1").tofile(o)
        np.round(g.surface(v[:, 0].astype(float), v[:, 1].astype(float), bare=True) * 255).astype("u1").tofile(o)
        np.round(turf(v[:, 0].astype(float) + g.ox, v[:, 1].astype(float) + g.oy, g.style) * 255).astype("u1").tofile(o)
    info[name] = dict(stl=fn + ".stl", files=files, ranks=ranks, file=file0, rank=rank0, style=style_of(name))
    if g.free:
        info[name]["free"] = g.free             # squares inside the block left for models
json.dump(info, open(os.path.join(R, "web/fillers.json"), "w"), indent=1)

os.makedirs(os.path.join(R, "site/trays"), exist_ok=True)


def tray_data(style):                    # same layout as a filler, but xyz in 1/250 mm because it is wider, and second colour in place of stone
    for kind, t in tray.TRAYS.items():
        m = tray.tri(tray.tray(kind, style))
        v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=min(80000, len(m.faces) - 1))
        x, y = v[:, 0].astype(float), v[:, 1].astype(float)
        with open(os.path.join(R, f"site/trays/{kind}_{style}.bin"), "wb") as o:
            np.array([len(v), len(f)], "<u4").tofile(o)
            f.astype("<u4").tofile(o)
            np.round(np.clip(v, 0, None) * 250).astype("<u2").tofile(o)
            for value in (lambda a, b: accent(a, b, style), lambda a, b: relief(a, b, style)[1], lambda a, b: turf(a, b, style)):
                np.round(np.clip(tray.blend(t, x, y, value), 0, 1) * 255).astype("u1").tofile(o)


with Pool(4) as pool:
    pool.map(tray_data, STYLES, 1)
json.dump({kind: dict(files=t.files, ranks=t.ranks, width=t.sx, depth=t.sy, floor=tray.FLOOR,
                      spots=[dict(r=r, f=f, x=x + BASE / 2 - t.sx / 2, y=y + BASE / 2 - t.sy / 2) for r, f, x, y in t.spots])
           for kind, t in tray.TRAYS.items()}, open(os.path.join(R, "web/trays.json"), "w"), indent=1)
