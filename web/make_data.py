"""Compact viewer data for the site: site/bases.bin and site/filler.bin."""
import os, sys
import numpy as np, trimesh, fast_simplification
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(R, "tomb_kings"))
from sand import BASE, FILES, RANKS, sand_height
from make_bases import GAP

N = 84                                   # samples per side, 16-bit heights in 1/1000 mm
s = np.linspace(GAP / 2, BASE - GAP / 2, N)
X, Y = np.meshgrid(s, s)
h = [sand_height(X + f * BASE, Y + r * BASE) for r in range(RANKS) for f in range(FILES)]
np.round(np.array(h) * 1000).astype("<u2").tofile(os.path.join(R, "site/bases.bin"))

m = trimesh.load(os.path.join(R, "tomb_kings/stl/filler_75x50_fallen_king.stl"))
v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=70000)
with open(os.path.join(R, "site/filler.bin"), "wb") as o:   # counts, u16 xyz in 1/800 mm, u32 faces
    np.array([len(v), len(f)], "<u4").tofile(o)
    f.astype("<u4").tofile(o)
    np.round(np.clip(v, 0, None) * 800).astype("<u2").tofile(o)
print(len(v), len(f))
