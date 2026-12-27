"""The shared dune field. Everything in the set is cut from sand_height(x, y).

x runs along the frontage, y runs from the front rank (0) to the back. The
field wraps in both directions, so a second set continues the first.
"""
import numpy as np

BASE = 25.0        # mm, base size. 20.0 for old-edition squares
FILES, RANKS = 6, 5
W, D = BASE * FILES, BASE * RANKS
FLOOR = 2.5        # thinnest sand
DUNE = 5.0         # trough to crest
RIPPLE = 0.60      # wind ripple, peak to trough
MAX_TILT = 9.0     # degrees; steeper standing spots are eased back to this

T = 2 * np.pi


def _dune(x, y):
    u, v = x / W * T, y / D * T
    # crests run mostly along the frontage, meandering, two to a unit depth
    p = 2 * v + u + 0.70 * np.sin(u + 0.6) + 0.30 * np.sin(2 * u - v + 2.0)
    # skewed wave: long windward slope, short lee slope, crisp crest
    s = np.sin(p + 0.55 * np.sin(p))
    s = s + 0.16 * s * np.abs(s)
    size = 0.82 + 0.18 * np.sin(u - v + 0.5)
    return s * size + 0.14 * np.sin(u + 2.2)


_g = _dune(*np.meshgrid(np.linspace(0, W, 400), np.linspace(0, D, 400)))
_LO, _HI = _g.min(), _g.max()


def dune(x, y):
    return FLOOR + RIPPLE / 2 + DUNE * (_dune(x, y) - _LO) / (_HI - _LO)


def ripple(x, y):
    u, v = x / W * T, y / D * T
    k = round(D / 3.6)
    p = k * v - 5 * u + 2.6 * np.sin(2 * u + v) + 1.9 * np.sin(3 * u - 2 * v + 1) \
        + 1.3 * np.sin(5 * u + 3 * v + 2) + 0.8 * np.sin(9 * u - 4 * v)
    fade = 0.72 + 0.28 * np.sin(3 * u + 2 * v + 0.7) * np.sin(2 * u - 3 * v)
    return RIPPLE / 2 * np.sin(p + 0.35 * np.sin(p)) * fade


def sand_height(x, y, pads=True):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    h, r = dune(x, y), ripple(x, y)
    if pads:
        cx = (np.floor(x / BASE) + .5) * BASE
        cy = (np.floor(y / BASE) + .5) * BASE
        d = np.hypot(x - cx, y - cy) / (BASE / 2)
        t = np.clip((0.96 - d) / 0.60, 0, 1)
        t = t * t * (3 - 2 * t)
        e = 4.0
        slope = np.hypot(dune(cx + e, cy) - dune(cx - e, cy),
                         dune(cx, cy + e) - dune(cx, cy - e)) / (2 * e)
        ease = np.clip(1 - np.tan(np.radians(MAX_TILT)) / slope, 0.15, 1)
        h = h + ease * t * (dune(cx, cy) - h)
        r = r * (1 - 0.7 * t)
    return h + r
