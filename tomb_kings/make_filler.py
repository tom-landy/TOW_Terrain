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
    return royal_head(g, frame(g, g.on_sand(27, 27, 7.1), yaw=9, pitch=-13, roll=9))


def royal_head(g, p, broken=True):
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
    if not broken:
        return out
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
    up = 9.0
    lo, hi = (2, 1, -1), (48, 49, 60)

    def plinth(p):
        x, y, z = q = frame(p, o, yaw=-4, pitch=2, roll=-3)
        d = rbox(q, (0, 0, 0), (15.0, 19.0, 9.5 + up), .5)
        d = np.minimum(d, rbox(q, (0, 0, 10.2 + up), (16.2, 20.2, 1.6), .5))
        d = np.minimum(d, rbox(q, (0, 0, -1), (17.4, 21.4, 3.2), .5))
        front, side = np.abs(y) - 19 > np.abs(x) - 15, np.abs(y) - 19 <= np.abs(x) - 15
        d = d + .5 * groove(z - 9.6, .4) * (np.maximum(np.abs(x) - 15, np.abs(y) - 19) > -1)
        d = d + carve(x * np.sign(-y), z - 14.0, [(-10, 0, 1), (-5, 0, 0), (0, 0, 5), (5, 0, 3), (10, 0, 1)], front)
        d = d + carve(y * np.sign(x), z - 14.0, [(-14, 0, 4), (-8.4, 0, 2), (-2.8, 0, 3), (2.8, 0, 0), (8.4, 0, 1), (14, 0, 4)], side)
        chip = ell(q, (15.5, 19, 11 + up), (5, 6, 6)) + .4 * p.n2
        return smax(d + .12 * p.n2, -chip, .2)

    def beetle(p):
        x, y, z = q = frame(p, (o[0], o[1], o[2]), yaw=-4, pitch=2, roll=-3)
        z = z - 11.5 - up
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


def jackal(g):
    """Big guardian dog lying on a carved plinth, head up, watching the front."""
    o = g.on_sand(25, 25.5, 0)
    up = 13.0
    lo, hi = (2, 1, -1), (48, 49.5, 68)
    tip = dict(yaw=3, pitch=1, roll=-2)

    def plinth(p):
        x, y, z = q = frame(p, o, **tip)
        d = rbox(q, (0, 0, 0), (12.5, 20.0, up - 2), .5)
        d = np.minimum(d, rbox(q, (0, 0, up - 1.4), (13.5, 21.0, 1.4), .5))
        d = np.minimum(d, rbox(q, (0, 0, -1), (14.8, 22.2, 3.2), .5))
        front = np.abs(y) - 20 > np.abs(x) - 12.5
        d = d + carve(x * np.sign(-y), z - 6.8, [(-7.5, 0, 3), (-2.5, 0, 0), (2.5, 0, 4), (7.5, 0, 1)], front)
        d = d + carve(y * np.sign(x), z - 6.8, [(-15, 0, 2), (-9, 0, 0), (-3, 0, 5), (3, 0, 3), (9, 0, 1), (15, 0, 4)], ~front)
        chip = ell(q, (-13, 20.5, up), (5, 5, 6)) + .4 * p.n2
        return smax(d + .12 * p.n2, -chip, .2)

    def dog(p):
        x, y, z = frame(p, o, **tip)
        z = z - up
        q = [x, y, z]
        a = np.abs(x)
        m = [a, y, z]
        b = cap(q, (0, 9.5, 6.0), (0, -5, 7.4), 5.7, 5.3)
        b = smin(b, ell(q, (0, -6.8, 7.2), (5.5, 5.4, 6.8)), 1.5)                # chest
        b = smin(b, rbox(q, (0, 2.5, 1.5), (4.3, 11.5, 3.0), .6), .6)             # belly sits on the plinth
        b = smin(b, ell(m, (4.6, 9.8, 5.2), (3.9, 7.8, 6.3)), .7)                # haunches
        b = smin(b, cap(m, (6.6, 9, 1.5), (6.8, -.5, 1.3), 1.9, 1.6), .5)        # hind feet
        fore = smin(cap(m, (3.6, -4, 3.0), (3.6, -16, 1.9), 2.6, 1.9), ell(m, (3.6, -17.4, 1.5), (2.3, 2.9, 1.9)), .5)
        toes = .6 * (groove(a - 2.9, .35) + groove(a - 4.3, .35)) * (y < -17.4)
        b = smin(b, fore + toes, .5)
        # neck with a broad collar
        neck = cap(q, (0, -5.6, 10.0), (0, -8.6, 21.5), 5.2, 3.3)
        s = z - 14.6 - .45 * (y + 7)
        neck = neck - .55 * (np.abs(s) < 2.3) + .5 * (groove(s, .35) + groove(np.abs(s) - 1.4, .3))
        b = smin(b, neck, .9)
        # head, snout tipped down so it prints without support
        h = ell(q, (0, -9.4, 23.6), (4.1, 5.0, 3.9))
        h = smin(h, cap(q, (0, -11.6, 23.0), (0, -17.6, 18.8), 2.9, 1.5), 1.2)
        h = smin(h, ell(q, (0, -18.4, 19.0), (1.1, .9, .8)), .3)                 # nose
        h = h + .5 * np.clip(1 - np.abs(z - 21.2 - .72 * (y + 12.9) + .9) / .4, 0, 1) * (y < -13)   # mouth
        eye = ell(m, (2.8, -12.1, 24.2), (.95, 1.5, .75))
        h = smin(h, eye, .15)
        h = h + .5 * np.clip(1 - np.abs(eye - .35) / .3, 0, 1)                   # outlined eyes
        ear = smin(cap(m, (2.4, -7.6, 25.6), (3.5, -6.4, 35.0), 2.3, .75), cap(m, (2.4, -7.6, 25), (2.6, -7.4, 27), 2.4), .4)
        ear = smax(ear, -cap(m, (2.7, -10.0, 27.4), (3.7, -7.6, 33.6), 1.5, .5), .3)
        h = smin(h, ear, .5)
        b = smin(b, h, .7)
        # tail hangs down the back of the plinth
        b = smin(b, cap(q, (0, 15.0, 5.0), (0, 20.2, 1.2), 1.9, 1.6), .6)
        b = np.minimum(b, cap(q, (0, 20.6, 1.2), (0, 20.9, -8.5), 1.6, 1.3))
        worn = (x - 3.6) * .5 + (z - 33.0) * .85 + .5 * p.n2                     # tip gone from one ear
        b = np.where(x > 0, smax(b, worn, .15), b)
        return np.maximum(b + .08 * p.n2, np.where(y > 19.5, -99, -z - 1))

    g.add(plinth, lo, hi)
    g.add(dog, lo, hi)
    rubble(g, 44, 8, 2.2, 25, 14, 12)
    rubble(g, 6, 41, 2.0, -20, 12, 20)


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


def coffin_shape(p, q, signs):
    """Mummy case, z from the feet (0) to the crown (37), face towards -y."""
    x, y, z = q
    w = np.interp(z, [0, 3, 6, 14, 20, 26, 29, 31, 33, 35.5, 37], [6.2, 6.0, 5.0, 6.0, 6.8, 8.0, 7.4, 5.6, 5.4, 4.6, 3.0])
    t = np.interp(z, [0, 3, 6, 20, 27, 31, 35.5, 37], [6.0, 5.4, 4.2, 4.6, 4.8, 4.4, 4.0, 2.6])
    d = (np.sqrt((np.abs(x) / w) ** 2.4 + (np.abs(y) / t) ** 2.4) ** (1 / 1.2) - 1) * 3.6
    d = np.maximum(d, np.maximum(-z, z - 37))
    a, front = np.abs(x), y < 0
    m = [a, y, z]
    d = d + .6 * groove(np.abs(y) - .2, .4) * (z > 1)                   # the lid seam
    # headcloth pleats and face
    cloth = front * (z > 24.5) * (z < 36.5) * (a > 2.9)
    d = d + .45 * cloth * (np.abs((z * .62 + a * .12) % 1 - .5) > .3)
    d = np.minimum(d, ell(q, (0, -3.7, 32.6), (2.9, 1.9, 3.2)))
    d = np.minimum(d, cap(q, (0, -5.4, 33.2), (0, -5.8, 31.9), .5, .65))
    d = d + .5 * np.clip(1 - ell(m, (1.25, -5.4, 33.4), (.75, 1.5, .5)) / .3, 0, 1) * front
    d = np.minimum(d, cap(q, (0, -5.0, 29.6), (0, -5.2, 26.2), .85, 1.1))   # beard
    # crossed arms, collar, bands
    d = smin(d, cap(m, (6.0, -3.6, 21.5), (-1.6, -4.9, 24.2), 1.15, 1.0), .4)
    for zc in (6.5, 12.6, 18.7):
        d = d + .5 * groove(z - zc, .42) * front
    d = d + carve(x, z, [(0, 9.6, signs[0]), (0, 15.7, signs[1])], y < -2, .7)
    return d


def coffins(g):
    for x, y, yaw, pitch, roll, signs in ((13, 34, 10, 5, -4, (0, 3)), (32, 37, -3, 4, 3, (5, 2)), (52, 35.5, -9, 6, 6, (4, 0))):
        o = g.on_sand(x, y, -2.5)
        def stand(p, o=o, k=(yaw, -pitch, roll), signs=signs):
            q = frame(p, o, *k)
            return np.minimum(coffin_shape(p, q, signs), rbox(q, (0, 0, 1), (7.4, 6.6, 3.6), .4)) + .1 * p.n2
        g.add(stand, (x - 14, y - 14, -1), (x + 14, y + 13, 60))

    # one on its back in the sand, lid pushed aside and the box empty
    o = g.on_sand(50, 13.5, 1.0)
    def lying(p):
        q = frame(p, o, yaw=82, pitch=-90)
        x, y, z = q
        w = np.interp(z, [0, 3, 6, 14, 20, 26, 29, 31, 33, 35.5, 37], [6.2, 6.0, 5.0, 6.0, 6.8, 8.0, 7.4, 5.6, 5.4, 4.6, 3.0])
        side = np.maximum(np.abs(x) - w, np.maximum(-z, z - 37)) * .9
        case = np.maximum(side, np.abs(y) - 4.6)
        return np.maximum(case, -np.maximum(side + 1.7, y - 1.5)) + .1 * p.n2
    g.add(lying, (6, 2, -1), (56, 27, 25))
    jar(g, 67.5, 15, 13, "jackal")
    jar(g, 66.5, 29.5, 11, "round")
    jar(g, 6.5, 14.5, 12, "round")
    for r in [(60, 6.5, 1.7, 30, 14, 10), (43, 27.5, 1.8, -15, 16, 18), (69, 43, 2.4, 40, 10, 15)]:
        rubble(g, *r)


def jar(g, x, y, h, lid, tilt=(0, 0, 0), sink=1.5, base=None):
    """Storage jar h mm tall without its stopper."""
    o = (x, y, base) if base is not None else g.on_sand(x, y, -sink)

    def fn(p):
        q = frame(p, o, *tilt)
        a, b, z = q
        r = np.hypot(a, b)
        R = h * np.interp(z / h, [0, .1, .35, .62, .82, .9, 1.0], [.22, .25, .33, .37, .29, .25, .29])
        d = np.maximum(r - R, np.abs(z - h / 2) - h / 2) * .85
        d = d + .35 * (groove(z - h * .66, .35) + groove(z - h * .28, .35))
        if lid == "jackal":
            s = h * .085
            m = [np.abs(a), b, z]
            d = np.minimum(d, ell(q, (0, 0, h + 1.6 * s), (2.5 * s, 2.7 * s, 2.7 * s)))
            d = smin(d, cap(q, (0, -1.6 * s, h + 1.6 * s), (0, -4.0 * s, h + 1.0 * s), 1.2 * s, .75 * s), .5)
            d = np.minimum(d, cap(m, (1.2 * s, .2 * s, h + 3.2 * s), (1.6 * s, .4 * s, h + 6.2 * s), .95 * s, .5 * s))
        elif lid == "round":
            d = np.minimum(d, ell(q, (0, 0, h), (h * .23, h * .23, h * .17)))
        else:                                                      # open
            d = np.maximum(d, -np.maximum(r - h * .19, h * .55 - z))
        return d + .08 * p.n2
    s = h * .8 + 3
    g.add(fn, (x - s, y - s, -1), (x + s, y + s, o[2] + h * 1.8 + 2))


def grave(g):
    o = g.on_sand(25, 37, -4)

    def stone(p):                      # round-topped grave stone, taller than a skeleton
        x, y, z = q = frame(p, o, yaw=3, pitch=4, roll=-3)
        w, spring = 11.0, 31.0
        flat = np.where(z < spring, np.abs(x) - w, np.hypot(x, z - spring) - w)
        d = np.maximum(flat, np.abs(y) - 3.0)
        inner = np.where(z < spring, np.abs(x) - w + 1.6, np.hypot(x, z - spring) - w + 1.6)
        d = np.maximum(d, np.where(y < 0, -np.maximum(np.maximum(inner, 9 - z), y + 2.4), -9))
        face = y < 0
        relief = np.maximum(ell(q, (0, -2.3, 36.6), (2.3, 1.3, 2.3)), -9)
        wing = np.maximum(np.maximum(np.abs(z - 36.8 - np.abs(x) * .08) - 1.5, np.abs(x) - 7.4), np.abs(y + 2.3) - .75 + .3 * (np.abs((x * .8) % 1 - .5) > .3))
        d = np.minimum(d, np.minimum(relief, wing))
        for zc in (32.6, 26.2, 19.8, 13.4):
            d = np.minimum(d, np.maximum(np.maximum(np.abs(z - zc) - .4, np.abs(x) - w + 1), np.abs(y + 2.3) - .6))
        rows = ((29.4, (3, 0, 5)), (23.0, (1, 2, 4)), (16.6, (0, 4, 3)))
        d = d + carve(x, z, [(-5.6 + 5.6 * i, zc, k) for zc, ks in rows for i, k in enumerate(ks)], face, .8)
        chip = ell(q, (11.5, 0, 37), (4.5, 6, 6)) + .5 * p.n2
        d = smax(d, -chip, .2)
        return np.minimum(d, rbox(q, (0, 0, 2), (13.4, 6.0, 5.0), .5)) + .12 * p.n2

    t = g.on_sand(25, 18.5, -3)
    top = 15.5                         # waist height on a skeleton

    def table(p):
        x, y, z = q = frame(p, t, yaw=-2)
        d = np.minimum(rbox(q, (0, 0, top / 2), (12.0, 6.0, top / 2), .4), rbox(q, (0, 0, top + .4), (13.0, 7.0, 1.2), .4))
        d = d + carve(x, z, [(-7.5, 9.4, 1), (-2.5, 9.4, 5), (2.5, 9.4, 0), (7.5, 9.4, 1)], y < -5)
        bowl = np.maximum(ell(q, (6.8, -1, top + 3.6), (4.2, 4.2, 3.2)), z - top - 4.0)
        bowl = np.maximum(bowl, -ell(q, (6.8, -1, top + 4.8), (3.2, 3.2, 2.8)))
        for bx, by in ((5.6, -1.6), (8.0, -1.4), (6.8, .6)):           # figs
            bowl = np.minimum(bowl, ell(q, (bx, by, top + 4.0), (1.35, 1.35, 1.3)))
        loaf = ell(q, (0.4, -2.6, top + 2.0), (2.6, 1.9, 1.8))
        return np.minimum(d, np.minimum(bowl, loaf)) + .1 * p.n2

    g.add(stone, (7, 26, -1), (43, 48.5, 60))
    g.add(table, (8, 7, -1), (42, 30, 32))
    tz = t[2] + top + 1.4
    jar(g, 17.0, 18.5, 7.5, "jackal", base=tz)
    jar(g, 23.4, 21.2, 7.0, "round", base=tz)
    jar(g, 43, 30, 15, "round", (0, 0, 6), 2.5)
    jar(g, 43.2, 14.5, 12, "open", (0, 0, -8), 3)
    jar(g, 6.8, 29, 13, "open", (0, 0, -7), 2.5)
    rubble(g, 7, 10.5, 1.9, 25, 14, 12)
    rubble(g, 31, 6.2, 1.5, -20, 12, 20)


def beast(g):
    """Bleached skeleton of something large, half swallowed by the sand."""
    x0, y0 = 60, 27
    o = g.on_sand(x0, y0, -5)

    def line(x):                       # the spine sags to the sand at the tail
        t = (x + 24) / 60
        return 40 - 16 * (t - .3) ** 2 - 22 * np.clip(t - .5, 0, 1) ** 1.4

    def spine(p):
        x, y, z = q = frame(p, o, yaw=-7)
        d = None
        xs = np.linspace(-22.8, 16.2, 9)          # only between ribs that hold it up
        for i, cx in enumerate(xs):
            cz = float(line(cx))
            v = ell(q, (cx, 0, cz), (2.9, 2.5, 2.3))
            v = np.minimum(v, cap(q, (cx, 0, cz + 1), (cx + 1.4, 0, cz + 5.2), 1.4, .8))
            d = v if d is None else np.minimum(d, v)
        return d

    def rib(cx, side, top):
        h = float(line(cx))
        spread = 16.5 - .013 * (cx + 6) ** 2

        def fn(p):
            q = frame(p, o, yaw=-7)
            d = None
            ts = np.linspace(0, 1, 15)
            ts = ts[ts <= top]
            # bows out from the sand, then sweeps up and forward to the spine
            out = lambda t: (.80 + .62 * t - .10 * t * t) * (1 - t ** 3.2) ** .85
            pts = [(cx + 8.0 * (1 - t) ** 1.4, side * (spread * out(t) + .5), t * h) for t in ts]
            for t, s, e in zip(ts, pts, pts[1:]):
                c = cap(q, s, e, 1.95 - .45 * t)
                d = c if d is None else smin(d, c, .3)
            return d + .08 * p.n2
        return fn

    lo, hi = (20, 3, -1), (98, 49.8, 55)
    g.add(spine, lo, hi)
    snapped = {(1, -1): .45, (3, -1): .62, (4, 1): .5}
    for i, cx in enumerate(np.arange(-22.8, 19, 7.8)):
        for side in (-1, 1):
            g.add(rib(cx, side, snapped.get((i, side), 1)), lo, hi)
    # snapped ribs further back
    for cx, side, h in ((32, -1, 9), (31, 1, 13)):
        def stub(p, cx=cx, side=side, h=h):
            q = frame(p, o, yaw=-7)
            return cap(q, (cx, side * 11, 0), (cx + 1, side * (11 - h * .15), h), 1.8, 1.2) + .1 * p.n2
        g.add(stub, lo, hi)

    s = g.on_sand(17.5, 19, 3.2)

    def skull(p):                      # long-snouted, lying on its jaw
        q = frame(p, s, yaw=-24, pitch=6, roll=5)
        x, y, z = q
        a = np.abs(x)
        m = [a, y, z]
        d = ell(q, (0, 7.5, 2), (8.4, 8.2, 7.4))
        d = smin(d, cap(q, (0, 3, .4), (0, -11.0, -1.0), 5.4, 3.5), 3.0)
        d = smin(d, ell(m, (6.6, 2.5, .2), (2.6, 5.5, 2.4)), 1.5)            # cheek arches
        d = smin(d, cap(m, (3.2, 0.5, 5.6), (6.6, 6.5, 7.0), 1.4, 1.1), 1.0)  # brow ridges
        d = smin(d, cap(m, (4.6, 10, 7.4), (6.8, 14.5, 10.0), 1.9, .9), .8)   # short horns
        d = smax(d, -ell(m, (5.9, 1.6, 3.2), (2.7, 3.0, 2.4)), .5)            # eyes
        d = smax(d, -ell(m, (1.5, -13.6, 1.2), (.95, 1.9, 1.3)), .3)          # nostrils
        tooth = .8 * groove((y + .9) % 2.6 - 1.3, .5) * (z < -1.6) * (y < 0)
        return np.maximum(d + tooth, -z - 9) + .1 * p.n2
    g.add(skull, (1, 2, -1), (36, 42, 30))

    def limb(p):                       # leg bone lying loose
        q = frame(p, g.on_sand(80, 8.2, .6), yaw=9)
        d = cap(q, (-8, 0, 0), (8, 0, 0), 1.6)
        for sx in (-1, 1):
            for sy in (-1, 1):
                d = smin(d, ell(q, (sx * 8.8, sy * 1.5, 0), (2.0, 1.8, 1.9)), .6)
        return d + .08 * p.n2
    g.add(limb, (66, 2, -1), (94, 16, 18))
    for r in [(8, 41, 2.2, 30, 14, 10), (93, 42, 2.0, -15, 12, 18), (40, 7, 1.6, 40, 15, 12)]:
        rubble(g, *r)


def throne(g):
    """Roofless throne room with a life-size seated king."""
    cx, cy = 50, 46
    o = g.on_sand(cx, cy, -4)
    seat = 13.0

    def dais(p):
        q = frame(p, o)
        d = rbox(q, (0, 0, 0), (13.5, 15.0, seat), .3)
        for i in range(3):
            d = np.minimum(d, rbox(q, (0, -15 - 3.2 * i, 0), (9.0, 4.0, seat - 2.6 - 2.6 * i), .25))
        x, y, z = q
        d = d + carve(x, z, [(s * 11.2, 8.8, k) for s, k in ((-1, 0), (1, 5))], y < -14)
        d = d + .5 * groove(z - seat + 1.6, .4) * (np.maximum(np.abs(x) - 13.5, np.abs(y) - 15) > -1)
        return d + .12 * p.n2

    def chair(p):
        q = frame(p, (o[0], o[1] + 3, o[2] + seat))
        x, y, z = q
        d = rbox(q, (0, 1, 6), (7.2, 7.0, 6.2), .3)
        d = np.minimum(d, rbox(q, (0, 7.0, 14), (7.2, 1.8, 14), .4))
        d = d + carve(y * np.sign(x), z, [(1, 6, 3)], np.abs(x) > 6, .6)
        return d + .1 * p.n2

    def sitter(p):
        q = frame(p, (o[0], o[1] + 3, o[2] + seat))
        x, y, z = q
        a = np.abs(x)
        m = [a, y, z]
        d = rbox(m, (3.0, -8.4, 5.5), (2.2, 2.1, 7.6), 1.4)                  # shins
        d = np.minimum(d, rbox(m, (3.0, -10.4, .9), (1.9, 3.2, 1.1), .6))     # feet
        d = smin(d, cap(m, (3.0, -8.2, 12.6), (3.2, 2.5, 13.2), 2.5, 2.9), .8)
        d = np.minimum(d, rbox(q, (0, -4.0, 11.6), (5.0, 5.6, 2.4), .8))     # kilt
        w = np.interp(z, [12, 17, 24, 28, 30], [4.6, 4.2, 6.2, 7.2, 5.0])
        torso = np.maximum((np.sqrt((a / w) ** 2.4 + (np.abs(y - 2.4) / 3.7) ** 2.4) - 1) * 3.4, np.maximum(12 - z, z - 30))
        d = smin(d, torso, .8)
        for zc in (18.6, 20.6, 22.6, 24.6):                                # bare ribs
            d = d + .5 * groove(z - zc - a * .12, .4) * (y < 1) * (a < 5) * (a > .6)
        d = smin(d, ell(m, (7.3, 2.2, 27.4), (2.3, 2.5, 2.4)), .8)
        d = smin(d, cap(m, (7.9, 2.2, 27), (7.4, 1.6, 18.0), 1.75, 1.5), .5)
        d = smin(d, cap(m, (7.4, 1.6, 17.6), (4.0, -6.8, 16.0), 1.55, 1.3), .5)
        k = .40
        h = royal_head(p, [x / k, (y - 1.4) / k, (z - 34.4) / k], broken=False) * k
        d = np.minimum(d, np.maximum(h, 24.5 - z))
        return d + .07 * p.n2

    top = lambda x: 27 + 5 * np.sin(x * .13 + 1) + 4 * np.sin(x * .31) - 14 * np.exp(-((x - 74) / 9) ** 2)
    w0 = g.on_sand(50, 67, -4)

    def wall(p):
        x, y, z = q = frame(p, (0, 67, w0[2]))
        d = np.maximum(np.maximum(np.abs(x - 50) - 43, np.abs(y) - 3.4 + z * .02), (z - top(x) + 1.0 * p.n2) * .75)
        for zc in (8, 15, 22):
            d = d + .5 * groove(z - zc, .4)
        course = np.floor((z - 1) / 7)
        d = d + .5 * groove((x + 5 * (course % 2)) % 10 - 5, .4)
        d = d + carve(x, z, [(12 + 9.5 * i, 18.5, (3, 0, 5, 1, 2, 4, 0, 3, 5)[i]) for i in range(9)], y < 0, .6)
        return d + .12 * p.n2

    g.add(dais, (34, 18, -1), (66, 64, 25))
    g.add(chair, (38, 36, -1), (62, 62, 60))
    g.add(sitter, (36, 32, -1), (64, 60, 74))
    g.add(wall, (3, 60, -1), (97, 73.5, 45))
    column(g, 17, 47, 37, "capital", seed=0)
    column(g, 83, 47, 24, "broken", (0, 0, -4), seed=5)
    column(g, 17, 19, 13, "broken", seed=4)
    column(g, 83, 18, 34, "capital", (0, 2, 4), seed=2)
    g.add(lambda p: drum(p, g.on_sand(68, 27, -2.2), -35), (55, 14, -1), (82, 41, 25))
    jar(g, 33, 24, 12, "jackal")
    jar(g, 28.5, 33, 11, "round")
    for r in [(75, 58, 2.6, 30, 14, 10), (8, 33, 2.0, -15, 12, 18), (37, 10, 1.9, 40, 15, 12), (92, 34, 2.4, 10, 16, 12), (62, 9, 1.6, -20, 14, 12)]:
        rubble(g, *r)


# Every filler starts at rank 3, so the front two ranks are always models.
# name: (file name, files, ranks, first file, first rank, height, sculpt, drifts)
# each drift is (x, y, width x, width y, height) of sand banked against the stone
SCARAB_SAND = [(25, 40, 20, 9, 4.0), (8, 20, 7, 14, 2.5), (25, 5, 14, 4, -.5)]
FILLERS = {
    "king": ("filler_75x50_fallen_king", 3, 2, 2, 3, 65.0, king,
             [(27, 33, 21, 13, 5.5), (60, 38, 13, 9, 5.0), (52, 14, 12, 7, 2.2), (27, 9, 10, 4.5, -1.5)]),
    "scarab": ("filler_50x50_scarab", 2, 2, 3, 3, 54.0, scarab, SCARAB_SAND),
    # the same altar cut for files 6-7, to go beside another filler in a unit 8 wide
    "scarab_right": ("filler_50x50_scarab_files_6-7", 2, 2, 6, 3, 54.0, scarab, SCARAB_SAND),
    "jackal": ("filler_50x50_jackal", 2, 2, 3, 3, 68.0, jackal,
               [(25, 46, 20, 5, 3.0), (6, 24, 6, 14, 2.0), (45, 30, 6, 10, 1.5)]),
    "columns": ("filler_100x50_columns", 4, 2, 2, 3, 66.0, columns,
                [(16, 36, 13, 9, 3.0), (48, 37, 16, 8, 3.5), (84, 36, 12, 9, 4.0), (62, 13, 16, 7, 1.8)]),
    "coffins": ("filler_75x50_coffins", 3, 2, 2, 3, 56.0, coffins,
                [(32, 42, 28, 6, 3.0), (30, 15, 14, 6, 1.5), (8, 42, 7, 6, 1.5)]),
    "grave": ("filler_50x50_grave", 2, 2, 3, 3, 58.0, grave,
              [(25, 44, 18, 5, 3.0), (42, 32, 7, 10, 1.5), (7, 26, 6, 9, 1.5)]),
    "beast": ("filler_100x50_beast", 4, 2, 2, 3, 54.0, beast,
              [(60, 28, 22, 8, 2.0), (90, 28, 8, 10, 3.0), (15, 33, 12, 8, 2.5)]),
    "throne": ("filler_100x75_throne_room", 4, 3, 3, 3, 72.0, throne,
               [(50, 58, 30, 5, 2.0), (90, 60, 7, 10, 4.0), (10, 58, 8, 9, 3.0)]),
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
