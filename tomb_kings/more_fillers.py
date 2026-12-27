"""Woodland trees, and a second batch of fillers. Built by make_filler.py."""
import numpy as np
from props import royal_head, rubble, jar, plank, rope
from sculpt import smin, smax, frame, ell, cap, rbox, groove, carve


def least(parts, k=0):
    d = None
    for s in parts:
        d = s if d is None else (smin(d, s, k) if k else np.minimum(d, s))
    return d


def bark(p, q, depth=.45, n=9):
    """Ridges that wander up the trunk."""
    x, y, z = q
    th = np.arctan2(y, x)
    return depth * (np.abs(np.sin(th * n / 2 + .9 * np.sin(z * .13) + .5 * p.n2)) ** .7 - .6) + .1 * p.n2


def roots(q, n, reach, r0, up, seed, limit=None):
    """Root flare. Each root starts up the trunk and dives into the ground."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        a = 2 * np.pi * (i + rng.uniform(-.25, .25)) / n
        L = reach * rng.uniform(.8, 1.0)
        b = a + rng.uniform(-.35, .35)
        mid = (L * .55 * np.cos(a), L * .55 * np.sin(a), up * .22)
        out += [cap(q, (0, 0, up), mid, r0, r0 * .62), cap(q, mid, (L * np.cos(b), L * np.sin(b), -1.6), r0 * .62, r0 * .36)]
    return least(out, 1.0)


def limbs(starts, reach, seed, r0=1.7, top=None, twigs=2, steep=1.25):
    """Branches that always climb at 50 degrees or more, so they print without support, and stay inside `reach`."""
    rng = np.random.default_rng(seed)
    segs = []

    def grow(s, a, rad, L, depth):
        s = np.array(s, float)
        rise = L * np.sin(np.arctan(steep) + rng.uniform(0, .2))
        out = np.sqrt(max(L * L - rise * rise, .1))
        e = s + [out * np.cos(a), out * np.sin(a), rise]
        far = np.hypot(e[0], e[1])
        if far > reach - rad:                                 # turn up rather than leave the base
            e[:2] *= (reach - rad) / far
        if top is not None and e[2] > top:
            e[2] = top
        r1 = max(rad * .64, .78)
        segs.append((tuple(s), tuple(e), rad, r1))
        if depth:
            for k in range(2):
                grow(e, a + rng.uniform(.35, 1.0) * (1 if k else -1), r1, L * rng.uniform(.55, .8), depth - 1)

    for s, a, L in starts:
        grow(s, a, r0, L, twigs)
    return segs


def draw(q, segs, k=.5):
    return least([cap(q, *s) for s in segs], k)


# ---- single trees, each on one 25 mm base ----

def tree_oak(g):
    """Bare, crooked young oak."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        q = frame(p, o)
        t = [(0, 0, 0), (1.3, .6, 14), (-1.0, .9, 27), (.9, -.7, 40), (-.2, .3, 53)]
        d = least([cap(q, t[i], t[i + 1], 4.0 - .62 * i, 4.0 - .62 * (i + 1)) for i in range(4)], 1.0)
        s = [((.3, -.2, 35), .4, 13), ((.6, -.4, 38), 2.5, 13), ((.9, -.7, 41), 4.4, 12), ((.4, -.4, 45), 5.6, 12),
             ((.2, 0, 48), 1.4, 11), ((-.1, .2, 51), 3.4, 11), ((-.2, .3, 53), .0, 11)]
        d = smin(d, draw(q, limbs(s, 11.2, 3, 1.75)), 1.0)
        d = smin(d, roots(q, 6, 10.5, 2.1, 7, 2), 1.6)
        d = smin(d, cap(q, (-1, .9, 27), (-5.6, -.4, 33.5), 1.7, 1.4), .8)          # snapped stub
        knot = ell(q, (.6, -3.2, 20), (1.5, 1.6, 2.1))
        return smax(d + bark(p, q), -knot, .5) * .9
    g.add(fn)


def pine(q, p, z0, z1, R, tier, seed):
    """Overlapping rows of drooping boughs. Undersides slope at 45 degrees."""
    x, y, z = q
    r, th = np.hypot(x, y), np.arctan2(y, x)
    d = None
    n = int((z1 - z0) / tier)
    for i in range(n):
        t = i / n
        big = R * (1 - .86 * t ** 1.15) + .5
        m = 7 if t < .45 else 5
        a = th * m / 2 + i * 1.9 + seed
        bough = np.abs(np.cos(a)) ** .6                       # 1 along a bough, 0 between two
        rim = big * (.70 + .30 * bough) + .35 * p.n2
        zz = z - z0 - i * tier - .9 * np.sin(th * 2 + i * 2.4 + seed) - 1.4 * (1 - bough)
        under = (r - big * .52 - zz) * .71                     # opens at 45 degrees
        over = (r - rim + (zz - big * .42) * (big / (tier * 2.3))) / np.hypot(1, big / (tier * 2.3))
        c = np.maximum(np.maximum(under, over), (r - rim) * .8)
        d = c if d is None else np.minimum(d, c)
    return d + .45 * np.abs(np.sin(th * 17 + 1.5 * np.sin(z * 1.1))) ** .8 - .2


def tree_pine(g):
    """Tall pine with a bare trunk below, so it clears the heads of the models around it."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        q = frame(p, o)
        d = cap(q, (0, 0, -1), (0, 0, 84), 3.1, 1.2) + bark(p, q, .4, 8)
        d = smin(d, pine(q, p, 36, 87, 11.0, 5.6, 0), .6)
        d = np.minimum(d, cap(q, (0, 0, 80), (0, 0, 91), 1.8, .8))
        for z, a in ((24, .6), (29, 3.4), (33, 5.2)):            # dead stubs
            d = smin(d, cap(q, (0, 0, z), (4.6 * np.cos(a), 4.6 * np.sin(a), z + 5.4), 1.2, .9), .5)
        return smin(d, roots(q, 5, 9.5, 1.7, 5, 7), 1.4) * .92
    g.add(fn)


def tree_pine_young(g):
    """Shorter pine with a slight lean and a thicker crown."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        q = frame(p, o, yaw=30, roll=1.5)
        d = cap(q, (0, 0, -1), (0, 0, 64), 2.8, 1.2) + bark(p, q, .35, 7)
        d = smin(d, pine(q, p, 32, 69, 10.8, 5.2, 2), .6)
        d = np.minimum(d, cap(q, (0, 0, 60), (0, 0, 72), 1.7, .8))
        d = smin(d, cap(q, (0, 0, 21), (-3.6, 2.6, 26), 1.2, .9), .5)
        return smin(d, roots(q, 5, 9.0, 1.6, 4.5, 11), 1.4) * .92
    g.add(fn)


def tree_snag(g):
    """Dead trunk, snapped off, hollow, with shelf fungus."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        x, y, z = q = frame(p, o, roll=-2)
        th = np.arctan2(y, x)
        r = np.hypot(x, y)
        R = np.interp(z, [-2, 0, 8, 25, 60], [7.0, 6.6, 5.6, 5.0, 4.5])
        d = (r - R) * .9 + bark(p, q, .6, 11)
        rim = 47 + 6.0 * np.sin(th + 2.2) + 2.6 * np.sin(3 * th + 1) + 1.6 * np.abs(np.sin(6.5 * th))     # splintered
        d = np.maximum(d, (z - rim) * .45)
        d = np.maximum(d, -np.maximum(r - 2.7, 36 - z))                       # rotted out at the top
        hole = np.maximum(np.abs(x) - 2.1, np.abs(z - 21) - 6.5 + np.abs(x) * 1.2)
        d = np.maximum(d, -np.maximum(hole, np.maximum(r - 8, y + 1.2)))
        for a, zc, w in ((-.5, 11, 3.0), (-.2, 16.5, 2.6), (-.55, 30, 2.7), (2.7, 13, 3.0), (3.0, 27, 2.5)):
            c = [x - 4.7 * np.cos(a), y - 4.7 * np.sin(a), z - zc]
            rr = np.sqrt(c[0] ** 2 + c[1] ** 2)
            d = smin(d, np.maximum(rr - w - np.minimum(c[2], 0) * 1.0, c[2] - .8) * .7, .25)        # cone below, flat on top
        d = smin(d, cap(q, (0, 2, 33), (-1.5, 9.4, 42), 2.1, 1.3), .8)
        return smin(d, roots(q, 7, 11.0, 2.2, 7, 5), 1.6)
    g.add(fn)


def tree_birch(g):
    """Two slim birches from one root."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        x, y, z = q = frame(p, o)
        a = [(-1.6, .6, -1), (-2.9, 1.0, 20), (-3.4, 1.7, 42), (-2.6, 1.6, 62)]
        b = [(1.6, -.6, -1), (3.4, -1.4, 17), (4.3, -2.0, 34), (3.6, -2.2, 52)]
        d = least([cap(q, t[i], t[i + 1], 2.5 - .4 * i, 2.5 - .4 * (i + 1)) for t in (a, b) for i in range(3)], .5)
        d = d + .35 * groove((z + .8 * np.sin(np.arctan2(y, x + 3 * np.sign(-x)) * 2)) % 5.2 - 2.6, .4) + .07 * p.n2
        s = [((-3.2, 1.4, 36), 2.2, 11), ((-3.4, 1.7, 42), 4.2, 10), ((-3.2, 1.7, 47), .8, 11), ((-2.9, 1.7, 53), 3.0, 10), ((-2.6, 1.6, 61), 1.6, 9),
             ((4.2, -1.9, 34), -.9, 10), ((4.1, -2.0, 39), 1.2, 10), ((3.8, -2.1, 45), 4.4, 10), ((3.6, -2.2, 51), 5.8, 9)]
        d = smin(d, draw(q, limbs(s, 11.2, 8, 1.2, twigs=1)), .5)
        return smin(d, roots(q, 6, 8.5, 1.8, 4.5, 9), 1.4) * .92
    g.add(fn)


def skull(q, s):
    """Small skull facing -y, s mm wide."""
    q = [v * 4.6 / s for v in q]
    m = [np.abs(q[0]), q[1], q[2]]
    d = smin(ell(q, (0, .5, 1.0), (2.3, 2.7, 2.2)), rbox(q, (0, -1.2, -1.2), (1.3, 1.1, 1.3), .5), .6)
    d = smax(d, -ell(m, (1.0, -2.3, .4), (.75, 1.2, .7)), .15)
    d = np.maximum(d, -ell(q, (0, -2.5, -.7), (.35, .9, .5)))
    d = d + .35 * groove((q[0] + .4) % .8 - .4, .2) * (q[2] < -1.4) * (q[1] < -1.5)
    return d * s / 4.6


def tree_hollow(g):
    """Old, twisted trunk with a skull held in its roots."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        q0 = frame(p, o)
        z = q0[2]
        a = z * .035                                            # the whole trunk is wrung round
        q = [q0[0] * np.cos(a) + q0[1] * np.sin(a), q0[1] * np.cos(a) - q0[0] * np.sin(a), z]
        cord = least([cap(q, (2.5 * np.cos(t), 2.5 * np.sin(t), -1), (1.7 * np.cos(t), 1.7 * np.sin(t), 40), 2.7, 2.0) for t in (0, 1.57, 3.14, 4.71)], .7)
        d = cord + .4 * (np.abs(np.sin(np.arctan2(q[1], q[0]) * 6)) ** .7 - .6) + .1 * p.n2
        s = [((1.4, 0, 37), .2, 14), ((0, 1.4, 38), 1.8, 14), ((-1.4, 0, 37), 3.3, 13), ((0, -1.4, 39), 4.9, 13)]
        d = smin(d, draw(q0, limbs(s, 11.2, 21, 2.2)), 1.0)
        d = np.maximum(d, -np.maximum(ell(q0, (0, -5.4, 6.8), (3.3, 4.2, 6.6)), -9))
        d = smin(d, roots(q0, 7, 11.0, 2.0, 8, 14), 1.2)
        d = np.maximum(d, -ell(q0, (0, -6.4, 6.0), (3.1, 4.6, 5.0)))
        return np.minimum(d, skull(frame(p, (o[0], o[1] - 5.6, o[2] + 3.4), pitch=8), 5.0)) * .92
    g.add(fn)


# ---- woodland fillers ----

def great_oak(g):
    """Huge hollow oak, dead at the top."""
    o = g.on_sand(25, 26, -.5)

    def fn(p):
        x, y, z = q = frame(p, o)
        r, th = np.hypot(x, y), np.arctan2(y, x)
        R = np.interp(z, [-2, 0, 6, 14, 26, 36, 46], [16, 15, 12.4, 10.8, 9.8, 9.6, 9.0])
        flute = 1.0 * np.sin(th * 5 + .05 * z + .8) + .5 * np.sin(th * 9 - .08 * z)
        d = (r - R - flute) * .85 + bark(p, q, .8, 25)
        rim = 47 + 3 * np.sin(th * 2 + 1) + 1.5 * np.sin(th * 7)
        d = np.maximum(d, (z - rim) * .6)
        d = np.maximum(d, -np.maximum(r - 5.6, 33 - z))
        arms = [((6, -3, 33), -.5, 17), ((2, 7, 36), 1.3, 18), ((-6, 3, 32), 2.7, 18), ((-4, -6, 38), 4.1, 14), ((7, 3, 41), .4, 13)]
        d = smin(d, draw(q, limbs(arms, 22.5, 5, 3.7, twigs=3, steep=1.3), .7), 2.0)
        door = np.maximum(np.maximum(np.abs(x + .8) - 4.6 + .4 * np.sin(z * .6), (np.abs(x + .8) + z - 22.5) * .71), y)
        cave = np.maximum(r - 7.2, (r + z - 25) * .71)
        d = smax(d, -np.minimum(door, cave), .8)
        d = smin(d, roots(q, 9, 22.5, 3.2, 9, 17), 2.4)
        d = np.maximum(d, -np.maximum(np.maximum(np.abs(x + .8) - 4.2, (np.abs(x + .8) + z - 20) * .71), np.maximum(y, -y - 15)))
        for a, zc, w in ((-.15, 14, 4.0), (.1, 20.5, 3.4), (-.2, 27, 2.8)):
            c = [x - 9.8 * np.cos(a), y - 9.8 * np.sin(a), z - zc]
            d = smin(d, np.maximum(np.hypot(c[0], c[1]) - w - np.minimum(c[2], 0), c[2] - .9) * .7, .25)
        return d
    g.add(fn)
    g.add(lambda p: skull(frame(p, g.on_sand(41.5, 7.5, 1.6), yaw=20, pitch=6), 5.0), (36, 2, -1), (47, 14, 16))
    rubble(g, 7, 8, 2.0, 25, 14, 12)


def fallen_tree(g):
    """Uprooted tree lying across the unit, root plate in the air."""
    o = g.on_sand(17.5, 20.5, 5.0)
    lie = dict(yaw=24, roll=1)

    def fn(p):
        x, y, z = q = frame(p, o, **lie)
        r, th = np.hypot(y, z), np.arctan2(z, y)
        R = np.interp(x, [0, 6, 14, 54], [12, 9.6, 8.6, 7.2])
        d = (r - R) * .9 + .75 * (np.abs(np.sin(th * 5 + .5 * np.sin(x * .16) + .4 * p.n2)) ** .7 - .6) + .1 * p.n2
        d = np.maximum(d, np.maximum(x - 53 - 1.4 * np.sin(5 * th), -x))
        hollow = np.maximum(r - R + 1.9, 38 - x)
        d = np.maximum(d, -hollow)
        for a, b, r0 in (((23, 0, 5), (29, -3, 25), 2.6), ((36, 1, 5), (41, 5, 21), 2.2), ((29, 4, 5), (30, 12, 17), 2.0)):
            c = cap(q, a, b, r0, r0 * .72)
            d = smin(d, np.maximum(c, (z - b[2] + 1.5 + 1.2 * np.sin(x * 2.2 + y)) * .7), 1.0)
        for xc, w in ((14, 3.2), (18.5, 2.6), (46, 2.8)):       # shelf fungus along the front
            c = [x - xc, y + 7.6, z - 1.5 - .15 * xc % 3]
            d = smin(d, np.maximum(np.hypot(c[0], c[1]) - w - np.minimum(c[2], 0), c[2] - .8) * .7, .25)
        return d

    rng = np.random.default_rng(6)
    spokes = []                                                # (root, thickness at each end) in the plane of the disc
    for i in range(17):
        a = np.pi * (-.12 + 1.24 * i / 16) + rng.uniform(-.07, .07)
        steep = np.clip(np.sin(a), 0, 1)
        L = 17 + (1.5 + 8.5 * steep ** 2) * rng.uniform(.6, 1.1)
        bend = rng.uniform(-.22, .22)
        at = lambda r, t, out: (out, r * np.cos(a + t), 6 + r * np.sin(a + t))
        k = [at(2.5, 0, -3.6), at(9.5, bend * .5, -4.6), at(16, bend, -3.0), at(L, bend * .3 + rng.uniform(-.1, .1), rng.uniform(-3, 0))]
        spokes += [(k[0], k[1], 1.9, 1.6), (k[1], k[2], 1.6, 1.25), (k[2], k[3], 1.25, .75)]
        if steep > .75 and i % 2:                               # fork
            spokes.append((k[2], at(L - 1.5, bend + .22, -2.4), 1.05, .7))

    def plate(p):
        x, y, z = q = frame(p, o, **lie)
        z = z - 6
        r, th = np.hypot(y, z), np.arctan2(z, y)
        rim = 17.6 + 1.3 * np.sin(th * 5 + 1) + .9 * np.sin(th * 11) + .5 * p.n2
        d = np.maximum(r - rim, np.abs(x + .3) - 3.6 + .10 * r + .55 * p.n2 + .2 * p.n1) * .85
        d = smin(d, draw(q, spokes, .5), .7)
        return d + .08 * p.n2

    g.add(fn)
    g.add(plate, (1, 1, -1), (40, 49, 60))
    for x, y, h in ((51, 13, 7.0), (56, 10.5, 5.0), (48.5, 8.8, 3.8)):              # toadstools
        c = g.on_sand(x, y, -1)

        def toadstool(p, c=c, h=h):
            a, b, z = frame(p, c)
            r = np.hypot(a, b)
            cap_ = np.maximum(ell([a, b, z], (0, 0, h), (h * .62, h * .62, h * .5)), (r - h * .16 - (z - h * .55)) * .71)
            return np.minimum(np.maximum(r - h * .22, z - h) * .9, cap_)
        g.add(toadstool, (x - 6, y - 5, -1), (x + 6, y + 6, 20))
    rubble(g, 66, 9, 1.9, 25, 14, 12)
    rubble(g, 45, 43, 1.7, -20, 12, 18)


def menhir(p, o, h, w, t, tilt, signs, seed):
    x, y, z = q = frame(p, o, *tilt)
    k = np.clip(z / h, 0, 1)
    ww = w * (1 - .22 * k + .07 * np.sin(z * .19 + seed))
    tt = t * (1 - .25 * k)
    top = h - .32 * (x * (1 if seed % 2 else -1)) - .035 * x * x
    d = smax(smax(np.abs(x + .8 * np.sin(z * .12 + seed)) - ww, np.abs(y) - tt, 2.2), (z - top) * .9, 1.8)
    d = np.maximum(d, -z - 9) + .24 * p.n2 + .10 * p.n1
    for zc, R in signs:
        a, r = np.arctan2(z - zc, x), np.hypot(x, z - zc)
        turn = (r / 2.3 - a / (2 * np.pi)) % 1 - .5
        d = d + .75 * np.clip(1.25 - np.abs(turn) * 2.3 / .5, 0, 1) * (r < R) * (y < 0)
    for zc in np.arange(8, h * .3, 2.4):                       # tally marks up one edge
        d = d + .6 * groove(z - zc - .3 * x, .42) * (x > ww * .35) * (y < 0)
    return d


def standing_stones(g):
    for x, y, h, w, t, tilt, signs, s in ((13.5, 32, 42, 6.6, 4.2, (14, 2, -3), [(30, 4.4)], 1),
                                          (34, 35.5, 51, 7.8, 4.6, (-8, -2, 3), [(38, 5.2), (25, 3.6)], 2),
                                          (39, 13.5, 24, 5.4, 3.9, (-24, 3, 9), [(15, 3.4)], 3)):
        o = g.on_sand(x, y, -2)
        g.add(lambda p, o=o, a=(h, w, t, tilt, signs, s): menhir(p, o, *a), (x - 14, y - 11, -1), (x + 14, y + 11, h + 14))

    def slab(p):                                               # the one that fell, now an altar
        x, y, z = q = frame(p, g.on_sand(17, 12, 1.2), yaw=12, roll=-4)
        d = smax(smax(np.abs(x) - 11 + .3 * y, np.abs(y) - 5.6 + .06 * x, 2.0), np.abs(z) - 3.4, 1.2) + .4 * p.n2
        r, a = np.hypot(x - 3, y), np.arctan2(y, x - 3)
        return d + .75 * np.clip(1.25 - np.abs((r / 2.3 - a / 6.283) % 1 - .5) * 4.6, 0, 1) * (r < 3.6) * (z > 0)
    g.add(slab, (2, 2, -1), (32, 23, 20))
    g.add(lambda p: skull(frame(p, g.on_sand(11.5, 11.5, 6.6), yaw=-14), 5.0), (5, 5, 4), (18, 18, 22))
    rubble(g, 27, 24, 1.8, 25, 14, 12)
    rubble(g, 45, 26, 1.5, -20, 12, 18)


def charcoal_hut(g):
    """Charcoal burner's hut: poles and turf round a low door, with a log pile."""
    o = g.on_sand(28, 29, -.5)

    def hut(p):
        x, y, z = q = frame(p, o, yaw=-14)
        r, th = np.hypot(x, y), np.arctan2(y, x)
        R = 17.2 - z * .345
        d = (r - R) * .92
        turf = np.floor(z / 5.2)
        d = d + .5 * groove(z % 5.2 - 2.6, .55) + .4 * groove(((th * 5 + turf * .5) % 1 - .5) * r / 5, .45) + .22 * p.n2
        d = np.maximum(d, z - 42)
        for i in range(11):                                      # poles crossing at the top
            a = 2 * np.pi * i / 11 + .1
            if abs(np.angle(np.exp(1j * (a + np.pi / 2)))) < .28:
                continue
            c, s = np.cos(a), np.sin(a)
            d = np.minimum(d, cap(q, (17.4 * c, 17.4 * s, -1), (-2.6 * c, -2.6 * s, 50.5 + 2 * np.sin(i * 2.3)), 1.5, 1.05) + .08 * p.n2)
        door = np.maximum(np.maximum(np.abs(x) - 5.0, (np.abs(x) + z - 23.5) * .71), y)
        d = np.maximum(d, -np.maximum(door, 8.5 - r))
        jamb = np.abs(np.maximum(np.abs(x) - 5.9, (np.abs(x) + z - 25) * .71)) - 1.0
        d = np.minimum(d, np.maximum(np.maximum(jamb, np.abs(y + 11.8) - 5.4 + z * .10), np.maximum(z - 26, -y - 17.8)))
        return d

    def logs(p):
        x, y, z = q = frame(p, g.on_sand(11.0, 9.5, 1.2), yaw=8)
        out = []
        for j, n in enumerate((3, 2, 1)):
            for i in range(n):
                yy, zz = (i - (n - 1) / 2) * 4.1, 3.5 * j
                r = np.hypot(y - yy, z - zz)
                end = .3 * groove(r % 1.0 - .5, .25)
                th = np.arctan2(z - zz, y - yy)
                out.append(np.maximum(r - 2.15 + .25 * np.abs(np.sin(th * 5)), np.abs(x - .5 * np.sin(i * 3 + j)) - 7.6 + end))
        return least(out) + .06 * p.n2

    def stump(p):
        x, y, z = q = frame(p, g.on_sand(41.5, 7.8, -1))
        r = np.hypot(x, y)
        d = np.maximum(r - 4.4 - .9 * np.exp(-z / 2.5) + .3 * np.sin(np.arctan2(y, x) * 9), z - 7.4 + .3 * groove(r % 1.3 - .65, .3))
        return d * .85 + .08 * p.n2
    g.add(hut)
    g.add(logs, (1.5, 1, -1), (22, 19, 22))
    g.add(stump, (35, 2, -1), (48.5, 14, 18))


# ---- Empire fillers ----

def graveyard(g):
    """Village graveyard behind a lychgate. Two of the graves are already open."""
    o = g.on_sand(38, 34, -.8)

    def gate(p):
        x, y, z = q = frame(p, o, yaw=2)
        m = [np.abs(x), np.abs(y), z]
        d = plank(p, m, (9.6, 4.0, 17), (1.5, 1.5, 18), 2)
        d = np.minimum(d, plank(p, m, (9.6, 0, 31), (1.6, 6.6, 1.6), 1))
        d = np.minimum(d, rbox(m, (9.6, 0, 3), (2.6, 6.2, 5), .6) + .15 * p.n2)
        brace = np.maximum(np.maximum((9.6 - m[0]) + (22.5 - z), z - 32.5), np.maximum(np.abs(m[1] - 4) - 1.0, m[0] - 9.6)) * .71
        d = np.minimum(d, brace)
        d = np.minimum(d, np.maximum(plank(p, q, (0, 0, 31), (9.6, 5.0, 1.5), 0), -9))
        roof = (np.abs(y) * 1.05 + z - 49.5) * .69                                 # solid gable over the beams
        course = np.floor((z + 40) / 3.4)
        tiles = .5 * ((z + 40) % 3.4) / 3.4 + .35 * groove((x + 1.7 * (course % 2)) % 3.4 - 1.7, .35)
        body = np.maximum(np.maximum(roof + tiles, np.abs(x) - 13.6 + .3 * np.sin(z)), 31.6 - z + np.clip(m[1] - 5.4, 0, 9) * -1.0 + np.clip(m[1] - 5.4, 0, 9) * 2.0)
        under = np.maximum((m[1] - (z - 31.6) - 7.6) * .71, (m[0] - (z - 31.6) - 11.4) * .71)
        return np.minimum(d, np.maximum(body, under))

    def wall(p, x0, x1):
        q = frame(p, (0, 0, 0))
        x, y, z = q[0], q[1] - 35, q[2] - g.on_sand((x0 + x1) / 2, 35, 0)[2]
        top = 12.5 + 1.0 * np.sin(x * .5) - 5 * np.clip((np.abs(x - 38) - 27) / 8, 0, 1)
        d = np.maximum(np.maximum(np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(y) - 2.9), z - top)
        c = np.floor(z / 3.7)
        return d + .55 * groove(z % 3.7 - 1.85, .42) + .55 * groove((x + 3.1 * (c % 2) + np.sin(c * 5)) % 6.2 - 3.1, .42) + .25 * p.n2

    def stone(p, at, w, h, kind, tilt):
        x, y, z = q = frame(p, at, *tilt)
        if kind == 0:
            f = np.where(z < h - w, np.abs(x) - w, np.hypot(x, z - h + w) - w)
        elif kind == 1:
            f = np.maximum(np.abs(x) - w, (np.abs(x) * .9 + z - h) * .74)
        else:
            f = np.minimum(np.maximum(np.abs(x) - w, z - h + 3), np.hypot(x, z - h + 3.4) - w * .62)
        d = np.maximum(np.maximum(f, np.abs(y) - 1.7), -z - 4)
        inner = np.clip((f + 1.5) / .4, 0, 1) * np.clip((-f - .7) / .4, 0, 1)
        d = d + .5 * inner * (y < 0) * (z > 2)
        for zc in (h * .62, h * .48, h * .34):
            d = d + .5 * groove(z - zc, .4) * (np.abs(x) < w * .6) * (y < 0)
        return np.minimum(d, rbox(q, (0, 0, 0), (w + 1.1, 2.9, 2.0), .4)) + .16 * p.n2

    g.add(gate, (22, 22, -1), (54, 46, 64))
    g.add(lambda p: wall(p, 2.5, 27), (1, 30, -1), (29, 41, 28))
    g.add(lambda p: wall(p, 49, 72.5), (47, 30, -1), (74, 41, 28))
    for x, y, w, h, kind, tilt in ((11, 24, 4.6, 17, 0, (6, 3, -5)), (25, 21, 4.2, 15, 1, (-8, -4, 6)), (52, 23, 4.8, 18, 2, (-5, 3, 4)), (65.5, 23.5, 4.4, 16, 0, (9, -5, -7))):
        g.add(lambda p, a=(g.on_sand(x, y, -.6), w, h, kind, tilt): stone(p, *a), (x - 8.5, y - 6, -1), (x + 8.5, y + 7, 32))

    def mound(p, x, y, yaw, opened):
        a, b, z = q = frame(p, g.on_sand(x, y, -.4), yaw=yaw)
        d = ell(q, (0, 0, 0), (5.6, 8.2, 3.4)) + .5 * p.n2 + .25 * p.n1
        if opened:                                             # dug out from below
            d = np.maximum(d, -ell(q, (0, -.5, 3.6), (3.2, 5.4, 3.3)))
            m = least([cap(q, (0, 1, -1), (.3, 0, 7.2), 1.15, .95)]
                      + [cap(q, (.3, 0, 7.0), (.3 + 2.3 * np.sin(t), -.6, 7.0 + 3.6 * np.cos(t)), .85, .7) for t in (-.8, -.25, .3, .85)], .3)
            d = np.minimum(d, m)
        return d
    for x, y, yaw, op in ((11.5, 12, 4, 1), (25.5, 9.8, -6, 0), (52, 11, 3, 0), (65, 12, -5, 1)):
        g.add(lambda p, a=(x, y, yaw, op): mound(p, *a), (x - 9, y - 10.5, -1), (x + 9, y + 10.5, 24))
    rubble(g, 38.5, 9, 1.6, 25, 14, 12)


def scarecrow(g):
    """Scarecrow and a haystack at the edge of the ploughed field."""
    o = g.on_sand(14.5, 21, -1.5)

    def crow(p):
        x, y, z = q = frame(p, o, yaw=8, roll=-2)
        a = np.abs(x)
        m = [a, y, z]
        d = plank(p, q, (0, .8, 15), (1.6, 1.6, 17), 2)
        # ragged coat, flaring down; arms raised so nothing needs support
        th = np.arctan2(y, x)
        w = np.interp(z, [11, 14, 27, 33, 36], [6.4, 6.2, 4.6, 4.9, 2.4])
        coat = (np.sqrt((x / w) ** 2 + (y / (w * .72)) ** 2) - 1) * w * .72
        hem = 13.5 + 2.6 * np.abs(np.sin(th * 3.5 + .6)) + .6 * p.n2
        fold = .4 * np.sin(th * 9 + z * .12) * np.clip((30 - z) / 14, 0, 1)
        coat = np.maximum(coat + fold, np.maximum(hem - z, z - 36) * .8)
        under = (np.hypot(x, y) - 1.8 - (z - 8.6)) * .71              # cone under the hem
        d = np.minimum(d, np.maximum(coat, under))
        sleeve = cap(m, (3.2, 0, 30), (10.4, -.3, 38.6), 2.4, 2.5)
        d = smin(d, np.maximum(sleeve, (a * .62 + z * .78 - 38.6)), .6)
        straw = least([cap(m, (10, -.3, 37.8), (10.0 + 2.6 * np.sin(t), -.3 + s, 43.2), .95, .65) for t, s in ((-.7, .6), (.1, -1.0), (.8, .5))], .2)
        d = np.minimum(d, straw)
        d = d + .5 * groove(x, .4) * (y < 0) * (z > 16) * (z < 34)
        head = ell(q, (0, -.4, 38.6), (3.5, 3.4, 4.2))
        face = np.minimum(least([ell(m, (1.4, -3.8, 39.4), (.65, 1.2, .8))]), np.maximum(np.abs(z - 36.9 - .10 * x * x) - .35, np.maximum(a - 2.0, y + 2)))
        head = np.maximum(head, -face)
        r = np.hypot(x, y + .4)
        brim = np.maximum((r - 2.7 - (z - 39.8)) * .71, np.maximum(r - 6.0, z - 43.4 + .22 * r))
        crown = np.maximum(np.maximum(r - 3.5 + (z - 42) * .22, z - 49.0 + .5 * x), 41 - z)
        return np.minimum(d, np.minimum(head, np.minimum(brim, crown))) + .1 * p.n2

    h = g.on_sand(34.5, 31, -.5)

    def hay(p):
        x, y, z = q = frame(p, h, roll=2)
        r, th = np.hypot(x, y), np.arctan2(y, x)
        R = np.interp(z, [-1, 0, 6, 14, 20, 30, 38, 42], [12.2, 12.4, 13.2, 13.6, 12.6, 8.2, 3.6, 1.6])
        s = .8 * np.abs(np.sin(th * 13 + 1.8 * np.sin(z * .22) + .8 * p.n2)) ** .6 + .35 * np.abs(np.sin(th * 29 - z * .3))
        d = (r - R) * .8 + s - .5 + .35 * p.n2
        d = np.maximum(d, z - 41)
        d = np.minimum(d, cap(q, (0, 0, 20), (0, 0, 46.5), 1.5, 1.2))
        band = np.abs(z - 26 + .14 * x) - .8
        return np.minimum(d, np.maximum(np.abs(r - R - .5) - .7, band))

    def fence(p):
        x, y, z = q = frame(p, g.on_sand(27, 7.8, -1.5), yaw=-3)
        out = [plank(p, q, (c, 0, 7), (1.35, 1.35, 8), 2) for c in (-19, -6.5, 6, 18.5)]
        for zc, a, b in ((6.0, -21, 21), (11.6, -21, 8.5)):
            c = (a + b) / 2
            rail = plank(p, q, (c, -1.5, zc), ((b - a) / 2, .9, 1.45), 0)
            out.append(np.maximum(rail, -9))
        return least(out)
    g.add(crow, (1.2, 9, -1), (29, 33, 62))
    g.add(hay, (18, 15, -1), (49.5, 48.5, 60))
    g.add(fence, (2, 2.5, -1), (49.5, 13.5, 22))


def fountain(g):
    """Town fountain, full of sand, with a statue of some old burgomaster."""
    o = g.on_sand(25, 25.5, -1)

    def octo(x, y):
        a, b = np.abs(x), np.abs(y)
        return np.maximum(np.maximum(a, b), (a + b) * .7071)

    def basin(p):
        x, y, z = q = frame(p, o, yaw=22.5)
        r = octo(x, y)
        top = 13.5
        d = np.maximum(r - 19.0, z - top)
        d = np.minimum(d, np.maximum(r - 20.4, np.abs(z - top + .4) - 1.4))
        d = np.minimum(d, np.maximum(r - 20.8, z - 3.4))
        d = np.maximum(d, (r - 20.4 + np.clip(top - 1.8 - z, 0, 1.4)) * (np.abs(z - top) < 3.6) + -99 * (np.abs(z - top) >= 3.6))
        level = 9.5 + 2.6 * np.exp(-((x + 6) ** 2 + (y - 9) ** 2) / 60) + .3 * np.sin(1.3 * y + .5 * np.sin(x * .6)) + 1.8 * np.exp(-(r / 7) ** 2)
        d = np.maximum(d, -np.maximum(r - 16.2, level - z))
        ang = (np.arctan2(y, x) + np.pi / 8) % (np.pi / 4) - np.pi / 8
        face = np.hypot(x, y) * np.sin(ang)
        panel = np.maximum(np.abs(face) - 5.4, np.abs(z - 8) - 2.7)
        d = d + .6 * np.clip(-panel / .4, 0, 1) * (r > 18) * np.clip((np.abs(face) + 9) / 9, 0, 1)
        chip = ell(q, (-19, -9, top), (6, 6, 4.5)) + .5 * p.n2
        return smax(d, -chip, .2) + .12 * p.n2

    def statue(p):
        x, y, z = q = frame(p, o, yaw=-8)
        a = np.abs(x)
        r = octo(x, y)
        d = np.maximum(r - np.interp(z, [0, 24, 25.5, 29, 30, 32], [5.4, 4.7, 4.7, 7.0, 7.0, 6.6]), z - 31.5) * .85
        for i, (sx, sy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):                # spouts
            d = smin(d, cap(q, (3 * sx, 3 * sy, 17.5), (7.6 * sx, 7.6 * sy, 22), 1.7, 1.35), .5)
        z = z - 31.5
        q = [x, y, z]
        m = [a, y, z]
        th = np.arctan2(y, x)
        w = np.interp(z, [0, 2, 12, 15, 20, 22, 23.5], [6.0, 5.8, 4.0, 3.9, 5.2, 4.6, 2.2])
        s = (np.sqrt((x / w) ** 2 + (y / (w * .74)) ** 2) - 1) * w * .74
        s = np.maximum(s + .5 * np.sin(th * 8 + .5 * np.sin(z * .3)) * np.clip((13 - z) / 8, 0, 1), np.maximum(z - 23.6, -z - 1))
        s = np.minimum(s, np.maximum(np.abs(s) - .5, np.abs(z - 13.2) - .8))
        arm = smin(cap(m, (4.6, 0, 20.0), (5.4, -1.0, 13.2), 1.6, 1.4), cap(m, (5.4, -1.0, 13.2), (1.4, -4.4, 15.2), 1.4, 1.1), .5)
        s = smin(s, arm, .5)
        book = frame(p, (o[0], o[1], o[2]), yaw=-8)
        bk = [book[0], book[1] + 5.0, book[2] - 31.5 - 16.4]
        t = rbox(bk, (0, 0, 0), (2.3, .9, 2.5), .2) + .45 * groove(bk[0], .4) * (bk[1] < 0)
        s = np.minimum(s, np.maximum(t, -9))
        s = np.minimum(s, np.maximum(ell(bk, (0, 1.2, -2.4), (2.0, 2.6, 2.8)), -9))                 # hands under it
        chain = np.abs(np.hypot(x, (z - 22.5) * .8) - 4.4) - .5
        s = np.minimum(s, np.maximum(np.maximum(chain, s - .5), np.maximum(y, z - 21)))
        head = smin(cap(q, (0, 0, 22), (0, -.2, 26), 1.7, 1.7), ell(q, (0, -.4, 27.6), (2.5, 2.8, 3.2)), .5)
        head = smin(head, cap(q, (0, -2.2, 25.8), (0, -2.9, 22.8), 1.5, .9), .5)                       # beard
        head = smin(head, ell(q, (0, -3.1, 27.6), (.5, .8, .9)), .3)
        head = np.maximum(head, -ell(m, (1.0, -3.0, 28.3), (.55, .9, .4)))
        head = np.minimum(head, np.maximum(ell(q, (.3, 0, 30.2), (3.7, 3.7, 1.9)), -(z - 28.2 - (np.hypot(x, y) - 2.4))))      # flat cap
        return np.minimum(d, np.minimum(s, head)) + .08 * p.n2
    g.add(basin)
    g.add(statue, (12, 12, -1), (38, 39, 75))
    rubble(g, 6.5, 6.5, 1.7, 25, 14, 12)


# ---- desert fillers ----

def sphinx(g):
    """Lion with a dead king's head, facing the front."""
    o = g.on_sand(25, 39, 0)
    up = 9.0

    def plinth(p):
        x, y, z = q = frame(p, o, yaw=1.5, roll=1)
        d = np.minimum(rbox(q, (0, 0, 0), (17.5, 32.5, up - 2), .5), rbox(q, (0, 0, up - 1.4), (18.6, 33.6, 1.4), .5))
        d = np.minimum(d, rbox(q, (0, 0, -1.5), (19.6, 34.4, 2.6), .5))
        front = np.abs(y) - 32.5 > np.abs(x) - 17.5
        u = np.where(front, x * np.sign(-y), y * np.sign(x))
        cells = [(-27.5 + 5.5 * i, 0, k) for i, k in enumerate((1, 0, 4, 2, 5, 3, 0, 1, 4, 5, 2))]
        d = d + carve(u, (z - 4.6) * 1.35, [(a, b, k) for a, b, k in cells if abs(a) < 28], (np.abs(u) < 14.5) | ~front)
        chip = ell(q, (17.5, -33, up), (6, 6, 6)) + .5 * p.n2
        return smax(d + .12 * p.n2, -chip, .2)

    def lion(p):
        x, y, z = q = frame(p, (o[0], o[1], o[2]), yaw=1.5, roll=1)
        z = z - up
        q = [x, y, z]
        a = np.abs(x)
        m = [a, y, z]
        b = cap(q, (0, 17, 9.0), (0, -7, 11.0), 8.4, 8.2)
        b = smin(b, rbox(q, (0, 5, 2.5), (6.6, 18.5, 4.5), 1), 1.0)
        b = smin(b, ell(q, (0, -8.5, 12.0), (8.8, 8.0, 12.0)), 2.0)            # chest
        b = smin(b, ell(m, (7.0, 17.0, 8.0), (5.8, 11.6, 9.6)), 1.0)           # haunches
        b = smin(b, cap(m, (10.4, 15, 2.1), (10.8, 1.0, 2.0), 2.7, 2.4), .7)
        b = b + .35 * groove((y + .15 * z) % 5.0 - 2.5, .6) * (y > -4) * (y < 8) * (z > 5)       # ribs
        fore = smin(cap(m, (6.0, -7, 5.0), (6.0, -25, 3.2), 4.0, 3.0), ell(m, (6.0, -27.4, 2.6), (3.6, 4.4, 3.2)), .7)
        fore = fore + .8 * (groove(a - 4.8, .45) + groove(a - 7.2, .45)) * (y < -27.6)
        b = smin(b, fore, .8)
        b = smin(b, least([cap(q, (0, 27.5, 6), (6, 29.5, 1.6), 2.0, 1.7), cap(q, (6, 29.5, 1.6), (14.4, 24, 1.5), 1.7, 1.5), cap(q, (14.4, 24, 1.5), (14.8, 16, 1.6), 1.5, 2.0)], .5), .7)
        b = np.maximum(b, -z - 1)
        k = .90
        c, s = np.cos(-.05), np.sin(-.05)
        hq = [x / k, (y + 11.5) / k, (z - 29.5) / k]
        head = royal_head(p, hq, flare=.15, drop=35) * k                      # the headcloth reaches the plinth
        b = smin(b, head, .7)
        return b + .1 * p.n2
    g.add(plinth, (1, 1, -1), (49, 74.5, 24))
    g.add(lion, (2, 2, 3), (48, 74, 76))
    rubble(g, 5.5, 5, 1.6, 25, 14, 12)
    rubble(g, 45.5, 5.5, 1.9, -20, 12, 20)


def cobra(g):
    """Rearing cobra on its coils, twice the height of a man."""
    o = g.on_sand(25, 26, 0)
    up = 8.0

    def plinth(p):
        x, y, z = q = frame(p, o, yaw=-3, roll=2)
        d = np.minimum(rbox(q, (0, 0, 0), (18.0, 18.0, up - 1.6), .5), rbox(q, (0, 0, up - 1.2), (19.2, 19.2, 1.2), .5))
        d = np.minimum(d, rbox(q, (0, 0, -2), (20.4, 20.4, 2.6), .5))
        front = np.abs(y) > np.abs(x)
        u = np.where(front, x * np.sign(-y), y * np.sign(x))
        d = d + carve(u, (z - 4.0) * 1.35, [(-13.5 + 5.4 * i, 0, k) for i, k in enumerate((4, 0, 3, 5, 2, 1))], np.abs(u) < 16.5)
        return smax(d + .12 * p.n2, -(ell(q, (-19, -19, up), (7, 6, 6)) + .5 * p.n2), .2)

    def snake(p):
        x, y, z = q = frame(p, (o[0], o[1], o[2]), yaw=-3, roll=2)
        z = z - up
        q = [x, y, z]
        r, th = np.hypot(x, y), np.arctan2(y, x)
        scale = lambda s, t: .3 * np.abs(np.sin(s * 2.2 + t * 2.2) * np.sin(s * 2.2 - t * 2.2)) ** .5
        coils = None
        for R, zc, w in ((12.2, 3.9, 4.6), (9.0, 10.2, 4.2), (6.0, 15.8, 3.7)):
            zz = zc + .7 * np.sin(th + zc)
            c = np.hypot(r - R, (z - zz) * 1.02) - w
            c = c + scale(th * R, np.arctan2(z - zz, r - R) * w) - .15
            coils = c if coils is None else np.minimum(coils, c)
        d = np.minimum(coils, np.maximum(r - 11, z - 15) * .9)
        d = np.minimum(d, np.maximum(r - 12.2, z - 3.5))
        t = [(0, 5.0, 14), (0, 6.4, 24), (0, 3.6, 36), (0, 1.0, 45)]
        neck = least([cap(q, t[i], t[i + 1], (4.6, 4.3, 3.9, 3.5)[i], (4.3, 3.9, 3.5, 3.5)[i]) for i in range(3)], 1.0)
        # hood: a wide flat shape that narrows at 45 degrees underneath
        cy = np.interp(z, [20, 36, 48], [5.8, 3.6, .6])
        w = np.interp(z, [21, 25, 33, 38, 43, 47, 49], [2.5, 5.0, 11.0, 12.4, 10.4, 6.0, 3.0])
        thick = 2.6 + 1.0 * np.clip(1 - np.abs(x) / 9, 0, 1)
        hood = np.maximum((np.abs(x) - w) * .75, np.maximum(np.abs(y - cy + .012 * x * x) - thick, np.maximum(21 - z, z - 49)))
        belly = (y < cy) * np.clip((4.6 - np.abs(x)) / .5, 0, 1)
        mark = np.abs(np.hypot((np.abs(x) - 7.6) / .8, z - 38.5) - 2.2) - .4
        hood = hood + .5 * groove(z % 2.6 - 1.3, .4) * belly + .6 * np.clip(-mark / .3 + .5, 0, 1) * (y < cy) + scale(x, z) * (y > cy)
        d = smin(d, smin(neck, hood, 1.2), .6)
        m = [np.abs(x), y, z]
        h = ell(q, (0, -1.6, 48.4), (5.0, 6.0, 4.0))
        h = smin(h, cap(m, (1.0, -4.0, 47.4), (.8, -9.4, 43.6), 2.8, 1.9), 1.4)
        h = smin(h, ell(m, (3.6, -3.6, 49.6), (1.4, 2.4, 1.3)), .5)                    # brow
        h = np.maximum(h, -ell(m, (4.0, -5.0, 48.2), (1.2, 1.3, .8)))
        h = h + .5 * groove(z - 44.2 - .72 * (y + 9), .4) * (y < -4.5)                  # mouth
        d = smin(d, h, .8)
        disc = np.maximum(np.hypot(x, z - 55.6) - 5.4, np.abs(y - .4) - 1.6)              # sun disc
        disc = disc + .5 * groove(np.hypot(x, z - 55.6) - 4.0, .4)
        d = smin(d, disc, .5)
        tail = least([cap(q, (13.2, -4, 3), (15.0, -10.6, 2.2), 2.6, 2.0), cap(q, (15.0, -10.6, 2.2), (9.4, -15.0, 1.3), 2.0, 1.1)], .4)
        return np.maximum(smin(d, tail, .5), -z - .8) + .08 * p.n2
    g.add(plinth, (1, 1, -1), (49, 49, 22))
    g.add(snake, (3, 3, 3), (47, 47, 84))
    rubble(g, 5, 5.5, 1.7, 25, 14, 12)


def barge(g):
    """The king's river barge, run aground. The river has gone."""
    o = g.on_sand(50, 27, -3.5)
    lie = dict(yaw=5, pitch=4)

    def rise(x):
        return 35 * np.clip(np.abs(x) / 43, 0, 1.1) ** 4.2

    def hull(p):
        x, y, z = q = frame(p, o, **lie)
        t = np.clip(np.abs(x) / 43, 0, 1)
        up = rise(x)
        slope = 35 * 4.2 / 43 * t ** 3.2
        k = 1 / np.sqrt(1 + slope ** 2)
        w = np.interp(t, [0, .35, .6, .75, .86, 1], [11.5, 11.0, 8.6, 5.4, 3.2, 2.7])
        depth = np.interp(t, [0, .5, .75, .9, 1], [14.5, 14, 10, 6.4, 5.4])
        h = z - up                                                                  # 0 at the keel
        side = np.abs(y) - w * np.clip(.62 + .42 * h / depth, .5, 1.04)
        low = np.where(t < .70, -h - 12, -h * k)
        d = np.maximum(np.maximum(side, (h - depth) * k), np.maximum(low, np.abs(x) - 44))
        d = d + .5 * groove(h % 3.6 - 1.8, .4) * (t < .8)                              # strakes
        well_ = np.maximum(np.maximum(np.abs(y) - w + 1.7, (depth - 3.2 - h)), (t - .72) * 43)
        d = np.maximum(d, -well_)
        for xc in np.arange(-36, 37, 8):                                             # rope bindings
            d = np.minimum(d, np.maximum(np.maximum(np.abs(x - xc) - .9, side - .45), np.maximum((h - depth) * k, low)))
        return d + .1 * p.n2

    def ends(p):
        x, y, z = q = frame(p, o, **lie)
        out = []
        for s in (-1, 1):                                                          # papyrus bud on each end
            b = [x - s * 42.2, y, z - 38.2]
            r = np.hypot(b[0], b[1])
            R = np.interp(b[2], [-4, 0, 3, 9, 11.5], [2.8, 2.8, 5.2, 4.0, .8])
            th = np.arctan2(b[1], b[0])
            out.append(np.maximum((r - R - .35 * np.abs(np.sin(th * 4))) * .75, np.maximum(-b[2] - 6, b[2] - 11)))
            out.append(np.maximum(np.hypot(r - 2.9, b[2] + 1.0) - .8, -9))
        return least(out, .3)

    def cabin(p):
        x, y, z = q = frame(p, o, **lie)
        z = z - 11
        q = [x + 1, y, z]
        x = q[0]
        d = rbox(q, (0, 0, 9), (12.0, 7.6, 11.5), .4)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 12.0 - np.clip(z - 20, 0, 2.6) * .8, np.abs(y) - 7.6 - np.clip(z - 20, 0, 2.6) * .8), np.abs(z - 21.4) - 2.0))
        d = np.minimum(d, np.maximum(ell(q, (0, 0, 22.8), (12.5, 7.8, 5.2)), 22 - z))      # curved roof
        for zc in (19.4,):
            d = np.minimum(d, rbox(q, (0, 0, zc), (12.6, 8.2, .7), .3))
        front = np.abs(y) > 6.8
        d = d + carve(x * np.sign(-y), z - 15.2, [(-9, 0, 4), (-4, 0, 3), (4, 0, 0), (9, 0, 1)], front)
        d = d + carve(x * np.sign(-y), z - 8.6, [(-9, 0, 5), (9, 0, 2)], front)
        d = np.maximum(d, -np.maximum(np.maximum(np.abs(x) - 4.4, (np.abs(x) + z - 15.6) * .71), y + 3.4))
        side_ = np.abs(x) > 11.2
        d = d + carve(y * np.sign(x), z - 12, [(0, 0, 0)], side_)
        return smax(d + .12 * p.n2, -(ell(q, (13, 8, 24), (6, 6, 6)) + .5 * p.n2), .2)

    def coffin(p):                                          # the king himself, looking out of the door
        x, y, z = q = frame(p, o, **lie)
        q = [x + 1, y + 2.0, z - 11]
        m = [np.abs(q[0]), q[1], q[2]]
        d = cap(q, (0, 0, 2), (0, 0, 7.5), 2.6, 3.0)
        d = np.minimum(d, skull([q[0], q[1] + 1.4, q[2] - 11.2], 4.6))
        return smin(d, cap(m, (2.8, 0, 7.8), (.4, -2.6, 6.0), 1.0, .8), .4)
    g.add(hull)
    g.add(ends, None, None)
    g.add(cabin, (32, 13, 2), (68, 42, 48))
    g.add(coffin, (42, 14, 4), (57, 34, 34))
    d = 11 + o[2]
    jar(g, 74.5, 28.8, 9.5, "jackal", base=d - .3)
    jar(g, 25.5, 24.6, 9.0, "round", base=d - .6)
    jar(g, 14, 9, 10.5, "open", (20, 40, 0), .8)
    rubble(g, 84, 9, 2.1, 25, 14, 12)
    rubble(g, 47, 6.5, 1.7, -20, 12, 18)


def one(name, file, rank, height, fn):
    n = (rank - 1) * 6 + (file - 1) % 6 + 1
    return (f"wood_25x25_{n}_{name}", 1, 1, file, rank, height, fn, [])


FILLERS = {
    # trees: one model each, scattered from the third rank back
    "tree_14": one("oak", 2, 3, 84.0, tree_oak),
    "tree_17": one("pine", 5, 3, 104.0, tree_pine),
    "tree_21": one("dead_trunk", 3, 4, 66.0, tree_snag),
    "tree_25": one("young_pine", 1, 5, 86.0, tree_pine_young),
    "tree_29": one("birches", 5, 5, 90.0, tree_birch),
    "tree_20": one("twisted_tree", 8, 4, 78.0, tree_hollow),       # base 20, in the right-hand file of a unit of 40
    "great_oak": ("wood_50x50_hollow_oak", 2, 2, 3, 3, 98.0, great_oak, []),
    "fallen_tree": ("wood_75x50_fallen_tree", 3, 2, 2, 3, 58.0, fallen_tree, []),
    "standing_stones": ("wood_50x50_standing_stones", 2, 2, 3, 3, 66.0, standing_stones, []),
    "charcoal_hut": ("wood_50x50_charcoal_burners_hut", 2, 2, 3, 3, 68.0, charcoal_hut, []),
    "graveyard": ("march_75x50_graveyard", 3, 2, 2, 3, 66.0, graveyard, [(38, 45, 30, 4, 2.0)]),
    "scarecrow": ("march_50x50_scarecrow", 2, 2, 3, 3, 64.0, scarecrow, [(36, 45, 12, 5, 2.0)]),
    "fountain": ("march_50x50_town_fountain", 2, 2, 3, 3, 78.0, fountain, [(10, 42, 9, 7, 2.5), (42, 40, 7, 8, 2.0)]),
    "sphinx": ("filler_50x75_sphinx", 2, 3, 3, 3, 76.0, sphinx, [(25, 71, 20, 5, 3.0), (6, 50, 6, 15, 2.0)]),
    "cobra": ("filler_50x50_cobra", 2, 2, 3, 3, 84.0, cobra, [(25, 45, 18, 5, 2.5), (44, 28, 5, 12, 1.5)]),
    "barge": ("filler_100x50_river_barge", 4, 2, 2, 3, 74.0, barge,
              [(50, 39, 26, 6, 3.0), (30, 14, 14, 5, 1.8), (68, 15, 9, 5, 2.0)]),
}
STYLE = {**{n: "forest" for n in FILLERS if n.startswith("tree_") or n in ("great_oak", "fallen_tree", "standing_stones", "charcoal_hut")},
         "graveyard": "track", "scarecrow": "field", "fountain": "street"}
