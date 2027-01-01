"""Suggest alternative viewpoints for a named set of obstructed CityForge views.

Run after a complete capture. This writes suggestions only. Re-render both
levels from the chosen poses and compare the street evidence before grading.
"""

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
import shapely as sh

RUN = Path("runs/citypass")


def propose(entry, ring, trees, neighbours, datum):
    """Prefer clear sight lines to a spread of points along the nearest wall."""
    target = np.array(entry["target"], dtype=float)
    current = np.array(entry["eye"], dtype=float)
    edges = np.diff(ring, axis=0)
    widths = np.linalg.norm(edges, axis=1)
    if np.any(widths < 0.01):
        raise ValueError("Degenerate outline")
    corners = ring[:-1]
    pos = np.sum((target[:2] - corners) * edges, axis=1) / widths**2
    dist = np.linalg.norm(
        corners + edges * np.clip(pos, 0, 1)[:, None] - target[:2], axis=1
    )
    j = dist.argmin()
    side = edges[j] / widths[j]
    normal = np.array([side[1], -side[0]])
    delta = current[:2] - target[:2]
    if np.dot(normal, delta) < 0:
        normal *= -1
    depth = np.linalg.norm(delta)
    if depth < 2 or dist[j] > 0.6 or abs(np.dot(delta, normal)) < 0.56 * depth:
        return None
    span = depth * math.tan(math.radians(entry["fov"] / 2))
    rays = np.linspace(
        -min(span * 0.55, widths[j] * 0.425), min(span * 0.55, widths[j] * 0.425), 7
    )
    goals = target[:2] + rays[:, None] * side
    local = trees[np.linalg.norm(trees[:, :2] - target[:2], axis=1) < 2 * depth + 6]
    best = None
    for scale in [0.62, 0.715, 0.825, 1, 1.15]:
        for offset in [-0.56, -0.36, -0.19, 0, 0.19, 0.36, 0.56]:
            start = target[:2] + (normal + offset * side) * depth * scale
            if np.linalg.norm(start - current[:2]) < 1.65:
                continue
            if any(
                len(neighbours.query(sh.LineString([start, p]), predicate="intersects"))
                for p in goals[[0, 3, -1]]
            ):
                continue
            vec = goals - start
            path = local[:, None, :2] - start
            frac = np.clip((path * vec).sum(axis=2) / (vec * vec).sum(axis=1), 0, 1)
            gap = np.linalg.norm(path - frac[:, :, None] * vec, axis=2)
            crown = np.maximum(0, 2.54 * local[:, 3, None] - gap)
            cost = (crown**2).sum() + 40 * np.count_nonzero(gap < 0.46)
            # Minimise foreshortening and keep the whole elevation in shot.
            fov = round(math.degrees(2 * math.atan(span / (scale * depth))))
            if not 45 <= fov <= 99:
                continue
            cost += abs(scale - 0.8) * 3.16 + abs(offset) * 2.2
            if best is None or cost < best[0]:
                z = max(datum(*start) + 1.875, current[2] + 0.185)
                best = (
                    cost,
                    {
                        "eye": [*start.round(3), round(float(z), 3)],
                        "target": entry["target"],
                        "fov": fov,
                    },
                )
    return best[1] if best else None


def read(path):
    return json.loads(path.read_bytes())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("level")
    p.add_argument("cameras", nargs="+")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    if not re.fullmatch("SurveyCityPass[0-9]+", args.level):
        p.error("Expected a city-pass level")
    from oldport_review import evidence

    pin = read(RUN / "baseline.json")
    idx = pin["ids"]
    notes = evidence(Path("studies/city-pass"))
    data = read(RUN / args.level / "trees.json")
    trees = np.vstack([v for k, v in data.items() if "_bark" in k and v])
    plans = [np.asarray(r["outline"][0]) for r in pin["buildings"]]
    shapes = [sh.Polygon(p) for p in plans]
    terrain = (
        np.array(read(Path("runs/v2/glb/CityForge/report.json"))["terrain"]["cm"])
        * 0.01
    )

    def datum(x, y):
        u = (2240 + x) / 8
        v = (1600 - y) / 8
        j, i = math.floor(v), math.floor(u)
        u -= i
        v -= j
        return (
            terrain[j, i] * (1 - max(u, v))
            + terrain[j + 1, i + 1] * min(u, v)
            + terrain[j, i + 1] * max(0, u - v)
            + terrain[j + 1, i] * max(0, v - u)
        )

    result = {}
    for camera in args.cameras:
        if not re.fullmatch("C[0-9]{4}", camera) or not 1 <= int(camera[1:]) <= len(
            idx
        ):
            p.error(camera)
        i = int(camera[1:]) - 1
        k = idx[i]
        if pin["buildings"][i]["id"] != k or k not in notes:
            raise ValueError(camera)
        neighbours = sh.STRtree(shapes[:i] + shapes[i + 1 :])
        suggestion = propose(notes[k], plans[i], trees, neighbours, datum)
        if suggestion:
            result[k] = suggestion
        else:
            print(camera, "needs manual placement")
    print(len(result), "proposed cameras")
    with args.out.open("x", encoding="utf8") as out:
        json.dump(result, out, indent=1)
        out.write("\n")


if __name__ == "__main__":
    main()
