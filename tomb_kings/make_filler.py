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
    up = 17.0
    lo, hi = (2, 1, -1), (48, 49, 60)

    def plinth(p):
        x, y, z = q = frame(p, o, yaw=-4, pitch=2, roll=-3)
        d = rbox(q, (0, 0, 0), (15.0, 19.0, 9.5 + up), .5)
        d = np.minimum(d, rbox(q, (0, 0, 10.2 + up), (16.2, 20.2, 1.6), .5))
        d = np.minimum(d, rbox(q, (0, 0, -1), (17.4, 21.4, 3.2), .5))
        front, side = np.abs(y) - 19 > np.abs(x) - 15, np.abs(y) - 19 <= np.abs(x) - 15
        d = d + .5 * groove(z - 9.6, .4) * (np.maximum(np.abs(x) - 15, np.abs(y) - 19) > -1)
        d = d + carve(x * np.sign(-y), z - 14.0, [(-10, k, a) for k in (0, 7) for a in (1,)] + [(-5, 0, 0), (0, 0, 5), (5, 0, 3), (10, 0, 1), (-5, 7, 4), (0, 7, 2), (5, 7, 0), (10, 7, 1)], front)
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


def lying_dog(p, q, up=0):
    """Guardian dog, 38 mm long, lying with its head up. Its feet are at z = up."""
    x, y, z = q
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

    g.add(plinth, lo, hi)
    g.add(lambda p: lying_dog(p, frame(p, (o[0], o[1], o[2]), **tip), up), lo, hi)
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
    a = column(g, 16, 34, 50, "capital", seed=0)
    b = column(g, 37, 34, 50 + a[2] - g.on_sand(37, 34, -4)[2], "capital", seed=3)
    column(g, 60, 34.5, 38, "broken", (0, 0, 4), seed=5)
    column(g, 84, 34, 51, "broken", (0, -2, 5), seed=2)
    column(g, 14, 13.5, 15, "broken", seed=4)
    column(g, 82, 13, 10.5, "broken", (0, 3, 0), seed=1)
    top = a[2] + 50 + 9.2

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

    g.add(lintel, (5, 24, 40), (48, 45, 90))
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
        o = g.on_sand(x, y, 3.5)
        def stand(p, o=o, k=(yaw, -pitch, roll), signs=signs):
            q = frame(p, o, *k)
            return np.minimum(coffin_shape(p, q, signs), rbox(q, (0, 0, -3.6), (8.2, 7.4, 7.0), .4)) + .1 * p.n2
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
    jar(g, 67.5, 15, 12, "jackal")
    jar(g, 66.5, 29.5, 10, "round")
    jar(g, 6.5, 14.5, 11, "round")
    for r in [(60, 6.5, 1.7, 30, 14, 10), (43, 27.5, 1.8, -15, 16, 18), (69, 43, 2.4, 40, 10, 15)]:
        rubble(g, *r)


def jar(g, x, y, h, lid, tilt=(0, 0, 0), sink=1.5, base=None):
    """Storage jar h mm tall without its stopper."""
    o = (x, y, base) if base is not None else g.on_sand(x, y, -sink)
    x, y = o[:2]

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
    g.add(fn, (x - s, y - s, -1), (x + s, y + s, o[2] + h * 1.8 + 2), world=True)


def grave(g):
    o = g.on_sand(25, 37, -.5)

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
        return np.minimum(d, rbox(q, (0, 0, .5), (13.4, 6.0, 6.5), .5)) + .12 * p.n2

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
    jar(g, *g.xy(17.0, 18.5), 7.5, "jackal", base=tz)
    jar(g, *g.xy(23.4, 21.2), 7.0, "round", base=tz)
    jar(g, 43, 30, 12.5, "round", (0, 0, 6), 2.5)
    jar(g, 43.2, 14.5, 10.5, "open", (0, 0, -8), 3)
    jar(g, 6.8, 29, 11.5, "open", (0, 0, -7), 2.5)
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
    seat, man_ = 18.0, .68         # man_ brings the king down to 30 mm standing height

    def dais(p):
        q = frame(p, o)
        d = rbox(q, (0, 0, 0), (13.5, 15.0, seat), .3)
        for i in range(5):
            d = np.minimum(d, rbox(q, (0, -14 - 2.5 * i, 0), (8.0, 4.0, seat - 2.8 - 2.8 * i), .25))
        x, y, z = q
        d = d + carve(x, z, [(s * 10.8, 12.5, k) for s, k in ((-1, 0), (1, 5))], y < -14)
        d = d + .5 * groove(z - seat + 1.6, .4) * (np.maximum(np.abs(x) - 13.5, np.abs(y) - 15) > -1)
        return d + .12 * p.n2

    def chair(p):
        q = [v / man_ for v in frame(p, (o[0], o[1] + 3, o[2] + seat))]
        x, y, z = q
        d = rbox(q, (0, 1, 6), (7.2, 7.0, 6.2), .3)
        d = np.minimum(d, rbox(q, (0, 7.0, 14), (7.2, 1.8, 14), .4))
        d = d + carve(y * np.sign(x), z, [(1, 6, 3)], np.abs(x) > 6, .6)
        return (d + .1 * p.n2) * man_

    def sitter(p):
        q = [v / man_ for v in frame(p, (o[0], o[1] + 3, o[2] + seat))]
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
        return (d + .07 * p.n2) * man_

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

    g.add(dais, (34, 18, -1), (66, 64, 30))
    g.add(chair, (38, 36, -1), (62, 62, 60))
    g.add(sitter, (36, 32, -1), (64, 60, 74))
    g.add(wall, (3, 60, -1), (97, 73.5, 45))
    column(g, 17, 47, 46, "broken", seed=0)
    column(g, 83, 47, 24, "broken", (0, 0, -4), seed=5)
    column(g, 17, 19, 13, "broken", seed=4)
    column(g, 83, 18, 35, "broken", (0, 2, 4), seed=2)
    g.add(lambda p: drum(p, g.on_sand(68, 27, -2.2), -35), (55, 14, -1), (82, 41, 25))
    jar(g, 33, 24, 12, "jackal")
    jar(g, 28.5, 33, 11, "round")
    for r in [(75, 58, 2.6, 30, 14, 10), (8, 33, 2.0, -15, 12, 18), (37, 10, 1.9, 40, 15, 12), (92, 34, 2.4, 10, 16, 12), (62, 9, 1.6, -20, 14, 12)]:
        rubble(g, *r)


# ---- On the march in the Empire ------------------------------------------

def plank(p, q, c, h, along=0, r=.35):
    """A squared timber with grain running along one axis."""
    a, b = [q[i] for i in range(3) if i != along]
    grain = .16 * np.abs(np.sin(a * 2.9 + .5 * np.sin(q[along] * .35)) * np.sin(b * 2.5 + 1)) ** .5
    return rbox(q, c, h, r) + grain + .07 * p.n2


def rope(q, pts, r=.7):
    d = None
    for s, e in zip(pts, pts[1:]):
        c = cap(q, s, e, r)
        d = c if d is None else np.minimum(d, c)
    return d


def small_jackal(p, q, s):
    return lying_dog(p, [v / s for v in q]) * s


def chest(g, o, w, yaw=0, pitch=0, roll=0):
    """Lidded chest, w mm wide, sitting on o."""
    def fn(p):
        x, y, z = q = frame(p, o, yaw, pitch, roll)
        hx, hy, h = w / 2, w * .34, w * .42
        d = rbox(q, (0, 0, h / 2), (hx, hy, h / 2), .4)
        lid = np.maximum(np.maximum(np.hypot(y, (z - h) * 1.15) - hy - .35, np.abs(x) - hx - .35), h - 1.5 - z)
        d = np.minimum(d, lid)
        for bx in (-hx * .68, hx * .68):
            d = np.minimum(d, np.maximum(d - .45, np.abs(x - bx) - .8))
        d = np.minimum(d, rbox(q, (0, -hy - .2, h - .4), (1.3, .7, 1.5), .3))
        return d + .5 * groove(z - h + 1.5, .35) * (d > -.6) + .08 * p.n2
    g.add(fn, (o[0] - w, o[1] - w, -1), (o[0] + w, o[1] + w, o[2] + w * 1.4), world=True)


def sun_standard(g, x, y, h, tilt=(0, 0, 0)):
    """Tall pole with a sun disc between horns."""
    o = g.on_sand(x, y, -4)

    def fn(p):
        q = frame(p, o, *tilt)
        a, b, z = q
        m = [np.abs(a), b, z]
        d = cap(q, (0, 0, 0), (0, 0, h - 6), 1.35, 1.15)
        for zc in (h - 13, h - 11, 18):
            d = np.minimum(d, np.maximum(np.hypot(a, b) - 1.75, np.abs(z - zc) - .7))
        d = smin(d, cap(q, (0, 0, h - 10), (0, 0, h - 5), 1.4, 2.0), .5)
        disc = np.maximum(np.hypot(a, z - h) - 4.2, np.abs(b) - 1.25 + .4 * (np.hypot(a, z - h) < 3.2))
        d = smin(d, disc, .5)
        d = np.minimum(d, np.minimum(cap(m, (1.2, 0, h - 6.4), (5.6, 0, h - 1.2), 1.2, 1.0), cap(m, (5.6, 0, h - 1.2), (5.9, 0, h + 4.6), 1.0, .6)))
        return d + .07 * p.n2
    g.add(fn, (x - 14, y - 14, -1), (x + 14, y + 14, o[2] + h + 9))


def _bar(a, b, s, e):
    """2D distance to a line segment."""
    da, db = e[0] - s[0], e[1] - s[1]
    t = np.clip(((a - s[0]) * da + (b - s[1]) * db) / (da * da + db * db), 0, 1)
    return np.hypot(a - s[0] - t * da, b - s[1] - t * db)


def sledge(p, q, half, y0, y1, deck):
    """Two runners with turned-up fronts and a planked deck. Solid underneath, sunk in the ground."""
    x, y, z = q
    a = np.abs(x)
    m = [a, y, z]
    d = plank(p, m, (half - 2, (y0 + y1) / 2, deck / 2 - 1), (2.0, (y1 - y0) / 2, deck / 2 + .4), 1)
    for s, e in (((y0 + 2, deck * .35), (y0 - 2.6, deck * .75)), ((y0 - 2.6, deck * .75), (y0 - 3.4, deck + 2.6))):
        k = np.maximum(_bar(y, z, s, e) - 1.7, np.abs(a - half + 2) - 1.7)
        d = np.minimum(d, k)
    n = int((y1 - y0 - 4) / 4.4)
    for i in range(n):
        yc = y0 + 4.5 + (y1 - y0 - 7) * i / (n - 1)
        d = np.minimum(d, plank(p, q, (.35 * (-1) ** i, yc, deck), (half + .9, 1.95, 1.25), 0))
    return np.minimum(d, rbox(q, (0, (y0 + y1) / 2 + 1, deck / 2 - 2), (half - 3, (y1 - y0) / 2 - 3, deck / 2 + 2), .3))


def hauled(g):
    """The jackal god, roped to a sledge and dragged along on log rollers."""
    o = g.on_sand(25, 40, .5)
    tip = dict(yaw=-3, pitch=-2, roll=1.5)
    deck, top = 6.5, 15.5
    lo, hi = (1, 1, -1), (49, 74, 72)

    def sled(p):
        q = frame(p, o, **tip)
        return sledge(p, q, 15.0, -26, 27, deck)

    def block(p):
        x, y, z = q = frame(p, o, **tip)
        d = np.minimum(rbox(q, (0, 1, 11), (10.8, 20.5, top - 11), .4), rbox(q, (0, 1, top - .9), (11.7, 21.4, 1.0), .3))
        front = np.abs(y - 1) - 20.5 > np.abs(x) - 10.8
        d = d + carve(x * np.sign(1 - y), z - 10.9, [(-6.6, 0, 1), (0, 0, 3), (6.6, 0, 1)], front)
        d = d + carve((y - 1) * np.sign(x), z - 10.9, [(-15, 0, 0), (-3.2, 0, 5), (3.2, 0, 2), (15, 0, 4)], ~front)
        # ropes over the block, down to the sledge
        for yc in (-8.6, 9.8):
            for s in (-1, 1):
                d = np.minimum(d, rope(q, [(s * 13.6, yc + .8, deck), (s * 12.3, yc, top), (s * 7, yc, top + .4)], .75))
        return d + .1 * p.n2

    def god(p):
        x, y, z = q = frame(p, o, **tip)
        d = lying_dog(p, [x, y - 1, z], top)
        a = np.abs(x)                       # lashed down across the back
        body = np.hypot(a / 1.02, (z - top - 6.0)) - 6.1
        for yc in (1.0, 3.2):
            d = np.minimum(d, np.maximum(np.maximum(body - .2, np.abs(y - yc) - .8), top - z))
        return d

    def rollers(p):
        d = None
        for y, k in ((9.0, -5), (69.5, 6)):
            q = frame(p, g.on_sand(25, y, .3), yaw=k)
            r = np.hypot(q[1], q[2])
            c = np.maximum(r - 2.7 - .15 * np.sin(np.arctan2(q[2], q[1]) * 7 + q[0] * .2), np.abs(q[0]) - 19)
            c = c + .45 * groove(r - 1.4, .35) * (np.abs(q[0]) > 18)
            d = c if d is None else np.minimum(d, c)
        return d + .1 * p.n2

    g.add(sled, lo, hi)
    g.add(block, lo, hi)
    g.add(god, lo, hi)
    g.add(rollers, (2, 2, -1), (48, 74, 22))

    def tow(p):                             # slack tow ropes, lying on the road ahead
        d = None
        for s in (-1, 1):
            a = frame_point(g, o, tip, (s * 13, -28.6, deck + .6))
            pts = [a, g.on_sand(25 + s * 12.5, 8.6, 3.4), g.on_sand(25 + s * 9, 5.2, .5), g.on_sand(25 + s * 3, 3.2, .4)]
            c = rope([p.X, p.Y, p.Z], pts, .8)
            d = c if d is None else np.minimum(d, c)
        return d + .05 * p.n2
    g.add(tow, (4, 1.6, -1), (46, 20, 25))


def frame_point(g, o, tip, v):
    """Where a point in tilted local coordinates sits on the filler."""
    a, b, c = np.radians([tip.get("yaw", 0) + g.turn, tip.get("pitch", 0), tip.get("roll", 0)])
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    Ry = np.array([[np.cos(c), 0, np.sin(c)], [0, 1, 0], [-np.sin(c), 0, np.cos(c)]])
    return tuple(np.asarray(o) + Rz @ Rx @ Ry @ np.asarray(v, float))


def kings_coffin(g):
    """The king travels in his coffin, propped up on a sledge so he can see the road."""
    o = g.on_sand(37.5, 27, .5)
    tip = dict(yaw=2, pitch=0, roll=1)
    deck = 6.0
    lo, hi = (14, 1, -1), (61, 49, 70)

    def sled(p):
        return sledge(p, frame(p, o, **tip), 14.5, -20, 20, deck)

    def rest(p):                             # stepped bier behind and under the coffin
        x, y, z = q = frame(p, o, **tip)
        d = rbox(q, (0, 5.5, deck + 5), (9.6, 11.5, 5.4), .4)
        d = np.minimum(d, rbox(q, (0, 11.2, deck + 11), (7.6, 5.8, 11.5), .4))
        d = d + carve(x, z, [(-6.2, deck + 5.6, 1), (0, deck + 5.6, 5), (6.2, deck + 5.6, 1)], y < -5)
        d = d + carve((y - 5.5) * np.sign(x), z, [(-7.5, deck + 5.6, 0), (-1.5, deck + 5.6, 3), (4.5, deck + 5.6, 2)], np.abs(x) > 8.6)
        return d + .1 * p.n2

    def case(p):
        q = frame(p, frame_point(p, o, tip, (0, .2, deck + 9.2)), yaw=2, pitch=-17, roll=1)
        s = 1.06
        return coffin_shape(p, [v / s for v in q], (0, 2)) * s

    g.add(sled, lo, hi)
    g.add(rest, lo, hi)
    g.add(case, lo, hi)

    def lashing(p):
        q = frame(p, o, **tip)
        d = None
        for s in (-1, 1):
            c = rope(q, [(s * 14, -9, deck + 1), (s * 9.9, -5.4, deck + 10.6), (s * 9.0, 1.5, deck + 11.2)], .8)
            d = c if d is None else np.minimum(d, c)
        return d
    g.add(lashing, lo, hi)
    if g.turn:
        g.turn = 0                           # the rest is placed by hand round the turned sledge
        sun_standard(g, 32.5, 7.5, 47, (0, 0, -2))
        sun_standard(g, 67.5, 42.5, 45, (0, 2, 3))
        jar(g, 8.5, 33, 12, "jackal")
        jar(g, 41.5, 67, 11.5, "round")
        jar(g, 31, 66, 9, "round", (0, 0, 6))
        chest(g, g.on_sand(10, 66, -1), 12, yaw=30)
        rubble(g, 66, 9, 1.6, 25, 14, 12)
        return
    sun_standard(g, 11.5, 35, 47, (0, 0, -2))
    sun_standard(g, 63.8, 35.5, 45, (0, 2, 3))
    jar(g, 9.5, 18.5, 12, "jackal")
    jar(g, 67.5, 20.5, 11.5, "round")
    jar(g, 65.6, 9, 9, "round", (0, 0, 6))
    chest(g, g.on_sand(10.5, 6.8, -1), 12, yaw=8)
    rubble(g, 57, 44, 1.6, 25, 14, 12)


def wheel(p, q, R, spokes=8):
    """Spoked cart wheel in the local y-z plane."""
    x, y, z = q
    r, th = np.hypot(y, z), np.arctan2(z, y)
    d = np.maximum(np.abs(r - R + 1.3) - 1.4, np.abs(x) - 1.5)
    k = (th / (2 * np.pi) * spokes + .5) % 1 - .5
    spoke = np.maximum(np.maximum(np.abs(k) * 2 * np.pi / spokes * r - .95, np.abs(x) - 1.0), r - R + 1)
    d = np.minimum(d, spoke)
    d = np.minimum(d, np.maximum(r - 3.0, np.abs(x) - 2.3))
    return d + .06 * p.n2


def cart(g):
    """Grave goods on a two-wheeled cart that has bogged down to its axle."""
    o = g.on_sand(38, 27, .3)
    tip = dict(yaw=-14, pitch=3, roll=-5)
    at = lambda *v: frame_point(g, o, tip, v)
    lo, hi = (8, 1, -1), (68, 49.5, 62)
    bed = 11.0

    def body(p):
        x, y, z = q = frame(p, o, **tip)
        d = rbox(q, (0, 0, bed / 2 - 3), (12.6, 15, bed / 2 + 3), .4)
        for i in range(6):
            d = np.minimum(d, plank(p, q, (-11 + 4.4 * i, 0, bed), (2.0, 16, 1.1), 1))
        m = [np.abs(x), y, z]
        for zc in (bed + 2.6, bed + 6.6):                       # side boards
            d = np.minimum(d, plank(p, m, (13.0, 0, zc), (1.2, 16, 1.85), 1))
            d = np.minimum(d, plank(p, q, (0, 15.2, zc), (13.4, 1.2, 1.85), 0))
        for yc in (-14, 0, 14):
            d = np.minimum(d, plank(p, m, (14.4, yc, bed + 2.5), (.9, 1.3, 7.6), 2))
        # shafts run down into the ground in front
        d = np.minimum(d, cap(m, (10, -13, bed - 1.6), (7.6, -27, -1.5), 1.7, 1.4))
        return d

    def wheels(p):
        x, y, z = frame(p, o, **tip)
        return wheel(p, [np.abs(x) - 17.4, y - 1, z - 10.4], 12.6)

    g.add(body, lo, hi)
    g.add(wheels, lo, hi)
    chest(g, at(0, 5.0, bed + .8), 19, yaw=76, pitch=0, roll=0)

    def guard(p):                            # small jackal riding on the big chest
        q = frame(p, at(0, 5.3, bed + 13.4), **tip)
        return np.minimum(small_jackal(p, [q[0], q[1], q[2] - 1.6], .43), rbox(q, (0, 0, -1.6), (4.6, 8.6, 3.4), .4))
    g.add(guard, lo, hi)
    for x, y, h, lid, t in ((-7.6, -10.4, 11.5, "round", (0, 0, 3)), (0.4, -10.8, 12.5, "round", (0, 0, 0)), (8.0, -10.2, 11, "round", (0, 0, -4))):
        a = at(x, y, bed + .6)
        jar(g, a[0], a[1], h, lid, t, base=a[2])
    if g.turn:
        g.turn = 0
        jar(g, 35, 13, 11, "open", (30, 58, 0), .5, None)
        chest(g, g.on_sand(10.5, 65.5, -1.2), 12, yaw=-20, roll=5)
        jar(g, 24, 68, 11.5, "round")
        jar(g, 8, 32, 10, "round")
        rubble(g, 68, 66, 1.8, 25, 14, 12)
        rubble(g, 67, 8, 1.6, -15, 16, 18)
        return
    # things that fell off
    jar(g, 9.0, 11.5, 11, "open", (30, 58, 0), .5, None)
    chest(g, g.on_sand(66, 11, -1.2), 12, yaw=-20, roll=5)

    def spare(p):                            # spare wheel leaning on the cart's tail
        q = frame(p, g.on_sand(66, 36, 7.0), yaw=8, roll=14)
        return wheel(p, q, 10.5)
    g.add(spare, (52, 22, -1), (74, 49, 40))
    jar(g, 8.5, 39, 11.5, "round")
    rubble(g, 21, 44.5, 1.6, 25, 14, 12)


def crossroads(g):
    """Crooked Empire signpost and a wayside shrine, with the sand already round them."""
    o = g.on_sand(35, 29, -5)
    tip = dict(yaw=0, pitch=2, roll=4)

    def post(p):
        x, y, z = q = frame(p, o, **tip)
        d = plank(p, q, (0, 0, 25), (1.7, 1.7, 25), 2)
        d = np.maximum(d, z + np.abs(x) * .9 + np.abs(y) * .9 - 50.5)
        d = np.minimum(d, rbox(q, (0, 0, 4), (3.6, 3.6, 5), .6))
        # pointed boards; the underside slopes back to the post so nothing hangs in the air
        for zc, side, yaw, n in ((43.5, 1, -10, 14.0), (36.5, -1, 14, 13.5), (30, 1, 28, 11.0)):
            k = frame(p, frame_point(p, o, tip, (0, 0, zc)), yaw, 2, 4 + 3 * side)
            u, v, w = k[0] * side, k[1] + 2.0, k[2]
            b = np.maximum(np.maximum(np.abs(w) - 2.5, -u - 3.4), np.abs(v) - 1.0)
            b = np.maximum(b, (u + np.abs(w) * 1.0 - n) * .71)
            brace = np.maximum(np.maximum((u + (-w - 2.4) * 1.05) * .69 - (n - 2.8) * .69, np.abs(v - .3) - .65), np.maximum(w, -u - 2))
            b = np.minimum(b, np.maximum(brace, -w - n))
            line = groove(np.abs(w) - .85, .4) * (u > 2.4) * (u < n - 4.5) * (np.sin(u * 2.3 + zc) > -.6) * (v < 0)
            b = b + .45 * line + .06 * p.n2
            d = np.minimum(d, b)
        return d

    def crow(p):
        q = frame(p, frame_point(p, o, tip, (0, 0, 49.2)), yaw=35)
        x, y, z = q
        d = ell(q, (0, .6, 2.4), (1.7, 2.9, 2.0))
        d = smin(d, ell(q, (0, -2.0, 4.6), (1.35, 1.5, 1.35)), .7)
        d = np.minimum(d, cap(q, (0, -2.9, 4.7), (0, -4.6, 4.5), .8, .35))
        d = smin(d, cap(q, (0, 2.4, 2.3), (0, 5.6, 2.9), 1.1, .7), .5)
        return np.minimum(d, cap(q, (0, 0, -1.5), (0, .3, 2), 1.6, 1.6))

    s = g.on_sand(14, 25, -4)

    def shrine(p):
        x, y, z = q = frame(p, s, yaw=-7, pitch=1, roll=-3)
        d = np.minimum(rbox(q, (0, 0, 4), (8.4, 7.4, 5), .5), rbox(q, (0, 0, 14), (6.6, 5.6, 20), .4))
        d = np.minimum(d, rbox(q, (0, 0, 16.4), (7.4, 6.4, 1.1), .3))
        gable = np.maximum((np.abs(x) + (z - 41.5)) * .71, np.maximum(np.abs(y) - 7.0, 29.6 + .9 * np.maximum(np.abs(y) - 5.6, np.abs(x) - 6.6) - z))
        gable = np.maximum(gable, np.abs(x) - 8.8)
        tiles = .5 * groove((np.abs(x) * .71 - z * .71) % 2.6 - 1.3, .45) * (z > 31)
        d = np.minimum(d, gable + tiles)
        niche = np.maximum(np.maximum(np.abs(x) - 4.0, (np.abs(x) + z - 31.8) * .71), np.maximum(18.4 - z, y + 1.4))
        d = np.maximum(d, -niche)
        for cx, h, r in ((-1.9, 3.6, 1.05), (.2, 5.8, 1.15), (2.2, 2.6, 1.0)):     # candles
            c = np.maximum(np.hypot(x - cx, y + 3.0) - r, np.abs(z - 18.4 - h / 2) - h / 2 - .4)
            d = np.minimum(d, np.minimum(c, ell(q, (cx, -3.0, 19.4 + h), (.55, .55, 1.1))))
        for i, zc in enumerate((10.6, 13.0)):
            d = d + .5 * groove(z - zc, .4) * (y < -5) * (np.abs(x) < 4.6 - i)
        for zc, k in ((9.5, 0), (22.5, 3.2), (27, 0)):                               # stone courses
            d = d + .4 * groove(z - zc, .35) * ((np.abs(x) > 6) | (y > 0))
        chip = ell(q, (8.5, -6.5, 34), (3.4, 4, 4)) + .4 * p.n2
        return smax(d + .1 * p.n2, -chip, .2)

    g.add(post, (12, 8, -1), (49.4, 46, 66))
    g.add(crow, (26, 18, 40), (48, 42, 70))
    g.add(shrine, (2, 12, -1), (27, 40, 50))
    chest(g, g.on_sand(38, 11.5, -1.2), 11, yaw=24, roll=-4)
    rubble(g, 24, 11, 1.8, 25, 14, 12)
    rubble(g, 44, 40, 2.0, -20, 12, 20)


def well(g):
    """Village well. The water has turned to sand and is spilling over the rim."""
    cx, cy = 25, 28
    o = g.on_sand(cx, cy, -5)
    rim = 18.5

    def ring(p):
        x, y, z = q = frame(p, o)
        r, th = np.hypot(x, y), np.arctan2(y, x)
        d = np.maximum(r - 14.6, np.abs(z - rim / 2) - rim / 2)
        d = np.minimum(d, np.maximum(r - 15.5, np.abs(z - rim + .6) - 1.5))
        course = np.floor(z / 4.3)
        d = d + .6 * groove(z % 4.3 - 2.15, .45) * (z < rim - 2.4)
        d = d + .6 * groove(((th / (2 * np.pi) * 14 + .5 * (course % 2)) % 1 - .5) * 6.4, .45) * (z < rim - 2.4)
        d = d + .5 * groove(((th / (2 * np.pi) * 11) % 1 - .5) * 8.2, .45) * (z >= rim - 2.4)
        d = np.maximum(d, -np.maximum(r - 10.8, rim - 6 - z))
        gap = ell(q, (3.5, -14, rim + 1), (6.0, 6.0, 4.6)) + .5 * p.n2               # broken lip in front
        return smax(d + .13 * p.n2, -gap, .2)

    def fill(p):                                # heaped sand inside, running out through the gap
        x, y, z = q = frame(p, o)
        d = np.maximum(np.hypot(x, y) - 11.6, z - rim - 1.4 + .012 * (x * x + y * y) - .25 * np.sin(y * 1.7 + .4 * np.sin(x * .6)))
        d = smin(d, cap(q, (3.4, -8, rim - 2.8), (4.6, -18, 3.0), 4.0, 6.0), 1.5)
        return (d + .22 * np.sin(z * 1.7 + x * .3) * (y < -12)) * .85

    def beams(p):
        x, y, z = q = frame(p, o, roll=1.5)
        a = np.abs(x)
        m = [a, y, z]
        d = plank(p, m, (13.0, 0, 22.5), (1.7, 1.8, 22.5), 2)
        d = np.minimum(d, plank(p, q, (0, 0, 43.4), (17.0, 1.9, 1.9), 0))
        brace = np.maximum(np.abs((a - 11.5) + (z - 33) - 0) * .71 - 1.6, np.abs(y) - 1.5)
        brace = np.maximum(brace, np.maximum(a - 13, np.maximum(-a + 2.2, z - 42.8)))
        d = np.minimum(d, brace)
        d = np.minimum(d, cap(m, (14.4, 0, 38.8), (16.2, 0, 42.3), 1.4, 1.6))              # beam ends
        web = np.maximum(np.maximum((a + z - 42.5) * -.71, np.abs(y) - .8), np.maximum(z - 42.8, a - 13))
        return np.minimum(d, web)

    def bucket(p):
        x, y, z = q = [v / .78 for v in frame(p, g.on_sand(bx, by, -.8), yaw=20, pitch=0, roll=-9)]
        r, th = np.hypot(x, y), np.arctan2(y, x)
        R = 3.9 + .11 * z
        d = np.maximum(r - R, np.abs(z - 4.8) - 4.8) + .3 * groove(((th / (2 * np.pi) * 12) % 1 - .5) * 2.2, .35)
        for zc in (2.6, 7.4):
            d = np.minimum(d, np.maximum(r - R - .4, np.abs(z - zc) - .6))
        return (np.maximum(d, -np.maximum(r - R + 1.3, 5.5 - z)) + .05 * p.n2) * .78

    def coil(p):
        q = frame(p, g.on_sand(kx, ky, .6))
        r = np.hypot(q[0], q[1])
        return np.minimum(np.hypot(r - 4.0, q[2]) - 1.2, np.hypot(np.hypot(q[0] - .5, q[1]) - 3.4, q[2] - 1.7) - 1.1) + .25 * np.abs(np.sin(np.arctan2(q[1], q[0]) * 9 + r))

    g.add(ring, (7, 10, -1), (43, 46, 40))
    g.add(fill, (12, 3, -1), (40, 42, 40))
    g.add(beams, (4, 22, -1), (46, 34, 64))
    bx, by, kx, ky = 41.5, 12, 8.5, 11
    if g.turn:
        g.turn, bx, by, kx, ky = 0, 42.0, 9.0, 42.5, 42.5
    g.add(bucket, (bx - 8.5, by - 8.5, -1), (bx + 7.5, by + 8.5, 26))
    g.add(coil, (kx - 7, ky - 7, -1), (kx + 7, ky + 7, 16))
    rubble(g, 7.5, 41, 1.9, 25, 14, 12)
    rubble(g, 20, 6.5, 1.5, -20, 12, 20)


def timber_wall(p, q, half, top, posts, rails, braces, door=None, window=None):
    """Timber frame and plaster on a stone footing. Runs along local x, outside face towards -y."""
    x, y, z = q
    sill = 8.5
    edge = z - top(x) - .6 * p.n2
    wall = np.maximum(np.maximum(np.abs(x) - half, np.abs(y) - 1.9), edge * .8)
    foot = np.maximum(np.maximum(np.abs(x) - half - .8, np.abs(y) - 3.2), z - sill)
    course = np.floor(z / 4.2)
    foot = foot + .55 * groove(z % 4.2 - 2.1, .42) + .55 * groove((x + 3.3 * (course % 2)) % 7.6 - 3.8, .42)
    d = np.minimum(wall + .14 * p.n1 + .12 * p.n2, foot + .1 * p.n2)
    t = plank(p, q, (0, 0, sill + 1.4), (half, 2.9, 1.7), 0)
    for cx in posts:
        t = np.minimum(t, plank(p, q, (cx, 0, 31), (1.8, 2.9, 31), 2))
    for x0, x1, zc in rails:
        t = np.minimum(t, plank(p, q, ((x0 + x1) / 2, 0, zc), ((x1 - x0) / 2, 2.8, 1.5), 0))
    for x0, z0, x1, z1 in braces:
        n = np.hypot(x1 - x0, z1 - z0)
        off = ((x - x0) * (z1 - z0) - (z - z0) * (x1 - x0)) / n
        run = ((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / n
        t = np.minimum(t, np.maximum(np.maximum(np.abs(off) - 1.35, np.abs(y) - 2.7), np.abs(run - n / 2) - n / 2))
    d = np.minimum(d, np.maximum(t, (edge - 1.6) * .8))
    if door is not None:                    # corner braces hold up the lintel
        a = np.abs(x - door)
        hole = np.maximum(np.maximum(a - 7.2, (a + z - 45.5) * .71), np.maximum(z - 42.5, 1.5 - z))
        d = np.maximum(d, -np.maximum(hole, np.abs(y) - 9))
    if window is not None:
        a = np.abs(x - window)
        hole = np.maximum(np.maximum(a - 4.6, (a + z - 26.8) * .71), 13.6 - z)
        bars = np.maximum(np.minimum(a, np.abs(z - 18.4)) - .75, np.abs(y) - .9)
        d = np.maximum(d, -np.maximum(np.maximum(hole, np.abs(y) - 9), -bars))
        shutter = plank(p, q, (window - 7.0, -3.0, 19.6), (2.2, .9, 6.0), 2)
        d = np.minimum(d, np.maximum(shutter, 13.6 + (-y - 2.6) - z))
    return d


def cottage(g):
    """Corner of a burnt-out Empire cottage, both walls at 45 degrees, pointing at the front."""
    half, k = 23.4, np.sqrt(.5)
    ax, ay = 37.5, 19.3                                      # where the walls meet
    base = g.on_sand(ax, 36, 0)[2] - 5.0
    left, right = (ax - half * k, ay + half * k, base), (ax + half * k, ay + half * k, base)

    def eaves(p):                                           # long wall with the door
        q = frame(p, left, yaw=-45)
        top = lambda x: 46.6 - 9 * np.clip((-x - 8) / 14, 0, 1) + .9 * np.sin(x * .9) * (x < -6)
        return timber_wall(p, q, half, top, (-21.6, -5.4, 12.6, 21.8), ((-22, -5, 27.5), (12, 22, 27.5), (-22, 22, 44.0)),
                           ((-20.5, 11, -7, 26), (-20, 42, -7, 29), (14, 26, 20.5, 11)), door=3.6)

    def gable(p):                                           # end wall with the peak of the roof
        q = frame(p, right, yaw=45)
        top = lambda x: np.minimum(62 - .95 * np.abs(x), 45 + 40 * np.clip((13 - x) / 10, 0, 1)) - 15 * np.clip((x - 13) / 9, 0, 1) + .8 * np.sin(x * 1.1)
        return timber_wall(p, q, half, top, (-21.8, -7.5, 7.5, 21.6), ((-22, 22, 27.5), (-22, 22, 44.0)),
                           ((-20.5, 26, -9, 11), (-6, 29, 6, 42.5), (9, 11, 20, 26), (-20, 46, -4, 60)), window=0)

    c = g.on_sand(55.5, 62, -4)

    def chimney(p):
        x, y, z = q = frame(p, c, yaw=45, roll=-1.5)
        w = np.interp(z, [0, 24, 31, 72], [8.4, 8.0, 5.4, 5.0])
        t = np.interp(z, [0, 24, 31, 72], [6.6, 6.2, 5.0, 4.7])
        d = np.maximum(np.maximum(np.abs(x) - w, np.abs(y) - t), z - 64 + .4 * x + .9 * p.n2) * .92
        course = np.floor(z / 4.4)
        d = d + .6 * groove(z % 4.4 - 2.2, .45)
        d = d + .6 * groove((x + 2.6 * (course % 2)) % 6.2 - 3.1, .45) * (np.abs(y) > t - 1.2)
        d = d + .6 * groove((y + 2.6 * (course % 2)) % 6.2 - 3.1, .45) * (np.abs(x) > w - 1.2)
        d = np.maximum(d, -np.maximum(np.maximum(np.abs(x) - w + 2.2, np.abs(y) - t + 2.2), 46 - z))
        hearth = np.maximum(np.maximum(np.abs(x + 0) - 4.4, (np.abs(x) + z - 17.5) * .71), np.maximum(z - 15, -y))
        return np.maximum(d, -np.maximum(hearth, y - 9)) + .16 * p.n2

    def rafters(p):                                         # fallen roof timbers leaning on the walls
        d = None
        for a, b in (((31, 66, 2), (19, 40.5, 33)), ((43, 52, 2), (30, 29.5, 38)), ((22, 70, 2), (11, 49, 27)), ((35, 58, 2), (54, 38.5, 40))):
            s = cap([p.X, p.Y, p.Z], a, b, 1.9)
            d = s if d is None else np.minimum(d, s)
        return d + .3 * np.abs(np.sin(p.X * 1.9 + p.Z * .3)) + .1 * p.n2

    def barrel(p):
        x, y, z = q = [v / .85 for v in frame(p, g.on_sand(67.5, 31.5, -1.3), roll=3)]
        r, th = np.hypot(x, y), np.arctan2(y, x)
        R = 6.3 - .035 * (z - 8.5) ** 2 * .6
        d = np.maximum(r - R, np.abs(z - 8.5) - 8.5) + .35 * groove(((th / (2 * np.pi) * 14) % 1 - .5) * 2.8, .35)
        for zc in (3.2, 13.8):
            d = np.minimum(d, np.maximum(r - R - .35, np.abs(z - zc) - .9))
        return (np.maximum(d, -np.maximum(r - R + 1.5, 15.6 - z)) + .06 * p.n2) * .85

    def beam(p):
        return plank(p, frame(p, g.on_sand(37.5, 7.0, .7), yaw=14, roll=-4), (0, 0, 0), (9.5, 1.8, 1.8), 0)

    g.add(eaves, (1, 12, -1), (46, 60, 70))
    g.add(gable, (29, 12, -1), (74, 60, 74))
    g.add(chimney, (41, 47, -1), (70, 74, 76))
    g.add(rafters, (6, 26, -1), (60, 73, 50))
    g.add(barrel, (59, 23, -1), (74, 40, 26))
    g.add(beam, (26, 2, -1), (49, 13, 20))
    jar(g, 7.5, 67, 9.5, "open", (0, 0, 8))
    for a in [(20, 29.5, 1.5, 30, 14, 10), (68, 68, 2.2, -15, 12, 18), (14, 58, 2.0, 40, 15, 12), (30, 13, 1.3, 10, 16, 12)]:
        rubble(g, *a)


# Every filler starts at rank 3, so the front two ranks are always models.
# name: (file name, files, ranks, first file, first rank, height, sculpt, drifts)
# each drift is (x, y, width x, width y, height) of sand banked against the stone
# squares inside a 3 x 3 block that stay open for models
FRONT, STEP = ((0, 0), (2, 0)), ((0, 0), (2, 2))
WELL_SAND = [(29, 9.5, 8, 6, 3.0), (25, 43, 16, 6, 2.5), (9, 30, 5, 10, 1.5)]
MARCH = ("hauled", "kings_coffin", "cart", "crossroads", "well", "well_right", "cottage", "kings_coffin_45", "cart_45",
         "hauled_45", "well_turned", "crossroads_turned")   # these stand beside the dirt track
SCARAB_SAND = [(25, 40, 20, 9, 4.0), (8, 20, 7, 14, 2.5), (25, 5, 14, 4, -.5)]
FILLERS = {
    "king": ("filler_75x50_fallen_king", 3, 2, 2, 3, 65.0, king,
             [(27, 33, 21, 13, 5.5), (60, 38, 13, 9, 5.0), (52, 14, 12, 7, 2.2), (27, 9, 10, 4.5, -1.5)]),
    "scarab": ("filler_50x50_scarab", 2, 2, 3, 3, 62.0, scarab, SCARAB_SAND),
    # the same altar cut for files 6-7, to go beside another filler in a unit 8 wide
    "scarab_right": ("filler_50x50_scarab_files_6-7", 2, 2, 6, 3, 62.0, scarab, SCARAB_SAND),
    "jackal": ("filler_50x50_jackal", 2, 2, 3, 3, 68.0, jackal,
               [(25, 46, 20, 5, 3.0), (6, 24, 6, 14, 2.0), (45, 30, 6, 10, 1.5)]),
    "columns": ("filler_100x50_columns", 4, 2, 2, 3, 84.0, columns,
                [(16, 36, 13, 9, 3.0), (48, 37, 16, 8, 3.5), (84, 36, 12, 9, 4.0), (62, 13, 16, 7, 1.8)]),
    "coffins": ("filler_75x50_coffins", 3, 2, 2, 3, 62.0, coffins,
                [(32, 42, 28, 6, 3.0), (30, 15, 14, 6, 1.5), (8, 42, 7, 6, 1.5)]),
    "grave": ("filler_50x50_grave", 2, 2, 3, 3, 62.0, grave,
              [(25, 44, 18, 5, 3.0), (42, 32, 7, 10, 1.5), (7, 26, 6, 9, 1.5)]),
    "beast": ("filler_100x50_beast", 4, 2, 2, 3, 54.0, beast,
              [(60, 28, 22, 8, 2.0), (90, 28, 8, 10, 3.0), (15, 33, 12, 8, 2.5)]),
    "throne": ("filler_100x75_throne_room", 4, 3, 3, 3, 72.0, throne,
               [(50, 58, 30, 5, 2.0), (90, 60, 7, 10, 4.0), (10, 58, 8, 9, 3.0)]),
    # Empire dirt track from here down
    "hauled": ("march_50x75_hauled_jackal", 2, 3, 3, 3, 74.0, hauled, []),
    "kings_coffin": ("march_75x50_kings_coffin", 3, 2, 2, 3, 72.0, kings_coffin,
                     [(37, 44, 18, 6, 1.5)]),
    "cart": ("march_75x50_treasure_cart", 3, 2, 2, 3, 66.0, cart,
             [(36, 42, 18, 7, 1.5), (18, 24, 7, 10, 1.2), (57, 24, 6, 9, 1.2)]),
    "crossroads": ("march_50x50_crossroads", 2, 2, 3, 3, 72.0, crossroads,
                   [(16, 35, 13, 7, 3.0), (36, 33, 8, 7, 2.5)]),
    "well": ("march_50x50_well", 2, 2, 3, 3, 66.0, well, WELL_SAND),
    # the same well cut for files 6-7, to go beside another filler in a unit 8 wide
    "well_right": ("march_50x50_well_files_6-7", 2, 2, 6, 3, 66.0, well, WELL_SAND),
    "cottage": ("march_75x75_cottage", 3, 3, 2, 3, 78.0, cottage,
                [(21, 34, 8, 8, 4.0), (37, 46, 16, 14, 4.5), (62, 50, 9, 8, 2.5)], dict(free=FRONT)),
    # the same pieces turned
    "kings_coffin_45": ("march_75x75_kings_coffin_45", 3, 3, 2, 3, 72.0, kings_coffin,
                        [(37, 44, 14, 6, 1.5)], dict(free=STEP, turn=43, centre=(37.5, 25.0))),
    "cart_45": ("march_75x75_treasure_cart_45", 3, 3, 2, 3, 66.0, cart,
                [(36, 40, 14, 6, 1.5)], dict(free=((0, 0),), turn=59, centre=(36.5, 19.5))),
    "hauled_45": ("march_75x75_hauled_jackal_45", 3, 3, 2, 3, 74.0, hauled, [],
                  dict(free=STEP, turn=48, centre=(25, 38.5))),
    "well_turned": ("march_50x50_well_turned", 2, 2, 3, 3, 66.0, well, WELL_SAND, dict(turn=-42, centre=(25, 28))),
    "crossroads_turned": ("march_50x50_crossroads_turned", 2, 2, 3, 3, 72.0, crossroads,
                          [(16, 35, 13, 7, 3.0), (36, 33, 8, 7, 2.5)], dict(turn=-32, centre=(26, 25))),
    "jackal_turned": ("filler_50x50_jackal_turned", 2, 2, 3, 3, 68.0, jackal,
                      [(25, 46, 20, 5, 2.0), (45, 30, 6, 10, 1.5)], dict(turn=-16, centre=(25, 24.8))),
    "grave_turned": ("filler_50x50_grave_turned", 2, 2, 3, 3, 62.0, grave,
                     [(25, 44, 18, 5, 3.0)], dict(turn=20, centre=(25, 27))),
}


def style_of(name):
    return "track" if name in MARCH else "mixed"


def build(name):
    fn, files, ranks, file0, rank0, height, sculpt, drift, *more = FILLERS[name]
    g = Grid(files, ranks, file0, rank0, height, drift, style_of(name), **(more[0] if more else {}))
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
