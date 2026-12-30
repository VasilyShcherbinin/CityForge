"""Verify the new precinct on reopening and publish the local camera comparison."""

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
from finish_review import PROJECT, digest, publish, read
from portrait_review import require
from realm_review import captures

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
import precinct_ground

OUT = Path("runs/precinct")
BASE = "SurveyGrove04"
CONTENT = PROJECT / "Content/CityForge"
STAGING = PROJECT / "Saved/Precinct"


def passage(xyz):
    # Test the swept 6.6 m carriageway at three heights, well inside the portal.
    # Reject even a single wall triangle spanning the centre from outside.
    import shapely as sh

    axis = sh.LineString([(-1083.14, 887.7), (-1091.35, 938.97)])
    lane = axis.buffer(3.3, cap_style="flat")
    for h in (11.3, 13.9, 15.1):
        section = xyz[(xyz[:, :, 2].min(1) < h) & (xyz[:, :, 2].max(1) >= h)]
        a = section.reshape(-1, 3)
        b = np.roll(section, -1, axis=1).reshape(-1, 3)
        sel = (a[:, 2] < h) != (b[:, 2] < h)
        a, b = a[sel], b[sel]
        pts = a + (b - a) * ((h - a[:, 2:]) / (b[:, 2:] - a[:, 2:]))
        hits = sh.intersects(lane, sh.linestrings(pts[:, :2].reshape(-1, 2, 2)))
        require(not hits.any(), f"Obstruction under Portland Terrace at {h} m ODN")
    return True


def check(level):
    require(re.fullmatch("SurveyPrecinct[A-Za-z0-9]+", level), level)
    before, dest = OUT / BASE, OUT / level
    folder = CONTENT / level
    old = read(before / "surfaces.json")
    new = read(dest / "surfaces.json")
    edits = read(dest / "expected.json")
    require(old | edits == new, "Scene changed on reload")
    for field in ["trees", "sky", "instances"]:
        require(
            read(before / (field + ".json")) == read(dest / (field + ".json")), field
        )
    ground = (CONTENT / BASE / "ground.bin").read_bytes()
    obstacles = read(dest / "obstacles.json")
    require(
        precinct_ground.update(ground, obstacles)
        == (folder / "ground.bin").read_bytes(),
        "Grid mismatch",
    )
    passage(np.load(STAGING / "precinct_north.npy"))
    inventory = {
        "ground.bin",
        f"L_{level}.umap",
        "Materials/M_W_sail.uasset",
        "Materials/M_W_jade.uasset",
    }
    items = read(dest / "manifest.json")
    require(items == read(STAGING / "manifest.json"), "Wrong staging version")
    labels = set()
    added = removed = 0
    for item in items:
        name = Path(item["file"]).stem
        role = item["role"]
        label = item.get("replaces", name)
        inventory.add("Meshes/" + name + ".uasset")
        require(digest(STAGING / item["file"]) == item["sha256"], name)
        if "replaces" in item:
            require(digest(Path(item["original"])) == item["source"], name)
            require(
                old[label][0] == item["previous"]
                and old[label][2] == item["triangles"] + item["removed"],
                label,
            )
            removed += item["removed"]
            mat = old[label][1]
        else:
            added += item["triangles"]
            if role in ("sail", "jade"):
                mat = f"/Game/CityForge/{level}/Materials/M_W_{role}.M_W_{role}"
            elif role in ("lamp", "room", "pane"):
                mat = old["SM_P_" + role][1]
            else:
                mat = old["SM_CF_Centre_" + role][1]
        require(new[label] == [name, mat, item["triangles"]], label)
        labels.add(label)
    require(
        set(edits) == labels and removed == 69796 and len(new) == len(old) + 10,
        ("inventory", removed, len(new)),
    )
    files = [
        {"name": p.relative_to(folder).as_posix(), "sha256": digest(p)}
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    ]
    require(
        len(files) == 19 and {f["name"] for f in files} == inventory,
        "Content inventory",
    )
    names = {p["name"]: p["label"] for p in read(OUT / "poses.json")}
    views = captures(OUT, BASE, level, count=24, scale=2)
    commands = read(before / "performance.json")["commands"]
    require(
        commands == read(dest / "performance.json")["commands"]
        and "t.MaxFPS 50" in commands,
        "Capture settings",
    )
    summary = {
        "level": level,
        "benchmark": names,
        "precinct": True,
        "views": views,
        "files": files,
        "added": added,
        "removed": removed,
    }
    publish(
        summary,
        OUT,
        [
            ("Grove", before / "performance.json"),
            ("Precinct", dest / "performance.json"),
        ],
        tuple(names)[:5] + ("B08", "B11", "B16"),
    )
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(
        level,
        len(files),
        "files",
        len(views),
        "pairs",
        added,
        "new triangles",
        removed,
        "retired",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    check(parser.parse_args().level)
