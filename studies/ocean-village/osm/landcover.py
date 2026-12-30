"""Project supplementary OSM land use, trees and boundaries. See README.md."""

import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import numpy as np
import pyproj
import shapely as sh

ROOT = Path(__file__).parent
FRAME = sh.box(440720, 110380, 444160, 112440)


def category(t):
    if "building" in t or "building:part" in t or t.get("location") == "underground":
        return
    if t.get("barrier") in ("wall", "fence", "hedge"):
        return t["barrier"]
    if t.get("natural") in ("tree", "tree_row"):
        return t["natural"]
    if t.get("natural") in ("scrub", "wood"):
        return "wood"
    if (
        t.get("landuse")
        in ("grass", "flowerbed", "meadow", "recreation_ground", "cemetery")
        or t.get("leisure")
        in ("garden", "park", "pitch", "village_green", "common", "nature_reserve")
        or t.get("natural") in ("grassland", "wetland")
        or t.get("amenity") == "grave_yard"
        or t.get("surface") == "grass"
    ):
        return "green"
    if t.get("landuse") in ("railway", "brownfield", "construction"):
        return "aggregate"
    if (
        t.get("landuse") in ("industrial", "military")
        or t.get("surface") == "asphalt"
        or t.get("leisure") == "cruise_terminal"
    ):
        return "yard"
    if t.get("landuse") in ("retail", "commercial") or t.get("surface") in (
        "concrete",
        "paving_stones",
        "paved",
        "sett",
        "slabs",
    ):
        return "paving"


def main():
    grid = Path("runs/uk_os_OSTN15_NTv2_OSGBtoETRS.tif")
    assert (
        hashlib.sha256(grid.read_bytes()).hexdigest()
        == "5d6ed64d2119952c4c559fa1fccbc594b6520fc3ec3ef2fc10be13202c4384fa"
    )
    pyproj.datadir.append_data_dir(str(grid.resolve().parent))
    project = pyproj.Transformer.from_crs(4326, 27700, always_xy=True)
    data = {}
    for area in ("centre", "west", "extended"):
        for f in ET.parse(f"runs/ground/{area}.osm").getroot():
            if f.tag not in {"node", "way", "relation"}:
                continue
            key = f.tag + "/" + f.get("id")
            if key not in data or int(f.get("version")) > int(data[key].get("version")):
                data[key] = f
    nodes = {
        e.get("id"): (float(e.get("lon")), float(e.get("lat")))
        for e in data.values()
        if e.tag == "node"
    }
    points = dict(
        zip(nodes, np.array(project.transform(*zip(*nodes.values()))).T.round(3))
    )
    assert "OSTN15" in project.get_last_used_operation().definition

    def coords(w):
        return [points[n.get("ref")] for n in w.findall("nd")]

    def rings(r, role):
        lines = [
            coords(data["way/" + m.get("ref")])
            for m in r.findall("member")
            if m.get("type") == "way"
            and m.get("role") == role
            and "way/" + m.get("ref") in data
        ]
        return sh.union_all(
            [
                sh.Polygon(l)
                for l in sh.get_parts(sh.line_merge(sh.MultiLineString(lines)))
                if l.is_ring
            ]
        )

    features = []
    original = {
        f["id"]: sh.geometry.shape(f["geometry"])
        for f in json.loads((ROOT / "itchen.geojson").read_text(encoding="utf8"))[
            "features"
        ]
    }
    anchors = []
    for key, w in sorted(data.items()):
        tags = {n.get("k"): n.get("v") for n in w.findall("tag")}
        if (
            key in original
            and "building" in tags
            and w.tag == "way"
            and len(coords(w)) > 3
        ) and sh.hausdorff_distance(original[key], sh.Polygon(coords(w))) < 0.005:
            anchors.append(original[key].centroid.x)
        role = category(tags)
        if not role:
            continue
        if w.tag == "node":
            if role != "tree":
                continue
            g = sh.Point(points[w.get("id")])
        elif w.tag == "way":
            g = sh.LineString(coords(w))
            if role not in ("tree_row", "wall", "fence", "hedge"):
                if not g.is_ring or ("highway" in tags and tags.get("area") != "yes"):
                    continue
                g = sh.Polygon(g)
        elif tags.get("type") == "multipolygon" and role in (
            "green",
            "wood",
            "aggregate",
            "yard",
            "paving",
        ):
            g = rings(w, "outer").difference(rings(w, "inner"))
        else:
            continue
        if not FRAME.intersects(g) or g.is_empty:
            continue
        features.append(
            {
                "type": "Feature",
                "id": key,
                "properties": {"osm_version": int(w.get("version")), "cover": role},
                "geometry": sh.geometry.mapping(sh.make_valid(g)),
            }
        )
    assert min(anchors) < 441000 and max(anchors) > 443900
    print(
        len(anchors),
        "matched v2 building outlines",
        Counter(f["properties"]["cover"] for f in features),
    )
    result = {
        "type": "FeatureCollection",
        "crs": {"type": "name", "properties": {"name": "EPSG:27700"}},
        "features": features,
    }
    (ROOT / "landcover.geojson").write_text(
        json.dumps(result, separators=(",", ":")) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    main()
