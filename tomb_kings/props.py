"""Pieces used by more than one filler."""
import numpy as np
from sculpt import smin, smax, frame, ell, cap, rbox, groove, carve


def royal_head(g, p, broken=True, flare=.36, drop=30):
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
    half = 13.0 + np.clip(6 - z, 0, 40) * flare                     # flare
    wing = smax(smax(a - half, np.abs(y - 2.2) - (5.4 + np.clip(6 - z, 0, 22) * .10), 2.5),
                smax(z - 9.5 - (13 - a) * 0.4, -z - drop, 1.5), 2.5)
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


def rubble(g, x, y, h, yaw, pitch, roll):
    g.add(lambda p: rbox(frame(p, g.on_sand(x, y), yaw, pitch, roll), (0, 0, 0), (h * 1.25, h, h * .85), .35) + .22 * p.n2,
          (x - 2 * h - 2, y - 2 * h - 2, -1), (x + 2 * h + 2, y + 2 * h + 2, 25))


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


def coffin_shape(p, q, signs, upright=False):
    """Mummy case, z from the feet (0) to the crown (37), face towards -y. An upright one gets a plainer, larger face."""
    x, y, z = q
    w = np.interp(z, [0, 3, 6, 14, 20, 26, 29, 31, 33, 35.5, 37], [6.2, 6.0, 5.0, 6.0, 6.8, 8.0, 7.4, 5.6, 5.4, 4.6, 3.0])
    t = np.interp(z, [0, 3, 6, 20, 27, 31, 35.5, 37], [6.0, 5.4, 4.2, 4.6, 4.8, 4.4, 4.0, 2.6])
    d = (np.sqrt((np.abs(x) / w) ** 2.4 + (np.abs(y) / t) ** 2.4) ** (1 / 1.2) - 1) * 3.6
    d = np.maximum(d, np.maximum(-z, z - 37))
    a, front = np.abs(x), y < 0
    m = [a, y, z]
    d = d + .6 * groove(np.abs(y) - .2, .4) * (z > 1)                   # the lid seam
    # headcloth pleats and face
    if upright:
        cloth = front * (z > 23.5) * (z < 37) * (a > 3.7)
        d = d + .5 * cloth * groove((z + .5 * a) % 2.5 - 1.25, .5)
        face = ell(q, (0, -3.9, 31.6), (3.7, 2.3, 4.2))
        face = np.minimum(face, cap(q, (0, -6.0, 32.4), (0, -6.6, 30.6), .6, .85))
        eye = ell(m, (1.75, -5.6, 32.9), (1.15, .9, .6))
        face = np.minimum(face + .5 * np.clip(1 - np.abs(eye - .3) / .35, 0, 1) * front, eye)
        face = face + .5 * groove(z - 29.1, .35) * (a < 1.3) * (y < -4)
        d = np.minimum(d, face)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(z - 35.4) - .8, a - 4.2), np.abs(y + 2.6) - 2.3))    # brow band
        d = np.minimum(d, cap(q, (0, -5.2, 27.6), (0, -5.6, 25.0), .8, 1.1))
        # headcloth ends hang down either side of the beard, over a wide collar
        flap = rbox(m, (4.5, -3.2, 24.0), (1.6, 2.5, 4.6), .5)
        d = np.minimum(d, np.maximum(flap, (-z + 19.4 - y - 3.6) * .7) + .45 * groove(z % 2.2 - 1.1, .45) * front)
        r = np.hypot(x, z - 25.5)
        d = np.minimum(d, d - .5 * (r < 9.6) * front * (z < 25)) + .5 * groove(r - 8.0, .4) * front * (a < 2.7) * (z < 24)
        d = d + .55 * groove(z - 6.0, .45) * front
        return d + carve(x, (z - 11.0) * .75, [(0, 0, signs[0])], y < -2, .7)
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
