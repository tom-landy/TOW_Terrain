"""Plain grey stand-ins for models on bigger bases, for the pictures and the 3D view. They aren't prints. They face -y."""
import functools
import numpy as np
import trimesh
from skimage.measure import marching_cubes
from person import person
from sculpt import cap, ell, rbox, smin


def shape(fn, lo, hi, voxel=.4):
    ax = [np.arange(a, b, voxel, dtype=np.float32) for a, b in zip(lo, hi)]
    d = np.maximum(fn(np.meshgrid(*ax, indexing="ij")), 0 - ax[2])
    v, f, _, _ = marching_cubes(np.pad(d, 1, constant_values=5.), 0, spacing=(voxel,) * 3)
    m = trimesh.Trimesh(v + np.array(lo) - voxel, f)
    if m.volume < 0:
        m.invert()
    return m


def chain(q, points, k=.8):
    """Limbs through (x, y, z, radius) points."""
    d = None
    for a, b in zip(points, points[1:]):
        c = cap(q, a[:3], b[:3], a[3], b[3])
        d = c if d is None else smin(d, c, k)
    return d


def join(k, *parts):
    d = parts[0]
    for p in parts[1:]:
        d = smin(d, p, k)
    return d


def horse(q):
    m = [np.abs(q[0]), q[1], q[2]]
    body = join(2.5, cap(q, (0, -9, 23.5), (0, 11, 24), 5.0, 5.0), ell(q, (0, -12, 23), (4.8, 5.6, 6.4)), ell(q, (0, 13, 24.5), (5.2, 6.4, 6.2)))
    neck = chain(q, [(0, -14, 26, 4.2), (0, -19, 33, 3.0), (0, -21.5, 38.5, 2.5)], 1.5)
    head = join(.8, chain(q, [(0, -21.8, 39, 2.6), (0, -25, 36.5, 2.1), (0, -29, 32.8, 1.5)]), cap(m, (1.2, -20.8, 40.5), (1.5, -20.6, 43.6), .8, .35))
    fore = chain(m, [(3.0, -13, 20, 2.6), (3.2, -14, 11.5, 1.45), (3.2, -13, 2.4, 1.0), (3.2, -13.8, .6, 1.5)])
    hind = chain(m, [(3.2, 14, 22, 3.6), (3.4, 11.5, 14, 1.9), (3.4, 16.6, 10, 1.3), (3.4, 15.4, 2.4, 1.05), (3.4, 14.6, .6, 1.5)])
    tail = chain(q, [(0, 18.5, 28, 1.3), (0, 22.5, 22, 1.8), (0, 23.5, 11, .6)])
    return join(1.0, join(2.2, body, neck, fore, hind), head, tail)


def rider():
    def fn(q):
        m = [np.abs(q[0]), q[1], q[2]]
        man = join(1.2, ell(q, (0, -.2, 38.6), (3.5, 2.1, 3.7)), ell(q, (0, .4, 33), (2.8, 2.2, 2.6)), cap(q, (0, -.3, 41), (0, -.6, 44), 1.15, 1.0))
        man = join(.7, man, ell(q, (0, -.9, 46), (1.75, 2.0, 2.2)), chain(m, [(1.5, .2, 32, 1.8), (6.0, -4.2, 27.5, 1.35), (6.6, -1.4, 19.5, .95), (6.8, -3.8, 18.6, .9)]),
                   chain(m, [(3.0, -.2, 40.4, 1.2), (4.2, -2.4, 36.6, .95), (1.2, -7.4, 35.4, .8)]))
        return np.minimum(horse(q), man)
    return shape(fn, (-10, -32, -1), (10, 26, 50))


def wooden(size, seed, twigs):
    """A walking tree: root feet, long arms and a crown of branches."""
    rng = np.random.default_rng(seed)
    crown = [((9 * s, -1, 36), a, rng.uniform(9, 14)) for s in (-1, 1) for a in np.linspace(-.9, 1.4, twigs) + (np.pi if s < 0 else 0)] \
        + [((0, 2, 40), a, rng.uniform(10, 15)) for a in np.linspace(.3, 5.5, twigs)]

    def fn(p):
        q = [p[i] / size[i] for i in range(3)]
        m = [np.abs(q[0]), q[1], q[2]]
        d = join(3, cap(q, (0, 1, 19), (0, -1, 34), 6.5, 8.6), ell(q, (0, 0, 35), (11, 7, 6)))
        d = join(1.6, d, chain(m, [(4, 1, 19, 4.6), (7.5, -2, 10, 4.0), (8, 0, 2, 4.6)]))
        for a in np.linspace(0, 2 * np.pi, 6)[:-1]:                                  # root toes
            d = smin(d, cap(m, (8, 0, 3), (8 + 6.5 * np.cos(a), 6.5 * np.sin(a), 0), 2.2, .9), 1)
        d = join(1.4, d, chain(m, [(10, -1, 35, 4.0), (17, -3, 25, 3.0), (16.5, -9, 12, 3.4)]))
        for x, y in ((14, -13), (17, -14), (20, -12)):
            d = smin(d, cap(m, (16.5, -9, 12), (x, y, 4.5), 1.6, .8), .8)
        d = join(1.0, d, ell(q, (0, -8, 38), (4.2, 4.2, 5.6)), cap(q, (0, -10.5, 36), (0, -11, 29), 2.0, .8))
        d = np.maximum(d, -ell(m, (1.8, -12, 39.5), (1.0, 1.6, .8)))
        for o, a, L in crown:
            e = (o[0] + .55 * L * np.cos(a), o[1] + .55 * L * np.sin(a), o[2] + L)
            t = (e[0] + 3 * np.cos(a + 1), e[1] + 3 * np.sin(a + 1), e[2] + 5)
            d = join(.6, d, cap(q, o, e, 1.8, 1.0), cap(q, e, t, 1.0, .5), cap(q, e, (2 * e[0] - t[0], 2 * e[1] - t[1], t[2]), .9, .5))
        return (d + .35 * np.sin(q[0] * 2.2 + np.sin(q[2] * .3)) * np.cos(q[1] * 2.0)) * min(size)
    return shape(fn, (-27 * size[0], -19 * size[1], -1), (27 * size[0], 19 * size[1], 64 * size[2]), .4 * min(size))


def eagle():
    """Landing on a rock with its wings up."""
    def fn(q):
        m = [np.abs(q[0]), q[1], q[2]]
        d = join(2, cap(q, (0, 7, 23), (0, -5, 31), 5.0, 5.6), chain(q, [(0, -6, 33, 4.4), (0, -10, 39, 3.2)]), ell(q, (0, -12, 41), (3.2, 4.2, 3.3)))
        d = join(.6, d, chain(q, [(0, -15, 41.2, 1.7), (0, -18.4, 40, 1.1), (0, -19, 38, .5)]))
        d = join(1, d, chain(m, [(3, 2, 22, 2.8), (4, -1, 15, 1.4), (4, -2, 10, 1.2)]))
        for a in (-.5, 0, .5):
            d = smin(d, cap(m, (4, -2, 10.5), (4 + 4 * np.sin(a), -2 - 4 * np.cos(a), 9), 1.0, .6), .4)
        for x in (0, 2.2, 4.4):                                                       # tail
            d = smin(d, cap(m, (x * .4, 10, 21), (x, 23, 15), 1.7, 1.3), .5)
        wing = [np.array(k) for k in ((4., -3, 32), (13, -1, 47), (25, 4, 58))]
        d = join(1, d, chain(m, [(*wing[0], 2.6), (*wing[1], 1.9), (*wing[2], 1.2)]))
        for i, t in enumerate(np.linspace(0, 1, 12)):                                 # feathers
            a = wing[0] + (wing[1] - wing[0]) * t * 2 if t < .5 else wing[1] + (wing[2] - wing[1]) * (t * 2 - 1)
            L = 15 + 7 * t
            d = smin(d, cap(m, a, a + np.array([.55 * t * L, .75 * L, (-.62 + .75 * t) * L]), 1.7, .9), .5)
        rock = ell(q, (0, 0, 1), (15, 14, 8.6)) + .7 * np.sin(q[0] * .7 + 1) * np.sin(q[1] * .6)
        return np.minimum(d, rock)
    return shape(fn, (-47, -21, -1), (47, 28, 72), .5)


def wheel(q, x, y, r, spokes=6):
    a, b = q[1] - y, q[2] - r
    rad, side = np.hypot(a, b), np.abs(np.abs(q[0]) - x)
    rim = np.hypot(rad - r + 1.2, side) - 1.2
    th = np.arctan2(b, a) * spokes / 2 / np.pi
    spoke = np.maximum(np.hypot((th - np.round(th)) * 2 * np.pi / spokes * rad, side) - .8, rad - r + 1)
    return np.minimum(np.minimum(rim, spoke), np.maximum(rad - 2.4, side - 1.8))


def chariot():
    """Two horses, a small cart and two riders."""
    def fn(q):
        m = [np.abs(q[0]) - 9, q[1] + 27, q[2]]
        d = horse(m)
        x, y, z = q
        cart = rbox(q, (0, 30, 12), (12, 11, 1.2), .5)
        wall = np.abs(np.hypot(x, (y - 34) * .8) - 12) - .8                           # curved front, open at the back
        cart = np.minimum(cart, np.maximum(np.maximum(wall, y - 36), np.maximum(z - 24, 12 - z)))
        cart = np.minimum(cart, chain(q, [(0, 20, 12, 1.2), (0, -4, 17, 1.1), (0, -36, 31, 1.0)]))
        cart = np.minimum(cart, cap(q, (-10, -36, 31), (10, -36, 31), 1.1))
        cart = np.minimum(cart, cap(q, (-16, 32, 11), (16, 32, 11), 1.2))
        return np.minimum(np.minimum(d, cart), wheel(q, 16, 32, 11))
    crew = person(.4)
    return trimesh.util.concatenate([shape(fn, (-20, -59, -1), (20, 46, 46)), crew.copy().apply_translation((-4.6, 30, 13)), crew.copy().apply_translation((4.6, 33, 13))])


def catapult():
    """Only an outline of one, all in one piece: a timber frame and an upright arm."""
    def fn(q):
        m = [np.abs(q[0]), q[1], q[2]]
        d = rbox(m, (11, 0, 5), (2, 32, 2.6), .5)
        for y in (-29, -6, 10, 29):
            d = np.minimum(d, rbox(q, (0, y, 5), (11, 1.8, 2.0), .5))
        d = np.minimum(d, cap(m, (11, -6, 6), (11, -6, 31), 2.2, 2.0))
        d = np.minimum(d, cap(m, (11, 18, 6), (11, -5, 28), 1.6))
        d = np.minimum(d, cap(q, (-12, -6, 30), (12, -6, 30), 2.3))
        d = np.minimum(d, cap(q, (0, 10, 6), (0, -3, 44), 2.4, 1.8))
        return smin(d, ell(q, (0, -3.5, 47), (4.6, 4.6, 4.2)), 1)
    return shape(fn, (-16, -35, -1), (16, 35, 53), .45)


MAKE = dict(rider=rider, tree_kin=lambda: wooden((1.0, 1.0, .85), 3, 3), treeman=lambda: wooden((1.3, 1.45, 1.5), 8, 5), eagle=eagle, chariot=chariot, catapult=catapult)


@functools.cache
def stand_in(name):
    return MAKE[name]()
