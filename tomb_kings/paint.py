"""Colours for the pictures and the 3D view: sand, earth, grass, stone and wood, worked out from the same maths as the models."""
import numpy as np
from make_filler import FILLERS, style_of
from sand import BASE, accent, relief, turf
from sculpt import Grid

SAND, STONE, GRASS, BARK, NEEDLES = 0xcfa873, 0xd9d0bd, 0x5d6636, 0x82786a, 0x4f6238
BARE = dict(track=0x7d5d3f, field=0x6b4a31, street=0x85837d, paving=0xb3a78d, mud=0x8a6a4c, rock=0xa87345, forest=0x5f452c, path=0x6b4e33,
            lane=0x7d5d3f, meadow=0x7d5d3f, stream=0x8a7355, farmyard=0x6e5038, flags=0x7d5d3f, burnt=0x4e4a47, ruins=0xc49a64, bones=0xc49a64)
# Stones, water, straw, slabs, bricks and bones
SECOND = dict(meadow=0x9c9a92, stream=0x56706a, farmyard=0xc2a052, flags=0x9b978c, burnt=0x9c5238, ruins=0xc9bda0, bones=0xe6dcc2)
RIM = 0x4a3a2d                          # the sides of a base, painted dark
# What each piece is made of. Anything not listed is the pale stone.
MADE_OF = {0xc9a878: "jackal jackal_turned scarab scarab_right cat columns obelisk_17 throne sphinx",
           0xb8a58a: "king grave grave_turned fire_21 giant_hand",
           0xc69c62: "coffins coffin_25 kings_coffin kings_coffin_45 falcon cobra",
           0x8c6a48: "cart cart_45 barrels barge hauled hauled_45 notice_21 crossroads crossroads_turned camp embalmer",
           0xa89478: "cottage smithy well well_turned well_right",
           0xb59a5a: "scarecrow", 0x9a5f47: "chimney_25", 0x97948b: "chapel graveyard fountain standing_stones",
           0x5a5a58: "lamp_14", 0xd8ccb0: "beast", 0x7a6248: "charcoal_hut fallen_tree"}
MADE_OF = {name: colour for colour, names in MADE_OF.items() for name in names.split()}
LEAVES = dict(tree_17=41, tree_25=38, apple_17=40, palm_14=46)      # height where the needles or leaves start


def rgb(colour):
    """Hex to linear RGB."""
    c = np.array([colour >> 16 & 255, colour >> 8 & 255, colour & 255]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def ground(style, bare, grass, extra=0):
    c = mix(rgb(BARE.get(style, SAND)), rgb(GRASS), grass)
    if style in SECOND:
        c = mix(c, rgb(SECOND[style]), np.broadcast_to(extra, np.shape(bare)))
    return mix(rgb(SAND), c, bare)


def ground_at(style, x, y):
    """Colour at a point on the unit, and how much of it is water."""
    second = accent(x, y, style)
    return ground(style, relief(x, y, style)[1], turf(x, y, style), second), second if style == "stream" else np.zeros(np.shape(x))


def filler_layers(name, v):
    """For points on a filler: how far above the ground (0 to 1 over the first half millimetre), bare ground, and grass."""
    fn, files, ranks, file0, rank0, _h, _s, drift, *more = FILLERS[name]
    g = Grid.__new__(Grid)              # only the sand level is needed, not the voxels
    g.sx, g.sy, g.ox, g.oy, g.drift = files * BASE, ranks * BASE, (file0 - 1) * BASE, (rank0 - 1) * BASE, drift
    g.style, g.free, g.turn, g.centre = style_of(name), (), 0, None
    g.files, g.ranks = files, ranks
    g.__dict__.update(more[0] if more else {})
    x, y = v[:, 0].astype(float), v[:, 1].astype(float)
    return np.clip((v[:, 2] - g.surface(x, y) - .15) / .5, 0, 1), g.surface(x, y, bare=True), turf(x + g.ox, y + g.oy, g.style)


def filler_colours(name, v):
    up, bare, grass = filler_layers(name, v)
    wood = name in LEAVES or style_of(name) == "forest" and name != "standing_stones"
    top = np.where((v[:, 2] > LEAVES.get(name, 1e9))[:, None], rgb(NEEDLES), rgb(MADE_OF.get(name, BARK if wood else STONE)))
    c = ground(style_of(name), bare, grass)
    return c + (top - c) * up[:, None]


def split_sides(v, f, col):
    """Gives the sides and bottom their own points in the rim colour, so paint and shading stop at the edge."""
    lo, hi, f = v.min(0), v.max(0), f.copy()
    p, done = v[f], np.zeros(len(f), bool)
    for k, at in ((0, lo[0]), (0, hi[0]), (1, lo[1]), (1, hi[1]), (2, lo[2])):
        plane = (np.abs(p[..., k] - at) < .02).all(1) & ~done
        used, new = np.unique(f[plane], return_inverse=True)
        f[plane] = new.reshape(-1, 3) + len(v)
        v, done = np.r_[v, v[used]], done | plane
        col = np.r_[col, np.repeat(rgb(RIM)[None], len(used), 0)]
    return v, f, col
