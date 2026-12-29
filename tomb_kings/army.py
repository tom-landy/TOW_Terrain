"""The whole army on one piece of ground, cut into trays.  python3 army.py [wood_elves] [plan]  draws the plan, and the picture too unless you say plan.

x runs along the front, y from the front (0, the Empire) to the back (sand). Change UNITS and SCENERY when the list
changes: every piece takes its ground from its place on the map, so the ones you don't touch stay the same.
Another army has a file of its own like wood_elves.py, and use() switches to it.
"""
import importlib
import json
import os
import subprocess
import sys
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import paint
from person import person
from stands import stand_in
from sand import BASE, _ease, _field, _grass, _noise, _pebble, _prints, _stones, _cells, ripple

HERE = os.path.dirname(os.path.abspath(__file__))
WIDE, DEEP, EDGE = 721, 354, 4
UP = 4.35           # lifts the ground so the lowest base and the floor under it just fit
_SHINGLE = _stones(76, 64, .40, 55)
NAME, TAG, SHOT = "army", "army", (.05, .16, .95, .8)      # the name of its files, its lists on the page, and how the picture is cropped

# name, front left corner, files, ranks, empty places at the back right, who is in it
BLOCKS = [("A", 269, 68, 6, 6, 0, "35 spearmen + Necrotect"), ("B", 256.5, 226, 8, 4, 0, "30 archers + High Priest + Priest"),
          ("C", 427, 118, 6, 4, 2, "20 warriors + Necrotect + Priest"), ("D", 136, 118, 5, 4, 4, "15 warriors + Priest"),
          ("E", 0, 0, 5, 2, 0, "10 archers"), ("F", 588, 0, 5, 2, 0, "10 archers")]
SKIRMISH = [("G", 133, 0, "10 skirmishers"), ("H", 381.5, 0, "10 skirmishers")]
CARS = [("J", 0, 68, "Chariot"), ("K", 68, 68, "Chariot"), ("L", 585, 68, "Chariot"), ("M", 653, 68, "Chariot"),
        ("N", 188.5, 226, "Tomb King"), ("P", 464.5, 226, "Royal Herald")]
CATS = [("Q", 84.5, 226, "Catapult"), ("R", 532.5, 226, "Catapult")]
RANKED = {b[0] for b in BLOCKS}                              # these share one open pocket


def use(name):
    """Switches to the army in name.py."""
    other = importlib.import_module(name)
    globals().update({k: getattr(other, k) for k in ("NAME", "TAG", "SHOT", "WIDE", "DEEP", "UP", "RANKED", "pieces", "lay", "trees", "WOODS")})
    other.check()
    return other


WOODS = ()


def trees(p):
    """Trees standing on a tray. The Tomb Kings have none."""
    return []


def stand(s):
    """What stands on a place: "man", one of the figures in stands.py, or None."""
    w, d, what = s[2:]
    if what is False or what == "tree":
        return None
    return what if what is not True else "man" if w == BASE else "chariot" if d == 120 else "catapult"


def pieces():
    """Each tray: name, x, y, width, depth, what it holds, and its base spots (x, y, w, d, filled)."""
    out = []
    for n, x, y, files, ranks, spare, who in BLOCKS:
        spots = [(x + EDGE + BASE * f, y + EDGE + BASE * r, BASE, BASE, r < ranks - 1 or f < files - spare) for r in range(ranks) for f in range(files)]
        out.append((n, x, y, files * BASE + 2 * EDGE, (68 if ranks == 2 else ranks * BASE + 2 * EDGE), who, spots))       # the small archer trays are as deep as the skirmish trays
    for n, x, y, who in SKIRMISH:
        spots = [(x + 3 + 39 * f + 19.5 * r, y + 3 + 37 * r, BASE, BASE, True) for r in range(2) for f in range(5)]
        out.append((n, x, y, 206.5, 68, who, spots))
    for n, x, y, who in CARS:
        out.append((n, x, y, 68, 128, who, [(x + 4, y + 4, 60, 120, True)]))
    for n, x, y, who in CATS:
        out.append((n, x, y, 104, 128, who, [(x + 6, y + 24, 60, 100, True)] + [(x + 73, y + 14 + 36 * k, BASE, BASE, True) for k in range(3)]))
    return out


def lay(x, y):
    """Height, colour and wetness anywhere on the map."""
    wob = 14 * np.sin(x / 61 + 1) + 9 * np.sin(x / 27 + y / 40) + 7 * _noise(x, y, 30, 91)
    sand = _ease((y + wob - 105) / 135)                                       # 0 Empire, 1 desert
    # the river comes in on the left behind the front units and leaves at the front right
    line = 214 - .29 * x + 15 * np.sin(x / 88 + .5) + 5 * np.sin(x / 33)
    off = np.abs(y - line) * .96 - (17 + 3 * np.sin(x / 47) + 1.2 * np.sin(x / 13))
    water = 1 - _ease(off / 1.4 + .5)
    bank = np.exp(-((off - 2.6) / 3.4) ** 4) * (1 - water)
    # the road the army marches down, with a ford
    road = x - 372 - 26 * np.sin(y / 74 + .4)
    way = (1 - _ease((np.abs(road) - 21 + 1.6 * np.sin(y / 7) + np.sin(y / 3.7)) / 3 + .5)) * (1 - water)
    # ploughed fields, front left and front right
    turned = x * .95 + y * .3
    left = _ease((330 - x - .12 * y + 3 * np.sin(y / 9)) / 4) * _ease((line - 34 - y) / 5)
    left = left * _ease((x + .25 * y - 14 - 2 * np.sin(y / 6)) / 4)
    right = _ease((x - 425 + .2 * y + 3 * np.sin(y / 8)) / 4) * _ease((y - line - 30) / 5) * _ease((690 - x) / 4)
    plough = np.maximum(left, right) * (1 - way)
    grass = _grass(x, y)
    dirt = .15 * _noise(x, y, 8, 71) - .1 + _pebble(x, y, .1) + _prints(x, y, .35) * _ease((13 - np.abs(road)) / 3)
    for s in (-1, 1):
        dirt = dirt - .6 * np.exp(-((road - s * 13) / 1.8) ** 4)
    rows = _field(np.where(left > right, turned, y * 1.0 + 400), np.where(left > right, y, x))
    d, e, r = _cells(_SHINGLE, x, y)
    shingle = .5 * np.sqrt(np.clip(1 - (d / (.72 + .4 * r)) ** 2, 0, 1)) - .2
    land = grass * (1 - way) + dirt * way
    land = land * (1 - plough) + rows * plough
    land = land * .8 - 1.7 * sand
    dune = .5 * np.sin(y / 17 + x / 60 + 1.2 * np.sin(x / 45)) * _ease((y - 170) / 120)
    dry = ripple(x, y, "mixed") * 1.1 - 1.6 * (1 - sand)
    bare = np.clip(.5 + (land - dry) / .7, 0, 1)
    h = dry + (land - dry) * bare
    h = h * (1 - bank) + shingle * bank
    flow = .16 * np.sin((x * .29 + y) * .55 + 2.5 * _noise(x, y, 17, 73)) + .06 * np.sin(x * .5 + 3 * np.sin(y / 5))
    h = h * (1 - water) + (flow - .75) * water
    h = h + .35 * np.sin(x / 95) * np.sin(y / 70 + 1) + dune - .35 * np.exp(-(off / 14) ** 2)
    c = paint.mix(paint.rgb(paint.GRASS), paint.rgb(paint.BARE["lane"]), way)
    c = paint.mix(c, paint.rgb(paint.BARE["field"]), plough)
    c = paint.mix(paint.rgb(paint.SAND), c, bare)
    c = paint.mix(c, paint.rgb(paint.BARE["stream"]) * 1.2, bank)
    return h, paint.mix(c, paint.rgb(paint.SECOND["stream"]), water), water


def grid(x0, y0, x1, y1, step, spots=()):
    x, y = (np.linspace(a, b, round((b - a) / step) + 1) for a, b in ((x0 + .2, x1 - .2), (y0 + .2, y1 - .2)))
    X, Y = np.meshgrid(x, y)
    z, col, wet = lay(X, Y)
    z = z + UP
    for a, b, w, d, what in spots:                                      # flatter where a model stands, and a line round each base
        e = np.maximum(np.abs(X - a - w / 2) - w / 2, np.abs(Y - b - d / 2) - d / 2)
        line = np.abs(e) < step * .8
        z, col = np.where(line, z - 1.6, z), np.where(line[..., None], paint.rgb(paint.RIM) * .25, col)
        if what == "tree":                                           # its own base covers this
            z = np.where(e < 0, z - 1.5, z)
    for k in (0, -1):
        z[k], z[:, k] = 0, 0
        col[k], col[:, k], wet[k], wet[:, k] = paint.rgb(paint.RIM), paint.rgb(paint.RIM), 0, 0
    n = len(x)
    a = (np.arange(len(y) - 1)[:, None] * n + np.arange(n - 1)).ravel()
    return dict(v=np.stack([X, Y, z], -1).reshape(-1, 3), f=np.stack([a, a + 1, a + n + 1, a + n], 1), col=col.reshape(-1, 3), wet=wet.ravel(), kind="sand")


def rest():
    """What the trays leave free, as rectangles: the scenery pieces."""
    P = pieces()
    xs, ys = (sorted({0, m} | {round(p[i] + s * p[i + 2], 1) for p in P for s in (0, 1)}) for i, m in ((1, WIDE), (2, DEEP)))
    free = {(i, j) for i in range(len(xs) - 1) for j in range(len(ys) - 1)
            if not any(p[1] - .1 < (xs[i] + xs[i + 1]) / 2 < p[1] + p[3] + .1 and p[2] - .1 < (ys[j] + ys[j + 1]) / 2 < p[2] + p[4] + .1 for p in P)}
    out = []
    while free:                                                      # biggest rectangle first
        best = None
        for i, j in free:
            top = 99
            for i1 in range(i, len(xs) - 1):
                k = j
                while (i1, k) in free:
                    k += 1
                top = min(top, k)
                if top <= j:
                    break
                size = (xs[i1 + 1] - xs[i]) * (ys[top] - ys[j])
                if best is None or size > best[0]:
                    best = size, i, j, i1 + 1, top
        _, i, j, i1, j1 = best
        free -= {(a, b) for a in range(i, i1) for b in range(j, j1)}
        out.append((xs[i], ys[j], xs[i1], ys[j1]))
    return out


def check():
    P = pieces()
    for i, p in enumerate(P):
        assert p[1] >= 0 and p[2] >= 0 and p[1] + p[3] <= WIDE + .01 and p[2] + p[4] <= DEEP + .01, p[0] + " is off the map"
        assert max(p[3:5]) <= 220, p[0] + " is too big for the bed"
        for q in P[:i]:
            assert not (p[1] < q[1] + q[3] - .01 and q[1] < p[1] + p[3] - .01 and p[2] < q[2] + q[4] - .01 and q[2] < p[2] + p[4] - .01), p[0] + q[0] + " overlap"
    small = [s for p in P for s in p[6] if s[2] == BASE]
    print(len(P), "trays,", sum(stand(s) == "man" for s in small), "models on 25 mm bases,", sum(s[4] is False for s in small), "spare places,", len(rest()), "scenery pieces")
    return P


def plan(path):
    s = 3
    X, Y = np.meshgrid(np.arange(0, WIDE, 1 / s), np.arange(0, DEEP, 1 / s))
    h, c, _ = lay(X, Y)
    gy, gx = np.gradient(h, 1 / s)
    c = np.clip(c * np.clip(1 + .7 * (gx - gy), .4, 1.7)[..., None], 0, 1)
    c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    im = Image.fromarray((c[::-1] * 255).astype("u1"))
    d = ImageDraw.Draw(im, "RGBA")
    font = lambda n: ImageFont.truetype("DejaVuSans-Bold.ttf", n)
    box = lambda x, y, w, e: [x * s, (DEEP - y - e) * s, (x + w) * s, (DEEP - y) * s]
    for a, b, a1, b1 in rest():
        d.rectangle(box(a, b, a1 - a, b1 - b), outline=(255, 255, 255, 110), width=2)
    for n, x, y, w, e, who, spots in pieces():
        d.rectangle(box(x, y, w, e), fill=(20, 24, 34, 40), outline=(255, 255, 255, 255), width=5)
        for a, b, sw, sd, full in spots:
            d.rectangle(box(a + .6, b + .6, sw - 1.2, sd - 1.2), fill=(70, 120, 50, 190) if full == "tree" else (20, 24, 34, 70) if full else (240, 190, 90, 150), outline=(255, 255, 255, 120), width=1)
        lines, t = [n], ""
        if not who:                                                  # woods
            d.text(((x + 5) * s, (DEEP - y - 4) * s), n, font=font(30), fill="white", anchor="ls", stroke_width=4, stroke_fill=(20, 24, 34))
            continue
        for word in who.split():
            if d.textlength(t + " " + word, font=font(22)) > w * s - 24:
                lines.append(t.strip())
                t = ""
            t += " " + word
        lines.append(t.strip())
        cy = (DEEP - y - e / 2) * s - (44 + 27 * (len(lines) - 1)) / 2
        for k, l in enumerate(lines):
            d.text(((x + w / 2) * s, cy), l, font=font(40 if not k else 22), fill="white", anchor="ma", stroke_width=4, stroke_fill=(20, 24, 34))
            cy += 46 if not k else 27
    im.save(path)


def picture(out, w=2400, step=.45):
    body, parts = person(.3), []
    for p in pieces():
        n, x, y, pw, pd, _, spots = p
        parts.append(grid(x, y, x + pw, y + pd, step, spots))
        for s in spots:
            cx, cy, what = s[0] + s[2] / 2, s[1] + s[3] / 2, stand(s)
            z = float(lay(np.array([[cx]]), np.array([[cy]]))[0][0, 0]) + UP - .2
            if what == "man":
                parts.append(dict(v=body.vertices + [cx, cy, z], f=body.faces, kind="figure"))
            elif what:
                m = stand_in(what)
                parts.append(dict(v=m.vertices + [cx, cy, z], f=m.faces, kind="figure"))
        if trees(p):
            import army_trees
            parts += [army_trees.painted(p, k) for k in range(len(trees(p)))]
    parts += [grid(*r, step) for r in rest()]
    with tempfile.TemporaryDirectory() as tmp:
        names = [f"{tmp}/{i}.npz" for i in range(len(parts))]
        for name, p in zip(names, parts):
            np.savez(name, **p)
        json.dump({"parts": names, "out": out, "w": w, "h": w * 5 // 8, "from": (-.32, -1, .78), "light": (-105, -38, 62), "samples": 9}, open(f"{tmp}/job.json", "w"))
        run = subprocess.run([os.environ.get("BPY", sys.executable), f"{HERE}/render.py", f"{tmp}/job.json"], capture_output=True, text=True)
        if not os.path.exists(out):
            raise RuntimeError(run.stdout[-1500:] + run.stderr[-3000:])


def save(im, name):
    for size, folder in ((min(im.width, 2400), ""), (900, "small/")):
        im.convert("RGB").resize((size, round(im.height * size / im.width)), Image.LANCZOS).save(f"{HERE}/preview/{folder}{name}.jpg", quality=86, optimize=True, progressive=True)


if __name__ == "__main__":
    sys.modules["army"] = sys.modules[__name__]
    for a in sys.argv[1:]:
        if a != "plan":
            use(a)
    check()
    with tempfile.TemporaryDirectory() as tmp:
        plan(tmp + "/plan.png")
        save(Image.open(tmp + "/plan.png"), NAME + "_plan")
        if "plan" not in sys.argv:
            picture(tmp + "/army.png", 2700)
            im = Image.open(tmp + "/army.png")
            w, h = im.size
            save(im.crop(tuple(int(a * b) for a, b in zip(SHOT, (w, h, w, h)))), NAME)
