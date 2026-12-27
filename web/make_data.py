"""Compact viewer data for the site: site/sand/, site/fillers/, site/trays/ and site/person.bin.  Needs embreex."""
import json, os, sys
from multiprocessing import Pool
import numpy as np, trimesh, fast_simplification
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import gaussian_filter, map_coordinates
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(R, "tomb_kings"))
from sand import BASE, FILES, RANKS, STYLES, sand_height
from make_bases import GAP
from make_filler import FILLERS, style_of
from person import person
import make_tray as tray
import paint

N = 112                                  # samples per side, 16-bit heights in 1/1000 mm
FINE = .125                              # grid for finding the hollows in the ground
DARK = np.array([[.36, .25, .17]])       # what a dark wash does to a colour


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.round(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255).astype("u1")


def wash(colour, deep, high):
    """Darkens hollows and lightens raised edges, both 0 to 1, like a wash and a drybrush."""
    colour = colour * (1 - deep[..., None] * (1 - DARK)) * (1 + .3 * high[..., None])
    return colour


def ground_colours(style):
    """A function giving the painted colour anywhere on the unit."""
    x, y = np.meshgrid(np.arange(0, FILES * BASE, FINE), np.arange(0, RANKS * BASE, FINE))
    h = sand_height(x, y, style)
    d = h - gaussian_filter(h, .9 / FINE, mode="wrap")
    deep, high = np.clip(-d / .55 - .1, 0, .75), np.clip(d / .5 - .15, 0, 1)

    def at(a, b):
        where = [np.ravel(b) / FINE, np.ravel(a) / FINE]
        lo, hi = (map_coordinates(k, where, order=1, mode="grid-wrap").reshape(np.shape(a)) for k in (deep, high))
        return wash(paint.ground_at(style, a, b)[0], lo, hi)
    return at


def hollows(v, f, n, rays=48, reach=2.4):
    """How shut in each point is within a couple of mm, 0 to 1."""
    scene = rtcore_scene.EmbreeScene()
    TriangleMesh(scene, v[f].astype("f4"))
    rng = np.random.default_rng(1)
    hit = np.zeros(len(v))
    for _ in range(rays):
        d = rng.standard_normal(v.shape)
        d = n + d / np.linalg.norm(d, axis=1)[:, None]                  # more rays straight out than sideways
        d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        away = scene.run((v + n * .06).astype("f4"), d.astype("f4"), query="DISTANCE")
        hit += np.clip(1 - away / reach, 0, 1)
    return hit / rays


def sand_data(style):
    s = np.linspace(GAP / 2, BASE - GAP / 2, N)
    x, y = np.meshgrid(s, s)
    X = np.stack([x + f * BASE for r in range(RANKS) for f in range(FILES)])
    Y = np.stack([y + r * BASE for r in range(RANKS) for f in range(FILES)])
    colours = ground_colours(style)
    with open(os.path.join(R, f"site/sand/{style}.bin"), "wb") as o:      # heights, then u8 red, green, blue
        np.round(np.stack([sand_height(a, b, style) for a, b in zip(X, Y)]) * 1000).astype("<u2").tofile(o)
        srgb(np.stack([colours(a, b) for a, b in zip(X, Y)])).tofile(o)
    for kind, t in tray.TRAYS.items():
        m = tray.tri(tray.tray(kind, style))
        v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=min(80000, len(m.faces) - 1))
        x, y = v[:, 0].astype(float), v[:, 1].astype(float)
        known = {}

        def layer(k):
            turn = iter(range(len(t.spots)))

            def value(a, b):
                i = next(turn)
                if i not in known:
                    known[i] = colours(a, b)
                return known[i][:, k]
            return tray.blend(t, x, y, value)
        col = np.stack([layer(k) for k in range(3)], 1)
        col[np.minimum(np.minimum(x, x.max() - x), np.minimum(y, y.max() - y)) < .05] = paint.rgb(paint.RIM)
        write(f"site/trays/{kind}_{style}.bin", v, f, col, 250)           # 1/250 mm because it is wider


def write(path, v, f, col, scale):
    """Counts, u32 faces, u16 xyz in 1/scale mm, u8 red, green, blue."""
    with open(os.path.join(R, path), "wb") as o:
        np.array([len(v), len(f)], "<u4").tofile(o)
        f.astype("<u4").tofile(o)
        np.round(np.clip(v, 0, None) * scale).astype("<u2").tofile(o)
        srgb(col).tofile(o)


def filler_data(name):
    fn, files, ranks, file0, rank0, *_rest = FILLERS[name]
    m = trimesh.load(os.path.join(R, f"tomb_kings/stl/{fn}.stl"))
    v, f = m.vertices.astype("f4"), m.faces
    goal = 130000 if files * ranks > 1 else 50000
    if len(f) > goal:
        v, f = fast_simplification.simplify(v, f, target_count=goal)
    m = trimesh.Trimesh(v, f, process=False)
    n = np.nan_to_num(np.array(m.vertex_normals))
    shut = hollows(np.asarray(m.vertices, float), f, n)
    curve = np.zeros(len(v))                                             # raised edges: neighbours sit below the surface
    e = m.edges_unique
    d = ((v[e[:, 1]] - v[e[:, 0]]) * n[e[:, 0]]).sum(1), ((v[e[:, 0]] - v[e[:, 1]]) * n[e[:, 1]]).sum(1)
    count = np.bincount(e.ravel(), minlength=len(v))
    long = np.linalg.norm(v[e[:, 1]] - v[e[:, 0]], axis=1) + 1e-6
    curve = (np.bincount(e[:, 0], -d[0] / long, len(v)) + np.bincount(e[:, 1], -d[1] / long, len(v))) / np.maximum(count, 1)
    col = wash(paint.filler_colours(name, v), np.clip(shut * 1.9 - .12, 0, .85), np.clip(curve * 2.5 - .2, 0, 1))
    v, f, col = paint.split_sides(v, f, col)
    write(f"site/fillers/{name}.bin", v, f, col, 600)
    out = dict(stl=fn + ".stl", files=files, ranks=ranks, file=file0, rank=rank0, style=style_of(name))
    free = _rest[3].get("free") if len(_rest) > 3 and _rest[3] else None
    if free:
        out["free"] = free                      # squares inside the block left for models
    return out


if __name__ == "__main__":
    for d in ("sand", "fillers", "trays"):
        os.makedirs(os.path.join(R, "site", d), exist_ok=True)
    names, only = list(FILLERS), sys.argv[1:]                # give names to redo only those
    with Pool(4) as pool:
        got = pool.map_async(filler_data, [n for n in names if not only or n in only], 1)
        pool.map(sand_data, [s for s in STYLES if not only or s in only], 1)
        got = got.get()
    m = person(.3)
    v, f = fast_simplification.simplify(m.vertices.astype("f4"), m.faces, target_count=5000)
    write("site/person.bin", v + [8, 5, 0], f, np.full((len(v), 3), .3), 600)
    if not only:
        json.dump(dict(zip(names, got)), open(os.path.join(R, "web/fillers.json"), "w"), indent=1)
        json.dump({kind: dict(files=t.files, ranks=t.ranks, width=t.sx, depth=t.sy, floor=tray.FLOOR,
                              spots=[dict(r=r, f=f, x=x + BASE / 2 - t.sx / 2, y=y + BASE / 2 - t.sy / 2) for r, f, x, y in t.spots])
                   for kind, t in tray.TRAYS.items()}, open(os.path.join(R, "web/trays.json"), "w"), indent=1)
