"""Correct the isolated pre-terminal mound at Horizon in copies of the v2 surfaces.

Keep source XY, UV, colours, face order and each layer's offset above the datum.
The height delta uses the same NW-SE diagonal as city_marine and the driving pawn.
"""

import json

import numpy as np

# North-first row, column, original cm, replacement cm ODN. Rounded medians of
# EA P_13093 last returns in a +/-3 m square. Exclude row 105 column 35 where
# the canopy obscures the surface. See the Horizon study for counts and dates.
SAMPLES = (
    (103, 33, 415, 381),
    (103, 34, 559, 379),
    (103, 35, 514, 379),
    (104, 34, 458, 392),
    (104, 35, 611, 389),
    (104, 36, 627, 389),
    (104, 37, 463, 386),
    (105, 36, 460, 399),
    (105, 37, 590, 395),
    (105, 38, 506, 391),
    (106, 38, 421, 401),
)

DELTA = {(r, c): (new - old) / 100 for r, c, old, new in SAMPLES}


def correct(grid):
    for j, i, old, new in SAMPLES:
        if abs(grid[j, i] - old / 100) > 1e-5:
            raise ValueError("Changed parent elevation at Horizon")
        grid[j, i] = new / 100


def offset(x, y):
    """Signed elevation change in metres, for a point on any ground layer."""
    u, v = (x + 2240) / 8, (1600 - y) / 8
    i, j = int(u), int(v)
    u -= i
    v -= j
    return (
        DELTA.get((j, i), 0) * (1 - max(u, v))
        + DELTA.get((j + 1, i + 1), 0) * min(u, v)
        + DELTA.get((j, i + 1), 0) * max(0, u - v)
        + DELTA.get((j + 1, i), 0) * max(0, v - u)
    )


def amend(xyz):
    points = xyz.reshape(-1, 3)
    x, y, z = points.T
    touched = np.where((x > -198400) & (x < -192800) & (y > 74400) & (y < 78400))[0]
    count = 0
    for k in touched:
        delta = offset(x[k] * 0.01, y[k] * 0.01)
        if abs(delta) > 1e-7:
            if not 300 < z[k] < 650:
                raise ValueError("Unexpected surface near terminal")
            z[k] = np.float32(z[k] + 100 * delta)
            count += 1
    return count


def adjust_stone(actor, xyz, removed):
    # The road crossing also has a stone underlay. It belongs to an
    # already edited building batch. Adjust the surviving corners once,
    # without adding a second replacement for this actor.
    if actor != "CF_Outer_stone_00":
        return xyz
    result = xyz.copy()
    selected = result[~removed]
    if amend(selected) != 90:
        raise ValueError("Unexpected terminal path extent")
    result[~removed] = selected
    return result


def surfaces(out, base):
    import export
    from exclude_union import array
    from oldport_export import read
    from photo_mirror import flat_normals
    from precinct_export import retain_faces

    actors = read(base / "surfaces.json")
    root = out.parents[1]
    layers = {
        "CF_Outer_ground_00",
        "SM_R_Areas0_paving",
        *(f"CF_Outer_grass_{i:02d}" for i in range(4)),
        *(f"CF_Outer_asphalt_{i:02d}" for i in range(2)),
    }
    for folder in (root / "Data", root / "Saved/Areas/Street"):
        manifest = read(folder / "manifest.json")
        for item in manifest if isinstance(manifest, list) else manifest["files"]:
            src = folder / item["file"]
            label = src.stem
            if label not in layers:
                continue
            if actors[label][0] != label or export.digest(src) != item["sha256"]:
                raise ValueError(src)
            raw = src.read_bytes()
            xyz = array(raw, "Vertices").reshape(-1, 3, 3).copy()
            count = amend(xyz)
            if not count:
                raise ValueError(label)
            dest = out / ("SM_CP_" + label + ".fbx")
            with flat_normals():
                rec = retain_faces(
                    dest, label, src, item, raw, xyz, np.zeros(len(xyz), bool)
                )
            if rec["triangles"] != item["triangles"]:
                raise ValueError("Lost faces in terminal surface")
            layers.remove(label)
            yield dict(rec, parent_count=actors[label][2], adjusted_corners=count)
    if layers:
        raise ValueError(("Missing ground layers", layers))


def append_surfaces(out, base):
    path = out / "manifest.json"
    files = json.loads(path.read_bytes())
    if sum(q.get("replaces") == "CF_Outer_stone_00" for q in files) != 1:
        raise ValueError("Missing crossing underlay")
    extra = list(surfaces(out, base))
    if {q.get("replaces") for q in files} & {q["replaces"] for q in extra}:
        raise ValueError("Duplicate surface replacement")
    path.write_text(json.dumps(files + extra, indent=1))
