"""Trees and stones for an army display, each on its own base cut from the map. Worked out once and kept in .trees/."""
import hashlib
import os
import zlib
import numpy as np
import trimesh
import army
import make_army
import paint
from make_bases import GAP
from make_filler import FILLERS
from sand import BASE, _ease, _noise
from sculpt import Grid

KEPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".trees")
# the sculpt each one uses, and how high above the ground its leaves start
KINDS = dict(oak=("tree_14", 99), pine=("tree_17", 35), dead_trunk=("tree_21", 99), young_pine=("tree_25", 31), birch=("tree_29", 99),
             twisted=("tree_20", 99), leafy=("apple_17", 32), hollow_oak=("great_oak", 99), fallen_tree=("fallen_tree", 99), standing_stones=("standing_stones", 99))


class Spot(Grid):
    """A sculpting grid whose ground is a piece of the army's map."""

    def __init__(self, files, ranks, x0, y0, floor, height, turn):
        self.x0, self.y0, self.floor = x0, y0, floor
        super().__init__(files, ranks, 1, 1, height, [], turn=turn)

    def surface(self, x, y, bare=False):
        x, y = (np.clip(np.asarray(k, float), GAP / 2, s - GAP / 2) for k, s in ((x, self.sx), (y, self.sy)))
        return army.lay(x + self.x0, y + self.y0)[0] + army.UP - self.floor


def tree(p, k):
    """Tree k of a tray, from its front left corner, with the bottom at 0."""
    kind, x, y, files, ranks, places = army.trees(p)[k]
    floor = make_army.floors(p)[places[0]]
    marks = [(make_army.label(p, i), p[6][i][0] + p[6][i][2] / 2 - x, p[6][i][1] + p[6][i][3] / 2 - y) for i in places]
    ground = army.lay(*np.meshgrid(np.arange(x, x + files * BASE, 1.), np.arange(y, y + ranks * BASE, 1.)))[0]
    code = open(os.path.join(os.path.dirname(KEPT), "army_trees.py")).read().split("def painted")[0]
    key = hashlib.md5(repr((kind, x, y, floor, army.UP, marks, zlib.crc32(np.round(ground, 3).tobytes()), code)).encode()).hexdigest()[:16]
    path = f"{KEPT}/{kind}_{key}.stl"
    if not os.path.exists(path):
        sculpt = FILLERS[KINDS[kind][0]]
        turn = 0 if files * ranks > 1 else (int(x) * 37 + int(y) * 61) % 360         # no two single trees face the same way
        g = Spot(files, ranks, x, y, floor, sculpt[5] - 3, turn)
        g.marks = lambda: make_army.mark_all(marks)
        g.detail = .05
        sculpt[6](g)
        os.makedirs(KEPT, exist_ok=True)
        m = g.mesh()
        m.export(path + ".part", file_type="stl")
        os.replace(path + ".part", path)
    return trimesh.load(path)


def colours(p, k, v):
    """Bark, leaves, stone and moss for points on a tree."""
    kind, x, y, files, ranks, places = army.trees(p)[k]
    X, Y = v[:, 0].astype(float) + x, v[:, 1].astype(float) + y
    h, ground, _ = army.lay(X, Y)
    up = v[:, 2] - (h + army.UP - make_army.floors(p)[places[0]])
    name, leaves = KINDS[kind]
    bark = paint.rgb(paint.MADE_OF.get(name, paint.BARK))
    moss = _ease((26 - up) / 30) * _ease(.45 + 1.1 * _noise(X + up, Y - up, 11, 5))
    c = paint.mix(np.broadcast_to(bark, (len(v), 3)), paint.rgb(0x55632f), .75 * moss)
    green = {"leafy": 0x5f7a34, "young_pine": 0x56703c}.get(kind, paint.NEEDLES)
    c = np.where((up > leaves)[:, None], paint.rgb(green), c)
    return ground + (c - ground) * np.clip((up - .15) / .5, 0, 1)[:, None]


def painted(p, k):
    """A tree in its place on the map, for the picture."""
    m = tree(p, k)
    _, x, y, _, _, places = army.trees(p)[k]
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 1.2, max_iter=12)
    m = trimesh.Trimesh(v, f)
    v, f, c = paint.split_sides(np.asarray(m.vertices), np.asarray(m.faces), colours(p, k, m.vertices))
    return dict(v=v + [x, y, make_army.floors(p)[places[0]]], f=f, col=c, wet=np.zeros(len(v)), kind="paint")
