"""Convert the archived OSM response to projected features for the Ocean Village trial."""

import gzip
import json
import xml.etree.ElementTree as ET
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
import pyproj
from shapely import (
    LineString,
    MultiLineString,
    Point,
    Polygon,
    box,
    line_merge,
    orient_polygons,
)
from shapely.geometry import mapping
from shapely.ops import split

ROOT = Path(__file__).resolve().parent
GRIDS = ROOT.parents[2] / "runs"
BOUNDS = (442550, 110450, 443400, 111250)
for path, digest in (
    (
        ROOT / "ocean.osm.gz",
        "6a33ce969bb6e888d6231e37bdb5831df577fb1d04c2311f3b7b3a20c513a661",
    ),
    (
        GRIDS / "uk_os_OSTN15_NTv2_OSGBtoETRS.tif",
        "5d6ed64d2119952c4c559fa1fccbc594b6520fc3ec3ef2fc10be13202c4384fa",
    ),
):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected bytes in {path.name}")
pyproj.datadir.append_data_dir(str(GRIDS))
proj = pyproj.Transformer.from_crs(4326, 27700, always_xy=True)
with gzip.open(ROOT / "ocean.osm.gz", "rb") as f:
    source = ET.parse(f)
nodes = {
    n.get("id"): [float(n.get("lon")), float(n.get("lat"))] for n in source.iter("node")
}
xy = dict(zip(nodes, np.array(proj.transform(*zip(*nodes.values()))).T.round(3)))
if "uk_os_OSTN15_NTv2_OSGBtoETRS.tif" not in proj.get_last_used_operation().definition:
    raise RuntimeError("OSTN15 required")
ways = {w.get("id"): w for w in source.iter("way")}
relations = {r.get("id"): r for r in source.iter("relation")}
features = []


def tags(w):
    return {n.get("k"): n.get("v") for n in w.findall("tag")}


def coords(w):
    return [xy[n.get("ref")] for n in w.findall("nd")]


def add(element, geom, **extra):
    ident = element.tag + "/" + element.get("id")
    if geom.is_empty or not geom.is_valid:
        raise ValueError("Bad geometry " + ident)
    if isinstance(geom, Polygon):
        geom = orient_polygons(geom)
    props = {
        **tags(element),
        "osm_id": ident,
        "osm_version": int(element.get("version")),
        **extra,
    }
    features.append(
        {"type": "Feature", "id": ident, "geometry": mapping(geom), "properties": props}
    )


for w in ways.values():
    t = tags(w)
    if t.get("building") or t.get("building:part") or t.get("natural") == "water":
        add(w, Polygon(coords(w)))
    elif t.get("highway") or t.get("man_made") == "pier":
        add(w, Polygon(coords(w)) if t.get("area") == "yes" else LineString(coords(w)))


for r in relations.values():
    if "building" not in tags(r):
        continue
    members = r.findall("member")
    lines = [coords(ways[m.get("ref")]) for m in members if m.get("role") == "outer"]
    holes = [coords(ways[m.get("ref")]) for m in members if m.get("role") == "inner"]
    outer = line_merge(MultiLineString(lines))
    if not isinstance(outer, LineString) or not outer.is_ring:
        raise ValueError("Expected a single closed building outline")
    add(r, Polygon(outer.coords, holes))


# Only the western bank of this large relation intersects the downloaded region.
# The complete river extends past three sides of the local elevation grid.
river = relations["3534881"]
lines = [
    coords(ways[m.get("ref")])
    for m in river.findall("member")
    if m.get("ref") in ways and m.get("role") == "outer"
]
bank = line_merge(MultiLineString(lines))
pieces = split(box(*BOUNDS), bank)
if len(pieces.geoms) != 2:
    raise ValueError("Unexpected riverbank")
(water,) = [p for p in pieces.geoms if p.contains(Point(443290, 110830))]
add(river, water, derived="west bank clipped to elevation bounds, east side filled")
doc = {
    "type": "FeatureCollection",
    "name": "Ocean Village",
    "crs": {"type": "name", "properties": {"name": "EPSG:27700"}},
    "features": features,
}
(ROOT / "ocean.geojson").write_text(
    json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n"
)
print(Counter(f["geometry"]["type"] for f in features))
