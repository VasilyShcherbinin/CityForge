"""Prepare manual panorama requests without retrieving imagery."""

import json
from pathlib import Path

import shapely as sh

from cityforge.ocean.survey import _world


def streets():
    source = Path("studies/ocean-village/osm/itchen.geojson")
    roads = []
    for feature in json.loads(source.read_text())["features"]:
        tags = feature["properties"]
        if (
            tags.get("highway")
            not in {
                "primary",
                "secondary",
                "tertiary",
                "unclassified",
                "residential",
                "service",
                "living_street",
            }
            or tags.get("access") in {"no", "private"}
            or tags.get("tunnel") == "yes"
        ):
            continue
        if feature["geometry"]["type"] == "LineString":
            roads.append(sh.LineString(feature["geometry"]["coordinates"]))
    return sh.STRtree(roads)


def views(row, roads):
    eye = sh.Point(row["eye"][0] + 442960, row["eye"][1] + 110840)
    target = sh.Point(row["target"])
    result = [(row["lat"], row["lon"], row["heading"])]
    line = roads.geometries[roads.nearest(eye)]
    start = line.project(eye)
    seen = [eye]
    for step in (0, -9, 9, -18, 18):
        point = line.interpolate(max(0, min(line.length, start + step)))
        if point.distance(eye) > 40 or any(point.distance(p) < 4 for p in seen):
            continue
        seen.append(point)
        result.append(_world(sh.Point(point.x - 442960, point.y - 110840), target))
        if len(result) == 5:
            break
    return result
