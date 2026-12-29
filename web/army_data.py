"""An army display for the 3D view: site/army.bin, web/army.json and its lists in site/index.html.  python3 web/army_data.py [wood_elves]"""
import json
import os
import re
import sys
from multiprocessing import Pool
import fast_simplification
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(R, "tomb_kings"), os.path.join(R, "web")]
import army
import make_army
import paint
import stands
from make_data import hollows, srgb, wash, write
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
    z = z + army.UP
    low = z - gaussian_filter(z, .9 * FINE / STEP)
    col = wash(col, np.clip(-low / .55 - .1, 0, .75), np.clip(low / .5 - .15, 0, 1))
    cut = (slice(pad, -pad, FINE),) * 2
    X, Y, z, col = X[cut], Y[cut], z[cut], col[cut]
    stands, big = [], []
    if p:
        level = make_army.floors(p)
        if p[0] in army.RANKED:                                   # the gap round the block, down to the floor
            s = np.array([q[:4] for q in p[6]])
            a, b, a1, b1 = s[:, 0].min(), s[:, 1].min(), (s[:, 0] + s[:, 2]).max(), (s[:, 1] + s[:, 3]).max()
            e = np.maximum(np.maximum(a - X, X - a1), np.maximum(b - Y, Y - b1))
            gap = (e > 0) & (e < make_army.ROOM)
            z, col = np.where(gap, level[0], z), np.where(gap[..., None], paint.rgb(paint.RIM) * .3, col)
        for s in p[6]:
            a, b, w1, d1, what = s
            e = np.maximum(np.abs(X - a - w1 / 2) - w1 / 2, np.abs(Y - b - d1 / 2) - d1 / 2)
            line = np.abs(e) <= STEP * .51
            z, col = np.where(line, z - .8, z), np.where(line[..., None], paint.rgb(paint.RIM) * .4, col)
            c = np.array([[a + w1 / 2]]), np.array([[b + d1 / 2]])
            at = [round(float(k), 2) for k in (c[0][0, 0] - x - w / 2, c[1][0, 0] - y - d / 2, army.lay(*c)[0][0, 0] + army.UP - .2)]
            if what == "tree":                                          # its own base covers this
                z = np.where(e < 0, z - 1.5, z)
                continue
            on = army.stand(s)
            if on == "man":
                stands.append(at)
            elif on:
                big.append(at + [on])
    return dict(nx=nx, ny=ny, stands=stands, big=big), np.round(np.clip(z, 0, 60) * 1000).astype("<u2").tobytes(), srgb(col).tobytes()


def tree(job):
    """A tree in the same form as the fillers in make_data.py."""
    import army_trees
    p, k = job
    m = army_trees.tree(p, k)
    _, x, y, files, ranks, places = army.trees(p)[k]
    v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=9000 if files * ranks == 1 else 30000)
    m = trimesh.Trimesh(v, f, process=False)
    shut = hollows(np.asarray(m.vertices, float), f, np.nan_to_num(np.array(m.vertex_normals)))
    v, f, col = paint.split_sides(v, f, wash(army_trees.colours(p, k, v), np.clip(shut * 1.9 - .12, 0, .85), np.zeros(len(v))))
    data = np.array([len(v), len(f)], "<u4").tobytes() + f.astype("<u4").tobytes() + np.round(np.clip(v, 0, None) * 600).astype("<u2").tobytes() + srgb(col).tobytes()
    at = [x - p[1] - p[3] / 2, y - p[2] - p[4] / 2, make_army.floors(p)[places[0]]]
    return p[0], [round(float(a), 2) for a in at], data


def lists():
    """Rows for the page: each tray, then the scenery."""
    mm = lambda k: f"{k:.0f}" if abs(k - round(k)) < .3 else f"{k:.1f}"
    li = lambda b, s, href, t: f'      <li><div><b>{b}</b><span>{s}</span></div><a class="btn" download href="{href}">{t}</a></li>'
    trays = []
    for p in army.pieces():
        if army.NAME != "army":
            break
        small = sum(s[2] == BASE for s in p[6])
        spare = sum(not s[4] for s in p[6])
        block = next((b for b in army.BLOCKS if b[0] == p[0]), None)
        says = f"{block[3]} wide and {block[4]} deep" if block else "5 wide and 2 deep, spaced out" if small == 10 else "One 60 x 120 mm base" if not small else f"One 60 x 100 mm base and {small} crew"
        trays.append(li(f"{p[0]}: {p[5].replace(' + ', ', ')}", f"{says}. {mm(p[3])} x {mm(p[4])} mm." + (f" {spare} spare places." if spare else ""),
                        f"stl/army/tray_{p[0]}.zip?v=2", f"Download {p[0]}"))
    if army.NAME != "army":
        units, woods = [p for p in army.pieces() if p[0] not in army.WOODS], [p for p in army.pieces() if p[0] in army.WOODS]
        row = lambda p, name, says: li(name, f"{says}. {mm(p[3])} x {mm(p[4])} mm.", f"stl/{army.NAME}/tray_{p[0]}.zip", f"Download {p[0]}")
        trees = lambda p: [t[0].replace("_", " ") for t in army.trees(p)]
        return [row(p, f"{p[0]}: {p[5].replace(' + ', ', ')}", L.SAYS[p[0]]) for p in units], \
               [row(p, p[0], ", ".join(trees(p)).capitalize()) for p in woods] + \
               [li(f"S{i}", f"The stream. {mm(r[2] - r[0])} x {mm(r[3] - r[1])} mm.", f"stl/{army.NAME}/S{i}.stl", f"Download S{i}") for i, r in enumerate(army.rest(), 1)]
    rest = [li(f"S{i}", f"{mm(r[2] - r[0])} x {mm(r[3] - r[1])} mm.", f"stl/army/S{i}.stl?v=2", f"Download S{i}") for i, r in enumerate(army.rest(), 1)]
    return trays, rest


if __name__ == "__main__":
    L = army.use(sys.argv[1]) if sys.argv[1:] else army
    jobs = [(p[1], p[2], p[3], p[4], p) for p in army.pieces()] + [(a, b, a1 - a, b1 - b, None) for a, b, a1, b1 in army.rest()]
    with Pool() as pool:
        got = pool.map(piece, jobs, 1)
    out, at = [], 0
    with open(f"{R}/site/{army.NAME}.bin", "wb") as o:                        # for each piece: u16 heights in 1/1000 mm, then u8 red, green, blue
        for i, (job, (info, z, col)) in enumerate(zip(jobs, got)):
            x, y, w, d, p = job
            name = p[0] if p else f"S{i - len(army.pieces()) + 1}"
            out.append(dict(id=name, who=p[5] if p else "", x=round(x + w / 2 - army.WIDE / 2, 2), y=round(y + d / 2 - army.DEEP / 2, 2), w=round(w, 2), d=round(d, 2), at=at, **info))
            col += b"\0" * (len(col) % 2)
            o.write(z + col)
            at += len(z) + len(col)
        jobs = [(p, k) for p in army.pieces() for k in range(len(army.trees(p)))]
        with Pool() as pool:
            for name, where, data in pool.imap(tree, jobs, 1):
                data += b"\0" * (-len(data) % 4)
                o.write(b"\0" * (-at % 4))
                at += -at % 4
                next(i for i in out if i["id"] == name).setdefault("trees", []).append(dict(at=at, size=len(data), x=where[0], y=where[1], z=where[2]))
                o.write(data)
                at += len(data)
    json.dump(out, open(f"{R}/web/{army.NAME}.json", "w"), indent=None, separators=(",", ":"))
    os.makedirs(R + "/site/stands", exist_ok=True)
    m = person(.3)
    v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=1400)
    write("site/person_small.bin", v + [8, 5, 0], f, np.full((len(v), 3), .3), 600)
    for name in stands.MAKE:
        m = stands.stand_in(name)
        v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=5000)
        write(f"site/stands/{name}.bin", v + [50, 65, 1], f, np.full((len(v), 3), .3), 480)
    page = open(R + "/site/index.html").read()
    for tag, rows in zip(("trays", "scenery"), lists()):
        page = re.sub(f"(<!-- {army.TAG} {tag} -->\n).*?( *<!-- end -->)", lambda m: m[1] + "\n".join(rows) + "\n" + m[2], page, flags=re.S)
    open(R + "/site/index.html", "w").write(page)
    print(len(out), "pieces,", at // 1024, "KB,", sum(len(p["stands"]) for p in out), "figures")
