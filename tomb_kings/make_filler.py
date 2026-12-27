"""75 x 50 mm unit filler, stands in for 6 models.  python3 make_filler.py"""
import os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
from sand import BASE, sand_height, dune, ripple
from make_bases import man, tri, box, GAP, OUT, MAGNET_D, MAGNET_H
import manifold3d as m3

VOX = float(os.environ.get("VOX", 0.25))
OX, OY = BASE, BASE              # sits on files 2-4, ranks 2-3
SX, SY, SZ = 3 * BASE, 2 * BASE, 65.0

ax = [np.arange(-1, s + 1 + VOX, VOX, dtype=np.float32) for s in (SX, SY, SZ)]
X, Y, Z = np.meshgrid(*ax, indexing="ij", sparse=True)


def noise(size):
    rng = np.random.default_rng(int(size * 100))
    n = gaussian_filter(rng.standard_normal([len(a) for a in ax]).astype(np.float32), size / VOX)
    return n / n.std()


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def frame(o, yaw=0, pitch=0, roll=0):
    """Local coordinates of an object at o. Local -y faces the front."""
    a, b, c = np.radians([yaw, pitch, roll])
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    Ry = np.array([[np.cos(c), 0, np.sin(c)], [0, 1, 0], [-np.sin(c), 0, np.cos(c)]])
    R = (Rz @ Rx @ Ry).astype(np.float32)
    x, y, z = X - o[0], Y - o[1], Z - o[2]
    return [R[0, i] * x + R[1, i] * y + R[2, i] * z for i in range(3)]


def on_sand(x, y, up):
    """A point `up` mm above the local sand, so stonework follows dune changes."""
    return x, y, float(surface(np.float64(x), np.float64(y))) + up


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


def colossus():
    """Half-buried statue: a skull wearing a striped royal headcloth."""
    p = frame(on_sand(27, 27, 7.1), yaw=9, pitch=-13, roll=9)
    x, y, z = p
    f, a = -y, np.abs(x)
    m = [a, y, z]                                   # mirrored half
    # skull
    s = ell(p, (0, 0, 2), (10.6, 11.5, 11))
    s = smin(s, rbox(p, (0, -5.5, -7), (5.6, 5.2, 7), 3), 3.0)
    s = smin(s, ell(m, (6.3, -6.4, -4.6), (3.0, 4.4, 2.2)), 2.6)          # cheekbones
    s = smin(s, cap(m, (1.2, -11.3, 1.6), (7.0, -8.4, 1.5), 1.4, 1.2), 1.8)  # brow
    s = smin(s, rbox(p, (0, -7.2, -15.5), (6.2, 4.6, 3.6), 2.2), 1.2)     # lower jaw
    s = smax(s, -ell(m, (4.3, -11.6, -2.0), (3.0, 5.6, 2.9)), 0.7)        # eyes
    nose = smin(ell(m, (1.1, -11.6, -7.0), (1.15, 4.0, 1.7)),
                ell(p, (0, -11.6, -5.4), (1.0, 4.0, 1.9)), .5)
    s = smax(s, -nose, 0.4)
    # teeth: vertical grooves and a bite line, only on the mouth
    mouth = np.clip((z + 14.8) / .5, 0, 1) * np.clip((-9.4 - z) / .5, 0, 1) * (f > 5)
    pitch = 1.85
    s = s + mouth * 0.75 * groove((x + pitch / 2) % pitch - pitch / 2, 0.42)
    s = s + (f > 5) * 0.9 * groove(z + 12.1, 0.45)
    # headcloth: dome plus flaring side panels, cut open around the face
    dome = ell(p, (0, 1.8, 3.5), (13.6, 13.2, 12.8))
    half = 13.0 + np.clip(6 - z, 0, 40) * 0.36                     # flare
    wing = smax(smax(a - half, np.abs(y - 2.2) - (5.4 + np.clip(6 - z, 0, 22) * .10), 2.5),
                smax(z - 9.5 - (13 - a) * 0.4, -z - 30, 1.5), 2.5)
    cloth = smin(dome, wing, 3.0)
    face = smax(a - (8.7 + np.clip(-z, 0, 20) * 0.05), z - 5.0 + a * a * 0.045, 2.0)
    cloth = smax(cloth, -smax(face, y + 1.0, 0.8), 0.6)
    # raised pleats, dropping outwards
    k = z * 0.93 + a * 0.36 + 0.10 * y
    pl = 0.5 + 0.5 * np.cos(k * 2 * np.pi / 3.0)
    band = np.clip(1 - np.abs(z - 6.4 + a * a * 0.040) / 1.5, 0, 1) * (y < -1)
    cloth = cloth + 0.6 * pl ** 2 * (band < .05) - 0.7 * np.clip(band * 3, 0, 1)
    # stubby rearing cobra on the brow, fused to the cloth so it cannot snap
    snake = smin(cap(p, (0, -11.2, 7), (0, -11.6, 13), 1.7, 1.5), ell(p, (0, -11.9, 11.4), (3.1, 1.3, 3.3)), .6)
    snake = smin(snake, ell(p, (0, -12.6, 14.6), (1.35, 2.3, 1.25)), .5)
    snake = smin(snake, cap(p, (0, -11, 13), (0, -5, 14.5), 1.5, 1.3), .8)
    cloth = smin(cloth, snake, 0.8)
    out = np.minimum(s, cloth)
    # a corner of the headcloth has broken away, and a crack runs from it
    chip = ell(p, (15.5, -3, 8.5), (6.0, 8, 5.0)) + N2 * 0.35
    out = smax(out, -chip, 0.3)
    crack = np.abs(x - 7.5 - 0.35 * (z - 8) - N2 * 0.55) + 4 * np.clip(3.5 - z, 0, 9)
    return out + 0.9 * np.clip(1 - crack / 0.55, 0, 1)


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


def obelisk():
    p = frame(on_sand(59.5, 34, -10.7), yaw=-14, pitch=-3, roll=6)
    x, y, z = p
    half = 6.9 - z * 0.041
    ax_, ay = np.abs(x), np.abs(y)
    d = np.maximum(ax_, ay) - half
    top = 50.0
    tip = (np.maximum(ax_, ay) + (z - top) * 0.62) * 0.85 - (6.9 - top * .041) * .85
    body = smax(np.maximum(d, tip), -z - 10, .3)
    cut = np.zeros_like(body)
    order = [[2, 0, 3, 1, 5, 4], [4, 1, 5, 0, 3, 2], [1, 3, 0, 5, 2, 4], [0, 5, 2, 4, 1, 3]]
    for k, (u, on) in enumerate([(x, y < 0), (y, x > 0), (-x, y > 0), (-y, x < 0)]):
        on = on & ((ay >= ax_) if k % 2 == 0 else (ax_ > ay))
        side = np.abs(np.abs(u) - (half - 1.35)) - .3
        for j, g in enumerate(order[k]):
            cz = 14.5 + j * 6.4
            q = glyph(g, u, z - cz)
            q = np.minimum(q, np.maximum(np.abs(z - cz + 3.2) - .26, np.abs(u) - half + 1.35))
            cut = np.maximum(cut, on * np.clip(.5 - q / .3, 0, 1) * (np.abs(z - cz) < 3.3))
        cut = np.maximum(cut, on * np.clip(.5 - side / .3, 0, 1) * (z < top - 1.5))
    body = body + 0.75 * cut
    # weathered corners and a bite out of the shaft
    body = np.maximum(body, np.hypot(ax_, ay) - half * 1.385 + 0.35 * N2)
    bite = ell(p, (-7.2, -6.0, 37), (3.4, 3.4, 6)) + .4 * N2
    body = smax(body, -bite, .2)
    # stepped plinth, mostly under the sand
    return np.minimum(body, rbox(p, (0, 0, 1.5), (9.6, 9.6, 4.6), .5) + .15 * N2)


def drum():
    """A fallen papyrus-column drum lying in the drift."""
    p = frame(on_sand(58.5, 11.5, -2.5), yaw=24, pitch=0, roll=5)
    x, y, z = p
    r, th = np.hypot(y, z), np.arctan2(z, y)
    R = 6.0 - .55 * np.abs(np.sin(th * 6)) ** .5 * -1 - .5
    d = np.maximum(r - R, np.abs(x) - 8.0) 
    for s in (-5.7, 5.7):
        d = np.minimum(d, np.maximum(r - 6.5, np.abs(x - s) - 1.0))
    d = d + .9 * groove(r - 3.6, .5) * (np.abs(x) > 7) 
    return smax(d, -(ell(p, (8.5, -3, 5), (3.5, 5, 4)) + .4 * N2), .2)


def rubble():
    ds = []
    for x, y, h, yw, pt, rl in [(43.5, 9.5, 3.0, 30, 14, 10), (47.5, 15, 2.0, -20, 10, 25),
                                (70, 23, 2.2, 10, 20, -15), (9.5, 9.5, 2.3, 50, 12, 18),
                                (46, 42, 2.5, 15, 15, 12)]:
        ds.append(rbox(frame(on_sand(x, y, 0), yw, pt, rl), (0, 0, 0), (h * 1.25, h, h * .85), .35))
    return np.minimum.reduce(ds) + .22 * N2


with ThreadPoolExecutor(2) as _ex:
    N1, N2 = _ex.map(noise, (0.45, 1.3))        # surface grain, erosion


def surface(x, y):
    """Sand level: the dune field, plus drifts piled against the stonework."""
    edge = np.minimum(np.minimum(x, SX - x), np.minimum(y, SY - y))
    t = np.clip(edge / 9.0, 0, 1)
    t = t * t * (3 - 2 * t)
    g = lambda cx, cy, sx, sy, h: h * np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    drift = g(27, 33, 21, 13, 5.5) + g(60, 38, 13, 9, 5.0) + g(52, 14, 12, 7, 2.2) - g(27, 9, 10, 4.5, 1.5)
    xx, yy = np.clip(x, GAP / 2, SX - GAP / 2) + OX, np.clip(y, GAP / 2, SY - GAP / 2) + OY
    # at the rim this is exactly the surface of the neighbouring bases
    rim = sand_height(xx, yy)
    free = dune(xx, yy) + drift + ripple(xx, yy + drift * .8) * 1.1
    return rim * (1 - t) + free * t


def sand():
    h = surface(*np.broadcast_arrays(X[:, :, 0], Y[:, :, 0]))
    return (Z - h[:, :, None].astype(np.float32)) * 0.9


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:               # numpy releases the GIL
        parts = [q.result() for q in [ex.submit(fn) for fn in (colossus, obelisk, drum, rubble)]]
    stone = np.minimum.reduce(parts)
    stone = stone + 0.07 * N1                       # sandstone grain
    vol = smin(stone, sand(), 0.9).astype(np.float32)
    vol[:, :, 0] = np.maximum(vol[:, :, 0], -10)
    vol = np.pad(vol, 1, constant_values=5.0)
    v, f, _, _ = marching_cubes(vol, 0.0)
    v = (v - 1) * VOX - 1
    solid = man(v, f[:, ::-1])
    if solid.volume() < 0:
        solid = man(v, f)
    solid = max(solid.decompose(), key=lambda q: q.volume())
    solid = solid ^ box(GAP / 2, GAP / 2, SX - GAP / 2, SY - GAP / 2, 0, 200)
    if MAGNET_D:
        for i in range(3):
            for j in range(2):
                solid -= m3.Manifold.cylinder(MAGNET_H + 1, MAGNET_D / 2, quality=48) \
                    .translate([(i + .5) * BASE, (j + .5) * BASE, -1])
    solid = solid.simplify(0.02)
    os.makedirs(OUT, exist_ok=True)
    m = max(tri(solid).split(only_watertight=False), key=lambda q: len(q.faces))  # drop trapped pores
    m.export(OUT + "/filler_75x50_fallen_king.stl")
    print(len(m.faces), m.extents, "watertight", m.is_watertight, "bodies", m.body_count)
