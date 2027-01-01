"""Fine mown grass and windblown autumn leaves at the western edge of East Park."""

import json
from pathlib import Path

import numpy as np
import shapely as sh
from autumn_litter import mesh
from grove_floor import AREAS, sheets
from scipy.spatial import cKDTree

CENTRE = np.array([-940.5, 1348.5])
TRUNKS = Path("runs/grove/SurveyPortrait02/trees.json")


def lawn(p):
    """Snap to the surveyed grass skin. Erode the perimeter, never the internal seams."""
    points = sh.points(p)
    index = sh.STRtree(points)
    avoid = np.zeros(len(p), bool)
    low, high = p.min(0) - 1, p.max(0) + 1
    grass = []
    for role, tri in sheets():
        if role == "ground":
            continue
        tri = tri[((tri.max(1)[:, :2] > low) & (tri.min(1)[:, :2] < high)).all(1)]
        if not len(tri):
            continue
        if role == "grass":
            grass.append(tri)
        else:
            paths = sh.polygons(tri[:, :, :2])
            avoid[index.query(paths, "dwithin", distance=0.14)[1]] = True
    tri = np.concatenate(grass)
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flat = abs(normal[:, 2]) > 1e-7
    tri, normal = tri[flat], normal[flat]
    faces = sh.polygons(tri[:, :, :2])
    turf = sh.buffer(sh.union_all(faces), -0.122)
    sh.prepare(turf)
    valid = sh.contains_xy(turf, *p.T) & ~avoid
    j, i = index.query(faces, "intersects")
    gradient = -normal[j, :2] / normal[j, 2:]
    z = tri[j, 0, 2] + ((p[i] - tri[j, 0, :2]) * gradient).sum(1)
    height = np.full(len(p), -np.inf)
    slope = np.zeros_like(p)
    order = np.argsort(z)
    height[i[order]] = z[order]
    slope[i[order]] = gradient[order]
    return height, slope, valid & np.isfinite(height)


def blades(rng, p, height, slope):
    # Six individual blades per tiller. Soil moisture and wear vary across
    # the sward at several scales. Retain short, faded patches in the mix.
    x, y = (p - CENTRE).T
    vigour = (
        0.53
        + 0.17 * np.sin(x * 1.36 + y * 0.68)
        + 0.12 * np.cos(y * 2.9 - x * 1.66)
        + 0.09 * np.sin(x * 7.63 + y * 4.09)
        + rng.normal(0, 0.12, len(p))
    ).clip(0, 1)
    tint = [157, 139, 83] + vigour[:, None] * [-79, -29, -29]
    tint *= rng.uniform(0.76, 1.22, (len(p), 1))
    per = 6
    count = len(p) * per
    a = rng.uniform(0, np.pi * 2, (len(p), 1)) + np.arange(per) * np.pi * 2 / per
    a = a.ravel() + rng.normal(0, 0.25, count)
    spread = np.column_stack([np.cos(a), np.sin(a)])
    offset = spread * rng.uniform(0.002, 0.019, (count, 1))
    anchor = np.repeat(p, per, axis=0) + offset
    base = (
        np.repeat(height, per) + (np.repeat(slope, per, axis=0) * offset).sum(1) - 0.004
    )
    length = np.repeat(0.027 + 0.028 * vigour, per) * rng.uniform(0.75, 1.21, count)
    lean = spread * rng.uniform(0.14, 0.67, (count, 1)) + [0.08, 0.03]
    tip = anchor + length[:, None] * lean
    edge = spread[:, ::-1] * [-1, 1] * rng.uniform(0.0025, 0.0048, (count, 1))
    xyz = np.stack(
        [
            np.column_stack([anchor + edge, base]),
            np.column_stack([anchor - edge, base]),
            np.column_stack([tip, base + length]),
        ],
        axis=1,
    )
    rgb = np.repeat(tint, per, axis=0) * rng.uniform(0.86, 1.14, (count, 1))
    return xyz, rgb


def build(m):
    rng = np.random.default_rng(468721)
    # Feather the patch into the existing turf around the lawn.
    candidates = np.vstack(
        [
            rng.normal(CENTRE, (4.46, 3.38), (21000, 2)),
            rng.normal(CENTRE, (6.5, 6.5), (8000, 2)),
        ]
    )
    candidates = rng.permutation(candidates)
    trees = np.array(
        [
            (x, y)
            for k, rows in json.loads(TRUNKS.read_bytes()).items()
            if "_bark_" in k
            for x, y, *_ in rows
        ]
    )
    nearby = trees[np.linalg.norm(trees - CENTRE, axis=1) < 10]
    drops = np.repeat(nearby, 180, axis=0)
    drops += rng.normal((1.2, 0.26), (2.75, 2.12), drops.shape)
    drops = np.vstack([drops, rng.normal(CENTRE, (3.96, 3.15), (125, 2))])
    p = np.vstack([drops, candidates])
    z, slope, valid = lawn(p)
    valid &= cKDTree(trees).query(p)[0] > 0.42
    old = np.load(AREAS / "leaves.npz")["centres"][:, :2]
    ids = np.flatnonzero(valid[: len(drops)] & (cKDTree(old).query(drops)[0] > 0.24))
    pairs = cKDTree(p[ids]).query_pairs(0.22, output_type="ndarray")
    ids = np.delete(ids, np.unique(pairs[:, 1]))[:375]
    sample = np.column_stack([p[ids], z[ids], rng.integers(0, 5, len(ids))])
    # Some blades poke through the folded edges of the fallen leaves.
    xyz, rgb = mesh(rng, lambda _: (sample, z[ids] + 0.009, slope[ids]))
    m.parts["litter"].extend(zip(xyz, rgb))
    ok = np.flatnonzero(valid[len(drops) :]) + len(drops)
    pairs = cKDTree(p[ok]).query_pairs(0.029, output_type="ndarray")
    ok = np.delete(ok, np.unique(pairs[:, 1]))[:16000]
    grass, tones = blades(rng, p[ok], z[ok], slope[ok])
    m.parts["litter"].extend(zip(grass, tones))
    print("East Park blades", len(grass), "leaves", len(sample))
