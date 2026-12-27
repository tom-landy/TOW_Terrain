"""A plain 30 mm mannequin, only for judging size. It isn't one of the prints."""
import numpy as np
import trimesh
from skimage.measure import marching_cubes


def person(voxel=.18):
    ax = [np.arange(a, b, voxel) for a, b in ((-8, 8), (-5, 5), (-1, 32))]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1)

    def limb(a, b, r0, r1):
        a, b = np.array(a, float), np.array(b, float)
        t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        return np.linalg.norm(P - a - t[..., None] * (b - a), axis=-1) - (r0 + (r1 - r0) * t)

    def blob(c, r):
        q = np.linalg.norm((P - c) / r, axis=-1)
        return (q - 1) * min(r)

    def join(a, b, k):
        h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
        return b + (a - b) * h - k * h * (1 - h)

    d = blob((0, 0, 20.2), (3.5, 2.1, 3.7))                                             # chest
    d = join(d, blob((0, .1, 15), (2.7, 1.9, 2.3)), 1.6)                                # hips
    for s in (-1, 1):
        d = join(d, limb((1.45 * s, 0, 14.2), (1.9 * s, -.35, 8), 1.55, 1.15), .7)      # thigh
        d = join(d, limb((1.9 * s, -.35, 8), (2.2 * s, .3, 1.5), 1.2, .8), .4)
        d = join(d, limb((2.2 * s, .2, .8), (2.5 * s, -1.9, .6), .9, .8), .6)           # foot
        d = join(d, limb((2.9 * s, .1, 21.9), (4.3 * s, .3, 17.6), 1.2, .9), 1.3)       # arm
        d = join(d, limb((4.3 * s, .3, 17.6), (4.5 * s, -1.0, 13.4), .9, .65), .5)
        d = join(d, blob((4.5 * s, -1.3, 12.5), (.7, .8, 1.1)), .4)
    d = join(d, limb((0, 0, 23), (0, -.1, 26), 1.15, 1.0), 1.1)                           # neck
    d = join(d, blob((0, -.2, 27.7), (1.75, 2.0, 2.2)), .6)
    d = np.maximum(d, -P[..., 2])                                                       # flat soles
    v, f, _, _ = marching_cubes(d, 0, spacing=(voxel,) * 3)
    return trimesh.Trimesh(v + [ax[0][0], ax[1][0], ax[2][0]], f[:, ::-1] if trimesh.Trimesh(v, f).volume < 0 else f)
