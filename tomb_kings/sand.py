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


# Ripple patterns. All sit on the same dunes, so bases with the same number swap freely.
STYLES = ("mixed", "straight", "crescent", "smooth", "wide")


def _straight(u, v):
    k = round(D / 3.6)
    p = k * v - 5 * u + 2.6 * np.sin(2 * u + v) + 1.9 * np.sin(3 * u - 2 * v + 1) \
        + 1.3 * np.sin(5 * u + 3 * v + 2) + 0.8 * np.sin(9 * u - 4 * v)
    fade = 0.72 + 0.28 * np.sin(3 * u + 2 * v + 0.7) * np.sin(2 * u - 3 * v)
    return RIPPLE / 2 * np.sin(p + 0.35 * np.sin(p)) * fade


def _crescent(u, v):
    """Curved crests that bow out, pinch and start again."""
    k = 2 * round(D / 4.8 / 2)
    p = k * v + 4 * u + 1.6 * np.sin(2 * u + v + .4) + 1.1 * np.sin(3 * u - 2 * v)
    q = round(W / 17) * u + 1.3 * np.sin(2 * u - 3 * v + 1) + .9 * np.sin(u + 4 * v)
    cell = np.cos(p / 2) * np.cos(q) + .35 * np.sin(p / 2 + 1) * np.cos(2 * q + 1 + v)
    p = p + 1.75 * cell
    s = np.sin(p + .5 * np.sin(p))
    return RIPPLE * .62 * s * (.72 + .28 * np.cos(q + p / 2))


def _smooth(u, v):
    """Wind-swept sand: soft swells, with fine ripples only in patches."""
    p = round(D / 15) * v + 5 * u + 1.6 * np.sin(2 * u - v + 1) + 1.0 * np.sin(4 * u + 2 * v)
    swell = np.sin(p + .5 * np.sin(p)) * (.75 + .25 * np.sin(3 * u - 2 * v))
    q = round(D / 3.0) * v + 7 * u + 2.4 * np.sin(2 * u + v + 3) + 1.5 * np.sin(4 * u - 3 * v)
    patch = np.clip((np.sin(2 * u + v + 1) + .7 * np.sin(u - 2 * v) + .4 * np.sin(4 * u + 3 * v) + .5) / 1.9, 0, 1)
    patch = patch * patch * (3 - 2 * patch)
    return RIPPLE * .50 * swell + RIPPLE * .34 * patch * np.sin(q + .3 * np.sin(q))


def _wide(u, v):
    """Broad, deep waves that split and join."""
    p = round(D / 7.4) * v + 3 * u + 1.5 * np.sin(2 * u + v + 1) + 1.1 * np.sin(3 * u - v) + .7 * np.sin(5 * u + 2 * v)
    fork = .5 * np.sin(p / 1 + 3 * np.sin(3 * u + 1) + 1) * (.5 + .5 * np.sin(2 * u - v + 2))
    s = np.sin(p + .55 * np.sin(p)) + .35 * fork
    return RIPPLE * .72 * s + RIPPLE * .10 * np.sin(round(D / 2.6) * v + 6 * u + 2 * np.sin(3 * u + v))


def ripple(x, y, style="mixed"):
    u, v = x / W * T, y / D * T
    one = {"straight": _straight, "crescent": _crescent, "smooth": _smooth, "wide": _wide}
    if style != "mixed":
        return one[style](u, v)
    # patches of each, a few bases across, melting into one another
    w = [np.exp(4.0 * s) for s in (
        np.sin(u + v + .3) + .5 * np.sin(2 * u - v),
        np.sin(u - v + 2.2) + .5 * np.sin(2 * v + u + 1),
        np.sin(2 * u + v + 4.0) + .5 * np.sin(u - 2 * v),
        np.sin(v - 2 * u + 5.4) + .5 * np.sin(u + 2 * v + 3))]
    return sum(k * f(u, v) for k, f in zip(w, one.values())) / sum(w)


def sand_height(x, y, style="mixed", pads=True):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    h, r = dune(x, y), ripple(x, y, style)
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
