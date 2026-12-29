"""The Wood Elf display, laid out like army.py.  python3 army.py wood_elves [plan]  draws it, make_army.py wood_elves makes the files.

The trees stand on bases of their own. Some take the place of models in the Eternal Guard, the rest go in the woods between the trays.
"""
import numpy as np
import paint
from sand import BASE, _cells, _ease, _grass, _litter, _noise, _pebble, _prints, _stones

NAME, TITLE, TAG = "wood_elves", "WOOD ELF DISPLAY, 66 x 28 cm", "wood elf"
WIDE, DEEP, EDGE, UP = 660, 284, 4, 4.15
SHOT = (.02, .12, .98, .88)
_SHINGLE = _stones(76, 64, .40, 55)

# points: (what, points, group)
LIST = [("Araloth, Lord of Talsyn", 150, "Characters"), ("Spellweaver, level 4", 155 + 30, "Characters"),
        ("Glade Captain, battle standard and shield", 70 + 25 + 2, "Characters"),
        ("28 Eternal Guard, shields, Drilled, full command", 28 * (12 + 1 + 1) + 15, "Core"),
        ("11 Glade Guard, hagbane tips, champion", 11 * (10 + 2) + 6, "Core"), ("10 Glade Guard, hagbane tips, champion", 10 * (10 + 2) + 6, "Core"),
        ("10 Dryads, champion", 10 * 13 + 5, "Core"), ("4 Glade Riders, champion", 4 * 17 + 6, "Core"),
        ("5 Sisters of the Thorn, champion", 5 * 22 + 8, "Special"), ("8 Wardancers, champion", 8 * 16 + 6, "Special"),
        ("3 Tree Kin, champion", 3 * 51 + 7, "Special"), ("Treeman", 215, "Rare"), ("Great Eagle", 60, "Rare")]

RIDER, KIN, TREEMAN, EAGLE = "rider", "tree_kin", "treeman", "eagle"
# what stands on the Eternal Guard's tray in place of 12 models: kind, file, rank, files, ranks
GUARD_TREES = [("birch", 2, 3, 1, 1), ("hollow_oak", 5, 3, 2, 2), ("fallen_tree", 1, 4, 3, 2), ("pine", 4, 5, 1, 1)]
# name, x, y, width, depth, trees (kind, x, y in from the corner, files, ranks)
WOODED = [("W1", 0, 0, 48.5, 68, [("leafy", 19, 5), ("oak", 4, 39)]),
         ("W2", 409, 0, 35, 68, [("young_pine", 5, 38)]),
         ("W3", 577, 0, 83, 68, [("dead_trunk", 8, 8), ("leafy", 52, 34), ("birch", 16, 39)]),
         ("W4", 409, 68, 35, 133, [("leafy", 5, 8), ("pine", 5, 53), ("oak", 5, 98)]),
         ("W5", 158, 143, 58, 58, [("twisted", 4, 28), ("young_pine", 31, 5)]),
         ("W6", 612, 136, 48, 65, [("pine", 18, 35), ("leafy", 4, 5)]),
         ("W7", 0, 201, 110, 83, [("pine", 6, 52), ("leafy", 40, 38), ("oak", 78, 52), ("young_pine", 12, 10), ("dead_trunk", 78, 10)]),
         ("W8", 168, 201, 192, 83, [("pine", 8, 52), ("birch", 6, 8), ("standing_stones", 96, 20, 2, 2), ("leafy", 160, 53), ("twisted", 158, 10)]),
         ("W9", 360, 201, 190, 83, [("hollow_oak", 12, 25, 2, 2), ("pine", 74, 52), ("leafy", 108, 34), ("young_pine", 76, 8), ("pine", 146, 53), ("birch", 154, 12)]),
         ("W10", 550, 201, 110, 83, [("oak", 6, 38), ("pine", 44, 53), ("leafy", 80, 40), ("young_pine", 44, 12)])]
SAYS = dict(A="6 wide and 5 deep, with trees in place of 12 models", B="6 wide and 2 deep", C="5 wide and 2 deep", D="5 wide and 2 deep, spaced out. 30 mm bases",
            E="4 wide and 2 deep, spaced out", F="3 wide. 50 mm bases", G="One 50 x 75 mm base", H="One 50 mm base", J="5 wide. 30 x 60 mm bases", K="4 wide, spaced out. 30 x 60 mm bases")
RANKED = {"A", "B", "C", "F", "J"}
WOODS = [w[0] for w in WOODED]


def pieces():
    def ranks(n, x, y, files, deep, who, w=BASE, d=BASE, stands="man", depth=None):
        spots = [(x + EDGE + w * f, y + EDGE + d * r, w, d, stands) for r in range(deep) for f in range(files)]
        return n, x, y, files * w + 2 * EDGE, depth or deep * d + 2 * EDGE, who, spots

    def loose(n, x, y, files, deep, who, size, across, back, edge=3):
        spots = [(x + edge + across * f + across / 2 * r, y + edge + back * r, size, size, "man") for r in range(deep) for f in range(files)]
        return n, x, y, 2 * edge + across * (files - 1) + across / 2 * (deep - 1) + size, 2 * edge + back * (deep - 1) + size + (68 - 62 - 2 * edge if size == BASE else 0), who, spots
    a = ranks("A", 251, 68, 6, 5, "28 Eternal Guard + Araloth + Glade Captain")
    under = {(f + i, r + k) for _, f, r, w, d in GUARD_TREES for i in range(w) for k in range(d)}
    a[6][:] = [(*s[:4], "tree") if (i % 6 + 1, i // 6 + 1) in under else s for i, s in enumerate(a[6])]
    out = [a, ranks("B", 251, 0, 6, 2, "11 Glade Guard + Spellweaver", depth=68), ranks("C", 444, 0, 5, 2, "10 Glade Guard", depth=68),
           loose("D", 0, 68, 5, 2, "10 Dryads", 30, 40, 39), loose("E", 48.5, 0, 4, 2, "8 Wardancers", BASE, 39, 37),
           ranks("F", 0, 143, 3, 1, "3 Tree Kin", 50, 50, KIN), ranks("G", 110, 201, 1, 1, "Treeman", 50, 75, TREEMAN),
           ranks("H", 602, 68, 1, 1, "Great Eagle", 50, 50, EAGLE, 68), ranks("J", 444, 68, 5, 1, "5 Sisters of the Thorn", 30, 60, RIDER),
           ("K", 444, 136, 168, 65, "4 Glade Riders", [(447 + 44 * k, 138.5, 30, 60, RIDER) for k in range(4)])]
    for n, x, y, w, d, trees in WOODED:
        out.append((n, x, y, w, d, "", [(x + t[1], y + t[2], BASE * (t[3] if t[3:] else 1), BASE * (t[4] if t[4:] else 1), "tree") for t in trees]))
    return out


def trees(p):
    """The trees on a tray: kind, x, y, files, ranks, and the places they stand on."""
    if p[0] == "A":
        return [(k, p[1] + EDGE + BASE * (f - 1), p[2] + EDGE + BASE * (r - 1), w, d, [(r - 1 + b) * 6 + f - 1 + a for b in range(d) for a in range(w)])
                for k, f, r, w, d in GUARD_TREES]
    return [(t[0], s[0], s[1], int(s[2] // BASE), int(s[3] // BASE), [i]) for i, (t, s) in enumerate(zip(next((w[5] for w in WOODED if w[0] == p[0]), ()), p[6]))]


def lay(x, y):
    """Height, colour and wetness anywhere on the map."""
    a, b = x * .94 - y * .34 + 400, x * .34 + y * .94 + 400                    # turned, so the leaves don't repeat in line with the trays
    leaves = _litter(a, b)
    moss = _ease(.35 + .9 * _noise(b, a, 26, 12))
    grass = _grass(x, y)
    wob = 9 * np.sin(x / 23 + y / 31) + 6 * np.sin(y / 14 - x / 40)
    glade = np.maximum(_ease((104 - np.hypot((x - 300) / 1.15, y - 262) + wob) / 22), _ease((82 - np.hypot((x - 520) / 1.3, y - 6) + wob) / 22))
    # a stream down from the back, between the trays
    off = np.abs(x - 234 - 7 * np.sin(y / 34 + .6) - 2 * np.sin(y / 13)) - (10.5 + 1.8 * np.sin(y / 29) + 1.0 * np.sin(y / 9))
    water = 1 - _ease(off / 1.4 + .5)
    bank = np.exp(-((off - 2.4) / 3.0) ** 4) * (1 - water)
    # and a path across, with a ford
    road = y - 106 - 24 * np.sin(x / 92 + 2.2) - 5 * np.sin(x / 31)
    way = (1 - _ease((np.abs(road) - 13 + 1.6 * np.sin(x / 7) + np.sin(x / 3.7)) / 3 + .5)) * (1 - water)
    dirt = .15 * _noise(x, y, 8, 71) - .15 + _pebble(x, y, .1) + _prints(y, x, .35) * _ease((8 - np.abs(road)) / 3)
    d, e, r = _cells(_SHINGLE, x, y)
    shingle = .5 * np.sqrt(np.clip(1 - (d / (.72 + .4 * r)) ** 2, 0, 1)) - .2
    h = leaves + .18 * moss
    h = h + (grass * .8 - h) * glade
    h = h + (dirt - h) * way
    h = h * (1 - bank) + shingle * bank
    flow = .16 * np.sin((y - x * .2) * .55 + 2.5 * _noise(x, y, 17, 73)) + .06 * np.sin(y * .5 + 3 * np.sin(x / 5))
    h = h * (1 - water) + (flow - .75) * water
    h = h + .4 * np.sin(x / 71 + 1) * np.sin(y / 53) - .35 * np.exp(-(off / 14) ** 2)
    c = paint.mix(paint.rgb(paint.BARE["forest"]), paint.rgb(0x7d5a30), _ease(.4 + .8 * _noise(a, b, 9, 33)))
    c = paint.mix(c, paint.rgb(0x55632f), .75 * moss)
    c = paint.mix(c, paint.rgb(paint.GRASS), glade)
    c = paint.mix(c, paint.rgb(paint.BARE["path"]), way)
    c = paint.mix(c, paint.rgb(paint.BARE["stream"]), bank)
    return h, paint.mix(c, paint.rgb(paint.SECOND["stream"]), water), water


README = """WOOD ELF DISPLAY, 66 x 28 cm

plan.jpg shows where every tray goes. The front of the display is the bottom of the plan.

PRINT THIS FIRST: test_first/
  test_tray_3x2.stl and test_bases_A1-3_A7-9.stl. Put the six bases in, then lift one out by its model.
  The bases are real ones from tray A, so keep them. The small tray is only for the test.

trays/     A to K are the units. W1 to W10 are the woods, with a place for each tree. Print flat.
bases/     the bases for each unit. The 25 mm and 30 mm square ones stand on edge: print them that way, with a
           5 mm brim. The rest print flat.
trees/     every tree has its own base. Print them upright at 0.12 mm layers with a brim, one or two at a time.
scenery/   S1, the stream. Print flat.

Everything fits a 220 x 220 mm bed. No supports.

Each base and tree has its place marked underneath, and the same mark is in the tray. The arrow points to the
front of the tray. Each tray says FRONT underneath, on its front edge. There are no magnet holes.
Number 1 is front left. Count to the right, then go back a row.

Tray A holds 30, with trees taking the place of 12 of the Eternal Guard. That leaves 16 Eternal Guard, Araloth and
the Glade Captain. A_bases_for_tree_places.stl has plain bases for those 12 places if you want to use more models.
"""


def check():
    share = {g: sum(p for _, p, k in LIST if k == g) for g in ("Characters", "Core", "Special", "Rare")}
    total = sum(share.values())
    assert total <= 2000 and share["Characters"] <= 1000 and share["Core"] >= 500 and share["Special"] <= 1000 and share["Rare"] <= 500
    print(total, "points", share)
