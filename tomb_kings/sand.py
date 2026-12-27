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
EMPIRE = ("track", "lane", "meadow", "field", "farmyard", "stream", "flags", "street", "burnt")
# Hard desert ground, also with sand blowing in from the back. Works with the desert fillers.
HARD = ("paving", "mud", "rock", "ruins", "bones")
# Woodland all the way back, with only a little sand. From the third rank on, both are the same.
WOODS = ("forest", "path")
GROUND = EMPIRE + HARD + WOODS
STYLES = DESERT + GROUND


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
    if style in WOODS:                                    # moss in patches
        u, v = x / W * T, y / D * T
        moss = np.sin(2 * u + v + 1 + 1.3 * np.sin(3 * v - u)) * np.sin(u - 2 * v + 1.5 * np.sin(2 * u + v)) + .3 * np.sin(7 * u + 5 * v) * np.sin(6 * v - 4 * u) + .12 * np.sin(17 * u - 13 * v)
        return .8 * np.clip((moss - .12) * 1.8, 0, 1) * (_off_path(x, y)[0] if style == "path" else 1)
    if style in VARIED:
        return np.clip(VARIED[style](x, y)[1], 0, 1)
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


_SLABS = np.random.default_rng(12).random((10, 12, 5))
_CRACKS = _stones(11, 9, .48, 31)
_PLATES = _stones(25, 21, .40, 17)
_CHIPS = _stones(62, 52, .44, 5)
_LEAVES = [_stones(56, 46, .48, 41), _stones(50, 42, .48, 43)]


def _paving(x, y):
    """Temple floor: slabs about 70 cm across, worn, cracked and no longer quite level."""
    u, v = x / W * T, y / D * T
    ny, nx, _ = _SLABS.shape
    q = y / D * ny + .02 * np.sin(5 * u + v)
    j = np.floor(q)
    row = j.astype(int) % ny
    p = x / W * nx + .5 * (row % 2) + .22 * (_SLABS[row, 0, 1] - .5) + .015 * np.sin(7 * v)
    i = np.floor(p)
    s = _SLABS[row, i.astype(int) % nx]
    fx, fy = p - i - .5, q - j - .5
    e = np.minimum((.5 - np.abs(fx)) * W / nx, (.5 - np.abs(fy)) * D / ny)
    grain = .05 * np.sin(31 * u + 9 * v) * np.sin(27 * v - 8 * u) + .04 * np.sin(53 * u - 17 * v)
    d, ce, cr = _cells(_CRACKS, x + .7 * np.sin(17 * v + 6 * u), y + .7 * np.sin(19 * u - 5 * v))
    crack = np.clip(1 - ce / .75, 0, 1) * (s[..., 2] < .6)
    top = .62 + .30 * (s[..., 0] - .5) + .45 * (s[..., 3] - .5) * fx + .45 * (s[..., 4] - .5) * fy + grain
    chip = np.clip(1 - np.hypot(np.abs(fx) - .5, np.abs(fy) - .5) / .17, 0, 1) * (s[..., 1] < .4)
    edge = np.clip((e - .32) / .55, 0, 1)
    edge = edge * edge * (3 - 2 * edge)
    return (top - .5 * crack - .5 * chip) * edge - .15


def _mud(x, y):
    """River mud dried into plates with curled edges."""
    u, v = x / W * T, y / D * T
    d, e, r = _cells(_PLATES, x + .5 * np.sin(13 * v + 4 * u), y + .5 * np.sin(15 * u - 3 * v))
    f, fe, fr = _cells(_CLODS, x, y)
    s = np.clip((e - .45) / .8, 0, 1)
    s = s * s * (3 - 2 * s)
    fine = .22 * np.clip(1 - fe / .55, 0, 1) * (r > .45)                  # finer cracks on some plates
    return s * (.55 + .22 * (r - .5) + .30 * np.exp(-((e - 1.5) / 1.1) ** 2) - fine) - .2


def _rock(x, y):
    """Bare sandstone in thin, broken layers with grit on the steps."""
    u, v = x / W * T, y / D * T
    n = np.sin(2 * u + 3 * v + 1.2 * np.sin(3 * u - v)) + .7 * np.sin(4 * u - 2 * v + 2 + np.sin(3 * v + u)) \
        + .45 * np.sin(7 * u + 5 * v + 1) + .22 * np.sin(13 * u - 9 * v) + .14 * np.sin(23 * u + 14 * v)
    k = n * 1.05
    i = np.floor(k)
    t = np.clip((k - i) / .16, 0, 1)
    step = i + t * t * (3 - 2 * t)
    d, e, r = _cells(_CRACKS, x + 2.2 * np.sin(5 * v) + .8 * np.sin(23 * v + 9 * u), y + 2.2 * np.sin(6 * u) + .8 * np.sin(21 * u - 11 * v))
    c, ce, cr = _cells(_CHIPS, x, y)
    grit = np.where(cr < .10, .5 * np.sqrt(np.clip(1 - (c / (.7 + 5 * cr)) ** 2, 0, 1)), 0)
    return .42 * step + .5 - .40 * np.clip(1 - e / .6, 0, 1) * (r < .6) + grit + .05 * np.sin(29 * u + 21 * v)


def _litter(x, y):
    """Fallen leaves in two layers, with roots and twigs running through them."""
    u, v = x / W * T, y / D * T
    out = .10 * np.sin(5 * u + 3 * v) * np.sin(4 * v - 2 * u)
    for k, which in enumerate(_LEAVES):
        tree, rand = which
        n = tree.query(np.c_[np.ravel(x % W), np.ravel(y % D)])[1]
        dx = (np.ravel(x % W) - tree.data[n, 0]).reshape(x.shape)
        dy = (np.ravel(y % D) - tree.data[n, 1]).reshape(x.shape)
        s = rand[n].reshape(x.shape)
        a = s * 97.0
        p, q = dx * np.cos(a) + dy * np.sin(a), dy * np.cos(a) - dx * np.sin(a)
        size = 1.45 + .5 * ((s * 13) % 1)
        shape = 1 - (np.abs(p) / size) ** 1.7 - np.abs(q) / (size * .62)    # pointed at both ends
        leaf = np.clip(shape / .30, 0, 1) * (.26 + .16 * ((s * 7) % 1) + .10 * p) - .13 * np.clip(1 - np.abs(q) / .3, 0, 1) * (shape > 0)
        out = np.maximum(out, leaf + .16 * k)
    for k, (m, w, ph) in enumerate(((1, 1.15, .4), (2, .8, 2.2), (1, .9, 4.4))):         # roots
        c = y - D * ((.17 + .31 * k) + .10 * np.sin(m * u + ph) + .035 * np.sin(5 * u + 2 * ph) + .012 * np.sin(13 * u + ph))
        c = (c + D / 2) % D - D / 2
        show = np.clip(np.sin(2 * u + ph * 3) * 2.2 + .5, 0, 1)
        out = np.maximum(out, 1.15 * np.sqrt(np.clip(1 - (c / (w + .2)) ** 2, 0, 1)) * show - .1)
    return out


def _off_path(x, y):
    u = x / W * T
    mid = y - 25 - 2.8 * np.sin(u + 1) - 1.2 * np.sin(3 * u)
    m = np.clip((np.abs(mid) - 14 + 1.4 * np.sin(5 * u + 2) + .8 * np.sin(11 * u)) / 3 + .5, 0, 1)
    return m * m * (3 - 2 * m), mid


def _path(x, y):
    """A narrow forest path crossing the front two ranks, with leaf litter on both sides."""
    u, v = x / W * T, y / D * T
    m, mid = _off_path(x, y)
    dirt = .12 * np.sin(9 * u + 2 * v) * np.sin(7 * v - 3 * u) + .09 * np.sin(17 * u - 5 * v + 1) * np.sin(13 * v + 2) - .04
    for side, w in ((-1, 0), (1, 1.3)):
        rut = np.abs(mid - side * 7.0 - .8 * np.sin(4 * u + w))
        dirt = dirt - .42 * np.exp(-(rut / 1.7) ** 4) + .16 * np.exp(-((rut - 2.8) / 1.0) ** 2)
    c, ce, cr = _cells(_CLODS, x, y)
    dirt = dirt + np.where(cr < .10, .6 * np.sqrt(np.clip(1 - (c / (.9 + 5 * cr)) ** 2, 0, 1)), 0)
    litter = _litter(x, y)
    return dirt * (1 - m) + litter * m


# ---- grounds that change across the unit. Each returns height, how grassy, and how much of its second colour ----

def _noise(x, y, size, seed, n=20):
    """Soft random bumps about size mm across, repeating with the field. Roughly -1 to 1."""
    rng = np.random.default_rng(seed)
    a, k = rng.uniform(0, T, n), rng.uniform(.6, 1.25, n) / size
    i, j = np.round(k * np.cos(a) * W), np.round(k * np.sin(a) * D)
    ph = rng.uniform(0, T, n)
    return sum(np.sin(T * (p * x / W + q * y / D) + s) for p, q, s in zip(i, j, ph)) / np.sqrt(n) * .8


def _ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def _near(which, x, y):
    """Offset to the nearest scattered point, turned to that point's own angle, and three random numbers."""
    tree, rand = which
    k = tree.query(np.c_[np.ravel(x % W), np.ravel(y % D)])[1]
    dx, dy = (np.ravel(x % W) - tree.data[k, 0]).reshape(x.shape), (np.ravel(y % D) - tree.data[k, 1]).reshape(x.shape)
    r = rand[k].reshape(x.shape)
    a = r * 97.0
    return dx * np.cos(a) + dy * np.sin(a), dy * np.cos(a) - dx * np.sin(a), r, (r * 13) % 1, (r * 71) % 1


def _slab(p, q, a, b, soft=.45):
    """1 inside a rectangle of half sizes a and b, easing to 0 at its edge."""
    return np.clip(np.minimum(a - np.abs(p), b - np.abs(q)) / soft, 0, 1)


def _bar(x, y, cx, cy, turn, half, wide):
    """Along and across a straight piece lying at (cx, cy), and 1 where it is."""
    dx, dy, a = (x - cx + W / 2) % W - W / 2, y - cy, np.radians(turn)
    p, q = dx * np.cos(a) + dy * np.sin(a), dy * np.cos(a) - dx * np.sin(a)
    return p, q, _slab(p, q, half, wide, .3)


_MARKS = _stones(22, 18, .40, 51)        # 6.8 mm apart
_BITS = _stones(30, 25, .46, 52)         # 5 mm apart
_BIG = _stones(13, 11, .42, 53)          # 11.5 mm apart
_FLAGS = _stones(17, 15, .34, 54)
_PEBBLES = _stones(76, 64, .40, 55)


def _grass(x, y):
    """Tufts, from cropped to long in patches."""
    tree, rand = _TUFTS
    d, k = tree.query(np.c_[np.ravel(x % W), np.ravel(y % D)])
    d, r = d.reshape(x.shape), rand[k].reshape(x.shape)
    th = np.arctan2(np.ravel(y % D) - tree.data[k, 1], np.ravel(x % W) - tree.data[k, 0]).reshape(x.shape)
    blades = .5 + .5 * np.cos(5 * th + r * 40)
    long = _ease(.5 + 1.1 * _noise(x, y, 34, 61))
    return .15 * _noise(x, y, 13, 62) + np.clip(1.08 - d / (1.35 + 1.25 * blades), 0, 1) * (.22 + .95 * long) * (.6 + .6 * r)


def _pebble(x, y, part, size=1.0):
    c, ce, r = _cells(_CLODS, x, y)
    return np.where(r < part, .66 * size * np.sqrt(np.clip(1 - (c / (.8 + size * (.4 + .8 * r / part))) ** 2, 0, 1)), 0)


def _prints(x, y, hoof=.5):
    """Hoof and boot marks pressed into soft ground, with a low rim."""
    p, q, r, s, t = _near(_MARKS, x, y)
    d = np.hypot(p, q)
    horse = np.exp(-((d - 1.35) / .55) ** 2) * _ease((p + 1.1) / .8)                    # horseshoe, open at the back
    sole = np.maximum(1 - np.hypot(p - .8, q * 1.1) / 1.45, 1 - np.hypot(p + 1.6, q * 1.1) / 1.0)
    boot = _ease(sole / .4)
    mark = np.where(s < hoof, horse, boot)
    rim = np.exp(-((np.where(s < hoof, d - 2.5, -sole * 1.6 - .45)) / .5) ** 2)
    return (-.52 * mark + .16 * rim) * (t < .8)


def _lane(x, y):
    """A lane running with the march, ploughed on one side and meadow on the other."""
    u, v = x / W * T, y / D * T
    mid = (x - 70 - 6 * np.sin(1.2 * v + .5) - 1.5 * np.sin(3 * v) + W / 2) % W - W / 2
    edge = 19 + 1.3 * np.sin(6 * v + 1) + .8 * np.sin(11 * v)
    off = np.abs(mid) - edge
    verge = _ease(off / 2.5 + .5)
    dirt = .16 * _noise(x, y, 8, 71) - .10 + _pebble(x, y, .10)
    for side, w in ((-1, 0), (1, 2.1)):
        rut = np.abs(mid - side * 12.6 - .7 * np.sin(3 * v + w))
        wet = _ease(.5 + 1.6 * np.sin(2.3 * v + w * 2))                                  # deeper, flatter stretches
        dirt = dirt - (.45 + .25 * wet) * np.exp(-(rut / (1.6 + .5 * wet)) ** 4) + .24 * np.exp(-((rut - 3.0) / 1.0) ** 2)
    dirt = dirt + _prints(x, y, .75) * _ease((8.5 - np.abs(mid)) / 2)
    grass, field = _grass(x, y), _field(x, y) - .1
    far = _ease((off - 5.5) / 2.5)                                                       # a grass strip, then the plough
    plough = far * (mid < 0) * _ease((mid + 74) / 4)
    side = (grass + .25 * np.exp(-((off - 2.5) / 2.0) ** 2)) * (1 - plough) + field * plough
    return dirt * (1 - verge) + side * verge, verge * (1 - plough), 0 * x


def _meadow(x, y):
    """Rough grass with a trodden path, molehills and a few stones."""
    u, v = x / W * T, y / D * T
    mid = (x - 30 - .75 * y - 5 * np.sin(1.5 * v) + W / 2) % W - W / 2
    path = 1 - _ease((np.abs(mid * .8) - 4.6 + .9 * np.sin(7 * v) + .5 * np.sin(13 * v)) / 2 + .5)
    p, q, r, s, t = _near(_BIG, x, y)
    d = np.hypot(p, q)
    hill = 1.35 * np.sqrt(np.clip(1 - (d / (2.5 + 1.0 * s)) ** 2, 0, 1)) * (r < .13)
    rock = np.clip(1.5 - np.hypot(p / 1.4, q) * .62 + .07 * np.sin(4 * np.arctan2(q, p) + 9 * s), 0, .95 + .2 * p * .3) * (r > .90)
    d2, ce, cr = _cells(_PEBBLES, x, y)
    hill = np.where(hill > 0, hill + .16 * np.clip(ce / .8, 0, 1), 0)
    dirt = .13 * _noise(x, y, 7, 72) - .22 + _pebble(x, y, .12, .8)
    ground = _grass(x, y) * (1 - path) + dirt * path
    top = np.maximum(ground, np.maximum(hill, rock))
    return top, (1 - path) * (hill <= 0) * (rock < .3), (rock >= .3) * 1.0


def _stream(x, y):
    """A shallow stream crossing in front, with a pebble edge, stepping stones and long grass on the banks."""
    u, v = x / W * T, y / D * T
    mid = y - 26 - 4.5 * np.sin(u + .6) - 1.8 * np.sin(3 * u + 1)
    off = np.abs(mid) - (12.5 + 1.8 * np.sin(2 * u + 2) + .8 * np.sin(7 * u))
    water = 1 - _ease(off / 1.2 + .5)
    flow = 1.0 * np.sin(24 * u + 1.2 * np.sin(mid * .55 + 3 * u) - .028 * mid ** 2 + 2.2 * _noise(x, y, 17, 73))
    wave = -.42 + .15 * flow * (.55 + .45 * _noise(x, y, 26, 74)) + .07 * np.sin(mid * 2.1 + 3 * np.sin(5 * u))
    p, q, r, s, t = _near(_BIG, x, y)
    d = np.hypot(p / (1 + .35 * s), q) + .16 * np.sin(5 * np.arctan2(q, p) + 9 * r)
    size = 2.0 + 1.5 * s
    wet = r < .42
    stone = np.where(wet, np.clip((size - d) / .7, 0, 1) * (.75 + .3 * t + .06 * p), 0) * _ease((-off - 1) / 2)
    ring = np.where(wet, .15 * np.sin(4.2 * (d - size)) * np.exp(-np.abs(d - size - .8) / 1.6), 0)
    d2, ce, cr = _cells(_PEBBLES, x, y)
    shingle = .58 * np.sqrt(np.clip(1 - (d2 / (.72 + .40 * cr)) ** 2, 0, 1)) * (.7 + .5 * cr) - .25
    beach = np.exp(-((off - 1.6) / (2.6 + 1.2 * np.sin(4 * u))) ** 4)
    bank = _grass(x, y) + .55 * np.exp(-((off - 6) / 3.2) ** 2)
    land = bank * (1 - beach) + shingle * beach
    h = np.maximum((wave + ring) * water + land * (1 - water), np.where(stone > .02, stone - .1, -9))
    return h, (1 - water) * (1 - beach), water * (stone <= .12)


def _farmyard(x, y):
    """Trodden mud with puddles, hoof marks and straw, and what's left of a cobbled corner."""
    n = _noise(x, y, 24, 75)
    cob = _ease((_noise(x, y, 52, 76) - .30) / .16)
    puddle = _ease((-n - .55) / .12) * (1 - cob)
    mud = .30 * _noise(x, y, 11, 77) + .10 * _noise(x, y, 4.5, 78) + .1 + _prints(x, y, .6) + _pebble(x, y, .07)
    shore = .2 * np.exp(-((-n - .47) / .07) ** 2) * (1 - cob)
    straw, where = 0 * x, _ease((_noise(x, y, 30, 79) + .02) / .3)
    for which, up in ((_BITS, .34), (_MARKS, .46), (_CLODS, .26)):
        p, q, r, s, t = _near(which, x, y)
        stalk = np.clip((.52 - np.abs(q + .05 * p * p * (s - .5))) / .3, 0, 1) * (np.abs(p) < 1.9 + 1.2 * s)
        straw = np.maximum(straw, up * stalk * (t < .35 + .6 * where) * (where > .15))
    straw = straw * (1 - puddle)
    h = (mud * (1 - puddle) - .42 * puddle + shore) * (1 - cob) + (_street(x, y) - .05) * cob
    return h + straw, 0 * x, np.clip(straw / .2, 0, 1)


def _flags(x, y):
    """An old stone road running with the march. Slabs are missing and the grass is taking it back."""
    u, v = x / W * T, y / D * T
    mid = (x - 72 - 4 * np.sin(1.1 * v + 1) + W / 2) % W - W / 2
    d, e, r = _cells(_FLAGS, x + .35 * np.sin(23 * v), y + .35 * np.sin(21 * u))
    p, q, r, s, t = _near(_FLAGS, x, y)
    tree, rand = _FLAGS
    k = tree.query(np.c_[np.ravel(x % W), np.ravel(y % D)])[1]
    cx, cy = tree.data[k, 0].reshape(x.shape), tree.data[k, 1].reshape(x.shape)
    # whether a slab is still there is decided once, at its middle
    cm = (cx - 72 - 4 * np.sin(1.1 * cy / D * T + 1) + W / 2) % W - W / 2
    there = (np.abs(cm) + 12 * (s - .5) < 32) & (t > .14)
    f, fe, fr = _cells(_CRACKS, x + .7 * np.sin(17 * v + 6 * u), y + .7 * np.sin(19 * u - 5 * v))
    crack = np.clip(1 - fe / .7, 0, 1) * (s > .5)
    rut = np.exp(-((np.abs(mid) - 12.6) / 2.2) ** 2)
    slab = _ease((e - .5) / .7) * (.92 + .35 * (s - .5) + .055 * p * (t - .5) * 2 + .05 * q * (s - .5) * 2 - .45 * crack - .28 * rut) + .05 * _noise(x, y, 5, 81)
    dirt = .15 * _noise(x, y, 8, 82) - .12 + _pebble(x, y, .16)
    green = _ease((np.abs(mid) - 24 + 9 * _noise(x, y, 20, 83)) / 6)
    under = dirt * (1 - green) + _grass(x, y) * green
    stone = there & (slab > .16)
    h = np.where(there, np.maximum(slab, under * .45 * _ease((.9 - e) / .5) - .1), under)
    return h, green * (~stone), stone * 1.0


_BEAMS = ((22, 17, 24, 15, 1.7), (31, 24, -52, 11, 1.5), (92, 13, -12, 17, 1.8), (100, 31, 38, 12, 1.5), (131, 40, 78, 13, 1.7), (58, 45, 8, 14, 1.6),
          (68, 8, 63, 8, 1.4), (142, 12, 20, 10, 1.5), (12, 52, -30, 11, 1.6), (108, 58, -65, 12, 1.6), (40, 70, 40, 12, 1.6), (84, 76, 12, 11, 1.5))


def _burnt(x, y):
    """What's left of a village: ash, broken bricks, fallen roof tiles and charred beams."""
    u, v = x / W * T, y / D * T
    h = .30 * _noise(x, y, 15, 84) + .05 * _noise(x, y, 6, 85) + .05 + _pebble(x, y, .16, .9)
    red = 0 * x
    heap = _ease((_noise(x, y, 40, 86) + .15) / .5)
    for which, up, tile in ((_BITS, 0, False), (_MARKS, .22, False), (_BITS, .1, True)):
        p, q, r, s, t = _near(which, x + (2.5 if tile else 0), y + (2.5 if tile else 0))
        half = np.where(s < .4, 1.15, 2.05)                                              # some are snapped in two
        if tile:
            piece = _slab(p, q, 1.7, 1.5, .3) * (.55 + .28 * np.cos(q * 1.5)) * (t < .30 * heap)
        else:
            piece = _slab(p, q, half, 1.05, .3) * (.95 + .22 * p * (t - .5) + .3 * q * (s - .5)) * (t < .12 + .62 * heap)
        piece = piece * (1 + .3 * up)
        lift = np.where(piece > .05, h * .4 + up * heap + piece, -9)
        red = np.where(lift > h, np.clip(piece / .4, 0, 1), red)
        h = np.maximum(h, lift)
    for i, (cx, cy, turn, half, wide) in enumerate(_BEAMS):
        p, q, on = _bar(x, y, cx, cy, turn, half, wide)
        char = .14 * np.maximum(np.sin(p * 1.9 + .6 * np.sin(q * 3 + i)), 0) + .10 * np.sin(q * 3.4 + 1.2 * np.sin(p * .4))      # scorched into blocks
        top = np.where(on > 0, on * (1.45 + .035 * p * (-1) ** i) - char * on, -9)
        red = np.where(top > h, 0, red)
        h = np.maximum(h, top)
    return h, 0 * x, red


_BONES = ((16, 20, 30), (47, 12, -40), (88, 34, 15), (121, 15, 70))


def _bones(x, y):
    """Packed sand and gravel with old bones coming to the surface."""
    u, v = x / W * T, y / D * T
    sand = .5 * ripple(x, y, "smooth") + .14 * _noise(x, y, 9, 87) + .2 + _pebble(x, y, .14, .8)
    bone = -9 + 0 * x
    p, q, r, s, t = _near(_BIG, x, y)
    # loose long bones with knuckled ends
    long = np.where((np.abs(p) < 3.6) & (np.abs(q) < .85), np.sqrt(np.clip(1 - (q / .85) ** 2, 0, 1)) * .95, -9)
    for end in (-3.6, 3.6):
        for side in (-.65, .65):
            long = np.maximum(long, 1.15 * np.sqrt(np.clip(1 - ((p - end) ** 2 + (q - side) ** 2) / 1.05, 0, None)) - 9 * (((p - end) ** 2 + (q - side) ** 2) > 1.05))
    bone = np.where(t < .42, np.maximum(bone, long + .1), bone)
    # skulls looking up at the sky
    d = np.hypot(p / 1.15, q)
    skull = np.where(d < 2.2, 1.75 * np.sqrt(np.clip(1 - (d / 2.25) ** 2, 0, 1)), -9)
    skull = np.maximum(skull, np.where((np.abs(q) < 1.15) & (p > 0) & (p < 3.1), .95, -9))
    for side in (-.85, .85):
        skull = skull - 1.0 * np.exp(-(((p - 1.0) / .62) ** 2 + ((q - side) / .55) ** 2) ** 2)
    skull = skull - .6 * np.exp(-(((p - 2.2) / .45) ** 2 + (q / .35) ** 2) ** 2)
    bone = np.where((t > .42) & (t < .58), np.maximum(-9, skull + .1), bone)
    # rib cages: a spine with ribs curving away on both sides
    for i, (cx, cy, turn) in enumerate(_BONES):
        a, b, _ = _bar(x, y, cx, cy, turn, 1, 1)
        spine = np.where((np.abs(a) < 7.5) & (np.abs(b) < 1.1), .9 * np.sqrt(np.clip(1 - (b / 1.1) ** 2, 0, 1)) * (.8 + .25 * np.cos(a * 2.9)), -9)
        wave = np.abs((a + .055 * b * b + 1.25) % 2.5 - 1.25)
        rib = np.where((wave < .62) & (np.abs(b) < 5.8 - .10 * np.abs(a) ** 1.4 * .5) & (np.abs(a) < 6.5), (.55 + .75 * np.sin(np.clip(np.abs(b) / 6, 0, 1) * np.pi)) * np.sqrt(np.clip(1 - (wave / .62) ** 2, 0, 1)), -9)
        here = np.maximum(spine, rib)
        clear = (np.abs(a) < 9) & (np.abs(b) < 7.5)
        bone = np.where(clear, here + .12, bone)
    show = bone > sand
    return np.maximum(sand, bone), 0 * x, show * 1.0


_DRUMS = ((24, 40), (110, 22), (70, 64))


def _ruins(x, y):
    """A fallen temple: broken paving, carved blocks and pieces of column under the sand."""
    u, v = x / W * T, y / D * T
    keep = _ease((_noise(x, y, 36, 88) + .25) / .25)
    sand = .55 * ripple(x, y, "crescent") + .12 * _noise(x, y, 8, 89) + .1 + _pebble(x, y, .22)
    pav = _paving(x, y) - .05
    h = np.maximum(sand - .55 * keep, np.where(keep > .02, pav - 1.4 * (1 - keep), -9))
    stone = ((pav - 1.4 * (1 - keep)) > sand - .55 * keep) * 1.0
    p, q, r, s, t = _near(_BIG, x, y)
    block = _slab(p, q, 2.4 + 1.6 * s, 1.7 + .9 * t, .35) * (1.25 + .10 * p * (s - .5) * 2 + .16 * q * (t - .5) * 2)
    line = .4 * np.clip(1 - np.abs(np.abs(q) - .75) / .3, 0, 1) * (np.abs(p) < 1.7 + 1.4 * s) * (s > .4)       # a carved band
    block = np.where((r < .34) & (block > .02), block - line, -9)
    stone = np.where(block > h, 1, stone)
    h = np.maximum(h, block)
    for cx, cy in _DRUMS:                                                                                  # column drums lying flat
        dx, dy = (x - cx + W / 2) % W - W / 2, y - cy
        d, a = np.hypot(dx, dy), np.arctan2(dy, dx)
        flute = d - 5.6 + .38 * np.abs(np.cos(10 * a))
        top = np.where(flute < 0, np.clip(-flute / .4, 0, 1) * (1.3 + .05 * dx) + .10 * np.sin(1.7 * dx + 1.1 * dy) * np.sin(1.3 * dy - .6 * dx) - .6 * (np.maximum(np.abs(dx), np.abs(dy)) < .8), -9)
        chip = np.hypot(dx - 4.2, dy + 3.4) < 2.6
        top = np.where(chip, -9, top)
        stone = np.where(top > h, 1, stone)
        h = np.maximum(h, top)
    return h, 0 * x, stone


# height, grass and second colour come from one function in these
VARIED = {"lane": _lane, "meadow": _meadow, "stream": _stream, "farmyard": _farmyard, "flags": _flags, "burnt": _burnt,
          "bones": _bones, "ruins": _ruins}


def accent(x, y, style):
    """How much of the ground's second colour shows: water, straw, slabs, brick or bone."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    return np.clip(VARIED[style](x, y)[2], 0, 1) if style in VARIED else np.zeros(x.shape)


# texture, how far it sinks under the sand, and where the sand starts and how long it takes to win
_GROUND = {"track": (_track, 1.6, 12, 84), "field": (_field, 2.0, 12, 84), "street": (_street, 1.45, 12, 84),
           "paving": (_paving, 1.8, 12, 84), "mud": (_mud, 1.6, 12, 84), "rock": (_rock, 2.2, 12, 84),
           "forest": (_litter, 1.7, 74, 110), "path": (_path, 1.7, 74, 110)}
_GROUND.update({k: (lambda x, y, f=f: f(x, y)[0], 1.9, 12, 84) for k, f in VARIED.items()})


def relief(x, y, style="mixed", drift=0.0, flat=0.0):
    """Texture on top of the dunes, and how much of it is bare ground (0 sand, 1 ground)."""
    x, y, drift = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(drift, float))
    if style in DESERT:
        return ripple(x, y + drift * .8, style) * (1 - .7 * flat) + drift, np.zeros(x.shape)
    u, v = x / W * T, y / D * T
    wander = 13 * np.sin(2 * u + v + 1) + 8 * np.sin(3 * u - 2 * v) + 5 * np.sin(7 * u + 2 * v + 2)
    ground_fn, sink, start, run = _GROUND[style]
    b = np.clip((y + wander - start) / run, 0, 1)
    b = b * b * (3 - 2 * b)                     # 0 at the front rank, 1 at the back
    ground = ground_fn(x, y) * (1 - (.8 if style == "path" else .7 if style in VARIED else .45) * flat) - sink * b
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
