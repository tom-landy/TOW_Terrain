"""Distance-field sculpting: a voxel grid, basic shapes, and turning it into a mesh."""
import io

import trimesh
import os
from concurrent.futures import ThreadPoolExecutor
import manifold3d as m3
import numpy as np
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
from sand import BASE, sand_height, dune, relief
from make_bases import man, tri, box, underside, number, GAP

VOX = float(os.environ.get("VOX", 0.25))


class Grid:
    """Sample points for one filler, in mm from its front left corner."""

    def __init__(self, files, ranks, file0, rank0, height, drift, style="mixed", free=(), turn=0, centre=None):
        self.files, self.ranks, self.style = files, ranks, style
        self.free = free                    # (file, rank) squares inside the block left open for models
        self.turn = turn                    # degrees the whole sculpt is turned about `centre`
        self.centre = centre or (files * BASE / 2, ranks * BASE / 2)
        self.file0, self.rank0 = file0, rank0
        self.ox, self.oy = (file0 - 1) * BASE, (rank0 - 1) * BASE
        self.sx, self.sy, self.drift = files * BASE, ranks * BASE, drift
        ax = [np.arange(-1, s + 1 + VOX, VOX, dtype=np.float32) for s in (self.sx, self.sy, height)]
        self.ax = ax
        self.X, self.Y, self.Z = np.meshgrid(*ax, indexing="ij", sparse=True)
        with ThreadPoolExecutor(2) as ex:
            self.n1, self.n2 = ex.map(self.noise, (0.45, 1.3))      # surface grain, erosion
        self.vol = np.full([len(a) for a in ax], 5, np.float32)

    def noise(self, size):
        rng = np.random.default_rng(int(size * 100))
        n = gaussian_filter(rng.standard_normal([len(a) for a in self.ax], dtype=np.float32), size / VOX)
        return n / n.std()

    def part(self, lo, hi):
        """The same grid cut down to a box, so small objects are cheap."""
        p = object.__new__(Grid)
        p.__dict__.update(self.__dict__)
        s = [slice(max(0, np.searchsorted(a, l) - 1), np.searchsorted(a, h) + 1) for a, l, h in zip(self.ax, lo, hi)]
        p.X, p.Y, p.Z = self.X[s[0]], self.Y[:, s[1]], self.Z[:, :, s[2]]
        p.n1, p.n2, p.vol = (a[tuple(s)] for a in (self.n1, self.n2, self.vol))
        return p

    def xy(self, x, y):
        if not self.turn:
            return x, y
        a = np.radians(self.turn)
        dx, dy = x - self.centre[0], y - self.centre[1]
        return (self.files * BASE / 2 + dx * np.cos(a) - dy * np.sin(a),
                self.ranks * BASE / 2 + dx * np.sin(a) + dy * np.cos(a))

    def add(self, fn, lo=None, hi=None, world=False):
        if lo is not None and self.turn and not world:
            c = np.array([self.xy(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])])
            lo, hi = (*c.min(0), lo[2]), (*c.max(0), hi[2])
        p = self.part(lo, hi) if lo is not None else self
        np.minimum(p.vol, fn(p).astype(np.float32), out=p.vol)

    def surface(self, x, y, bare=False):
        """Sand level: the dune field, plus drifts piled against the stonework."""
        edge = np.minimum(np.minimum(x, self.sx - x), np.minimum(y, self.sy - y))
        for i, j in self.free:
            dx = np.maximum(np.maximum(i * BASE - x, x - (i + 1) * BASE), 0)
            dy = np.maximum(np.maximum(j * BASE - y, y - (j + 1) * BASE), 0)
            edge = np.minimum(edge, np.hypot(dx, dy))
        t = np.clip(edge / 9.0, 0, 1)
        t = t * t * (3 - 2 * t)
        drift = 0
        for cx, cy, wx, wy, h in self.drift:
            cx, cy = self.xy(cx, cy)
            drift = drift + h * np.exp(-((x - cx) / wx) ** 2 - ((y - cy) / wy) ** 2)
        xx = np.clip(x, GAP / 2, self.sx - GAP / 2) + self.ox
        yy = np.clip(y, GAP / 2, self.sy - GAP / 2) + self.oy
        # at the rim this is exactly the surface of the neighbouring bases
        r, ground = relief(xx, yy, self.style, drift * t)
        if bare:
            return ground
        return sand_height(xx, yy, self.style) * (1 - t) + (dune(xx, yy) + r) * t

    def on_sand(self, x, y, up=0):
        """A point `up` mm above the local sand, so stonework follows dune changes."""
        x, y = self.xy(x, y)
        return x, y, float(self.surface(np.float64(x), np.float64(y))) + up

    detail = .025

    def marks(self):
        """Cut into the underside: the numbers of the bases it replaces."""
        return m3.Manifold.batch_boolean([underside(number(self.rank0 + j, self.file0 + i)).translate([(i + .5) * BASE, (j + .5) * BASE, 0])
                                          for i in range(self.files) for j in range(self.ranks) if (i, j) not in self.free], m3.OpType.Add)

    def mesh(self):
        h = self.surface(*np.broadcast_arrays(self.X[:, :, 0], self.Y[:, :, 0]))
        sand = (self.Z - h[:, :, None].astype(np.float32)) * 0.9
        vol = smin(self.vol + 0.07 * self.n1, sand, 0.9).astype(np.float32)
        vol[:, :, 0] = np.maximum(vol[:, :, 0], -10)
        vol = np.pad(vol, 1, constant_values=5.0)
        for level in (0, .012, -.012, .024):       # a hair thicker or thinner if a surface just touches itself
            v, f, _, _ = marching_cubes(vol, level)
            v = (v - 1) * VOX - 1
            solid = man(v, f[:, ::-1])
            if solid.volume() < 0:
                solid = man(v, f)
            solid = max(solid.decompose(), key=lambda q: q.volume())
            solid = solid ^ box(GAP / 2, GAP / 2, self.sx - GAP / 2, self.sy - GAP / 2, 0, 200)
            for i, j in self.free:
                solid -= box(i * BASE - GAP / 2, j * BASE - GAP / 2, (i + 1) * BASE + GAP / 2, (j + 1) * BASE + GAP / 2, -5, 200)
            solid -= self.marks()
            parts = tri(solid.simplify(self.detail)).split(only_watertight=False)
            best = max(parts, key=lambda q: len(q.faces))        # drop trapped pores
            # rounding in the STL can fold a tiny edge shut, so read it back to be sure
            back = trimesh.load(io.BytesIO(best.export(file_type="stl")), file_type="stl")
            if back.is_watertight and back.body_count == 1:
                return best
        raise RuntimeError("no clean mesh")


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def frame(g, o, yaw=0, pitch=0, roll=0):
    """Local coordinates of an object at o. Local -y faces the front."""
    a, b, c = np.radians([yaw + g.turn, pitch, roll])
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    Ry = np.array([[np.cos(c), 0, np.sin(c)], [0, 1, 0], [-np.sin(c), 0, np.cos(c)]])
    R = (Rz @ Rx @ Ry).astype(np.float32)
    x, y, z = g.X - o[0], g.Y - o[1], g.Z - o[2]
    return [R[0, i] * x + R[1, i] * y + R[2, i] * z for i in range(3)]


def ell(p, c, r):
    q = [(p[i] - c[i]) / r[i] for i in range(3)]
    k = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)
    return (k - 1) * min(r)


def cap(p, a, b, r0, r1=None):
    r1 = r0 if r1 is None else r1
    a, b = np.float32(a), np.float32(b)
    d = b - a
    t = np.clip(sum((p[i] - a[i]) * d[i] for i in range(3)) / d.dot(d), 0, 1)
    return np.sqrt(sum((p[i] - a[i] - t * d[i]) ** 2 for i in range(3))) - (r0 + (r1 - r0) * t)


def rbox(p, c, h, r=0.5):
    q = [np.abs(p[i] - c[i]) - h[i] + r for i in range(3)]
    out = np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q))
    return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def groove(s, w):
    """0..1 profile, 1 at the middle of a groove of half width w."""
    return np.clip(1 - np.abs(s) / w, 0, 1)


def glyph(kind, u, v):
    """2D distance to a simple carved sign in a cell about 5 mm across."""
    B = lambda cx, cy, hx, hy: np.maximum(np.abs(u - cx) - hx, np.abs(v - cy) - hy)
    C = lambda cx, cy, r: np.hypot(u - cx, v - cy) - r
    R = lambda cx, cy, r, w: np.abs(np.hypot(u - cx, v - cy) - r) - w
    lo = np.minimum
    if kind == 0:  # looped cross
        return lo(lo(R(0, 1.25, .95, .32), B(0, -1.1, .36, 1.3)), B(0, -.15, 1.6, .34))
    if kind == 1:  # water
        zig = np.abs((u + 10) % 1.6 - .8) - .4
        return np.maximum(lo(np.abs(v - .9 - zig), np.abs(v + .9 - zig)) - .34, np.abs(u) - 2.2)
    if kind == 2:  # sun over horizon
        return lo(C(0, .75, 1.05), lo(B(0, -1.0, 2.2, .34), B(0, -2.0, 2.2, .3)))
    if kind == 3:  # eye
        e = np.abs(np.maximum(np.hypot(u, v + 1.5) - 2.6, np.hypot(u, v - 1.9) - 2.6)) - .3
        return lo(lo(e, C(0, .2, .5)), B(.2, -1.7, .32, .8))
    if kind == 4:  # reeds
        return lo(lo(B(-1.4, 0, .36, 2), B(0, 0, .36, 2)), B(1.4, 0, .36, 2))
    # beetle
    return lo(np.hypot(u / .75, v + .3) * .75 - 1.05,
              np.maximum(R(0, .2, 1.9, .3), np.minimum(-v + .2, 9)))


def carve(u, v, cells, on, depth=0.75):
    """Material to remove for signs at (cu, cv, kind) on a flat face."""
    cut = np.float32(0)
    for cu, cv, kind in cells:
        near = (np.abs(u - cu) < 2.9) & (np.abs(v - cv) < 2.9)
        cut = np.maximum(cut, near * np.clip(.5 - glyph(kind, u - cu, v - cv) / .3, 0, 1))
    return depth * cut * on
