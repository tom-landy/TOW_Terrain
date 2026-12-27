"""Unit fillers cut from the same dunes as the bases.

python3 make_filler.py            all of them
python3 make_filler.py scarab     just one
"""
import os
import subprocess
import sys
import numpy as np
from make_bases import OUT
from sculpt import Grid, smin, smax, frame, ell, cap, rbox, groove, glyph, carve


def colossus(g):
    """Half-buried statue: a skull wearing a striped royal headcloth."""
    p = frame(g, g.on_sand(27, 27, 7.1), yaw=9, pitch=-13, roll=9)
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
    chip = ell(p, (15.5, -3, 8.5), (6.0, 8, 5.0)) + g.n2 * 0.35
    out = smax(out, -chip, 0.3)
    crack = np.abs(x - 7.5 - 0.35 * (z - 8) - g.n2 * 0.55) + 4 * np.clip(3.5 - z, 0, 9)
    return out + 0.9 * np.clip(1 - crack / 0.55, 0, 1)


def obelisk(g):
    p = frame(g, g.on_sand(59.5, 34, -10.7), yaw=-14, pitch=-3, roll=6)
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
        for j, kind in enumerate(order[k]):
            cz = 14.5 + j * 6.4
            q = glyph(kind, u, z - cz)
            q = np.minimum(q, np.maximum(np.abs(z - cz + 3.2) - .26, np.abs(u) - half + 1.35))
            cut = np.maximum(cut, on * np.clip(.5 - q / .3, 0, 1) * (np.abs(z - cz) < 3.3))
        cut = np.maximum(cut, on * np.clip(.5 - side / .3, 0, 1) * (z < top - 1.5))
    body = body + 0.75 * cut
    # weathered corners and a bite out of the shaft
    body = np.maximum(body, np.hypot(ax_, ay) - half * 1.385 + 0.35 * g.n2)
    bite = ell(p, (-7.2, -6.0, 37), (3.4, 3.4, 6)) + .4 * g.n2
    body = smax(body, -bite, .2)
    # stepped plinth, mostly under the sand
    return np.minimum(body, rbox(p, (0, 0, 1.5), (9.6, 9.6, 4.6), .5) + .15 * g.n2)


def drum(g, o, yaw):
    """A fallen papyrus-column drum lying in the drift."""
    p = frame(g, o, yaw=yaw, pitch=0, roll=5)
    x, y, z = p
    r, th = np.hypot(y, z), np.arctan2(z, y)
    R = 6.0 - .55 * np.abs(np.sin(th * 6)) ** .5 * -1 - .5
    d = np.maximum(r - R, np.abs(x) - 8.0) 
    for s in (-5.7, 5.7):
        d = np.minimum(d, np.maximum(r - 6.5, np.abs(x - s) - 1.0))
    d = d + .9 * groove(r - 3.6, .5) * (np.abs(x) > 7) 
    return smax(d, -(ell(p, (8.5, -3, 5), (3.5, 5, 4)) + .4 * g.n2), .2)


def rubble(g, x, y, h, yaw, pitch, roll):
    g.add(lambda p: rbox(frame(p, g.on_sand(x, y), yaw, pitch, roll), (0, 0, 0), (h * 1.25, h, h * .85), .35) + .22 * p.n2,
          (x - 2 * h - 2, y - 2 * h - 2, -1), (x + 2 * h + 2, y + 2 * h + 2, 25))


def king(g):
    g.add(colossus, (2, 5, -1), (52, 47, 60))
    g.add(obelisk, (42, 18, -1), (75, 50, 70))
    g.add(lambda p: drum(p, g.on_sand(58.5, 11.5, -2.5), 24), (45, 0, -1), (75, 25, 25))
    for r in [(43.5, 9.5, 3.0, 30, 14, 10), (47.5, 15, 2.0, -20, 10, 25), (70, 23, 2.2, 10, 20, -15),
              (9.5, 9.5, 2.3, 50, 12, 18), (46, 42, 2.5, 15, 15, 12)]:
        rubble(g, *r)


def scarab(g):
    o = g.on_sand(25, 26, 0)
    lo, hi = (2, 1, -1), (48, 49, 50)

    def plinth(p):
        x, y, z = q = frame(p, o, yaw=-4, pitch=2, roll=-3)
        d = rbox(q, (0, 0, 0), (15.0, 19.0, 9.5), .5)
        d = np.minimum(d, rbox(q, (0, 0, 10.2), (16.2, 20.2, 1.6), .5))
        d = np.minimum(d, rbox(q, (0, 0, -1), (17.4, 21.4, 3.2), .5))
        front, side = np.abs(y) - 19 > np.abs(x) - 15, np.abs(y) - 19 <= np.abs(x) - 15
        d = d + carve(x * np.sign(-y), z - 5.4, [(-10, 0, 1), (-5, 0, 0), (0, 0, 5), (5, 0, 3), (10, 0, 1)], front)
        d = d + carve(y * np.sign(x), z - 5.4, [(-14, 0, 4), (-8.4, 0, 2), (-2.8, 0, 3), (2.8, 0, 0), (8.4, 0, 1), (14, 0, 4)], side)
        chip = ell(q, (15.5, 19, 11), (5, 6, 6)) + .4 * p.n2
        return smax(d + .12 * p.n2, -chip, .2)

    def beetle(p):
        x, y, z = q = frame(p, (o[0], o[1], o[2]), yaw=-4, pitch=2, roll=-3)
        z = z - 11.5
        q = [x, y, z]
        a = np.abs(x)
        m = [a, y, z]
        # wing cases, ribbed lengthwise and split down the middle
        w = ell(q, (0, 6.5, 0), (11.2, 12.6, 10.8))
        ang = np.arctan2(a, np.maximum(z, 0) + 1.5)
        rib = np.abs((ang * 5.2) % 1 - .5) * 2
        back = np.clip((y + 1.6) / 1.0, 0, 1) * np.clip((17 - y) / 3, 0, 1)
        w = w + back * (0.55 * np.clip((rib - .72) / .28, 0, 1) + 0.9 * groove(x, .55))
        t = ell(q, (0, -6.8, 0), (10.6, 6.2, 8.4))
        body = smin(w, t, .5) + .9 * groove(y + 1.9 - .02 * x * x, .6)
        # head with a flat, toothed digging shield
        h = ell(q, (0, -12.2, .5), (5.6, 4.2, 5.0))
        fan = np.arctan2(x, -(y + 11.5))
        plate = np.hypot(x * .86, y + 11.5) - 5.9 - 1.0 * np.abs(np.cos(fan * 2.9)) ** .7
        h = smin(h, np.maximum(plate, np.abs(z - .9) - 1.5 + .12 * np.hypot(x, y + 11.5)), .8)
        h = smin(h, ell(m, (4.7, -11.4, 2.6), (1.4, 1.7, 1.5)), .3)   # eyes
        body = np.minimum(body, h)
        legs = None
        for pts in ([(7, -8, 1.2), (13.2, -10.5, 1.6), (11.6, -16.6, .9)],
                    [(8, 0, 1.2), (14.0, .5, 1.6), (13.4, 6.6, .9)],
                    [(7, 9, 1.2), (12.8, 10.5, 1.6), (11.0, 17.2, .9)]):
            for s, e in zip(pts, pts[1:]):
                c = cap(m, s, e, 1.45, 1.0)
                legs = c if legs is None else np.minimum(legs, c)
        body = smin(body, legs, .6)
        chip = ell(q, (-8.5, 13, 8.5), (4.5, 5, 4)) + .5 * p.n2
        return np.maximum(smax(body, -chip, .2) + .1 * p.n2, -z - 1)

    g.add(plinth, lo, hi)
    g.add(beetle, lo, hi)
    rubble(g, 43.5, 9, 2.2, 25, 14, 12)
    rubble(g, 6.8, 40, 1.8, -20, 12, 20)


def jackal(g, o, yaw):
    """A guardian lying on its own block, head up, watching the front."""
    def fn(p):
        x, y, z = q = frame(p, o, yaw=yaw)
        m = [np.abs(x), y, z]
        d = rbox(q, (0, 0, 0), (4.6, 9.4, 4.0), .4) + .1 * p.n2
        b = cap(q, (0, 5.5, 6.4), (0, -2.5, 6.8), 2.9, 2.7)
        b = smin(b, ell(m, (2.0, 5.2, 5.8), (2.0, 3.4, 2.7)), .8)               # haunches
        b = np.minimum(b, cap(m, (1.7, -1.0, 4.9), (1.7, -8.2, 4.7), 1.35, 1.2))  # forelegs
        b = smin(b, cap(q, (0, -2.6, 7.2), (0, -4.2, 12.4), 2.6, 1.9), 1.0)     # chest and neck
        b = smin(b, ell(q, (0, -4.9, 13.4), (2.1, 2.7, 2.0)), .6)
        b = smin(b, cap(q, (0, -6.2, 13.0), (0, -9.2, 12.0), 1.35, .85), .7)    # muzzle
        b = smin(b, cap(m, (1.15, -4.0, 14.4), (1.6, -3.3, 18.2), 1.15, .55), .4)  # ears
        return np.minimum(d, np.maximum(b, 3.2 - z))
    g.add(fn, (o[0] - 12, o[1] - 13, -1), (o[0] + 12, o[1] + 13, o[2] + 24))


def doorway(q, w, h, depth, y0):
    """Opening with a pointed top, so it prints without support."""
    x, y, z = q
    a = np.abs(x)
    arch = np.maximum(a - w, (a + (z - h)) * .71)
    return np.maximum(arch, np.abs(y - y0) - depth)


def gate(g):
    o = g.on_sand(37, 35, -4)

    def wall(p):
        x, y, z = q = frame(p, o, yaw=0, pitch=0, roll=1.5)
        a = np.abs(x)
        H = np.where(a > 11, 43.0, 34.0)
        lean = z * .085
        tower = np.maximum(np.maximum(np.abs(a - 19.5) - (11.0 - lean), np.abs(y) - (9.5 - lean)), z - 41)
        mid = np.maximum(np.maximum(a - 13, np.abs(y) - (7.6 - lean)), z - 32)
        d = np.minimum(tower, mid) * .98
        # flared cornices, held under 45 degrees
        for c, top, hx, hy in ((19.5, 41.0, 7.5, 6.0), (0, 32.0, 11.5, 4.9)):
            u = np.abs(a - c) if c else a
            fl = np.clip(z - (top - .5), 0, 3) * .75
            d = np.minimum(d, np.maximum(np.maximum(u - hx - fl, np.abs(y) - hy - fl), np.abs(z - top - 1.4) - 2.0))
            roll_ = np.hypot(np.maximum(np.abs(y) - hy - .1, u - hx - .1), z - top + 1) - .75
            d = np.minimum(d, np.maximum(roll_, np.maximum(u - hx - 1, np.abs(y) - hy - 1)))
        d = smax(d, -doorway(q, 5.6, 20.5, 7, -7.5), .2)
        # raised door frame
        fr = np.maximum(doorway(q, 7.6, 24, 1.0, -7.2 + 0 * z), -doorway(q, 5.6, 20.5, 9, -7.5))
        d = np.minimum(d, fr)
        # winged sun over the door
        face = (y < 0)
        d = np.minimum(d, ell(q, (0, -5.2, 28.2), (2.2, 1.6, 2.2)))
        wing = np.maximum(np.abs(z - 28.4 - a * .10) - (2.0 - a * .10), a - 10.5)
        feather = .35 * (np.abs((a * .8) % 1 - .5) > .32)
        d = np.minimum(d, np.maximum(wing, np.abs(y + 5.0) - .75 + feather))
        # signs down each tower, front and back
        cells = [(s * 19.5, 11 + 6.2 * i, k) for s, ks in ((-1, (2, 0, 3, 5, 1)), (1, (4, 3, 1, 0, 2))) for i, k in enumerate(ks)]
        d = d + carve(x, z, cells, np.abs(y) > 5)
        line = np.maximum(groove(np.abs(a - 19.5) - 5.2 + lean * .5, .45), 0) * (z > 7) * (z < 38.5)
        d = d + .6 * line * (np.abs(y) > 5)
        for zc in (9.5, 16, 22.5, 29, 35.5):                         # side courses
            d = d + .5 * groove(z - zc, .4) * (a > 29.5 - lean)
        # the right tower has lost its top corner
        brk = (x - 21) * .62 + (z - 38) * .78 + 1.3 * p.n2 - .8 * np.sin(y * .7 + x)
        d = smax(d, brk, .3)
        crack = np.abs(x + 21 + 2.2 * np.sin(z * .35) + p.n2 * .4) + 5 * np.clip(20 - z, 0, 9)
        return d + .9 * np.clip(1 - crack / .5, 0, 1) + .12 * p.n2

    def steps(p):
        q = frame(p, o)
        d = None
        for i in range(4):
            s = rbox(q, (0, -8 - 2.6 * i, 0), (8.6 + 1.1 * i, 6, 9.2 - 1.7 * i), .25)
            d = s if d is None else np.minimum(d, s)
        return d + .12 * p.n2

    g.add(wall, (1, 20, -1), (74, 49.5, 60))
    g.add(steps, (18, 4, -1), (56, 38, 22))
    jackal(g, g.on_sand(16.5, 14, 1.5), 5)
    jackal(g, g.on_sand(58, 14, 1.5), -6)
    rubble(g, 69, 24, 2.8, 30, 14, 10)
    rubble(g, 70, 9, 1.9, -15, 16, 18)
    rubble(g, 6, 27, 1.8, 40, 10, 15)


def column(g, x, y, h, top, tilt=(0, 0, 0), seed=0):
    """Papyrus-bundle column. top: 'capital' or 'broken'."""
    o = g.on_sand(x, y, -4)

    def fn(p):
        q = frame(p, o, *tilt)
        a, b, z = q
        r, th = np.hypot(a, b), np.arctan2(b, a)
        R = 5.2 - z * .022
        lobes = .5 * np.abs(np.sin(th * 4)) ** .6 - .5
        d = r - R - lobes
        for zc in (12, 14, h - 3, h - 5):
            d = np.minimum(d, np.maximum(r - R - .25, np.abs(z - zc) - .62))
        d = np.minimum(d, np.maximum(r - 7.0 + .35 * np.clip(z - 5, 0, 9), z - 7))      # foot
        # cartouche on the shaft
        band = (z > 16) & (z < 23) & (h > 30)
        d = np.where(band, r - R - .15, d) + carve((th + np.pi / 2) * 5, z - 19.5, [(0, 0, seed % 6)], band & (b < 0), .6)
        if top == "capital":
            t = np.clip((z - h) / 7, 0, 1)
            bell = r - (R + (4.0 * t ** 1.4)) - .35 * np.cos(th * 16) * t
            d = np.minimum(np.maximum(d, z - h - 1), np.maximum(bell, np.abs(z - h - 3.5) - 3.5) * .85)
            d = np.minimum(d, rbox(q, (0, 0, h + 7.8), (5.6, 5.6, 1.4), .25))
        else:
            d = smax(d, z - h + .32 * a * (1 if seed % 2 else -1) + .8 * p.n2, .3)
        return d * .92 + .1 * p.n2
    g.add(fn, (x - 14, y - 14, -1), (x + 14, y + 14, o[2] + h + 14))
    return o


def columns(g):
    a = column(g, 16, 34, 34, "capital", seed=0)
    b = column(g, 37, 34, 34 + a[2] - g.on_sand(37, 34, -4)[2], "capital", seed=3)
    column(g, 60, 34.5, 27, "broken", (0, 0, 4), seed=5)
    column(g, 84, 34, 39, "capital", (0, -2, 5), seed=2)
    column(g, 14, 13.5, 15, "broken", seed=4)
    column(g, 82, 13, 10.5, "broken", (0, 3, 0), seed=1)
    top = a[2] + 34 + 9.2

    def lintel(p):                     # spans two capitals: a 10 mm bridge when printed
        x, y, z = q = frame(p, (26.5, 34, top + 3.6))
        d = rbox(q, (0, 0, 0), (17.6, 5.2, 3.8), .3)
        d = np.minimum(d, rbox(q, (0, 0, 4.2), (18.4, 6.0, 1.0), .3))
        d = d + carve(x * np.sign(-y), z + .4, [(-14, 0, 1), (-8.4, 0, 3), (-2.8, 0, 0), (2.8, 0, 5), (8.4, 0, 2), (14, 0, 1)], np.abs(y) > 4.3)
        brk = (x - 15.5) + (z * .5) + 1.0 * p.n2
        return smax(d, brk, .3) + .12 * p.n2

    def fallen(p):                     # the other lintel, end down in the sand
        x, y, z = q = frame(p, g.on_sand(45, 13.5, 1.6), yaw=14, pitch=0, roll=-9)
        d = rbox(q, (0, 0, 0), (14, 5.0, 4.2), .3)
        d = d + carve(x, y, [(-10.5, 0, 4), (-5, 0, 3), (.5, 0, 0), (6, 0, 2)], z > 3)
        return smax(d, x - 11 + .5 * y + 1.1 * p.n2, .3) + .12 * p.n2

    g.add(lintel, (5, 24, 30), (48, 45, 75))
    g.add(fallen, (26, 2, -1), (64, 26, 25))
    g.add(lambda p: drum(p, g.on_sand(66, 14.5, -2.2), -38), (53, 2, -1), (80, 27, 25))
    for r in [(28, 14, 2.4, 20, 14, 10), (72.5, 37, 2.6, -25, 12, 18), (93, 22, 2.2, 40, 15, 12), (49, 41, 2.0, 10, 16, 12), (6, 24, 1.8, 30, 12, 16)]:
        rubble(g, *r)


def pyramid_at(g, x, y, half, yaw, roll, sink, course):
    """Smooth casing left near the top and in patches, bare stepped courses below."""
    o = g.on_sand(x, y, -sink)
    slope = 1.34                       # height per mm of run, about 53 degrees

    def fn(p):
        a, b, z = frame(p, o, yaw=yaw, roll=roll)
        k = np.maximum(np.abs(a), np.abs(b))
        H = half * slope
        case = (k - (H - z) / slope) * .8 + .35 * groove((z + 1) % (course * 1.5) - course * .75, .3)
        lvl = np.floor(z / course)
        core = k - (H - (lvl + 1) * course) / slope + .3
        along = np.where(np.abs(a) > np.abs(b), b, a)
        wide = course * 1.7
        core = core + .55 * groove((along + wide / 2 * (lvl % 2)) % wide - wide / 2, .36)
        core = core + .5 * (np.sin(lvl * 7.3 + np.floor((along + wide / 2 * (lvl % 2)) / wide) * 4.1) > .55)
        n = np.sin(a * .21 + 1.3) + np.sin(b * .23 + a * .09 + .4) + .5 * p.n2
        lost = np.maximum(H * .60 + 2.2 * n - z, z - H - 9)            # below this line it has gone
        patch = np.hypot(a + half * .55, z - H * .28) - half * .24 + n
        lost = np.minimum(lost, np.maximum(patch, b))
        return np.minimum(core * .8, np.maximum(case, lost * .8)) + .1 * p.n2
    r = half * 1.5
    g.add(fn, (x - r, y - r, -1), (x + r, y + r, o[2] + half * slope + 4))
    return o


def pyramid(g):
    o = pyramid_at(g, 55, 41, 32, 5, 1.5, 3.5, 3.2)
    pyramid_at(g, 15, 54, 12.5, -12, -3, 2.0, 2.2)

    def portal(p):
        x, y, z = q = frame(p, (o[0] + 2.0, o[1] - 24.5, o[2] - 1.5), yaw=5)
        lean = z * .07
        d = np.maximum(np.maximum(np.abs(x) - 9 + lean, np.abs(y - 6) - 9 + lean), z - 18.5)
        fl = np.clip(z - 18, 0, 3) * .75
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 7.8 - fl, np.abs(y - 6) - 7.8 - fl), np.abs(z - 19.4) - 1.8))
        d = smax(d, -doorway(q, 3.9, 12.6, 6, -3), .2)
        d = np.minimum(d, ell(q, (0, -1.6, 16.2), (1.4, 1.3, 1.4)))
        d = d + .5 * groove(np.abs(x) - 6.2 + lean * .5, .4) * (y < 0) * (z < 17)
        return d + .12 * p.n2

    g.add(portal, (38, 2, -1), (80, 40, 45))
    jackal(g, g.on_sand(37, 12.5, .5), 4)
    jackal(g, g.on_sand(76, 12.5, .5), -5)
    g.add(lambda p: drum(p, g.on_sand(14, 20, -2.4), 58), (1, 5, -1), (30, 35, 25))
    for r in [(23.5, 30, 2.6, 30, 14, 10), (92, 30, 2.6, -15, 12, 18), (26, 66, 2.4, 40, 15, 12), (93.5, 60, 2.2, 10, 16, 12),
              (44, 7, 1.8, 30, 12, 16), (7, 36, 1.9, -20, 14, 12)]:
        rubble(g, *r)


# Every filler starts at rank 3, so the front two ranks are always models.
# name: (file name, files, ranks, first file, first rank, height, sculpt, drifts)
# each drift is (x, y, width x, width y, height) of sand banked against the stone
SCARAB_SAND = [(25, 40, 20, 9, 4.0), (8, 20, 7, 14, 2.5), (25, 5, 14, 4, -.5)]
FILLERS = {
    "king": ("filler_75x50_fallen_king", 3, 2, 2, 3, 65.0, king,
             [(27, 33, 21, 13, 5.5), (60, 38, 13, 9, 5.0), (52, 14, 12, 7, 2.2), (27, 9, 10, 4.5, -1.5)]),
    "scarab": ("filler_50x50_scarab", 2, 2, 3, 3, 46.0, scarab, SCARAB_SAND),
    # the same altar cut for files 6-7, to go beside the king or gate in a unit 8 wide
    "scarab_right": ("filler_50x50_scarab_files_6-7", 2, 2, 6, 3, 46.0, scarab, SCARAB_SAND),
    "gate": ("filler_75x50_tomb_gate", 3, 2, 2, 3, 62.0, gate,
             [(10, 34, 9, 12, 5.0), (64, 38, 10, 11, 6.5), (37, 47, 26, 5, 2.5)]),
    "columns": ("filler_100x50_columns", 4, 2, 2, 3, 66.0, columns,
                [(16, 36, 13, 9, 3.0), (48, 37, 16, 8, 3.5), (84, 36, 12, 9, 4.0), (62, 13, 16, 7, 1.8)]),
    "pyramid": ("filler_100x75_pyramid", 4, 3, 3, 3, 60.0, pyramid,
                [(28, 52, 11, 18, 4.0), (82, 56, 12, 16, 5.0), (54, 69, 24, 5, 2.0)]),
}


def build(name):
    fn, files, ranks, file0, rank0, height, sculpt, drift = FILLERS[name]
    g = Grid(files, ranks, file0, rank0, height, drift)
    sculpt(g)
    m = g.mesh()
    os.makedirs(OUT, exist_ok=True)
    m.export(f"{OUT}/{fn}.stl")
    print(name, len(m.faces), m.extents.round(2), "watertight", m.is_watertight, "bodies", m.body_count, flush=True)


if __name__ == "__main__":
    names = sys.argv[1:] or list(FILLERS)
    if len(names) == 1:
        build(names[0])
    else:                              # one process each, two at a time to keep memory down
        me = [sys.executable, os.path.abspath(__file__)]
        for i in range(0, len(names), 2):
            jobs = [subprocess.Popen(me + [n]) for n in names[i:i + 2]]
            if any([j.wait() for j in jobs]):
                sys.exit(1)
