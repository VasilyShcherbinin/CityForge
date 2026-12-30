"""Drape footways and fill gaps between existing v2 kerbs outside Ocean Village.

Run from the repository root in .venv. Coordinates are metres ENU. Preserve
all source meshes. Kerb positions, drainage and ironwork are illustrative.
"""

import json
from pathlib import Path

import drive_ground as dg
import numpy as np
import shapely as sh
from exclude_union import DATA, array, attributes
from realm_views import heights

OUT = Path("runs/areas")
PILOT = sh.box(-483, -273, 202, 310)


def flat_sheet(path, ground, height, tint):
    """Identify the v2 path or carriageway by surveyed height and linear RGB."""
    raw = path.read_bytes()
    xyz = array(raw, "Vertices").reshape(-1, 3, 3) / 100
    _, rgba = attributes(raw)
    linear = ((np.asarray(tint) / 255 + 0.055) / 1.055) ** 2.4
    ok = np.max(abs(xyz[:, :, 2] - ground(xyz[:, :, :2]) - height), axis=1) < 0.001
    ok &= np.max(abs(rgba[:, :, :3] - linear), axis=(1, 2)) < 0.019
    return xyz[ok]


def topology(ground):
    footways = flat_sheet(
        DATA / "CF_Outer_stone_00.fbx", ground, 0.025, [202, 193, 172]
    )
    roads = np.vstack(
        [
            flat_sheet(f, ground, 0.05, [86, 86, 85])
            for f in sorted(DATA.glob("CF_Outer_asphalt_*.fbx"))
        ]
    )
    if len(footways) != 92440 or len(roads) != 237232:
        raise ValueError("Expected original v2 surfaces")
    # Keep the paths below the road sheet at crossings and above the stone.
    footways[:, :, 2] += 0.014
    # Match Realm's minimum triangle altitude for world-space paving UVs.
    normal = np.cross(footways[:, 1] - footways[:, 0], footways[:, 2] - footways[:, 0])
    longest = np.linalg.norm(footways - np.roll(footways, 1, axis=1), axis=2).max(
        axis=1
    )
    good = np.linalg.norm(normal, axis=1) > np.maximum(0.003, longest * 0.005)
    return footways[good], sh.STRtree(sh.polygons(roads[:, :, :2]))


def sources():
    named = []
    walls = []
    crossings = []
    for feat in json.loads(dg.MAP.read_bytes())["features"]:
        tags = feat["properties"]
        h = tags.get("highway")
        if not (h or tags.get("building") or tags.get("railway")):
            continue
        g = sh.transform(
            sh.geometry.shape(feat["geometry"]), lambda p: p - [442960, 110840]
        )
        if tags.get("building") or tags.get("railway") == "rail":
            walls.append(g)
        elif "bridge" in tags or "tunnel" in tags or feat["id"] in dg.RAMPS:
            walls.append(g.buffer(6))
        elif h in ("footway", "pedestrian", "cycleway", "path", "steps"):
            crossings.append(g)
        elif (
            h in dg.MOTOR - {"service"}
            and tags.get("name")
            and g.geom_type == "LineString"
            and tags.get("junction") != "roundabout"
            and g.length > 5
        ):
            named.append(g)
    with np.load(dg.SAVED / "StreetInputs/markings.npz") as f:
        # Street builder writes the two top triangles for each of eight
        # subdivisions before the matching side faces. Use their actual edges.
        top = f["curb"][: len(f["curb"]) // 3, :, :2]
        drain = f["drain"].reshape(-1, 6, 3)[:, [0, 1, 2, 5], :2].astype(float)
    if len(top) != 107984 or len(drain) != 1668:
        raise ValueError("Expected StreetInputs kerbs and drain plates")
    existing = sh.STRtree(sh.polygons(top))
    return named, sh.STRtree(walls), sh.STRtree(crossings), existing, drain


def intersect(index, geom, radius=0):
    if radius:
        hits = index.query(geom, predicate="dwithin", distance=radius)
    else:
        hits = index.query(geom, predicate="intersects")
    mask = np.zeros(len(geom), bool)
    mask[hits[0]] = True
    return mask


def candidates(named):
    pieces = []
    for i, line in enumerate(named):
        # The district v2 road buffer is 3.55 m, except for service roads.
        # Follow the offset edge through bends and omit the tight corners.
        n = round(line.length / 1.36)
        d = np.linspace(0, line.length, n + 1)
        p = sh.get_coordinates(sh.line_interpolate_point(line, d))
        f = np.diff(
            sh.get_coordinates(
                sh.line_interpolate_point(
                    line,
                    np.r_[np.maximum(0, d - 0.48), np.minimum(line.length, d + 0.48)],
                )
            ).reshape(2, -1, 2),
            axis=0,
        )[0]
        f /= np.maximum(0.001, np.linalg.norm(f, axis=1)[:, None])
        for side in [-1, 1]:
            normal = side * f[:, ::-1] * [-1, 1]
            edge = p + normal * 3.63
            # Orient both edges with pavement on the left, keeping adjacent
            # endpoints coincident for the dropped-stone test below.
            vertices = np.column_stack([edge, normal, np.full(n + 1, i)])[::side]
            pieces.append(np.stack([vertices[:-1], vertices[1:]], axis=1))
    return np.concatenate(pieces)


def edges(named, walls, crossings, existing, asphalt):
    raw = candidates(named)
    ends = raw[:, :, :2]
    mid = ends.mean(axis=1)
    width = np.linalg.norm(ends[:, 0] - ends[:, 1], axis=1)
    ok = (width > 0.79) & (width < 1.86) & ~sh.intersects_xy(PILOT, *mid.T)
    ok &= np.linalg.norm(raw[:, 0, 2:4] - raw[:, 1, 2:4], axis=1) < 0.19
    raw = raw[ok]
    geom = sh.linestrings(raw[:, :, :2])
    ok = ~intersect(existing, geom, 0.22)
    ok &= ~intersect(crossings, geom, 1.24)
    ok &= ~intersect(walls, geom, 0.38)
    raw = raw[ok]
    # Probe against the actual two v2 asphalt FBXs, omitting intersections
    # and unpaved breaks. End probes keep kerbs clear of flared entries.
    ok = np.ones(len(raw), bool)
    for sample in (raw[:, 0], raw.mean(axis=1), raw[:, 1]):
        ok &= intersect(asphalt, sh.points(sample[:, :2] - 0.31 * sample[:, 2:4]))
        ok &= ~intersect(asphalt, sh.points(sample[:, :2] + 0.19 * sample[:, 2:4]))
    # On narrow central reservations the two pavement edges can meet.
    # Drop both stones unless the segments share an endpoint in one run.
    ok &= np.all(
        (raw[:, :, :2] > [-2239.7, -459.7]) & (raw[:, :, :2] < [1199.7, 1599.7]),
        axis=(1, 2),
    )
    raw = raw[ok]
    lines = sh.linestrings(raw[:, :, :2])
    first, second = sh.STRtree(lines).query(lines, predicate="dwithin", distance=0.23)
    adjacent = (abs(first - second) == 1) & np.all(
        raw[np.minimum(first, second), 1] == raw[np.maximum(first, second), 0], axis=1
    )
    ok = np.ones(len(raw), bool)
    ok[first[(first != second) & ~adjacent]] = False
    # Omit isolated fragments and taper each unbroken run at either end.
    joined = np.all(raw[1:, 0] == raw[:-1, 1], axis=1) & ok[1:] & ok[:-1]
    start = ~np.r_[False, joined]
    end = ~np.r_[joined, False]
    ok &= ~(start & end)
    return raw[ok], np.column_stack([start, end])[ok]


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    ground = heights()
    rng = np.random.default_rng(42601)
    paving, asphalt = topology(ground)
    named, walls, crossings, existing, drains = sources()
    runs, dropped = edges(named, walls, crossings, existing, asphalt)
    print("Kerb segments", len(runs), "paving", len(paving), flush=True)
    cast = []

    def add(xyz, tint):
        tri = xyz.reshape(-1, 3, 3)
        color = np.broadcast_to(tint, (len(xyz), len(tri) // len(xyz), 3))
        cast.append((tri, color.reshape(-1, 3)))

    # Each stone includes a small chamfer, the top and both upright faces.
    # Offset the joints along the tangent so sections share no coplanar faces.
    a, b = runs[:, 0, :2], runs[:, 1, :2]
    length = np.linalg.norm(b - a, axis=1)
    axis = (b - a) / length[:, None]
    p = runs[:, :, :2] + axis[:, None, :] * np.array([0.005, -0.005])[None, :, None]
    xy = (
        p[:, :, None, :]
        + runs[:, :, None, 2:4]
        * np.array([-0.1, -0.1, -0.075, 0.105, 0.105])[None, None, :, None]
    )
    z = ground(xy) + np.where(
        dropped[:, :, None],
        [0.004, 0.054, 0.069, 0.069, 0.004],
        [0.004, 0.109, 0.131, 0.131, 0.004],
    )
    blocks = np.concatenate([xy, z[..., None]], axis=-1).reshape(len(runs), 10, 3)
    idx = np.arange(4)[:, None] + [0, 5, 6, 0, 6, 1]
    color = np.array([150, 145, 136]) + rng.uniform(-18, 12, (len(runs), 1, 1))
    add(blocks[:, idx], color)
    for end, indices in enumerate(
        [[0, 1, 2, 0, 2, 3, 0, 3, 4], [5, 7, 6, 5, 8, 7, 5, 9, 8]]
    ):
        add(blocks[dropped[:, end]][:, indices], color[dropped[:, end]])

    def quad(p, u, v, lift, tint):
        corners = p[:, None, :] + np.array(
            [[-1, -1], [1, -1], [1, 1], [-1, 1]]
        ) @ np.stack([u, v], axis=1)
        xyz = np.concatenate([corners, (ground(corners) + lift)[..., None]], axis=2)
        add(xyz[:, [0, 1, 2, 0, 2, 3]], tint)

    # Existing dark drain plates get raised bars, preserving openings
    # between the metal strips. Keep the new work outside the pilot.
    active = intersect(asphalt, sh.points(drains.mean(axis=1)))
    active &= ~sh.intersects_xy(PILOT, *drains.mean(axis=1).T)
    active &= ~intersect(walls, sh.points(drains.mean(axis=1)), 0.44)
    d = drains[active]
    u = d[:, 1] - d[:, 0]
    v = d[:, 3] - d[:, 0]
    for x in np.linspace(-0.44, 0.44, 9):
        quad(d.mean(axis=1) + x * u, u * 0.021, v * 0.46, 0.072, [93, 90, 83])
    for sign in [-1, 1]:
        quad(
            d.mean(axis=1) + sign * v * 0.449,
            u * 0.5,
            v * 0.049,
            0.075,
            [117, 111, 104],
        )

    # Utility covers sit to one side of the centre line. Keep their
    # envelopes away from junctions, other covers and pavement openings.
    chosen = (np.arange(len(runs)) % 29 == 3) & ~dropped.any(axis=1)
    mean = runs.mean(axis=1)
    pos = mean[:, :2] - mean[:, 2:4] * 2.49
    chosen &= intersect(asphalt, sh.points(pos))
    chosen &= np.all((pos > [-2239.4, -459.4]) & (pos < [1199.4, 1599.4]), axis=1)
    chosen &= ~intersect(crossings, sh.points(pos), 2)
    chosen &= ~intersect(walls, sh.points(pos), 1)
    chosen &= axis[:, 0] > 0
    chosen &= np.abs(ground(pos) - ground(pos + axis * 0.45)) < 0.06
    p = pos[chosen]
    f = axis[chosen]
    s = f[:, ::-1] * [-1, 1]
    quad(p, 0.35 * f, 0.35 * s, 0.061, [51, 49, 45])
    quad(p, 0.313 * f, 0.313 * s, 0.067, [102, 98, 91])
    for t in np.linspace(-0.26, 0.26, 9):
        quad(p + t * s, 0.28 * f, 0.014 * s, 0.071, [64, 60, 58])
    # Keep soil and rails on paved tree pits only. Orient each square with
    # the source street, and exclude mapped lawn even over bare ground.
    from area_views import roads
    from realm_layout import frame

    by_id = {key: g for g, _, key in roads()}
    trunks = [
        (key, x, y)
        for _, role, key, _, x, y, _ in json.loads(
            (OUT / "placements.json").read_bytes()
        )
        if role == "Tree"
    ]
    xy = np.array([[x, y] for _, x, y in trunks])
    index = sh.STRtree(sh.points(xy))
    on_path = np.zeros(len(xy), bool)
    lawn = on_path.copy()
    on_path[index.query(sh.polygons(paving[:, :, :2]), predicate="intersects")[1]] = (
        True
    )
    for file in sorted(DATA.glob("CF_Outer_grass_*.fbx")):
        turf = array(file.read_bytes(), "Vertices").reshape(-1, 3, 3) / 100
        lawn[index.query(sh.polygons(turf[:, :, :2]), predicate="intersects")[1]] = True
    keep = (
        (on_path | ~lawn)
        & ~intersect(asphalt, sh.points(xy), 0.72)
        & ~intersect(walls, sh.points(xy), 0.8)
    )
    axes = []
    for k in np.flatnonzero(keep):
        line = by_id[trunks[k][0]]
        axes.append(frame(line, line.project(sh.Point(xy[k])))[1])
    u = np.array(axes)
    v = u[:, ::-1] * [-1, 1]
    centres = xy[keep]
    quad(centres, 0.51 * u, 0.51 * v, 0.046, [56, 46, 35])
    for sign in (-1, 1):
        quad(centres + sign * 0.492 * u, 0.019 * u, 0.517 * v, 0.052, [88, 86, 80])
        quad(centres + sign * 0.492 * v, 0.473 * u, 0.019 * v, 0.053, [88, 86, 80])
        for t in np.linspace(-0.44, 0.44, 13):
            w = 0.093 if abs(t) < 0.27 else 0.228
            quad(
                centres + sign * (0.474 - w) * u + t * v,
                w * u,
                0.022 * v,
                0.051,
                [73, 73, 68],
            )
    print("Street tree grilles", len(centres))
    (OUT / "pits.json").write_text(json.dumps(centres.tolist()))
    tri = np.concatenate([t for t, c in cast]).astype("f")
    rgb = np.concatenate([c for t, c in cast]).astype("u1")
    paving = paving.astype("f")
    for vertices in [tri, paving]:
        normal = np.cross(
            vertices[:, 1] - vertices[:, 0], vertices[:, 2] - vertices[:, 0]
        )
        if (
            not np.isfinite(vertices).all()
            or np.min(np.linalg.norm(normal, axis=1)) < 1e-6
        ):
            raise ValueError("Invalid detail geometry")
    print("Drain inserts", len(d), "utility covers", len(p), "cast triangles", len(tri))
    (OUT / "kerbs.json").write_text(json.dumps(mean[:, :2].round(5).tolist()))
    np.savez(
        OUT / "kerbs.npz",
        cast=tri,
        cast_rgb=rgb,
        paving=paving,
        paving_rgb=np.full((len(paving), 3), 255, "u1"),
    )


if __name__ == "__main__":
    main()
