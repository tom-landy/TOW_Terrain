"""The shared dune field. Everything in the set is cut from sand_height(x, y).

x runs along the frontage, y runs from the front rank (0) to the back. The
field wraps in both directions, so a second set continues the first.
"""
import numpy as np
from scipy.spatial import cKDTree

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
DESERT = ("mixed", "straight", "crescent", "smooth", "wide")
# Empire ground with the desert blowing in from the back ranks. Same dunes again.
EMPIRE = ("track", "field", "street")
STYLES = DESERT + EMPIRE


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


def _stones(nx, ny, jitter, seed):
    """Staggered, jittered points that repeat with the field, with a random number each."""
    rng = np.random.default_rng(seed)
    i, j = np.meshgrid(np.arange(nx), np.arange(ny))
    px = (i + .5 * (j % 2) + rng.uniform(-jitter, jitter, i.shape)) * W / nx
    py = (j + .5 + rng.uniform(-jitter, jitter, i.shape)) * D / ny
    p, r = np.c_[px.ravel(), py.ravel()], rng.random(i.size)
    shifts = [(a * W, b * D) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    return cKDTree(np.concatenate([p + s for s in shifts])), np.tile(r, 9)


_CLODS = _stones(46, 38, .42, 9)
_TUFTS = _stones(50, 42, .42, 21)
_SETTS = np.random.default_rng(4).random((36, 40, 2))     # 3.7 x 3.5 mm, about 20 cm in real life


def _cells(which, x, y):
    tree, rand = which
    d, k = tree.query(np.c_[np.ravel(x % W), np.ravel(y % D)], k=2)
    return d[:, 0].reshape(x.shape), (d[:, 1] - d[:, 0]).reshape(x.shape), rand[k[:, 0]].reshape(x.shape)


def _street(x, y):
    """Town street: worn cobbles in rows, with cart ruts and a few stones missing."""
    u, v = x / W * T, y / D * T
    ny, nx, _ = _SETTS.shape
    q = y / D * ny + .30 * np.sin(3 * u + v) + .10 * np.sin(11 * u - 2 * v) + .04 * np.sin(26 * u + 9 * v)
    j = np.floor(q)
    row = j.astype(int) % ny
    p = x / W * nx + .5 * (row % 2) + .3 * _SETTS[row, 0, 1] + .13 * np.sin(9 * v + 3 * u) + .04 * np.sin(31 * v - 7 * u)
    i = np.floor(p)
    r = _SETTS[row, i.astype(int) % nx, 0]
    ex, ey = (.5 - np.abs(p - i - .5)) * W / nx, (.5 - np.abs(q - j - .5)) * D / ny
    e = 1.2 - np.hypot(np.clip(1.2 - ex, 0, None), np.clip(1.2 - ey, 0, None))     # rounded corners
    s = np.clip(e / 1.0, 0, 1)
    top = s * s * (3 - 2 * s) * (.66 + .26 * (r - .5))
    top = np.where(r < .04, .2 * top, top)
    rut = np.abs((x - 20 + 2.2 * np.sin(v) + 1.2 * np.sin(2 * v + u)) % 37.5 - 18.75)
    return top + .06 - .55 * np.exp(-(rut / 2.4) ** 2)


def _verge(x, y):
    """1 on the grass beside the dirt track, 0 on the track itself, and the distance from its middle."""
    u, v = x / W * T, y / D * T
    mid = y - 26 - 3.0 * np.sin(u + 1) - 1.4 * np.sin(3 * u)
    m = np.clip((np.abs(mid) - 20.5 + 1.8 * np.sin(5 * u + 2 * v) + 1.1 * np.sin(11 * u - 3 * v)) / 3 + .5, 0, 1)
    return m * m * (3 - 2 * m), mid


def _track(x, y):
    """Dirt track crossing in front of the unit: two wheel ruts, stones, and rough grass on both sides."""
    u, v = x / W * T, y / D * T
    m, mid = _verge(x, y)
    d, e, r = _cells(_TUFTS, x, y)
    # star-shaped tufts with blades, big enough for a 0.4 mm nozzle
    tree = _TUFTS[0]
    k = tree.query(np.c_[np.ravel(x % W), np.ravel(y % D)])[1]
    th = np.arctan2(np.ravel(y % D) - tree.data[k, 1], np.ravel(x % W) - tree.data[k, 0]).reshape(x.shape)
    blades = .5 + .5 * np.cos(5 * th + r * 40)
    tuft = np.clip(1.08 - d / (1.35 + 1.25 * blades), 0, 1) * (.55 + .75 * r)
    lumps = .13 * np.sin(9 * u + 2 * v) * np.sin(7 * v - 3 * u) + .09 * np.sin(17 * u - 5 * v + 1) * np.sin(13 * v + 2)
    dirt = lumps - .22
    for side, w in ((-1, 0), (1, 1.3)):
        rut = np.abs(mid - side * 13 - .9 * np.sin(4 * u + w))
        dirt = dirt - .62 * np.exp(-(rut / 1.7) ** 4) + .26 * np.exp(-((rut - 2.9) / 1.0) ** 2)
        old = np.abs(mid - side * 9.5 - 2.2 * np.sin(2 * u + 2 + w))         # older, half filled ruts
        dirt = dirt - .24 * np.exp(-(old / 1.3) ** 2)
    c, ce, cr = _cells(_CLODS, x, y)
    dirt = dirt + np.where(cr < .10, .62 * np.sqrt(np.clip(1 - (c / (.9 + 5 * cr)) ** 2, 0, 1)), 0)    # stones
    dirt = dirt + .34 * tuft * np.exp(-(mid / 3.0) ** 4)                      # grass down the middle
    return dirt * (1 - m) + (.02 + 1.0 * tuft) * m


def turf(x, y, style):
    """How grassy the ground is, for colouring."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    if style != "track":
        return np.zeros(x.shape)
    m, mid = _verge(x, y)
    return np.maximum(m, .6 * np.exp(-(mid / 3.0) ** 4))


def _field(x, y):
    """Ploughed furrows running with the march, broken into clods."""
    u, v = x / W * T, y / D * T
    p = 17 * u + .9 * np.sin(v + u) + .45 * np.sin(3 * v - 2 * u)
    p = p + .3 * np.sin(23 * v + 5 * u)
    d, e, r = _cells(_CLODS, x, y)
    clod = np.clip(e / 2.2, 0, 1) * (.08 + .42 * r ** 2)
    return .34 + .74 * np.sin(p + .35 * np.sin(p)) + clod


def relief(x, y, style="mixed", drift=0.0, flat=0.0):
    """Texture on top of the dunes, and how much of it is bare ground (0 sand, 1 ground)."""
    x, y, drift = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(drift, float))
    if style in DESERT:
        return ripple(x, y + drift * .8, style) * (1 - .7 * flat) + drift, np.zeros(x.shape)
    u, v = x / W * T, y / D * T
    wander = 13 * np.sin(2 * u + v + 1) + 8 * np.sin(3 * u - 2 * v) + 5 * np.sin(7 * u + 2 * v + 2)
    b = np.clip((y + wander - 12) / 84, 0, 1)
    b = b * b * (3 - 2 * b)                     # 0 at the front rank, 1 at the back
    ground = {"track": _track, "field": _field, "street": _street}[style](x, y) * (1 - .45 * flat) - {"track": 1.6, "field": 2.0, "street": 1.45}[style] * b
    sand = ripple(x, y + drift * .8, "mixed") * (1 - .7 * flat) - 1.5 * (1 - b) + drift
    k = .35
    h = np.clip(.5 + .5 * (ground - sand) / k, 0, 1)
    return sand + (ground - sand) * h + k * h * (1 - h), h


def sand_height(x, y, style="mixed", pads=True):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    h, t = dune(x, y), 0.0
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
    return h + relief(x, y, style, flat=t)[0]
