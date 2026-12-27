"""Checks the exported STLs: solid, sized, seams matching, printable.  python3 check.py [styles]"""
import glob, os, sys
import numpy as np, trimesh
from sand import *
from make_bases import OUT, GAP
from make_filler import FILLERS, style_of

def overhang(m, lim=50):
    """Area leaning more than lim degrees past vertical, bed face excluded."""
    down = -m.face_normals[:, 2]
    bad = (down > np.sin(np.radians(lim))) & (m.triangles_center[:, 2] > .3)
    return m.area_faces[bad].sum(), m.area

def edge(w, axis, hi):
    v = w.vertices; c = v[:, axis]
    k = (np.abs(c - (c.max() if hi else c.min())) < .03) & (v[:, 2] > 1)
    q = v[k][:, [1 - axis, 2]]; q = q[np.argsort(q[:, 0])]
    return np.interp(np.linspace(.2, 24.8, 100), q[:, 0], q[:, 1])
for style in [s for s in sys.argv[1:] if s in STYLES] or STYLES:
    tiles, bad = {}, []
    for p in sorted(glob.glob(f"{OUT}/bases/{style}/*.stl")):
        m = trimesh.load(p)
        n = int(p[-6:-4]); r, f = (n - 1) // FILES + 1, (n - 1) % FILES + 1
        if not (m.is_watertight and m.volume > 0 and m.body_count == 1): bad.append(p)
        o, a = overhang(m)
        w = m.copy(); w.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        w.apply_translation(-w.bounds[0] + [GAP / 2, GAP / 2, 0])
        tiles[r, f] = w, o / a, m.extents
    gap = []
    for (r, f), (w, *_) in tiles.items():      # wraps, so also proves files 7 and 8 fit
        gap.append(np.abs(edge(w, 0, 1) - edge(tiles[r, f % FILES + 1][0], 0, 0)).max())
        if style in GROUND and r == RANKS: continue      # road at the front, sand at the back
        gap.append(np.abs(edge(w, 1, 1) - edge(tiles[r % RANKS + 1, f][0], 1, 0)).max())
    e = np.array([t[2] for t in tiles.values()])
    g = np.linspace(0, 150, 1501); swap = 0          # step if a base from this set sits in the mixed set
    for q in range(FILES): swap = max(swap, np.abs(sand_height(q * 25 + .1, g[:1250] , style) - sand_height(q * 25 + .1, g[:1250])).max())
    for q in range(RANKS): swap = max(swap, np.abs(sand_height(g[:1500], q * 25 + .1, style) - sand_height(g[:1500], q * 25 + .1)).max())
    print("%-9s %d bases, faulty %s, width %.2f-%.2f, thickest %.1f, overhang %.1f%%, worst seam %.3f, step against mixed %.2f mm" % (
        style, len(tiles), bad, e[:, 1:].min(), e[:, 1:].max(), e[:, 0].max(), 100 * max(t[1] for t in tiles.values()), max(gap), swap))
for style in [s for s in sys.argv[1:] if s in STYLES] or ("mixed",) + GROUND:
  tilt = []
  for r in range(RANKS):
      for f in range(FILES):
          g = np.linspace(-6, 6, 25); X, Y = np.meshgrid(g, g); k = np.hypot(X, Y) < 6
          z = sand_height(X + (f + .5) * BASE, Y + (r + .5) * BASE, style)
          c = np.linalg.lstsq(np.c_[X[k], Y[k], np.ones(k.sum())], z[k], rcond=None)[0]
          tilt.append(np.degrees(np.arctan(np.hypot(*c[:2]))))
  print("standing spot tilt, %s: median %.1f, worst %.1f deg" % (style, np.median(tilt), max(tilt)))
for name, (fn, files, ranks, f0, r0, _h, _s, _d, *more) in ({} if sys.argv[1:] else FILLERS).items():
    fl = trimesh.load(f"{OUT}/{fn}.stl")
    o, a = overhang(fl, 55)
    v = fl.vertices - fl.bounds[0]
    worst = 0
    for ax, (n, org, other) in enumerate([(files, (f0 - 1) * BASE, (r0 - 1) * BASE), (ranks, (r0 - 1) * BASE, (f0 - 1) * BASE)]):
        k = (np.abs(v[:, 1 - ax]) < .03) & (v[:, 2] > 1.5)
        q = v[k]; q = q[np.argsort(q[:, ax])]
        t = np.linspace(1, n * BASE - 1, 300)
        for c in (more[0].get("free", ()) if more else ()):      # open corner squares have no rim
            if c[1 - ax] == 0:
                t = t[(t < c[ax] * BASE - .5) | (t > (c[ax] + 1) * BASE + .5)]
        want = sand_height(t + org, np.full(len(t), other + GAP / 2), style_of(name)) if ax == 0 else sand_height(np.full(len(t), other + GAP / 2), t + org, style_of(name))
        worst = max(worst, np.abs(np.interp(t, q[:, ax] + GAP / 2, q[:, 2]) - want).max())
    ok = fl.is_watertight and fl.body_count == 1
    print("%-13s %-22s solid %s  %.0f cm3  overhang %.1f%%  rim error %.3f mm" % (name, fl.extents.round(1), ok, fl.volume / 1000, 100 * o / a, worst))
