"""Validate the reopened autumn map against Fronts01, then build a local slider."""

import argparse
import json
import re
from pathlib import Path

import numpy as np
from finish_review import PROJECT, digest, publish, read
from realm_review import captures

OUT = Path("runs/autumn")
BASE = "SurveyFronts01"
CONTENT = PROJECT / "Content/CityForge"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_grid(parent, after, rows):
    require(len(parent) == len(after) == 28792116, "Driving grid length")
    size = 4120 * 6880
    require(parent[size:] == after[size:], "Terrain heights")
    old = np.frombuffer(parent, "u1", count=size).reshape(4120, 6880)
    cells = old.copy()
    for row in rows:
        x, y = row["pose"][:2]
        i = int((x + 2240) * 2)
        j = int((1600 - y) * 2)
        require(
            1 <= i < 6879
            and 1 <= j < 4119
            and not old[j - 1 : j + 2, i - 1 : i + 2].any(),
            "New tree obstruction",
        )
        for a in range(i - 1, i + 2):
            for b in range(j - 1, j + 2):
                dist = np.hypot(-2240 + 0.5 * a + 0.25 - x, 1600 - 0.5 * b - 0.25 - y)
                if dist < 0.54 and abs(dist - 0.54) > 0.001:
                    cells[b, a] = 1
    observed = np.frombuffer(after, "u1", count=size).reshape(old.shape)
    require(np.all((old == 0) | (old == observed)), "Changed road or parking")
    require(
        np.all((cells == observed) | ((old == 0) & (observed == 1))), "Unexpected cell"
    )
    require(np.all(observed[cells == 1] == 1), "Missing obstacles")
    b, a = np.where((old == 0) & (observed != 0))
    pts = np.array([q["pose"][:2] for q in rows])
    for y, x in zip(b, a, strict=True):
        centre = np.array([x * 0.5 - 2239.75, 1599.75 - y * 0.5])
        require(np.linalg.norm(pts - centre, axis=1).min() < 0.541, "Off-site changes")
    return len(a)


def check_trees(dest, rows):
    before = read(OUT / BASE / "trees.json")
    after = read(dest / "trees.json")
    require(before.keys() == after.keys() and len(after) == 8, "Tree batches")
    for number in range(4):
        name = f"SM_CF_Tree{number}_bark_0"
        old = np.array(before[name])
        new = np.array(after[name])
        added = np.array([r["pose"] for r in rows if r["tree"] == number])
        require(
            np.allclose(
                new, after[name.replace("bark", "foliage")], atol=0.0001, rtol=0
            ),
            "Unpaired branches",
        )
        require(np.array_equal(old[:, :3], new[: len(old), :3]), "Moved tree")
        require(
            np.allclose(
                new[len(old) :], added[:, [0, 1, 2, 4, 4, 5]], atol=0.0002, rtol=0
            ),
            "Planting layout",
        )
        ratios = new[: len(old), 3:] / old[:, 3:]
        require(
            np.all((ratios[:, 2] >= 1.159) & (ratios[:, 2] <= 1.481))
            and np.all(ratios[:, :2] <= 1.101),
            "Tree scale",
        )


def check(level):
    require(re.fullmatch("SurveyAutumn[A-Za-z0-9]+", level), level)
    folder = CONTENT / level
    dest = OUT / level
    expected = read(dest / "expected.json")
    sky = read(dest / "sky.json")
    require(
        sky == expected["sky"] and "grade" in sky and "skyRGB" in sky,
        "Lighting mismatch",
    )
    old = read(OUT / BASE / "surfaces.json")
    new = read(dest / "surfaces.json")
    require(
        old | expected["meshes"] == new and len(new) == len(old) + 1, "Static actors"
    )
    require(
        all(new[k][::2] == v[::2] for k, v in old.items()), "Changed original geometry"
    )
    changes = {k for k in old if old[k] != new[k]}
    require(
        changes
        == {
            "CF_Marina_asphalt_00",
            "CF_Outer_asphalt_00",
            "CF_Outer_asphalt_01",
            "SM_CF_Road_line_0",
            "SM_CF_Road_yellow_0",
            "SM_CF_Road_yellow_1",
        },
        "Unexpected road material",
    )
    litter = PROJECT / "Saved/Autumn/Litter"
    (item,) = read(litter / "manifest.json")
    require(
        digest(litter / item["file"]) == item["sha256"]
        and new["SM_R_Autumn_plain"][2] == item["triangles"] == 128000,
        "Fallen leaves",
    )
    rows = read(OUT / "avenue.json")
    check_trees(dest, rows)
    prev = read(OUT / BASE / "instances.json")
    inst = read(dest / "instances.json")
    require(
        prev.keys() == inst.keys() and prev | expected["instances"] == inst,
        "Instance mismatch",
    )
    for k, v in prev.items():
        count = sum(k.startswith("SM_CF_Tree" + str(r["tree"]) + "_") for r in rows)
        require(inst[k][:2] == [v[0] + count, v[1]], k)
        if "_foliage_" not in k:
            require(inst[k][2] == v[2], k)
    require(
        digest(folder / "ground.bin") == digest(OUT / "ground.bin"), "Layout mismatch"
    )
    changed = verify_grid(
        (CONTENT / BASE / "ground.bin").read_bytes(),
        (folder / "ground.bin").read_bytes(),
        rows,
    )
    files = [
        {"name": f.relative_to(folder).as_posix(), "sha256": digest(f)}
        for f in sorted(folder.rglob("*"))
        if f.is_file()
    ]
    require(
        {v["name"] for v in files}
        == {
            "ground.bin",
            f"L_{level}.umap",
            "Meshes/SM_R_Autumn_plain.uasset",
            "Materials/M_A_asphalt.uasset",
            "Materials/M_A_roadpaint.uasset",
            "Materials/M_A_canopy.uasset",
        },
        "Extra files",
    )
    views = captures(OUT, BASE, level, count=27)
    summary = {
        "level": level,
        "autumn": len(rows),
        "files": files,
        "sky": sky,
        "views": views,
        "gridCells": changed,
    }
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(
        level, len(rows), "trees", changed, "grid cells", len(views), "paired cameras"
    )
    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("level")
    p.add_argument("--check-only", action="store_true")
    args = p.parse_args()
    report = check(args.level)
    if not args.check_only:
        publish(
            report,
            OUT,
            [
                ("Fronts", OUT / BASE / "performance.json"),
                ("Autumn", OUT / args.level / "performance.json"),
            ],
        )
