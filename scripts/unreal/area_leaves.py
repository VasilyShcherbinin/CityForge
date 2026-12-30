"""Wind-aligned autumn drifts beyond the marina, in ENU metres."""

import json
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh
from area_views import OUT, area
from autumn_litter import ROOT, mesh
from exclude_union import DATA, array
from scipy.spatial import cKDTree

GOAL = 40000


def origins():
    # Read back the actual Urban and Realm trunk positions from Autumn03.
    # Trees in the previous study already have drifts. New street trees
    # around Chapel and Terminus can still fall inside that old footprint.
    source = Path("runs/autumn/SurveyAutumn03/trees.json")
    trees = [
        [x, y, z, width, 0]
        for name, poses in sorted(json.loads(source.read_bytes()).items())
        if "_bark_" in name
        for x, y, z, width, *_ in poses
        if abs(x) >= 475 or abs(y) >= 455
    ]
    extra = [
        [x, y, z, width, 1]
        for name, poses in sorted(
            json.loads((OUT / "layout.json").read_bytes()).items()
        )
        if name.startswith("Tree")
        for x, y, z, _, _, _, width, *_ in poses
    ]
    return np.array(trees + extra)


def candidates(rng):
    # Two clumps per crown. Their long axes follow the same prevailing wind
    # as the marina study. Keep some loose leaves well beyond the tree pit.
    trees = np.repeat(origins(), 2, axis=0)
    n = len(trees)
    drifts = trees[:, :2] + rng.normal((0.85, 0.25), (2.1, 1.9), (n, 2)) * trees[:, 3:4]
    xy = drifts[:, None] + rng.normal(size=(n, 12, 2)) @ [[1.16, 0.37], [-0.12, 0.42]]
    xy[:, 0] = trees[:, :2] + rng.normal(size=(n, 2)) * 3.2
    pts = xy.reshape(-1, 2)
    origin = np.repeat(np.arange(n), 12)
    col, row = np.floor(pts * [2, -2] + [4480, 3200]).astype(int).T
    ok = (
        (col > 20)
        & (row > 20)
        & (col < 6860)
        & (row < 4100)
        & (
            (pts[:, 0] < -479)
            | (pts[:, 0] > 219)
            | (pts[:, 1] < -241)
            | (pts[:, 1] > 247)
        )
    )
    pts, col, row, origin = (v[ok] for v in (pts, col, row, origin))
    grid = np.fromfile(OUT / "ground.bin", "u1", count=4120 * 6880).reshape(4120, 6880)
    # Reject solid cells and the road interior. Deposits are more likely
    # along the outer verge than on lawns far from a street.
    interior = grid[row, col] == 2
    near = interior.copy()
    for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        interior &= grid[row + 2 * j, col + 2 * i] == 2
        for distance in (3, 8, 13):
            near |= grid[row + distance * j, col + distance * i] == 2
    previous = fbx(ROOT / "Saved/Autumn/Litter/SM_R_Autumn_plain.fbx")[::8, 2, :2]
    valid = (
        ~interior
        & (grid[row, col] != 1)
        & (cKDTree(previous).query(pts, distance_upper_bound=0.2)[0] > 0.115)
    )
    # Give each clump a common priority to preserve coherent groups when
    # selecting a subset. Keep park interiors less dense.
    weight = (
        rng.random(n)[origin]
        + 0.115 * rng.random(len(pts))
        + 0.29 * near
        + 0.24 * trees[origin, 4]
    )
    tone = rng.integers(0, 5, n)[origin]
    return np.column_stack([pts, trees[origin, 2], tone, weight])[valid]


def fbx(path):
    return array(path.read_bytes(), "Vertices").reshape(-1, 3, 3) / 100


def sheets():
    for role in ("asphalt", "ground", "grass"):
        for path in sorted(DATA.glob(f"CF_*_{role}_*.fbx")):
            yield role, fbx(path)
    for path in sorted((ROOT / "Saved/StreetInputs").glob("SM_CF_Road_*.fbx")):
        yield "avoid", fbx(path)
    for path in (Path("runs/realm/street.npz"), OUT / "kerbs.npz"):
        with np.load(path) as details:
            if "paving" in details:
                yield "paving", details["paving"]
            yield "avoid", details["cast"]


def place(rng):
    sample = candidates(rng)
    p = sample[:, :2]
    index = sh.STRtree(sh.points(p))
    height = np.full(len(p), -np.inf)
    slope = np.zeros_like(p)
    safe = np.zeros(len(p), bool)
    avoid = np.zeros(len(p), bool)
    for role, tri in sheets():
        # Work one source mesh at a time instead of holding the whole city.
        normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        valid = abs(normal[:, 2]) > 1e-7
        tri, normal = tri[valid], normal[valid]
        polygons = sh.polygons(tri[:, :, :2])
        if role == "avoid":
            # Existing kerbs, grilles, ironwork and line markings.
            avoid[index.query(polygons, "dwithin", distance=0.12)[1]] = True
            continue
        jj, ii = index.query(polygons, "intersects")
        if not len(ii):
            continue
        gradient = -normal[jj, :2] / normal[jj, 2:]
        z = tri[jj, 0, 2] + ((p[ii] - tri[jj, 0, :2]) * gradient).sum(axis=1)
        order = np.lexsort((-z, ii))
        hit = order[np.r_[True, np.diff(ii[order]) != 0]]
        hit = hit[z[hit] > height[ii[hit]]]
        ids = ii[hit]
        height[ids] = z[hit]
        slope[ids] = gradient[hit]
        # A leaf fits inside a 12 cm radius disc. Avoid projecting beyond
        # a support triangle into a kerb or down a steep bank.
        corners = tri[jj[hit], :, :2]
        edges = np.roll(corners, 1, axis=1) - corners
        delta = p[ids, None] - corners
        area = edges[:, :, 0] * delta[:, :, 1] - edges[:, :, 1] * delta[:, :, 0]
        safe[ids] = (abs(area) > 0.12 * np.linalg.norm(edges, axis=2)).all(axis=1)
    legal = (
        safe
        & ~avoid
        & (abs(height - sample[:, 2]) < 0.85)
        & (np.linalg.norm(slope, axis=1) < 0.19)
    )
    order = np.flatnonzero(legal)
    order = order[np.argsort(-sample[order, 4])]
    pairs = cKDTree(p[order]).query_pairs(0.115, output_type="ndarray")
    hit = np.delete(order, np.unique(pairs[:, 1]))[:GOAL]
    if len(hit) != GOAL:
        raise ValueError(f"Found only {len(hit)} suitable leaf sites")
    return sample[hit, :4], height[hit], slope[hit]


def main():
    tri, rgb = mesh(np.random.default_rng(796351), placement=place)
    tri = tri.astype("f")
    centres = tri[::8, 2, :2]
    edge = tri[:, 1:] - tri[:, :1]
    if (
        not np.isfinite(tri).all()
        or not np.isfinite(rgb).all()
        or np.cross(edge[:, 0], edge[:, 1])[:, 2].min() <= 1e-6
        or np.linalg.norm(tri[:, :, :2] - tri[:, 2:, :2], axis=2).max() >= 0.12
        or len(centres) != GOAL
    ):
        raise ValueError("Invalid leaf geometry")
    np.savez(OUT / "leaves.npz", plain=tri, plain_rgb=rgb.astype("u1"), centres=centres)
    print(len(centres), "leaves", len(tri), "faces")
    print("Bounds", centres.min(axis=0), centres.max(axis=0))
    print(Counter(area(*xy) for xy in centres))


if __name__ == "__main__":
    main()
