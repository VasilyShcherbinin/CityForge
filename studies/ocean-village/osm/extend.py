"""Derive the offline Itchen map from three OSM responses and EA WCS tiles in runs/."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pyproj
import shapely as sh
from PIL import Image
from shapely.geometry import mapping

root = Path(__file__).parent
pyproj.datadir.append_data_dir(str(Path("runs").resolve()))
proj = pyproj.Transformer.from_crs(4326, 27700, always_xy=True)
nodes = {}
ways = {}
relations = {}
for file in ["centre", "west", "extended"]:
    src = ET.parse(f"runs/{file}.osm")
    nodes.update(
        {
            n.get("id"): (float(n.get("lon")), float(n.get("lat")))
            for n in src.iter("node")
        }
    )
    ways.update({w.get("id"): w for w in src.iter("way")})
    relations.update({r.get("id"): r for r in src.iter("relation")})
xy = dict(zip(nodes, np.array(proj.transform(*zip(*nodes.values()))).T.round(3)))
assert "OSTN15" in proj.get_last_used_operation().definition
dsm, dtm = [
    np.hstack(
        [np.asarray(Image.open(f"runs/{prefix}{k}.tif")) for prefix in ("centre-", "")]
    )
    for k in ["dsm", "dtm"]
]
assert dsm.shape == dtm.shape == (2060, 3440)
bounds = sh.box(440720, 110380, 444160, 112440)
features = []


def tags(w):
    return {n.get("k"): n.get("v") for n in w.findall("tag")}


def coords(w):
    return [xy[n.get("ref")] for n in w.findall("nd")]


def rings(r, role):
    return sh.get_parts(
        sh.line_merge(
            sh.MultiLineString(
                [
                    coords(ways[m.get("ref")])
                    for m in r.findall("member")
                    if m.get("ref") in ways and m.get("role") == role
                ]
            )
        )
    )


def add(w, g, **extra):
    if not g.intersects(bounds):
        return
    t = {
        k: v
        for k, v in tags(w).items()
        if k
        in (
            "name",
            "building",
            "building:levels",
            "highway",
            "bridge",
            "tunnel",
            "addr:street",
            "addr:housenumber",
            "amenity",
            "leisure",
            "roof:shape",
            "railway",
            "natural",
            "barrier",
            "parking",
        )
    }
    t.update(extra)
    if "building" in t:
        if not bounds.covers(g) or g.area < 3:
            return
        g = sh.orient_polygons(g)
        inner = g.buffer(-1.5)
        if inner.area < 8:
            inner = g
        x, y, X, Y = inner.bounds
        r, c = np.mgrid[
            int(112440 - Y) : int(112441 - y), int(x - 440720) : int(X - 440719)
        ]
        mask = sh.contains_xy(inner, c + 440720.5, 112439.5 - r)
        r, c = r[mask], c[mask]
        if len(r):
            h = float(np.percentile(dsm[r, c] - dtm[r, c], 90))
            if 2.4 <= h < 100:
                t["p90"] = round(h, 2)
    assert g.is_valid and not g.is_empty, w.get("id")
    features.append(
        {
            "type": "Feature",
            "id": w.tag + "/" + w.get("id"),
            "properties": t,
            "geometry": mapping(g),
        }
    )


# Close both banks beyond the frame before clipping. Dock mouths also lie outside.
river = relations["3534881"]
west, east = rings(river, "outer")
water = sh.make_valid(sh.Polygon([*west.coords, *east.coords])).intersection(bounds)
add(
    river,
    sh.union_all([g for g in sh.get_parts(water) if g.geom_type == "Polygon"]),
    natural="water",
)
for key in ["3519614", "3520479"]:
    r = relations[key]
    (line,) = rings(r, "outer")
    add(r, sh.make_valid(sh.Polygon(line)).intersection(bounds), natural="water")
# The northern shore of Southampton Water runs west from Ocean Dock.
sound = relations["3535360"]
shore = next(l for l in rings(sound, "outer") if l.bounds[3] > bounds.bounds[1])
assert shore.coords[0][0] < 440720 and shore.coords[-1][1] < 110380
sea = sh.Polygon([*shore.coords, (440000, 110000)])
add(sound, sh.make_valid(sea).intersection(bounds), natural="water")
members = set()
for r in relations.values():
    if "building" not in tags(r):
        continue
    outer = [sh.Polygon(l) for l in rings(r, "outer") if l.is_ring]
    if not outer:
        continue
    holes = [sh.Polygon(l) for l in rings(r, "inner") if l.is_ring]
    add(
        r,
        sh.union_all(outer).difference(sh.union_all(holes)),
        **(tags(relations["976258"]) if r.get("id") == "7299940" else {}),
    )
    members.update(
        m.get("ref") for m in r.findall("member") if m.get("role") == "outer"
    )
for k, w in ways.items():
    t = tags(w)
    if k == "23216725":
        continue
    elif k == "497396512" or t.get("natural") == "water":
        add(w, sh.Polygon(coords(w)))
    elif (
        "building" in t
        and k not in members
        and t["building"] not in ("roof", "boat", "no")
    ):
        g = sh.Polygon(coords(w))
        if g.is_valid:
            add(w, g)
    elif (
        t.get("amenity") == "parking"
        and t.get("parking", "surface") == "surface"
        and sh.LineString(coords(w)).is_ring
    ):
        add(w, sh.Polygon(coords(w)))
    elif (
        "highway" in t or t.get("railway") == "rail" or t.get("barrier") == "city_wall"
    ):
        g = sh.LineString(coords(w))
        if not g.is_valid:
            continue
        extra = {}
        if k == "9703382":
            pts = [g.interpolate(t, normalized=True) for t in np.linspace(0, 1, 81)]
            extra["deck"] = [
                round(float(dsm[int(112440 - p.y), int(p.x - 440720)]), 2) for p in pts
            ]
        add(w, sh.Polygon(g) if t.get("area") == "yes" and g.is_ring else g, **extra)
doc = {
    "type": "FeatureCollection",
    "crs": {"type": "name", "properties": {"name": "EPSG:27700"}},
    "features": features,
}
(root / "itchen.geojson").write_text(
    json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n"
)
