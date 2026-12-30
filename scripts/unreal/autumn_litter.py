"""Street leaf drifts, ENU metres. Run from the root with the street venv."""

import json
from pathlib import Path

import numpy as np
import shapely as sh
from exclude_union import DATA, array, attributes
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree

ROOT = DATA.parent
OUT = ROOT / "Saved/Autumn/Litter"


def trees():
    for source in (ROOT / "Saved/Urban/trees.json", Path("runs/realm/layout.json")):
        for name, rows in sorted(json.loads(source.read_bytes()).items()):
            if not name.startswith("Tree"):
                continue
            for i, row in enumerate(rows):
                if (
                    source.name == "layout.json"
                    and name == "Tree3"
                    and i in {0, 12, 14}
                ):
                    continue  # Same three removals as photo_level.py
                if abs(row[0]) < 475 and abs(row[1]) < 455:
                    yield row


def candidates(rng):
    # Narrow, wind-aligned patches around each tree plus individual outliers.
    samples = []
    added = json.loads(Path("runs/autumn/avenue.json").read_bytes())
    poses = [[*row["pose"][:4], 0, 0, row["pose"][4]] for row in added]
    for x, y, z, yaw, _, _, size in [*trees(), *poses]:
        tone = rng.integers(0, 5)
        # Concentrate detail in Ocean Village and along the Canute Road drive.
        count = rng.integers(3, 8)
        if -245 < y < 260 and x < 213:
            count *= 3 if 154 < y < 186 else 2
        for _ in range(count):
            centre = [x, y] + rng.normal([1, 0.25], [2.65, 2.2]) * size
            n = rng.integers(8, 23)
            p = centre + rng.normal(size=(n, 2)) @ [[1.23, 0.36], [-0.16, 0.44]]
            p[0] = [x, y] + rng.normal(size=2) * 3.65
            samples.append(np.column_stack((p, np.full(n, z), np.full(n, tone))))
    return np.concatenate(samples)


def surfaces():
    for role in ("grass", "asphalt", "ground"):
        raw = (DATA / f"CF_Marina_{role}_00.fbx").read_bytes()
        yield array(raw, "Vertices").reshape(-1, 3, 3) / 100
    with np.load("runs/realm/street.npz") as detail:
        yield detail["paving"]
        yield detail["cast"]  # Avoid grates, kerbs and painted lines.


def place(rng):
    sample = candidates(rng)
    p = sample[:, :2]
    cells = np.fromfile(
        ROOT / "Content/CityForge/SurveyFronts01/ground.bin", "u1", count=4120 * 6880
    ).reshape(4120, 6880)[2280:4120, 3520:5440]
    x, y = np.floor(p * [2, -2] + [960, 920]).astype(int).T
    ok = (x > 0) & (y > 0) & (x < 1920) & (y < 1840)
    x, y, sample = x[ok], y[ok], sample[ok]
    curb = distance_transform_edt(cells == 2)[y, x] * 0.5
    sample = sample[(cells[y, x] != 1) & (curb <= 1.5)]
    p = sample[:, :2]

    # Query the topmost sheet. Direct plane equations preserve small elevation
    # differences between footways, grass and tarmac even on slopes.
    sheets = list(surfaces())
    role = np.repeat(np.arange(len(sheets)), [len(s) for s in sheets])
    tri = np.concatenate(sheets)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    valid = abs(n[:, 2]) > 1e-7
    tri, role, n = tri[valid], role[valid], n[valid]
    ii, jj = sh.STRtree(sh.polygons(tri[:, :, :2])).query(sh.points(p), "intersects")
    slope = -n[jj, :2] / n[jj, 2:]
    z = tri[jj, 0, 2] + ((p[ii] - tri[jj, 0, :2]) * slope).sum(axis=1)
    order = np.lexsort((-z, ii))
    hit = order[np.r_[True, np.diff(ii[order]) != 0]]
    r = role[jj[hit]]
    legal = (
        (r != 4)
        & (abs(z[hit] - sample[ii[hit], 2]) < 0.85)
        & (np.linalg.norm(slope[hit], axis=1) < 0.19)
    )
    # Reduce deposition in traffic, prefer drifts on footways and verges.
    distance = distance_transform_edt(cells != 2) * 0.5
    col, row = np.floor(p[ii[hit]] * [2, -2] + [960, 920]).astype(int).T
    keep = np.array([0.86, 0.62, 0.79, 0.93, 0])[r]
    keep[(r == 0) & (distance[row, col] > 7)] *= 0.18
    legal &= rng.random(len(hit)) < keep
    hit = rng.permutation(hit[legal])
    overlap = cKDTree(p[ii[hit]]).query_pairs(0.08, output_type="ndarray")
    hit = np.delete(hit, np.unique(overlap[:, 1]))[:16000]
    distribution = np.bincount(role[jj[hit]], minlength=5)
    if not np.all(distribution[:4]) or distribution[4]:
        raise ValueError(distribution)
    print("Grass, asphalt, ground, paving, ironwork", distribution)
    return sample[ii[hit]], z[hit], slope[hit]


def mesh(rng, placement=place):
    samples, height, slope = placement(rng)
    n = len(samples)
    # A folded broadleaf with an asymmetric lobed silhouette, 8 triangles.
    outline = np.array(
        [
            [-0.47, 0],
            [-0.24, -0.31],
            [0.02, -0.19],
            [0.25, -0.30],
            [0.53, 0.02],
            [0.17, 0.32],
            [0.01, 0.19],
            [-0.25, 0.29],
            [0, 0],
        ]
    )
    theta = rng.uniform(-np.pi, np.pi, n)
    cs, sn = np.cos(theta), np.sin(theta)
    rotation = np.stack([cs, sn, -sn, cs], axis=1).reshape(n, 2, 2)
    shape = outline * rng.uniform(0.90, 1.12, (n, 9, 2))
    shape[:, :, 1] *= rng.uniform(0.70, 1.32, (n, 1))
    delta = (shape @ rotation) * rng.uniform(0.092, 0.183, (n, 1, 1))
    xy = samples[:, None, :2] + delta
    lift = rng.uniform(0, 0.009, (n, 9))
    lift[:, 8] = 0
    lift[:, 4] += rng.uniform(0, 0.012, n)
    z = height[:, None] + (slope[:, None] * delta).sum(axis=2) + 0.005 + lift
    xyz = np.dstack([xy, z])
    k = np.arange(8)
    tris = xyz[:, np.stack([k, (k + 1) % 8, np.full(8, 8)], axis=1)].reshape(-1, 3, 3)
    palette = np.array(
        [[184, 100, 47], [147, 86, 55], [218, 158, 57], [169, 127, 60], [164, 148, 79]]
    )
    tint = (
        0.67 * palette[samples[:, 3].astype(int)]
        + 0.33 * palette[rng.integers(0, 5, n)]
    )
    tint *= rng.uniform(0.71, 1.15, (n, 1))
    rgb = np.repeat(tint, 8, axis=0) * rng.uniform(0.90, 1.08, (8 * n, 1))
    return tris, rgb.clip(0, 255)


def main():
    from realm_export import export_assets

    tri, rgb = mesh(np.random.default_rng(930917))
    OUT.mkdir(exist_ok=True, parents=True)
    export_assets({"Autumn": {"plain": (tri, rgb)}}, OUT.resolve())
    (item,) = json.loads((OUT / "manifest.json").read_bytes())
    raw = (OUT / item["file"]).read_bytes()
    vertices = array(raw, "Vertices").reshape(-1, 3, 3) / 100
    if not np.allclose(vertices, tri, rtol=0, atol=0.0001):
        raise ValueError("Coordinates changed")
    edge = vertices[:, 1:] - vertices[:, :1]
    if np.cross(edge[:, 0], edge[:, 1])[:, 2].min() <= 1e-6:
        raise ValueError("Reversed or degenerate leaf")
    uv, rgba = attributes(raw)
    if not np.isfinite(uv).all() or np.ptp(rgba[:, :, :3]) < 0.3:
        raise ValueError("Invalid leaf attributes")
    print(len(tri) // 8, "leaves", item)


if __name__ == "__main__":
    main()
