"""Compact viewer data for the site: site/sand/ and site/fillers/."""
import json, os, sys
import numpy as np, trimesh, fast_simplification
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(R, "tomb_kings"))
from sand import BASE, FILES, RANKS, STYLES, sand_height, relief
from make_bases import GAP
from make_filler import FILLERS, style_of
from sculpt import Grid

N = 84                                   # samples per side, 16-bit heights in 1/1000 mm
s = np.linspace(GAP / 2, BASE - GAP / 2, N)
X, Y = np.meshgrid(s, s)
os.makedirs(os.path.join(R, "site/sand"), exist_ok=True)
for style in STYLES:
    h = [sand_height(X + f * BASE, Y + r * BASE, style) for r in range(RANKS) for f in range(FILES)]
    bare = [relief(X + f * BASE, Y + r * BASE, style)[1] for r in range(RANKS) for f in range(FILES)]
    with open(os.path.join(R, f"site/sand/{style}.bin"), "wb") as o:      # heights, then u8 bare ground
        np.round(np.array(h) * 1000).astype("<u2").tofile(o)
        np.round(np.array(bare) * 255).astype("u1").tofile(o)

os.makedirs(os.path.join(R, "site/fillers"), exist_ok=True)
info = {}
for name, (fn, files, ranks, file0, rank0, _h, _s, drift) in FILLERS.items():
    m = trimesh.load(os.path.join(R, f"tomb_kings/stl/{fn}.stl"))
    v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=65000)
    with open(os.path.join(R, f"site/fillers/{name}.bin"), "wb") as o:   # counts, u32 faces, u16 xyz in 1/600 mm, u8 stone, u8 bare ground
        np.array([len(v), len(f)], "<u4").tofile(o)
        f.astype("<u4").tofile(o)
        np.round(np.clip(v, 0, None) * 600).astype("<u2").tofile(o)
        g = Grid.__new__(Grid)          # only the sand level is needed, not the voxels
        g.sx, g.sy, g.ox, g.oy, g.drift = files * BASE, ranks * BASE, (file0 - 1) * BASE, (rank0 - 1) * BASE, drift
        g.style = style_of(name)
        stone = v[:, 2] - g.surface(v[:, 0].astype(float), v[:, 1].astype(float))
        np.round(np.clip((stone - .15) / .5, 0, 1) * 255).astype("u1").tofile(o)
        np.round(g.surface(v[:, 0].astype(float), v[:, 1].astype(float), bare=True) * 255).astype("u1").tofile(o)
    info[name] = dict(stl=fn + ".stl", files=files, ranks=ranks, file=file0, rank=rank0)
json.dump(info, open(os.path.join(R, "web/fillers.json"), "w"), indent=1)
