"""The army display for the 3D view: site/army.bin, web/army.json and the lists in site/index.html.  python3 web/army_data.py"""
import json
import os
import re
import sys
from multiprocessing import Pool
import fast_simplification
import numpy as np
from scipy.ndimage import gaussian_filter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(R, "tomb_kings"), os.path.join(R, "web")]
import army
import make_army
import paint
from make_data import srgb, wash, write
from person import person
from sand import BASE

STEP, FINE = .8, 2          # mm between points, and how many times finer the hollows are worked out


def piece(job):
    x, y, w, d, p = job
    nx, ny = (int(round((k - .2) / STEP)) + 1 for k in (w, d))
    pad = 6
    fx, fy = ((np.arange(-pad, (n - 1) * FINE + pad + 1)) * (k - .2) / (n - 1) / FINE + a + .1 for n, k, a in ((nx, w, x), (ny, d, y)))
    X, Y = np.meshgrid(fx, fy)
    z, col, _ = army.lay(X, Y)
    z = z + make_army.UP
    low = z - gaussian_filter(z, .9 * FINE / STEP)
    col = wash(col, np.clip(-low / .55 - .1, 0, .75), np.clip(low / .5 - .15, 0, 1))
    cut = (slice(pad, -pad, FINE),) * 2
    X, Y, z, col = X[cut], Y[cut], z[cut], col[cut]
    stands, big = [], []
    if p:
        level = make_army.floors(p)
        if p[0] in make_army.RANKED:                                   # the gap round the block, down to the floor
            s = np.array([q[:4] for q in p[6]])
            a, b, a1, b1 = s[:, 0].min(), s[:, 1].min(), (s[:, 0] + s[:, 2]).max(), (s[:, 1] + s[:, 3]).max()
            e = np.maximum(np.maximum(a - X, X - a1), np.maximum(b - Y, Y - b1))
            gap = (e > 0) & (e < make_army.ROOM)
            z, col = np.where(gap, level[0], z), np.where(gap[..., None], paint.rgb(paint.RIM) * .3, col)
        for a, b, w1, d1, full in p[6]:
            e = np.maximum(np.abs(X - a - w1 / 2) - w1 / 2, np.abs(Y - b - d1 / 2) - d1 / 2)
            line = np.abs(e) <= STEP * .51
            z, col = np.where(line, z - .8, z), np.where(line[..., None], paint.rgb(paint.RIM) * .4, col)
            c = np.array([[a + w1 / 2]]), np.array([[b + d1 / 2]])
            at = [round(float(k), 2) for k in (c[0][0, 0] - x - w / 2, c[1][0, 0] - y - d / 2, army.lay(*c)[0][0, 0] + make_army.UP - .2)]
            if w1 != BASE:
                big.append(at)
            elif full:
                stands.append(at)
    return dict(nx=nx, ny=ny, stands=stands, big=big), np.round(np.clip(z, 0, 60) * 1000).astype("<u2").tobytes(), srgb(col).tobytes()


def lists():
    """Rows for the page: each tray, then the scenery."""
    mm = lambda k: f"{k:.0f}" if abs(k - round(k)) < .3 else f"{k:.1f}"
    li = lambda b, s, href, t: f'      <li><div><b>{b}</b><span>{s}</span></div><a class="btn" download href="{href}">{t}</a></li>'
    trays = []
    for p in army.pieces():
        small = sum(s[2] == BASE for s in p[6])
        spare = sum(not s[4] for s in p[6])
        block = next((b for b in army.BLOCKS if b[0] == p[0]), None)
        says = f"{block[3]} wide and {block[4]} deep" if block else "5 wide and 2 deep, spaced out" if small == 10 else "One 60 x 120 mm base" if not small else f"One 60 x 100 mm base and {small} crew"
        trays.append(li(f"{p[0]}: {p[5].replace(' + ', ', ')}", f"{says}. {mm(p[3])} x {mm(p[4])} mm." + (f" {spare} spare places." if spare else ""),
                        f"stl/army/tray_{p[0]}.zip", f"Download {p[0]}"))
    rest = [li(f"S{i}", f"{mm(r[2] - r[0])} x {mm(r[3] - r[1])} mm.", f"stl/army/S{i}.stl", f"Download S{i}") for i, r in enumerate(army.rest(), 1)]
    return trays, rest


if __name__ == "__main__":
    jobs = [(p[1], p[2], p[3], p[4], p) for p in army.pieces()] + [(a, b, a1 - a, b1 - b, None) for a, b, a1, b1 in army.rest()]
    with Pool() as pool:
        got = pool.map(piece, jobs, 1)
    out, at = [], 0
    with open(R + "/site/army.bin", "wb") as o:                        # for each piece: u16 heights in 1/1000 mm, then u8 red, green, blue
        for i, (job, (info, z, col)) in enumerate(zip(jobs, got)):
            x, y, w, d, p = job
            name = p[0] if p else f"S{i - len(army.pieces()) + 1}"
            out.append(dict(id=name, who=p[5] if p else "", x=round(x + w / 2 - army.WIDE / 2, 2), y=round(y + d / 2 - army.DEEP / 2, 2), w=round(w, 2), d=round(d, 2), at=at, **info))
            col += b"\0" * (len(col) % 2)
            o.write(z + col)
            at += len(z) + len(col)
    json.dump(out, open(R + "/web/army.json", "w"), indent=None, separators=(",", ":"))
    m = person(.3)
    v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=1400)
    write("site/person_small.bin", v + [8, 5, 0], f, np.full((len(v), 3), .3), 600)
    page = open(R + "/site/index.html").read()
    for tag, rows in zip(("trays", "scenery"), lists()):
        page = re.sub(f"(<!-- army {tag} -->\n).*?( *<!-- end -->)", lambda m: m[1] + "\n".join(rows) + "\n" + m[2], page, flags=re.S)
    open(R + "/site/index.html", "w").write(page)
    print(len(out), "pieces,", at // 1024, "KB,", sum(len(p["stands"]) for p in out), "figures")
