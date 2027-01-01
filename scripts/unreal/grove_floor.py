"""Leaf windrows on Above Bar and radial tree grilles in Guildhall Square."""

import json
from pathlib import Path

import numpy as np
import shapely as sh
from autumn_litter import ROOT, mesh
from exclude_union import DATA, array
from scipy.spatial import cKDTree

AREAS = Path("runs/areas")


def fbx(path):
    return array(path.read_bytes(), "Vertices").reshape(-1, 3, 3) / 100


def sheets():
    for role in ("ground", "asphalt", "grass"):
        for path in sorted(DATA.glob(f"CF_Outer_{role}_*.fbx")):
            yield role, fbx(path)
    with np.load(AREAS / "kerbs.npz") as src:
        yield "paving", src["paving"]
        yield "avoid", src["cast"]
    with np.load(ROOT / "Saved/StreetInputs/markings.npz") as src:
        for key in ("curb", "drain", "line", "yellow"):
            yield "avoid", src[key]
    yield "avoid", fbx(ROOT / "Saved/Benchmark/SM_CF_Benchmark_roadpaint.fbx")


def support(p):
    """Intersect each site with the highest built surface and keep the tangent plane."""
    index = sh.STRtree(sh.points(p))
    low, high = p.min(0) - 1, p.max(0) + 1
    height = np.full(len(p), -np.inf)
    slope = np.zeros_like(p)
    avoid = np.zeros(len(p), bool)
    safe = avoid.copy()
    for role, tri in sheets():
        tri = tri[((tri.max(1)[:, :2] > low) & (tri.min(1)[:, :2] < high)).all(1)]
        normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        valid = abs(normal[:, 2]) > 1e-7
        tri, normal = tri[valid], normal[valid]
        polygons = sh.polygons(tri[:, :, :2])
        if role == "avoid":
            avoid[index.query(polygons, "dwithin", distance=0.11)[1]] = True
            continue
        jj, ii = index.query(polygons, "intersects")
        if not len(ii):
            continue
        gradient = -normal[jj, :2] / normal[jj, 2:]
        z = tri[jj, 0, 2] + ((p[ii] - tri[jj, 0, :2]) * gradient).sum(1)
        order = np.lexsort((-z, ii))
        hit = order[np.r_[True, np.diff(ii[order]) != 0]]
        hit = hit[z[hit] > height[ii[hit]]]
        ids = ii[hit]
        height[ids], slope[ids] = z[hit], gradient[hit]
        corners = tri[jj[hit], :, :2]
        edge = np.roll(corners, 1, axis=1) - corners
        d = p[ids, None] - corners
        safe[ids] = (
            abs(edge[:, :, 0] * d[:, :, 1] - edge[:, :, 1] * d[:, :, 0])
            > 0.12 * np.linalg.norm(edge, axis=2)
        ).all(1)
    return height, slope, safe & ~avoid & (np.linalg.norm(slope, axis=1) < 0.17)


def corridor(name):
    p = np.array(json.loads((AREAS / name).read_bytes()))
    x, y = p.T
    return p[
        ((abs(x + 990) < 13) & (abs(y - 1158) < 49))
        | ((abs(x + 1010) < 12) & (abs(y - 1503) < 25))
    ]


def drifts(rng, trees):
    groups = []
    # Broken windrows against the kerb, tapering onto the carriageway.
    for x, y in corridor("kerbs.json"):
        mid = (
            -985.321 - 0.0796 * (y - 1118.5)
            if y < 1300
            else -1010.718 - 0.094 * (y - 1502.65)
        )
        if abs(abs(x - mid) - 3.63) > 0.7 or rng.random() < 0.38:
            continue
        u = np.array([0.996, 0.082]) * np.sign(mid - x)
        v = u[::-1] * [-1, 1]
        n = rng.integers(14, 66)
        pts = [x, y] + rng.normal(0, 0.59, (n, 1)) * v
        pts += (
            (0.19 + rng.exponential(0.176, (n, 1)))
            * u
            * rng.choice([1, -1], (n, 1), p=[0.77, 0.23])
        )
        groups.append(pts)
    # Keep the open court clear by limiting the drift to the immediate crown.
    for p in trees:
        for _ in range(5):
            q = p + rng.normal([0.58, 0.18], [1.23, 1.09])
            pts = q + rng.normal(size=(54, 2)) @ [[0.69, 0.22], [-0.1, 0.38]]
            groups.append(pts[np.linalg.norm(pts - p, axis=1) < 3.75])
    p = np.concatenate(groups)
    col, row = np.floor(p * [2, -2] + [4480, 3200]).astype(int).T
    grid = np.fromfile(
        ROOT / "Content/CityForge/SurveyPortrait02/ground.bin", "u1", count=4120 * 6880
    ).reshape(4120, 6880)
    old = np.load(AREAS / "leaves.npz")["centres"][:, :2]
    valid = (
        (grid[row, col] != 1)
        & (cKDTree(trees).query(p)[0] > 0.82)
        & (cKDTree(old).query(p)[0] > 0.23)
    )
    return rng.permutation(p[valid])


def grille(m, p, height, slope, rng):
    """Cast iron sectors with paired hoops and a recessed earth collar."""

    def point(a, r, h):
        delta = np.array([np.cos(a), np.sin(a)]) * r
        return [*(p + delta), height + h + delta @ slope]

    for j in range(40):
        a, b = np.pi / 20 * np.array([j, j + 1])
        m.poly(
            [point(a, 0, 0.006), point(a, 0.596, 0.006), point(b, 0.596, 0.006)],
            (51, 43, 33) if j % 3 else (56, 45, 36),
            "plain",
        )
        for inner, outer in ((0.329, 0.352), (0.45, 0.464), (0.563, 0.601)):
            m.poly(
                [
                    point(a, inner, 0.019),
                    point(a, outer, 0.019),
                    point(b, outer, 0.019),
                    point(b, inner, 0.019),
                ],
                (81, 81, 76),
                "paint",
            )
        half = 0.045 if j % 10 == 0 else 0.025
        m.poly(
            [
                point(a - half, 0.341, 0.015),
                point(a - half, 0.575, 0.015),
                point(a + half, 0.575, 0.015),
                point(a + half, 0.341, 0.015),
            ],
            (70, 70, 66),
            "paint",
        )
        m.poly(
            [
                point(a, 0.601, 0.019),
                point(a, 0.601, -0.021),
                point(b, 0.601, -0.021),
                point(b, 0.601, 0.019),
            ],
            (51, 50, 46),
            "paint",
        )
    # Sparse tufts in pockets of damp soil beneath the rim.
    for angle in rng.uniform(0, 2 * np.pi, 4):
        for _ in range(8):
            a = angle + rng.normal(0, 0.059)
            r = rng.uniform(0.269, 0.321)
            m.poly(
                [
                    point(a - 0.022, r, 0.007),
                    point(a + 0.022, r, 0.007),
                    point(
                        a + rng.normal(0, 0.11),
                        r + rng.uniform(0.01, 0.055),
                        rng.uniform(0.036, 0.114),
                    ),
                ],
                rng.choice([[93, 93, 49], [112, 106, 65], [91, 98, 57]]),
                "litter",
            )


def build(m, new):
    rng = np.random.default_rng(291826)
    added = np.asarray(new, float).reshape(-1, 7)[:, 1:3]
    trees = np.vstack([corridor("pits.json"), added])
    candidates = drifts(rng, trees)
    p = np.vstack([added, candidates])
    height, slope, safe = support(p)
    for i, pos in enumerate(added):
        if not np.isfinite(height[i]) or abs(height[i] - new[i][3]) > 0.32:
            raise ValueError(f"Check tree grille support at {pos}, z={height[i]}")
        grille(m, pos, height[i], slope[i], rng)
    safe[: len(added)] = False
    ids = np.flatnonzero(safe)
    pairs = cKDTree(p[ids]).query_pairs(0.136, output_type="ndarray")
    ids = np.delete(ids, np.unique(pairs[:, 1]))[:9300]
    sample = np.column_stack([p[ids], height[ids], rng.integers(0, 5, len(ids))])
    xyz, rgb = mesh(rng, lambda _: (sample, height[ids], slope[ids]))
    # At this scale even a slight overlap can leave twinkling pixels.
    # Intersect the actual lobed outlines after rotating and folding them.
    outline = sh.polygons(xyz[:, 0, :2].reshape(-1, 8, 2))
    a, b = sh.STRtree(outline).query(outline, "intersects")
    keep = np.ones(len(ids), dtype=bool)
    keep[b[b > a]] = False
    mask = np.repeat(keep, 8)
    m.parts["litter"].extend(zip(xyz[mask], rgb[mask]))
    print(
        "Guildhall grilles",
        len(added),
        "Above Bar and Guildhall fallen leaves",
        keep.sum(),
    )
