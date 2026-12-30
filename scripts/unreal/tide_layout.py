"""Underplant existing verges and lawn margins without extending grass onto hardstanding."""

import json
from pathlib import Path

import numpy as np
from drive_ground import SHAPE
from exclude_union import DATA, array
from PIL import Image, ImageDraw
from realm_views import heights
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
from tide_views import OUT


def main():
    ground = heights()
    rng = np.random.default_rng(10110840)
    # Half-metre ENU cell centres at x=-479.75, y=459.75 in the north-west.
    raw = (DATA / "CF_Marina_grass_00.fbx").read_bytes()
    tri = array(raw, "Vertices").reshape(-1, 3, 3) / 100
    im = Image.new("1", (1920, 1840))
    draw = ImageDraw.Draw(im)
    for xy in (tri[:, :, :2] * [2, -2] + [960, 920]).astype(int):
        draw.polygon(xy.ravel().tolist(), 1)
    parent = Path("unreal/CityForge/Content/CityForge/SurveyRealm03")
    grid = np.fromfile(parent / "ground.bin", "u1", count=int(np.prod(SHAPE))).reshape(
        SHAPE
    )
    land = np.asarray(
        Image.open(DATA.parent / "Saved/Urban/T_LandUse.png").crop(
            (4160, 4200, 6080, 6040)
        )
    )
    lawn = np.asarray(im) & (land.max(axis=2) == 0)
    cells = grid[2280:4120, 3520:5440]
    clearance = distance_transform_edt(lawn & (cells == 0)) * 0.5
    margin = distance_transform_edt(lawn) * 0.5
    roads = distance_transform_edt(cells != 2) * 0.5
    y, x = np.where((clearance >= 0.71) & (roads < 24) & (margin <= 4.5))
    points = np.column_stack((x * 0.5 - 479.75, 459.75 - y * 0.5))
    valid = (
        (points[:, 0] > -402)
        & (points[:, 0] < 228)
        & (points[:, 1] > -271)
        & (points[:, 1] < 303)
    )
    trees = []
    for source in (
        DATA.parent / "Saved/Urban/trees.json",
        Path("runs/realm/layout.json"),
    ):
        for name, rows in json.loads(source.read_bytes()).items():
            if name.startswith("Tree"):
                trees.extend([p[:2] for p in rows])
    near = cKDTree(trees).query(points)[0]
    cameras = cKDTree(
        [p["eye"][:2] for p in json.loads((OUT / "poses.json").read_bytes())]
    )
    valid &= (cameras.query(points)[0] > 1.35) & (near > 0.6)
    # Plant in drifts rather than distributing every specimen independently.
    pattern = np.sin(points @ np.array([0.36, 0.21])) + 0.7 * np.cos(
        points @ np.array([0.13, -0.35])
    )
    valid &= (near < 2.35) | (pattern > 0.50)
    ids = rng.permutation(np.flatnonzero(valid))
    occupied = np.zeros_like(lawn)
    layout = {k: [] for k in ("Tussock", "Border", "Shrub")}
    for i in ids:
        a, b = y[i], x[i]
        if occupied[a, b]:
            continue
        p = points[i]
        if clearance[a, b] >= 1.42 and near[i] > 1.85 and rng.random() < 0.39:
            role, radius = "Shrub", 3
        elif clearance[a, b] >= 1.11 and rng.random() < 0.58:
            role, radius = "Border", 2
        else:
            if rng.random() > 0.48:
                continue
            role, radius = "Tussock", 1
        s = rng.uniform(0.66, 1.08)
        if (
            np.ptp(
                ground(p + np.array([[1, 0], [-1, 0], [0, 1], [0, -1]]) * radius * 0.23)
            )
            > 0.11
        ):
            continue
        occupied[a - radius : a + radius + 1, b - radius : b + radius + 1] = True
        layout[role].append(
            [*p, float(ground(p) + 0.009), rng.uniform(0, 360), 0, 0, s]
        )
    # Smaller offsets soften gaps at the edges of broad planting groups.
    # Stay on the same lawn and on cells clear of obstacles.
    grass = list(layout["Tussock"])
    for role in ("Shrub", "Border"):
        for px, py, *_ in layout[role]:
            if rng.random() > 0.54:
                continue
            angle = rng.uniform(0, 6.283)
            for delta in [0, 0.56]:
                p = np.array([px, py]) + 0.88 * np.array(
                    [np.sin(angle + delta), np.cos(angle + delta)]
                )
                j, i = np.floor(p * [2, -2] + [960, 920]).astype(int)
                if clearance[i, j] < 0.71 or cameras.query(p)[0] < 1.2:
                    continue
                grass.append(
                    [
                        *p,
                        float(ground(p) + 0.009),
                        rng.uniform(0, 360),
                        0,
                        0,
                        rng.uniform(0.62, 0.91),
                    ]
                )
    layout["Tussock"] = grass
    print({k: len(v) for k, v in layout.items()})
    (OUT / "layout.json").write_text(json.dumps(layout))


if __name__ == "__main__":
    main()
