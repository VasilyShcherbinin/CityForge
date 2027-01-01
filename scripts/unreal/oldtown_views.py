"""Reproducible public views of the pinned Old Town register."""

import json
from pathlib import Path

import numpy as np
import shapely as sh
from precinct_walk import paving

OUT = Path("runs/oldtown")
BASE = "SurveyParade01"
STUDY = Path("studies/old-town")


def read(p):
    return json.loads(Path(p).read_bytes())


def views():
    pin = read(OUT / "baseline.json")
    if (
        pin["sequence_sha256"]
        != "363d1aef802f133bf867a4e879de7c1b5936a338f45fe6adb3ff038ae61cfba1"
    ):
        raise ValueError("Review Old Town selection")
    audit = read(f"runs/quality/{BASE}/audit.json")
    obstacles = sh.STRtree([sh.Polygon(r["outline"][0]) for r in audit["buildings"]])
    trees = read(f"runs/parade/{BASE}/trees.json")
    grove = sh.STRtree(
        [sh.Point(x, y) for k, v in trees.items() if "bark" in k for x, y, *_ in v]
    )
    src = {r["id"]: r for r in read("runs/v2/glb/CityForge/report.json")["extension"]}
    for j, key in enumerate(pin["ids"], 1):
        r = src[key]
        shape = sh.Polygon(r["outline"][0]).buffer(0)
        eye = np.array(r["eye"], float)
        mid = np.array(r["target"], float)
        if not shape.contains(sh.Point(mid)):
            mid = np.array(shape.representative_point().coords[0])
        d = eye - mid
        d /= np.linalg.norm(d)
        hits = sh.get_coordinates(
            sh.LineString([mid, mid + d * 350]).intersection(shape.boundary)
        )
        at = hits[np.argmax(hits @ d)]
        height = r["height"]
        best = None
        for turn in [0, -0.26, 0.26, -0.52, 0.52, -0.88, 0.88]:
            heading = d + turn * d[::-1] * [1, -1]
            heading /= np.linalg.norm(heading)
            distance = min(68, max(10, height * 1.24, np.linalg.norm(at - eye)))
            for mult in [1, 0.75, 0.58, 1.25, 0.42]:
                p = at + distance * mult * heading
                line = sh.LineString([p, at + heading * 0.35])
                score = (
                    len(obstacles.query(line, predicate="intersects")) * 20
                    + len(grove.query(line, predicate="dwithin", distance=1.5)) * 2
                    + abs(turn) * 0.85
                    + abs(mult - 1)
                )
                if best is None or score < best[0]:
                    best = score, p
        score, p = best
        z = paving(*p) + 1.65
        if score >= 20:
            p = at + d * max(18, height * 1.6)
            z = r["ground"] + max(23, height * 1.65)
        elif score >= 2:
            z = max(z, r["ground"] + min(11, 0.72 * height))
        if j in (252, 254, 256, 262, 264, 267, 274, 276):
            # The Esplanade is below a retaining wall. Stand on the upper terrace.
            p = at + d * 4.55
            z = r["ground"] + 2.08
        aim = [*at, r["ground"] + 0.45 * height]
        fov = np.clip(
            np.degrees(2 * np.arctan2(max(6, height * 0.92), np.linalg.norm(at - p))),
            54,
            99,
        )
        yield {
            "id": key,
            "name": f"O{j:03}",
            "eye": [*p, z],
            "target": aim,
            "fov": float(fov),
            "size": [1024, 768],
            "occluded": score >= 20,
        }
    yield {
        "name": "District",
        "eye": [-1360, -310, 590],
        "target": [-979, 338, 6],
        "size": [1600, 1000],
        "fov": 57,
    }
    yield {
        "name": "Control",
        "eye": [-1021, 1520, 19.7],
        "target": [-1004, 1526, 21.2],
        "size": [1600, 920],
        "fov": 83,
    }


if __name__ == "__main__":
    poses = list(views())
    for file in sorted(STUDY.glob("*.json")):
        if file.stem not in (
            "landmarks",
            "castle",
            "holyrood",
            "west",
            "high",
            "east",
            "quay",
            "overrides",
        ):
            continue
        for k, r in read(file).items():
            if all(s in r for s in ("eye", "target", "fov")):
                j = next(i for i, v in enumerate(poses) if v.get("id") == k)
                name = f"Detail{j + 1:03}"
                poses = [v for v in poses if v["name"] != name]
                poses.append(
                    {
                        "name": name,
                        "building": k,
                        "eye": r["eye"],
                        "target": r["target"],
                        "fov": r["fov"],
                        "size": [1400, 1100],
                    }
                )
    holy = next(iter(read(STUDY / "holyrood.json").values()))
    for k, name in [("chancel", "Chancel"), ("west_gate", "Gate")]:
        if k + "_eye" in holy:
            poses.append(
                {
                    "name": name,
                    "building": "way/1315223105",
                    "size": [1400, 1100],
                    **{q: holy[k + "_" + q] for q in ("eye", "target", "fov")},
                }
            )
    (OUT / "poses.json").write_text(json.dumps(poses, indent=1))
    print(len(poses), "cameras")
