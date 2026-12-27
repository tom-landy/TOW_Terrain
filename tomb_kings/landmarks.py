"""More desert and Empire fillers, and single-base pieces to scatter. Built by make_filler.py."""
import numpy as np
from props import rubble, jar, plank, rope, coffin_shape
from more_fillers import least, limbs, draw, roots, bark, skull
from sculpt import smin, smax, frame, ell, cap, rbox, groove, glyph, carve


def carved_plinth(p, q, hx, hy, h, signs=(3, 0, 4, 1, 5, 2)):
    """Stepped block with a row of signs on every side. Its top is at z = h."""
    x, y, z = q
    d = np.minimum(rbox(q, (0, 0, 0), (hx, hy, h - 2), .5), rbox(q, (0, 0, h - 1.4), (hx + 1, hy + 1, 1.4), .5))
    d = np.minimum(d, rbox(q, (0, 0, -1), (hx + 2.2, hy + 2.2, 3.2), .5))
    front = np.abs(y) - hy > np.abs(x) - hx
    for u, half, on in ((x * np.sign(-y), hx, front), (y * np.sign(x), hy, ~front)):
        n = int(2 * (half - 1) / 5.4)
        d = d + carve(u, z - (h + 1) / 2, [((i - (n - 1) / 2) * 5.4, 0, signs[i % 6]) for i in range(n)], on)
    return d + .12 * p.n2


# ---- desert ----

def falcon(g):
    """Falcon in a tall crown, on a carved plinth."""
    o, up, tip = g.on_sand(25, 26, 0), 12.0, dict(yaw=-6, roll=1.5)

    def bird(p):
        q = frame(p, o, **tip)
        x, y, z = q[0], q[1], q[2] - up
        q = [x, y, z]
        a = np.abs(x)
        m = [a, y, z]
        body = smin(ell(q, (0, 1.5, 15), (8.2, 8.4, 14)), cap(q, (0, 0, 20), (0, -1.5, 27), 6.6, 5.4), 2)
        lift = np.zeros_like(x)                                 # rounded feathers, each lapping the one below
        for k in range(-1, 2):
            row = np.floor(z / 3.2) + k
            u = (x + 2.0 * (row % 2)) % 4.0 - 2.0
            v = z - row * 3.2 - 2.2 * (u / 2.0) ** 2
            lift = np.maximum(lift, (v > 0) * np.clip(1 - v / 6.4, 0, 1))
        feather = -.8 * lift * (y < 0) * (z > 7) * (z < 27)
        body = body + .35 + feather
        # folded wings run down the sides into the tail
        wing = smax(ell(m, (5.6, 3.2, 14.0), (3.6, 7.6, 14.0)), -(z - 1), .3)
        rows = .55 * groove((z + .55 * y) % 3.4 - 1.7, .45) * (z < 20) + .5 * groove((y * .8 - z * .35) % 2.6 - 1.3, .4) * (z < 12)
        d = smin(body, wing + rows, .5)
        tail = np.maximum(np.maximum(a - 4.2, np.abs(y - 10.5 + .36 * z) - 2.0), np.maximum(z - 17, -z - 1))
        d = smin(d, tail + .5 * groove(a % 2.8 - 1.4, .4), .6)
        for zz, r in ((2.6, 3.0),):                              # feathered legs, then claws
            d = smin(d, cap(m, (3.8, -3.6, 8), (3.9, -4.6, zz), 3.6, r), .8)
        toe = least([cap(m, (3.9, -4.6, 1.5), (3.9 + t, -9.6 + abs(t) * .5, 1.0), 1.7, 1.15) for t in (-2.2, 0, 2.2)], .2)
        d = smin(d, toe, .3)
        h = smin(ell(q, (0, -2.4, 32.0), (5.7, 6.4, 5.6)), cap(q, (0, -1, 26), (0, -2, 30), 5.4, 5.2), 1.0)
        beak = smin(cap(q, (0, -7.2, 32.4), (0, -10.2, 30.6), 2.3, 1.5), cap(q, (0, -10.2, 30.6), (0, -10.0, 28.2), 1.5, .7), .4)
        h = smin(h, beak, .6)
        eye = ell(m, (3.9, -5.8, 33.2), (1.1, 1.4, 1.1))
        h = np.minimum(h + .5 * np.clip(1 - np.abs(eye - .5) / .35, 0, 1), eye)
        h = h + .55 * np.clip(1 - np.abs(np.hypot((y + 3.2) * .9, z - 29.6) - 2.0) / .4, 0, 1) * (z < 31) * (a > 2.4)
        d = smin(d, h, .8)
        r = np.hypot(x, y + 1.6)                                  # double crown
        d = np.minimum(d, np.maximum(r - 3.7 - (z - 35) * .14, np.maximum(35 - z, z - 40.0 - .55 * np.clip(y + 1.6, 0, 9))))
        d = np.minimum(d, np.maximum(ell([x, y + 1.6, z], (0, 0, 42), (2.9, 2.9, 8.2)), 36 - z))
        d = smin(d, ell(q, (0, -1.6, 49.8), (1.5, 1.5, 1.6)), .3)
        return np.maximum(d, -z - 1) + .08 * p.n2
    g.add(lambda p: smax(carved_plinth(p, frame(p, o, **tip), 13, 15.5, up), -(ell(frame(p, o, **tip), (13, -16, up), (5, 5, 6)) + .5 * p.n2), .2))
    g.add(bird, (7, 5, 3), (43, 47, 78))
    rubble(g, 41.5, 7, 2.1, 25, 14, 12)
    rubble(g, 6.5, 40, 1.8, -20, 12, 20)


def cat(g):
    """Temple cat, sitting bolt upright."""
    o, up, tip = g.on_sand(25, 26, 0), 10.0, dict(yaw=5, roll=-1.5)

    def fn(p):
        q = frame(p, o, **tip)
        x, y, z = q[0], q[1], q[2] - up
        q = [x, y, z]
        a = np.abs(x)
        m = [a, y, z]
        d = ell(q, (0, 6.0, 9.5), (8.2, 9.4, 11.5))
        d = smin(d, cap(q, (0, 4.5, 14), (0, -1.0, 27), 7.0, 4.8), 2.0)
        d = smin(d, ell(m, (5.8, 4.5, 6.0), (4.6, 9.2, 8.0)), .9)                # haunches
        d = smin(d, cap(m, (7.6, 3, 1.5), (7.8, -6.6, 1.4), 2.2, 1.9), .5)       # hind feet
        fore = smin(cap(m, (3.1, -2.6, 20), (3.0, -6.4, 2.0), 3.3, 2.1), ell(m, (3.0, -8.2, 1.4), (2.3, 3.2, 1.9)), .5)
        d = smin(d, fore + .5 * (groove(a - 2.3, .35) + groove(a - 3.8, .35)) * (y < -9), .7)
        neck = cap(q, (0, -.8, 25), (0, -2.2, 33), 4.7, 3.9)
        s = z - 26.4 - .25 * (y + 1)
        d = smin(d, neck - .6 * (np.abs(s) < 2.2) + .55 * (groove(s, .35) + groove(np.abs(s) - 1.4, .3)), .9)
        d = np.minimum(d, ell(q, (0, -6.7, 23.4), (2.0, 1.1, 2.2)) + .5 * groove(np.hypot(x, z - 23.4) - 1.1, .3))    # pendant
        h = ell(q, (0, -3.6, 36.0), (5.4, 5.4, 4.8))
        h = smin(h, ell(q, (0, -7.6, 34.5), (2.6, 2.7, 2.1)), 1.0)
        h = h + .4 * (groove(x, .35) * (z < 34.6) + groove(z - 33.8 + .25 * a, .35)) * (y < -8)
        eye = ell(m, (2.6, -7.6, 37.2), (1.35, 1.3, .8))
        h = np.minimum(h + .5 * np.clip(1 - np.abs(eye - .4) / .32, 0, 1), eye)
        ear = smax(cap(m, (3.3, -2.8, 39), (4.7, -2.2, 47.5), 3.3, .8), -cap(m, (3.6, -5.6, 41), (4.8, -4.2, 46.2), 1.9, .5), .3)
        h = smin(h, np.maximum(ear, np.abs(y + 2.4) - 2.7), .7)
        d = smin(d, h, .8)
        ring = np.hypot(np.hypot(a - 5.6, z - 42.0) - 1.2, y + 2.6) - .55
        d = np.minimum(d, ring)
        tail = least([cap(q, (0, 14, 2.4), (7.6, 12.6, 1.8), 2.0, 1.9), cap(q, (7.6, 12.6, 1.8), (11.2, 4, 1.6), 1.9, 1.7), cap(q, (11.2, 4, 1.6), (10.8, -5.6, 1.5), 1.7, 1.4)], .5)
        d = smin(d, tail, .5)
        crack = np.abs(x + 4.5 + .4 * (z - 14) - .8 * p.n2) + 4 * np.clip(np.abs(z - 13) - 7, 0, 9)
        return np.maximum(d + .7 * np.clip(1 - crack / .5, 0, 1), -z - 1) + .08 * p.n2
    g.add(lambda p: smax(carved_plinth(p, frame(p, o, **tip), 14, 17, up, (0, 5, 2, 3, 1, 4)), -(ell(frame(p, o, **tip), (-14, -17, up), (5, 6, 5)) + .5 * p.n2), .2))
    g.add(fn, (6, 6, 3), (44, 47, 68))
    rubble(g, 7, 7, 2.0, 25, 14, 12)
    rubble(g, 44, 38, 1.7, -20, 12, 20)


def giant_hand(g):
    """The hand of a buried colossus."""
    o = g.on_sand(25, 28, -3)
    lie = dict(yaw=12, pitch=-3, roll=5)

    def fn(p):
        x, y, z = q = frame(p, o, **lie)
        r = np.sqrt((x / 1.22) ** 2 + (y / .96) ** 2)
        d = r - np.interp(z, [-2, 10, 18], [9.0, 7.6, 7.0])
        d = np.maximum(d, z - 22)
        for zc, w in ((9.5, 3.4),):                               # bracelet
            band = np.maximum(r - 9.2 + .10 * (z - 9), np.abs(z - zc) - w)
            band = band + .5 * groove(np.abs(z - zc) - w + 1.0, .35) + carve(np.arctan2(x, -y) * 9.2, (z - zc) * 1.4, [(-11, 0, 4), (-5.5, 0, 3), (0, 0, 5), (5.5, 0, 0), (11, 0, 1)], np.abs(z - zc) < 2.2, .6)
            band = np.maximum(band, (r - 7.6 - (z - 4.5)) * .7)
            d = np.minimum(d, band)
        palm = rbox(q, (0, .4, 25.5), (10.6, 4.5, 9.2), 4.0)
        palm = smin(palm, ell(q, (-6.8, -3.2, 21.5), (4.6, 3.6, 7.0)), 1.5)
        palm = palm + .55 * np.clip(1 - np.abs(z - 27.5 - .30 * x - .03 * x * x) / .55, 0, 1) * (y < -2) + .5 * np.clip(1 - np.abs(z - 24.2 + .35 * x) / .5, 0, 1) * (y < -2) * (x > -5)
        d = smin(d, palm, 2.5)
        for fx, top, lean, curl in ((-7.7, 51, -2.0, -1.5), (-2.6, 55.5, -.5, -.6), (2.6, 43.0, .7, -.6), (7.6, 47, 2.6, -2.6)):
            k1 = (fx + lean * .45, -.2 + curl * .3, 33 + (top - 33) * .45)
            k2 = (fx + lean, curl, top)
            f = smin(cap(q, (fx, .4, 31), k1, 2.75, 2.5), cap(q, k1, k2, 2.5, 2.0), .3)
            f = f + .45 * groove(z - k1[2], .45) - .18 * np.clip(1 - np.abs(z - k1[2]) / 2.2, 0, 1)
            if fx == 2.6:                                         # snapped finger
                f = smax(f, z - 41.5 - .35 * x + .6 * p.n2, .3)
            else:                                                 # nails on the back
                f = f + .5 * np.clip(1 - np.abs(ell(q, (k2[0], k2[1] + 2.1, top - .8), (1.5, 1.2, 2.1))) / .35, 0, 1) * (y > k2[1])
            d = smin(d, f, .9)
        thumb = smin(cap(q, (-8.2, -1.4, 21), (-14.0, -4.0, 30.5), 3.5, 2.9), cap(q, (-14.0, -4.0, 30.5), (-14.6, -5.2, 38), 2.9, 2.2), .6)
        d = smin(d, thumb, 1.6)
        crack = np.abs(x - 4 - .5 * (z - 24) - 1.0 * p.n2) + 4 * np.clip(np.abs(z - 23) - 7, 0, 9)
        return d + .8 * np.clip(1 - crack / .6, 0, 1) + .14 * p.n2

    def tip_(p):                                                  # the missing fingertip
        x, y, z = q = frame(p, g.on_sand(38.5, 9, 1.0), yaw=-28)
        d = cap(q, (-4, 0, 0), (5.5, 0, 0), 2.6, 2.2) + .45 * groove(x + .5, .45)
        return smax(d, -x - 4.6 + .8 * p.n2, .3) + .1 * p.n2
    g.add(fn)
    g.add(tip_, (28, 2, -1), (49, 17, 16))
    rubble(g, 9, 8.5, 2.6, 25, 14, 12)
    rubble(g, 44, 40, 2.0, -20, 12, 20)
    rubble(g, 17.5, 11, 1.5, 10, 16, 12)


def embalmer(g):
    """Embalming table with a half-wrapped body, and a wall of shelves behind it."""
    o = g.on_sand(37.5, 39.5, -1)
    cells = [(cx, cz) for cz in (6.5, 21.5) for cx in (-20.4, -6.8, 6.8, 20.4)]

    def shelves(p):
        x, y, z = q = frame(p, o)
        d = np.minimum(rbox(q, (0, 0, 17), (28.5, 5.2, 19.0), .4), rbox(q, (0, 0, 37.2), (29.8, 6.4, 1.6), .4))
        d = np.minimum(d, rbox(q, (0, 0, 0), (30, 6.8, 3.4), .4))
        for cx, cz in cells:                                      # pointed niches need no support
            n = np.maximum(np.maximum(np.abs(x - cx) - 4.9, (np.abs(x - cx) + z - cz - 14.6) * .71), np.maximum(cz - z, y - 2.2))
            d = np.maximum(d, -n)
        for zc in (4.4, 19.6):
            d = d + .45 * groove(z - zc, .4) * (y < -4)
        brk = x * .7 + z - 47.5 + 1.2 * p.n2 + 3 * np.sin(x * .5) * (x > 10)
        return smax(d, brk * .8, .3) + .12 * p.n2

    t = g.on_sand(36, 17, -2)
    top = 15.0

    def table(p):
        x, y, z = q = frame(p, t, yaw=3)
        d = np.minimum(rbox(q, (0, 0, top / 2 - 1), (18.5, 6.4, top / 2), .4), rbox(q, (0, 0, top - .6), (20, 7.8, 1.2), .4))
        d = d + carve(x, z - 7.4, [(-15 + 5 * i, 0, k) for i, k in enumerate((4, 0, 3, 5, 2, 1, 4))], y < -5.6)
        z = z - top - .5
        q = [x, y, z]
        b = [np.abs(y), z]
        body = np.sqrt((y / np.interp(x, [-17, -13, -9, -5, 4, 13, 16.5], [2.0, 2.9, 4.4, 4.5, 3.4, 2.4, 2.4])) ** 2
                       + ((z - 1.6) / np.interp(x, [-17, -9, 4, 14, 16.5], [2.6, 3.4, 2.9, 2.6, 4.0])) ** 2)
        w = (body - 1) * 2.6
        w = np.maximum(w, np.abs(x - .4) - 16.4)
        wrap = .38 * groove((x + .45 * y * np.sign(np.sin(x * .9))) % 1.9 - .95, .4)
        d = np.minimum(d, w + wrap)
        return d + .08 * p.n2

    def head(p):                                                  # not wrapped yet
        c = frame(p, (0, 0, 0))
        s, r = np.sin(np.radians(3)), np.cos(np.radians(3))
        x, y, z = [c[0] - (t[0] - 18.0 * r), c[1] - (t[1] - 18.0 * s), c[2] - (t[2] + top + 3.0)]
        return skull([y, -z, -x], 5.2)
    g.add(shelves, (4, 31, -1), (71, 48.5, 56))
    g.add(table, (13, 6, -1), (60, 29, 28))
    g.add(head, (12, 9, 10), (24, 24, 30))
    lids = ("jackal", "round", "round", "jackal", "round", None, "jackal", None)
    for (cx, cz), lid in zip(cells, lids):
        if lid:
            jar(g, o[0] + cx, o[1] - 2.0, 7.4 if lid == "round" else 6.4, lid, base=o[2] + cz - .3)
    jar(g, 65, 21, 13, "open", (0, 0, 5), 2)
    jar(g, 65.5, 8.5, 10.5, "round", (0, 0, -6), 2)
    jar(g, 8, 24, 12, "open", (0, 0, -4), 2)

    def linen(p):                                                 # rolls of bandage
        out = []
        for x, y, z0 in ((8.0, 8.5, 1.6), (13.2, 8.0, 1.6), (10.6, 8.3, 5.4)):
            a, b, c = frame(p, g.on_sand(x, y, z0 - .4), yaw=10)
            r = np.hypot(a, c)
            out.append(np.maximum(r - 2.5, np.abs(b) - 3.2 + .35 * groove(r % 1.1 - .55, .3)))
        return least(out) + .06 * p.n2
    g.add(linen, (2, 2, -1), (19, 15, 20))


def palm(g):
    """Half-dead palm."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        x, y, z = q = frame(p, o)
        t = [(1.6, .8, -1), (1.0, .4, 14), (-.6, 0, 30), (-.4, -.2, 48)]
        d = least([cap(q, t[i], t[i + 1], (4.2, 3.0, 2.6)[i], (3.0, 2.6, 2.6)[i]) for i in range(3)], .8)
        th = np.arctan2(y, x - .4)
        k = (z + .35 * np.sin(th * 3)) % 3.0
        d = d - .55 * (k / 3.0) + .35                              # overlapping rings
        cx, cy = x + .4, y + .2
        r, th = np.hypot(cx, cy), np.arctan2(cy, cx)
        d = smin(d, ell([cx, cy, z], (0, 0, 47), (3.6, 3.6, 5.0)), .8)
        for row, (n, z0, reach, slope, ph) in enumerate(((7, 41, 10.6, 1.12, 0), (6, 45, 9.2, 1.7, .4), (4, 48, 5.6, 3.2, .2))):
            for i in range(n):
                a = 2 * np.pi * (i + ph) / n + .3 * np.sin(i * 2.7)
                s, u = cx * np.cos(a) + cy * np.sin(a), -cx * np.sin(a) + cy * np.cos(a)
                L = reach * (1 - .10 * (i % 3))
                mid = z0 + slope * s                               # the rib climbs, so it needs no support
                wide = np.interp(s, [0, 2, L * .6, L], [.9, 1.8, 2.5, .7])
                roof = np.abs(u) * .9                              # leaves fold down either side of the rib
                blade = np.maximum(np.maximum(np.abs(u) - wide - .5 * np.abs(np.sin(s * 2.4)), np.abs(z - mid + roof) / np.sqrt(1 + slope ** 2) - .85), np.maximum(-s, s - L))
                d = np.minimum(d, blade)
        for i in range(8):                                        # dead stubs under the crown
            a = 2 * np.pi * i / 8 + .2
            d = smin(d, cap([cx, cy, z], (1.6 * np.cos(a), 1.6 * np.sin(a), 35 + 2 * (i % 3)), (5.0 * np.cos(a), 5.0 * np.sin(a), 40 + 2 * (i % 3)), 1.2, .9), .4)
        d = smin(d, roots(q, 7, 7.0, 1.5, 3, 4), 1.2)
        return d + .07 * p.n2
    g.add(fn)


def small_obelisk(g):
    """Obelisk on two steps, leaning."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        x, y, z = q = frame(p, o, yaw=6, pitch=1.5, roll=2.5)
        half = 5.0 - z * .034
        ax, ay = np.abs(x), np.abs(y)
        d = np.maximum(ax, ay) - half
        top = 53.0
        d = np.maximum(d, (np.maximum(ax, ay) * 1.7 + z - top - (5.0 - top * .034) * 1.7) * .5)
        cut = np.zeros_like(d)
        for k, (u, on) in enumerate([(x, y < 0), (y, x > 0), (-x, y > 0), (-y, x < 0)]):
            on = on & ((ay >= ax) if k % 2 == 0 else (ax > ay))
            for j in range(7):
                cz = 14 + j * 5.4
                s = 1.18 + .035 * j
                cut = np.maximum(cut, on * np.clip(.5 - glyph((j * 5 + k * 2) % 6, u * s, (z - cz) * s) / .32, 0, 1) * (np.abs(z - cz) < 2.7))
        d = d + .65 * cut
        d = np.maximum(d, np.hypot(ax, ay) - half * 1.385 + .3 * p.n2)
        d = smax(d, -(ell(q, (4.6, -4.4, 33), (2.6, 2.6, 5)) + .4 * p.n2), .2)
        d = np.minimum(d, rbox(q, (0, 0, 2), (7.4, 7.4, 4.6), .4))
        return np.minimum(d, rbox(q, (0, 0, 0), (9.6, 9.6, 3.0), .4)) + .1 * p.n2
    g.add(fn)


def fire_bowl(g):
    """Temple fire bowl on a papyrus column."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        x, y, z = q = frame(p, o, roll=-1.5)
        r, th = np.hypot(x, y), np.arctan2(y, x)
        R = np.interp(z, [0, 5, 9, 20, 25], [4.6, 3.8, 3.3, 3.1, 3.3])
        d = np.maximum(r - R - .5 * np.abs(np.sin(th * 4)) ** .6 + .3, z - 27)
        d = np.minimum(d, rbox(q, (0, 0, 0), (7.0, 7.0, 3.6), .4))
        d = np.minimum(d, np.maximum(r - 5.4 + .3 * z, z - 7))
        for zc in (20, 22):
            d = np.minimum(d, np.maximum(r - 3.9, np.abs(z - zc) - .6))
        bowl = np.maximum((r - 3.0 - (z - 23.5) * 1.0) * .71, np.maximum(r - 9.4, z - 34.5))
        bowl = bowl + .5 * groove((th * 8 / np.pi) % 1 - .5, .16) * (z < 31) + .5 * groove(z - 32, .4)
        bowl = np.maximum(bowl, -np.maximum(r - 7.8, 32.2 - z))
        d = np.minimum(d, bowl)
        coals = np.maximum(ell(q, (0, 0, 31), (8.2, 8.2, 4.2)) + .5 * p.n2, -(z - 30))
        d = np.minimum(d, coals)
        for i, (a, rr, h, w) in enumerate(((0, 0, 21, 3.1), (.6, 3.8, 13, 2.3), (2.2, 4.0, 15.5, 2.4), (3.9, 3.8, 12.5, 2.3), (5.2, 3.9, 14.5, 2.3))):
            t = np.clip((z - 32) / h, 0, 1)
            sx = rr * np.cos(a) * (1 - .3 * t) + 1.1 * np.sin(t * 4.2 + i * 1.7) * t
            sy = rr * np.sin(a) * (1 - .3 * t) + 1.1 * np.cos(t * 3.7 + i) * t
            prof = w * np.interp(t, [0, .25, .6, 1], [.85, 1.0, .62, .22])
            fl = np.maximum((np.hypot(x - sx, y - sy) - prof) * .8, np.maximum(31 - z, z - 32 - h))
            d = smin(d, fl, .5)
        return d + .08 * p.n2
    g.add(fn)


def standing_coffin(g):
    """Coffin on end against a carved slab."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        q = frame(p, o, yaw=-6, pitch=2, roll=1.5)
        x, y, z = q
        up = 7.0
        d = carved_plinth(p, q, 9.0, 8.0, up, (1, 0, 4, 5, 3, 2))
        s = [x / 1.02, (y + 1.6) / 1.02, (z - up + .6) / 1.02]
        d = np.minimum(d, coffin_shape(p, s, (5, 0), True) * 1.02)
        slab = np.maximum(np.maximum(np.abs(x) - 9.9 + .02 * z, np.abs(y - 4.6) - 2.6), np.maximum(z - 50 + .10 * x * x * .5 + .7 * p.n2, -z))
        slab = slab + .5 * groove(np.abs(x) - 8.4 + .02 * z, .4) + carve(-x, z % 6.6 - 3.3, [(0, 0, 2), (0, 0, 0)], (y > 6) & (z > 10) & (z < 43))
        return np.minimum(d, slab) + .06 * p.n2
    g.add(fn)


# ---- Empire ----

def masonry(p, x, z, h=4.0, w=7.4, seed=0):
    c = np.floor(z / h)
    return .55 * groove(z % h - h / 2, .42) + .55 * groove((x + w / 2 * (c % 2) + .8 * np.sin(c * 5 + seed)) % w - w / 2, .42)


def lancet(x, z, half, spring, foot):
    """Pointed opening. Its sides close in at 45 degrees or steeper."""
    a = np.abs(x)
    R = half * 2.6
    arch = np.where(z > spring, np.hypot(a + R - half, z - spring) - R, a - half)
    return np.maximum(arch, foot - z)


def chapel(g):
    """Corner of a burnt chapel, with its bell in the sand."""
    o = g.on_sand(35, 38, -4)

    def wall(p):
        x, y, z = q = frame(p, o)
        top = 57 - .040 * (x + 4) ** 2 + 2.2 * np.sin(x * .55) + 1.2 * np.sin(x * 1.5) - 8 * np.clip((-x - 14) / 9, 0, 1)
        edge = (z - top - .9 * p.n2) * .75
        d = np.maximum(np.maximum(np.abs(x) - 32, np.abs(y) - 2.7), edge) + masonry(p, x, z)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 32.6, np.abs(y) - 4.0), z - 9.5))
        # window: two lights and a round one under a pointed arch
        big = lancet(x + 3, z, 11.0, 26, 15)
        d = np.maximum(d, -np.maximum(big, y - 9))
        frame_ = np.maximum(np.maximum(big - 1.8, -big), np.abs(y) - 3.6)
        stone = np.minimum(np.abs(x + 3) - 1.05, np.inf)
        lights = np.minimum(lancet(x + 3 - 5.6, z, 4.3, 27.5, 15), lancet(x + 3 + 5.6, z, 4.3, 27.5, 15))
        eye = np.maximum(np.hypot(x + 3, z - 38.6) - 3.4, (np.abs(x + 3) + z - 38.6 - 3.7) * .71)
        broken = ell(q, (4, 0, 29), (5.5, 9, 8)) + .8 * p.n2       # a hole knocked through one light
        tracery = np.maximum(np.maximum(big, np.abs(y) - 1.3), -np.minimum(np.minimum(lights, eye), broken))
        sill = np.maximum(rbox(q, (-3, -1.6, 14.0), (13.4, 3.4, 1.3), .3), ((-y - 2.7) - (z - 11.2)) * .71)
        d = least([d, np.maximum(frame_, edge), np.maximum(tracery, edge), sill])
        for bx, h in ((-20.5, 38), (15.0, 47)):                    # buttresses with sloping tops
            deep = 9.0 - 3.0 * (z > h * .52)
            b = np.maximum(np.maximum(np.abs(x - bx) - 3.3, -y - deep), np.maximum(y - 2, (z - h + (-y - 2.5) * 1.3) * .6))
            shelf = np.maximum(np.maximum(np.abs(x - bx) - 3.3, -y - 9), np.maximum(y - 2, (z - h * .52 - 5 + (-y - 5) * 1.3) * .6))
            d = np.minimum(d, np.minimum(b, shelf) + masonry(p, x - bx, z, 4.0, 6.6, 2))
        return d + .14 * p.n2

    def side(p):                                                  # return wall coming forward on the right
        x, y, z = q = frame(p, g.on_sand(64.5, 24, -4))
        top = 34 + .9 * (y + 2) + 1.8 * np.sin(y * .8)
        d = np.maximum(np.maximum(np.abs(x) - 2.7, np.abs(y) - 15), (z - top - .9 * p.n2) * .7) + masonry(p, y, z, seed=3)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 4.0, np.abs(y) - 15.6), z - 9.5))
        return d + .14 * p.n2

    def bell(p):
        x, y, z = q = frame(p, g.on_sand(43.5, 13.5, 1.6), yaw=24, pitch=0, roll=52)
        r = np.hypot(x, y)
        R = np.interp(z, [-7, -6, -2, 5, 9, 11], [8.2, 7.8, 5.8, 4.6, 3.9, 1.6])
        d = np.maximum(r - R, np.maximum(-z - 6.6, z - 10.6)) * .85
        d = d + .4 * (groove(z + 3.6, .4) + groove(z - 6.4, .4))
        d = np.maximum(d, -np.maximum(r - R + 1.5, z - 6))
        d = np.minimum(d, np.hypot(np.hypot(x, z - 11.2) - 1.7, y) - .8)
        return np.minimum(d, cap(q, (0, 0, 5), (1.0, 0, -5.4), .9, 1.7)) + .06 * p.n2
    g.add(wall, (1, 24, -1), (70, 47, 72))
    g.add(side, (57, 6, -1), (72, 44, 58))
    g.add(bell, (30, 2, -1), (58, 26, 26))

    def beam(p):
        return plank(p, frame(p, g.on_sand(16, 13, 1.0), yaw=-20, roll=4), (0, 0, 0), (12.5, 1.8, 1.8), 0)
    g.add(beam, (2, 3, -1), (31, 23, 16))
    for r in ((28, 24.5, 2.6, 25, 14, 12), (7, 24.5, 2.0, -20, 12, 20), (52, 26.5, 2.0, 40, 15, 12), (25, 7, 1.6, 10, 12, 16)):
        rubble(g, *r)


def camp(g):
    """Camp left in a hurry: tent, cooking pot and bedroll."""
    o = g.on_sand(51, 28, -2)

    def tent(p):
        x, y, z = q = frame(p, o, yaw=-10)
        a = np.abs(x)
        sag = 1.5 * np.sin(np.pi * np.clip(z / 40, 0, 1)) + .7 * np.sin(np.pi * (y + 16) / 16) ** 2 * np.clip((38 - z) / 38, 0, 1)
        side = (a * 1.0 + (z - 41) * .47 + sag) * .905
        fold = .35 * np.abs(np.sin(y * .75 + .06 * z)) ** .7
        d = np.maximum(np.maximum(side + fold, np.abs(y) - 16.5), -z - 3)
        d = d + .45 * groove(np.abs(y) - 8, .4)                    # seams
        flap = np.maximum(a - 7.2 + z * .215, z - 33)
        d = np.maximum(d, -np.maximum(np.maximum(flap, y + 5), -1.6 - z))
        roll = cap([a, y, z], (7.9, -17.0, 1), (1.6, -17.0, 32), 1.5, 1.1)
        d = np.minimum(d, roll + .3 * np.abs(np.sin(z * 1.4)))
        for yy in (-16.8, 16.0):                                   # poles
            d = np.minimum(d, cap([a, y, z], (0, yy, 20), (0, yy, 47), 1.3, 1.1))
        patch = np.maximum(np.abs(y - 6) - 3.2, np.abs(z - 17) - 3.4)
        d = d - .5 * np.clip(-patch / .4 + .3, 0, 1) * (x < 0) + .4 * np.clip(1 - np.abs(patch + .7) / .3, 0, 1) * (np.sin(8 * (y + z)) > 0) * (x < 0)
        return d + .08 * p.n2

    f = g.on_sand(15.5, 15.5, 0)

    def fire(p):
        x, y, z = q = frame(p, f)
        r = np.hypot(x, y)
        out = []
        for i in range(9):
            a = 2 * np.pi * i / 9
            out.append(ell(q, (8.6 * np.cos(a), 8.6 * np.sin(a), .5), (2.5, 2.2, 2.1 + .4 * (i % 2))) + .3 * p.n2)
        for i in range(5):
            a = 2 * np.pi * i / 5 + .4
            out.append(cap(q, (6.6 * np.cos(a), 6.6 * np.sin(a), 0), (-.8 * np.cos(a), -.8 * np.sin(a), 5.0), 1.4, 1.2))
        pot = np.maximum(ell(q, (0, 0, 10.4), (6.0, 6.0, 5.8)), z - 14.6)
        pot = np.minimum(pot, np.maximum(np.abs(r - 5.0) - .9, np.abs(z - 14.6) - .8))
        pot = np.maximum(pot, -np.maximum(r - 4.1, 12.8 - z))
        out += [pot, np.maximum(r - 3.6 + .25 * (z - 4), np.abs(z - 4.5) - 3.5)]
        for i in range(3):
            a = 2 * np.pi * i / 3 + 1.0
            c, s = np.cos(a), np.sin(a)
            out.append(cap(q, (9.8 * c, 9.8 * s, -1), (-1.5 * c, -1.5 * s, 34), 1.25, 1.0))
        return least(out, .25) + .06 * p.n2

    def bedroll(p):
        x, y, z = q = frame(p, g.on_sand(12, 40.5, 2.2), yaw=14)
        r = np.hypot(y, z)
        th = np.arctan2(z, y)
        d = np.maximum(r - 3.5, np.abs(x) - 8.2 + .4 * groove((r - th * .28) % 1.7 - .85, .35))
        for s in (-4.6, 4.6):
            d = np.minimum(d, np.maximum(r - 4.0, np.abs(x - s) - .8))
        return d + .08 * p.n2

    def sack(p):
        x, y, z = q = frame(p, g.on_sand(27.5, 42, -.5), yaw=-10)
        d = ell(q, (0, 0, 4.8), (4.6, 3.8, 6.0)) + .35 * np.sin(np.arctan2(y, x) * 7) * np.clip((z - 4) / 6, 0, 1)
        return np.minimum(d, np.maximum(np.hypot(x, y) - 1.4 - .55 * np.abs(z - 10.8), np.abs(z - 11) - 2.2)) + .1 * p.n2
    g.add(tent)
    g.add(fire, (3, 3, -1), (29, 29, 46))
    g.add(bedroll, (1.5, 33, -1), (23, 48, 14))
    g.add(sack, (21, 36, -1), (34, 48.5, 20))
    rubble(g, 32, 7.5, 1.6, 25, 14, 12)


def smithy(g):
    """Village smithy: hearth and chimney, anvil, and a water butt."""
    o = g.on_sand(24, 35, -2)

    def forge(p):
        x, y, z = q = frame(p, o, yaw=4)
        d = rbox(q, (0, 0, 7), (14.0, 9.0, 9.5), .5) + masonry(p, np.where(np.abs(x) - 14 > np.abs(y) - 9, y, x), z, 3.8, 6.8)
        d = np.minimum(d, rbox(q, (0, 0, 16.2), (15.0, 10.0, 1.3), .4))
        back = np.maximum(np.maximum(np.abs(x) - 14, np.abs(y - 5.6) - 3.4), z - 34) + masonry(p, x, z, 3.8, 6.8, 1)
        cheeks = np.maximum(np.maximum(np.abs(np.abs(x) - 12.2) - 1.8, np.abs(y) - 9), z - 33) + masonry(p, y, z, 3.8, 6.8, 2) * .8
        # the hood narrows to the chimney; inside, it closes at 45 degrees
        t = np.clip((z - 32) / 11, 0, 1)
        hx, hy, cy = 14.8 - 7.8 * t, 9.8 - 4.2 * t, 3.2 * t
        hood = np.maximum(np.maximum(np.abs(x) - hx, np.abs(y - cy) - hy) * .75, np.maximum(31 - z, z - 43.4))
        inside = np.maximum(np.maximum((np.abs(x) + z - 41.5) * .71, np.abs(x) - 10.4), np.maximum((-y + z - 39.5) * .71 - 9, np.maximum(y - 2.2, 17.4 - z)))
        lintel = np.maximum((np.abs(x) + z - 41.5) * .71, 0)
        hood = np.maximum(hood, -inside)
        cap_z = 60 + 1.2 * np.sin(x * 1.3)
        stack = np.maximum(np.maximum(np.abs(x) - 7.0, np.abs(y - 3.2) - 5.6), np.maximum(42 - z, z - cap_z)) + masonry(p, np.where(np.abs(x) - 7 > np.abs(y - 3.2) - 5.6, y, x), z, 3.8, 6.2, 3)
        rim = np.maximum(np.maximum(np.abs(x) - 8.0, np.abs(y - 3.2) - 6.6), np.abs(z - 56.4) - 1.2)
        rim = np.maximum(rim, (np.maximum(np.abs(x) - 7, np.abs(y - 3.2) - 5.6) - (z - 55.2)) * .71)
        stack = np.maximum(np.minimum(stack, rim), -np.maximum(np.maximum(np.abs(x) - 4.8, np.abs(y - 3.2) - 3.4), 52 - z))
        d = least([d, back, cheeks, hood, stack])
        coal = ell(q, (0, -1.5, 16.8), (8.0, 6.0, 3.6)) + .8 * p.n2
        return np.minimum(d, coal) + .13 * p.n2

    def anvil(p):
        x, y, z = q = frame(p, g.on_sand(24.5, 11.5, -1.2), yaw=-14)
        r = np.hypot(x, y)
        d = np.maximum(r - 5.0 - .8 * np.exp(-z / 2.2) + .3 * np.sin(np.arctan2(y, x) * 9), z - 9.6 + .3 * groove(r % 1.4 - .7, .3)) * .85
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 3.4 + .9 * np.clip(2.2 - np.abs(z - 11.8), 0, 2), np.abs(y) - 2.2), np.abs(z - 11.4) - 2.2))
        d = np.minimum(d, np.maximum(rbox(q, (.4, 0, 15.0), (4.6, 2.2, 1.7), .3), (np.abs(x) - 2.5 - (z - 12.4) * 1.0) * .71))
        horn = np.maximum(cap(q, (-3.4, 0, 15.2), (-9.0, 0, 15.9), 1.9, .6), (np.abs(x) - 2.7 - (z - 10.4) * 1.05) * .71)
        return smin(d, horn, .4) + .06 * p.n2

    def butt(p):
        x, y, z = q = frame(p, g.on_sand(42.3, 13.5, -1))
        r, th = np.hypot(x, y), np.arctan2(y, x)
        R = 5.7 - .025 * (z - 7.5) ** 2 * .6
        d = np.maximum(r - R, np.abs(z - 7.5) - 7.5) + .35 * groove(((th / (2 * np.pi) * 13) % 1 - .5) * 2.7, .35)
        for zc in (3, 12):
            d = np.minimum(d, np.maximum(r - R - .4, np.abs(z - zc) - .9))
        return np.maximum(d, -np.maximum(r - 4.3, 12.6 - z)) + .06 * p.n2

    def shoes(p):                                                  # horseshoes nailed to the chimney breast
        x, y, z = q = frame(p, o, yaw=4)
        s = None
        r = np.hypot(x, z - 48.6)
        c = np.maximum(np.maximum(np.abs(r - 2.8) - .85, 46.6 - z), np.abs(y + 2.7) - .9)
        return np.maximum(c, ((-y - 2.4) - .9))
    g.add(forge, (5, 21, -1), (43, 48.5, 72))
    g.add(anvil, (10, 3, -1), (34, 20, 26))
    g.add(butt, (34, 5, -1), (49.5, 22, 22))
    g.add(shoes, (14, 24, 38), (34, 40, 62))

    def iron(p):                                                   # bar stock leaning on the hearth
        a = g.on_sand(5.0, 17.5, -1)
        q = [p.X, p.Y, p.Z]
        return least([cap(q, (a[0] + i * 2.2, a[1] - .5 * i, a[2]), (a[0] + 3.2 + i * 1.6, 28.5, a[2] + 20 + 3 * (i % 2)), 1.0) for i in range(3)]) + .05 * p.n2
    g.add(iron, (2, 12, -1), (17, 33, 34))


def barrels(g):
    """Stack of beer barrels, with one already open."""
    o = g.on_sand(25.5, 30, 5.6)

    def cask(q, r0, half):
        """Lying along y."""
        x, y, z = q
        r, th = np.hypot(x, z), np.arctan2(z, x)
        R = r0 - .013 * y * y
        d = np.maximum(r - R, np.abs(y) - half) + .35 * groove(((th / (2 * np.pi) * 15) % 1 - .5) * 2.9, .35)
        for c in (-half + 1.6, -half * .42, half * .42, half - 1.6):
            d = np.minimum(d, np.maximum(r - R - .4, np.abs(y - c) - .9))
        head = np.maximum(r - R + 1.3, half - .9 - np.abs(y))
        d = np.maximum(d, -head)
        d = d + .3 * groove(x % 2.9 - 1.45, .3) * (r < R - 1.3)
        return np.minimum(d, np.maximum(np.hypot(x, z + 1.5) - 1.0, np.abs(y) - half + .1))    # bung

    def stack(p):
        q = frame(p, o, yaw=-7)
        out = []
        for row, n in enumerate((3, 2, 1)):
            for i in range(n):
                x = (i - (n - 1) / 2) * 14.6
                out.append(cask([q[0] - x, q[1] - .8 * np.sin(i * 2 + row), q[2] - row * 12.5], 7.4, 11.5))
        d = least(out, .7)
        for s in (-1, 1):                                          # wedges
            w = np.maximum(np.maximum((s * q[0] - 14.6) - 11.5, 5.0 - (s * q[0] - 14.6)), np.maximum((s * q[0] - 14.6) * .8 + q[2] - 3.0, -9))
            for yy in (-7, 7):
                d = np.minimum(d, np.maximum(w, np.abs(q[1] - yy) - 1.9))
        return d + .06 * p.n2

    def open_one(p):
        x, y, z = q = frame(p, g.on_sand(11.5, 9.6, -1.2), roll=-3)
        r, th = np.hypot(x, y), np.arctan2(y, x)
        R = 6.3 - .022 * (z - 8.5) ** 2 * .6
        d = np.maximum(r - R, np.abs(z - 8.5) - 8.5) + .35 * groove(((th / (2 * np.pi) * 13) % 1 - .5) * 2.9, .35)
        for zc in (3.2, 13.8):
            d = np.minimum(d, np.maximum(r - R - .4, np.abs(z - zc) - .9))
        d = np.maximum(d, -np.maximum(r - 4.8, 14.0 - z))
        lid = np.maximum(np.hypot(x - 1.2, (y + .8)) - 5.6, np.abs(z - 17.0 - .10 * x) - .7)
        return np.minimum(d, np.maximum(lid, -(x + 1.5))) + .06 * p.n2

    def mug(p):
        x, y, z = q = frame(p, g.on_sand(27.5, 9.5, -.6), yaw=30)
        r = np.hypot(x, y)
        d = np.maximum(np.maximum(r - 2.5, np.abs(z - 3) - 3), -np.maximum(r - 1.7, 4.4 - z))
        return np.minimum(d, np.maximum(np.abs(np.hypot(x - 2.4, z - 3) - 1.7) - .6, np.abs(y) - .7))

    def crate(p):
        q = frame(p, g.on_sand(40.5, 9.0, 3.6), yaw=16)
        d = rbox(q, (0, 0, 0), (5.6, 4.6, 5.0), .3)
        face = np.maximum(np.abs(q[0]) - 4.2, np.abs(q[2]) - 3.6)
        side_ = np.maximum(np.abs(q[1]) - 3.2, np.abs(q[2]) - 3.6)
        d = np.maximum(d, -np.maximum(face, 4.0 - np.abs(q[1])))
        d = np.maximum(d, -np.maximum(side_, 5.0 - np.abs(q[0])))
        d = d + .4 * groove(q[2] % 2.4 - 1.2, .3)
        for s in (-1, 1):
            bar = np.maximum(np.abs(q[0] * .66 - s * q[2] * .75) - .9, np.maximum(np.maximum(np.abs(q[0]) - 5.0, np.abs(q[2]) - 4.4), np.abs(q[1]) - 4.6))
            d = np.minimum(d, bar)
        return d + .07 * p.n2
    g.add(stack, (1, 13, -1), (50, 47, 52))
    g.add(open_one, (2, 1.5, -1), (20, 18.5, 24))
    g.add(mug, (22, 4, -1), (34, 15, 14))
    g.add(crate, (31, 1.5, -1), (49, 18, 18))


def lamp_post(g):
    """Street lantern on a stone foot."""
    o = g.on_sand(12.5, 12.5, 0)

    def fn(p):
        x, y, z = q = frame(p, o, yaw=12, roll=2)
        a, b = np.abs(x), np.abs(y)
        sq = np.maximum(a, b)
        octo = np.maximum(sq, (a + b) * .7071)
        d = np.maximum(octo - np.interp(z, [0, 4, 4.6, 9, 10], [6.8, 6.4, 5.2, 4.6, 3.2]), z - 10) + .12 * p.n2
        d = np.minimum(d, plank(p, q, (0, 0, 20), (1.9, 1.9, 21), 2))
        d = np.minimum(d, np.maximum(sq - 2.9, np.abs(z - 34) - 1.0))
        flare = np.maximum((sq - 1.9 - (z - 37)) * .71, np.maximum(sq - 5.0, z - 42))
        d = np.minimum(d, flare)
        case = np.maximum(sq - 4.7, np.abs(z - 46) - 5.2)
        pane = np.maximum(np.maximum(np.minimum(a, b) - 3.1, (np.minimum(a, b) + z - 51.5) * .71), np.maximum(np.abs(z - 46) - 3.9, 3.7 - sq))
        case = np.maximum(case, -pane) - .45 * np.clip(1 - np.minimum(a, b) / .5, 0, 1) * (sq > 3.2) * (sq < 4.6)
        d = np.minimum(d, case)
        roof = np.maximum((sq * 1.15 + z - 51 - 5.9 * 1.15) * .65, 50.4 - z)
        roof = np.maximum(roof, (sq - 4.7 - (z - 50.4)) * .71)
        d = np.minimum(d, roof)
        d = smin(d, ell(q, (0, 0, 58), (1.3, 1.3, 1.7)), .4)
        return d + .04 * p.n2
    g.add(fn)


def apple_tree(g):
    """Apple tree in leaf, small enough to stay on its base."""
    o = g.on_sand(12.5, 12.5, 0)
    rng = np.random.default_rng(4)
    clumps = []                                                  # evenly spread, then nudged
    for i in range(46):
        h = 1 - 2 * (i + .5) / 46
        a, c = 2.39996 * i + rng.uniform(-.35, .35), np.sqrt(1 - h * h)
        clumps.append(((7.6 * c * np.cos(a), 7.6 * c * np.sin(a), 47 + 11.0 * h + rng.uniform(-1, 1)), rng.uniform(2.4, 3.5)))
    fruit = [(rng.uniform(0, 6.28), rng.uniform(-.35, .75)) for _ in range(17)]

    def fn(p):
        x, y, z = q = frame(p, o)
        d = least([cap(q, (0, 0, -1), (.9, .3, 14), 3.0, 2.4), cap(q, (.9, .3, 14), (-.3, 0, 28), 2.4, 2.2), cap(q, (-.3, 0, 28), (0, 0, 44), 2.2, 1.6)], .8) + bark(p, q, .4, 8)
        for a in (.5, 2.4, 4.4):
            d = smin(d, cap(q, (0, 0, 27), (5 * np.cos(a), 5 * np.sin(a), 36), 1.6, 1.4), .7)
        d = smin(d, roots(q, 6, 9.0, 1.8, 5, 12), 1.4)
        crown = least([ell(q, c, r) for c, r in (((0, 0, 46), (9.6, 9.6, 11.5)), ((3.4, -2.2, 42), (7.0, 7.4, 7.6)), ((-3.6, 1.6, 43), (6.8, 7.4, 8.0)), ((.6, 3.0, 51), (7.4, 7.2, 8.4)), ((-1.2, -2.6, 53), (6.8, 6.6, 7.4)))], 1.2)
        crown = smin(crown + 1.2, least([ell(q, c, (s, s, s * .85)) for c, s in clumps], .25), .3)
        th, r = np.arctan2(y, x), np.hypot(x, y)
        leaf = .5 * p.n2 + .3 * np.sin(x * 2.3 + 1.7 * np.sin(z * 1.1)) * np.sin(y * 2.1 + 1.3 * np.sin(x)) * np.sin(z * 2.0 + y)
        cone = (r - 3.0 - (z - 31)) * .71
        crown = smax(crown + leaf - .1, cone, .5)
        for a, h in fruit:                                        # apples, set well into the leaves
            c = np.sqrt(1 - h * h)
            crown = np.minimum(crown, np.maximum(ell(q, (9.4 * c * np.cos(a), 9.4 * c * np.sin(a), 46 + 11.0 * h), (1.45, 1.45, 1.35)), cone))
        return smin(d, crown, .5) * .95
    g.add(fn)


def notice_board(g):
    """Village notice board, nobody left to read it."""
    o = g.on_sand(12.5, 12.5, -1.5)

    def fn(p):
        x, y, z = q = frame(p, o, yaw=-10, roll=-1)
        a = np.abs(x)
        m = [a, y, z]
        d = plank(p, m, (7.6, 0, 20), (1.6, 1.6, 22), 2)
        d = np.minimum(d, rbox(m, (7.6, 0, 1.5), (2.6, 2.6, 2.6), .5) + .15 * p.n2)
        board = np.maximum(rbox(q, (0, .2, 30), (7.8, 1.15, 10.5), .2), (27.5 - z - a) * .71)     # arched below, so it prints
        board = board + .4 * groove(z % 4.2 - 2.1, .35) * (y < 0)
        d = np.minimum(d, board)
        for cx, cz, w, h, t in ((-3.4, 34.6, 1.9, 2.6, .1), (1.4, 35.4, 1.6, 2.0, -.12), (4.4, 31.0, 1.5, 2.4, .08), (-.6, 30.0, 1.8, 2.0, -.05)):
            u, v = (x - cx) + t * (z - cz), (z - cz) - t * (x - cx)
            sheet = np.maximum(np.maximum(np.abs(u) - w, np.abs(v) - h), np.abs(y + 1.2) - .55)
            sheet = np.maximum(sheet, ((-y - .9) - (v + h + .3)) * .7)
            d = np.minimum(d, sheet + .35 * groove((v + .3) % 1.3 - .65, .25) * (np.abs(u) < w - .5) * (y < -1))
        roof = np.maximum((np.abs(y) * 1.1 + z - 49.4) * .67, a - 9.7)
        roof = roof + .4 * groove((x + 1.5) % 3.0 - 1.5, .35)
        under = np.maximum((np.abs(y) - 1.4 - (z - 39.4)) * .71, (a - 9.0 - (z - 39.4)) * .71)
        return np.minimum(d, np.maximum(roof, np.maximum(under, 39.4 - z)))
    g.add(fn)


def lone_chimney(g):
    """All that's left of a burnt house."""
    o = g.on_sand(12.5, 12.5, -1.5)

    def fn(p):
        x, y, z = q = frame(p, o, yaw=9, roll=-1.5)
        w = np.interp(z, [0, 24, 31, 70], [8.6, 8.4, 5.4, 5.0])
        t = np.interp(z, [0, 24, 31, 70], [6.8, 6.6, 4.8, 4.5])
        top = 57 + .7 * x + 1.4 * np.sin(x * 1.7 + y)
        d = np.maximum(np.maximum(np.abs(x) - w, np.abs(y - 1.5) - t), (z - top) * .8 + .35 * p.n2) * .9
        d = d + masonry(p, np.where(np.abs(x) - w > np.abs(y - 1.5) - t, y, x), z, 3.7, 5.8)
        d = np.maximum(d, -np.maximum(np.maximum(np.abs(x) - w + 2.0, np.abs(y - 1.5) - t + 2.0), 45 - z))
        hearth = np.maximum(np.maximum(np.abs(x) - 5.0, (np.abs(x) + z - 18.5) * .71), y - 3.4)
        d = np.maximum(d, -hearth)
        d = np.minimum(d, np.maximum(rbox(q, (0, -5.6, 20.4), (8.8, 1.7, 1.3), .3) + .1 * p.n2, ((-y - 5.0) - (z - 18.2)) * .71))   # mantel
        pot = np.maximum(ell(q, (0, -2.4, 5.6), (3.0, 3.0, 3.2)), z - 7.8)
        d = np.minimum(d, np.maximum(pot, -np.maximum(np.hypot(x, y + 2.4) - 2.0, 6.4 - z)))
        d = np.minimum(d, np.maximum(rbox(q, (0, -3.5, 1.6), (6.6, 6.6, 1.6), .4), -9) + .15 * p.n2)
        return d + .12 * p.n2
    g.add(fn)
    rubble(g, 4.6, 19.8, 1.5, 25, 14, 12)


def one(prefix, name, file, rank, height, fn):
    n = (rank - 1) * 6 + (file - 1) % 6 + 1
    return (f"{prefix}_25x25_{n}_{name}", 1, 1, file, rank, height, fn, [])


FILLERS = {
    "falcon": ("filler_50x50_falcon", 2, 2, 3, 3, 78.0, falcon, [(25, 46, 18, 4, 2.0), (6, 24, 5, 12, 1.5)]),
    "cat": ("filler_50x50_temple_cat", 2, 2, 3, 3, 70.0, cat, [(25, 46.5, 18, 4, 2.0), (45, 24, 5, 12, 1.5)]),
    "giant_hand": ("filler_50x50_giant_hand", 2, 2, 3, 3, 72.0, giant_hand, [(26, 33, 15, 11, 4.0)]),
    "embalmer": ("filler_75x50_embalmers_table", 3, 2, 2, 3, 62.0, embalmer, [(37, 47, 28, 4, 2.0)]),
    "chapel": ("march_75x50_ruined_chapel", 3, 2, 2, 3, 74.0, chapel, [(33, 45, 24, 5, 3.0), (56, 32, 6, 7, 2.0)]),
    "camp": ("march_75x50_abandoned_camp", 3, 2, 2, 3, 62.0, camp, [(52, 46, 18, 4, 2.0)]),
    "smithy": ("march_50x50_smithy", 2, 2, 3, 3, 78.0, smithy, [(25, 46, 16, 4, 2.0)]),
    "barrels": ("march_50x50_beer_barrels", 2, 2, 3, 3, 56.0, barrels, [(25, 45, 18, 5, 2.0)]),
    # one model each, scattered from the third rank back
    "palm_14": one("filler", "palm", 2, 3, 76.0, palm),
    "obelisk_17": one("filler", "obelisk", 5, 3, 70.0, small_obelisk),
    "fire_21": one("filler", "fire_bowl", 3, 4, 68.0, fire_bowl),
    "coffin_25": one("filler", "standing_coffin", 1, 5, 66.0, standing_coffin),
    "lamp_14": one("march", "lantern", 2, 3, 72.0, lamp_post),
    "apple_17": one("march", "apple_tree", 5, 3, 76.0, apple_tree),
    "notice_21": one("march", "notice_board", 3, 4, 64.0, notice_board),
    "chimney_25": one("march", "lone_chimney", 1, 5, 74.0, lone_chimney),
}
MARCH = ("chapel", "camp", "smithy", "barrels", "lamp_14", "apple_17", "notice_21", "chimney_25")
