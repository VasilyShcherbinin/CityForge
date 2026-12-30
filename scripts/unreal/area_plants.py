"""Extend the Tide beds to v2 grass outside Ocean Village. ENU metres."""

import json
from pathlib import Path

import numpy as np
import shapely as sh
from drive_ground import MAP, NORTH, ROAD, SHAPE, WEST
from exclude_union import DATA, array
from PIL import Image, ImageDraw
from realm_views import heights
from scipy.ndimage import maximum_filter, minimum_filter
from scipy.spatial import cKDTree

from cityforge.ocean.itchen import STADIUM

OUT = Path("runs/areas")
DRIVE = DATA.parent / "Content/CityForge/SurveyAutumn03/ground.bin"
URBAN = DATA.parent / "Saved/Urban"
NW = np.array([WEST, NORTH])
STEP = np.array([0.5, -0.5])


def grass():
    # The release grass sheet already subtracts both the roads and the paved
    # paths, including a 1.6 m unplanted setback. Urban further repurposes
    # some of that sheet for paving, yards and rail ballast.
    triangles = []
    image = Image.new("1", SHAPE[::-1])
    draw = ImageDraw.Draw(image)
    sources = sorted(DATA.glob("CF_*_grass_*.fbx"))
    if len(sources) != 5:
        raise ValueError("Expected all five v2 grass meshes")
    for f in sources:
        tri = array(f.read_bytes(), "Vertices").reshape(-1, 3, 3)[:, :, :2] / 100
        triangles.append(tri)
        for xy in ((tri - NW) / STEP).astype(int):
            draw.polygon(xy.ravel().tolist(), fill=1)
    # The pitch and open sports surfaces must remain free of landscaping.
    for feature in json.loads(MAP.read_bytes())["features"]:
        if feature["id"] == STADIUM or feature["properties"].get("leisure") in {
            "pitch",
            "playground",
            "track",
        }:
            for g in sh.get_parts(sh.geometry.shape(feature["geometry"])):
                if g.geom_type == "Polygon":
                    xy = (np.asarray(g.exterior.coords) - [442960, 110840] - NW) / STEP
                    draw.polygon(xy.astype(int).ravel().tolist(), fill=0)
    # Retain the Tide planting region, with a two-metre overlap guard.
    pilot = ((np.array([[-404, 305], [230, -273]]) - NW) / STEP).astype(int)
    draw.rectangle(pilot.ravel().tolist(), fill=0)
    with Image.open(URBAN / "T_LandUse.png") as tex:
        i, j = ((NW - [-2560, 2560]) / STEP).astype(int)
        hard = np.asarray(tex.crop((i, j, i + SHAPE[1], j + SHAPE[0]))).any(axis=2)
    return np.asarray(image) & ~hard, np.concatenate(triangles)


def anchors(lawn, free, grid, rng):
    # Select loose drifts, favouring the visible edges of verges, park
    # perimeters and the area under existing crowns. Keep open lawns.
    edge = ~minimum_filter(lawn, size=19)
    roadside = maximum_filter(grid == ROAD, size=85)
    y, x = np.where(free & (edge | roadside))
    xy = NW + (np.column_stack((x, y)) + 0.5) * STEP
    trees = [
        p[:2]
        for poses in json.loads((URBAN / "trees.json").read_bytes()).values()
        for p in poses
    ]
    near = cKDTree(trees).query(xy, distance_upper_bound=5)[0]
    # Choose one representative per 16 m tile. An independent random term
    # prevents alignment to tile corners on streets of different bearings.
    score = (
        rng.random(len(x))
        + 0.25 * edge[y, x]
        + 0.32 * roadside[y, x]
        + 0.22 * (near < 3)
    )
    tile = (y // 32) * SHAPE[1] + x // 32
    order = np.lexsort((-score, tile))
    first = order[np.r_[True, np.diff(tile[order]) != 0]]
    return np.column_stack((x, y))[rng.permutation(first)[:4300]]


def generate():
    rng = np.random.default_rng(713110840)
    ground = heights()
    grid = np.fromfile(DRIVE, "u1", count=int(np.prod(SHAPE))).reshape(SHAPE)
    lawn, triangles = grass()
    free = minimum_filter(lawn & (grid == 0), size=5, mode="constant")
    broad = minimum_filter(free, size=3, mode="constant")
    seeds = anchors(lawn, free, grid, rng)
    # Distribute each bed along a short, slightly irregular axis. The
    # woody or flowering plants sit on the deeper side of the planted strip.
    theta = rng.uniform(0, 2 * np.pi, len(seeds))
    f = np.column_stack((np.cos(theta), np.sin(theta)))
    offsets = np.array(
        [
            [0, 0],
            [1.65, 0.13],
            [-1.46, -0.22],
            [0.31, 1.04],
            [1.08, 1.19],
            [-0.52, 0.88],
            [-1.25, 0.57],
            [1.98, -0.95],
        ]
    )
    indices = np.rint(
        seeds[:, None, :]
        + 2
        * (
            offsets[None, :, 0:1] * f[:, None, :]
            + offsets[None, :, 1:] * f[:, None, ::-1] * [-1, 1]
        )
        + rng.normal(0, 0.26, (len(seeds), len(offsets), 2))
    ).astype(int)
    indices[:, 0] = seeds
    xy = NW + (indices + 0.5) * STEP
    corners = xy[:, :, None, :] + np.array([[1, 0], [0, 1], [-1, 0], [0, -1]]) * 0.68
    slopes = np.ptp(ground(corners), axis=2)
    z = ground(xy)
    roles = ("Tussock", "Border", "Shrub")
    layout = {k: [] for k in roles}
    occupied = np.zeros(SHAPE, bool)
    for i, row in enumerate(indices):
        favoured = 2 if rng.random() < 0.42 else 1
        for n, (x, y) in enumerate(row):
            if not (1 <= x < SHAPE[1] - 1 and 1 <= y < SHAPE[0] - 1):
                continue
            if occupied[y, x] or not free[y, x] or slopes[i, n] > 0.112:
                continue
            role = favoured if n < 3 and broad[y, x] and rng.random() < 0.84 else 0
            if role == 0 and n > 4 and rng.random() < 0.18:
                continue
            radius = 1 if role else 0
            occupied[y - radius : y + radius + 1, x - radius : x + radius + 1] = True
            p = xy[i, n]
            layout[roles[role]].append(
                [
                    *p,
                    float(z[i, n] + 0.009),
                    rng.uniform(0, 360),
                    0,
                    0,
                    rng.uniform(0.66, 1.06),
                ]
            )
    # Reject any raster edge error by checking the selected centres against
    # the actual FBX triangle footprints. Query only nearby plant locations.
    poses = np.vstack(list(layout.values()))
    if not np.isfinite(poses).all() or not all(layout.values()):
        raise ValueError("Invalid plant instances")
    locations = sh.STRtree(sh.points(poses[:, :2]))
    seen = np.zeros(len(poses), bool)
    for batch in np.array_split(triangles, 24):
        _, hits = locations.query(sh.polygons(batch), predicate="intersects")
        seen[hits] = True
    if not seen.all():
        raise ValueError(f"{(~seen).sum()} plants outside grass")
    return layout


if __name__ == "__main__":
    result = generate()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "plants.json").write_text(json.dumps(result, allow_nan=False))
    print({k: len(v) for k, v in result.items()})
