"""Virtual camera shortlist on the local Ocean Village map.

Street centrelines are framing suggestions, not walking directions or guarantees
of access or imagery. Visibility tests only the mapped building footprints in
plan. They omit trees, terrain, railings, traffic, scaffolding and vertical
clearance. Streets are grouped alphabetically after the museum street. Progress
within each uses the longest connected mapped line, so branches are approximate.

The inverse map is a local affine fit, not a general BNG transformation. We
matched archived ocean.osm.gz way nodes in order to the projected LineStrings
in ocean.geojson, keeping |east|, |north| < 450 m relative to (442960, 110840).
Least squares on [1, east, north] for 1,611 pairs (including shared nodes)
gave maximum in-sample residuals of 0.031 m east and 0.029 m north. This is
coordinate conversion precision, not map or camera position accuracy.
"""

from collections import defaultdict
from math import atan2, degrees, sqrt

import shapely as sh

MUSEUM = "way/31861783"
ADDRESS = "Royal Crescent Road"
# OSM entrance node 13140310046 on the southwest side of Solent Sky.
ENTRANCE = sh.Point(-201.521, 250.088)


def _world(eye, target):
    e, n = eye.x, eye.y
    lon = -1.390517876387 + 1.42185672735e-5 * e + 1.17053605319e-7 * n
    lat = 50.895440296631 - 7.44050293975e-8 * e + 8.99197488830e-6 * n
    # Grid north is about 0.474 degrees east of true north at the marina.
    bearing = degrees(atan2(target.x - e, target.y - n)) + 0.474
    return round(lat, 8), round(lon, 8), round(bearing, 2) % 360


def _choose(poly, tags, streets, lines, index, obstacles, own, clearance=0):
    aim = poly.centroid
    if not poly.contains(aim):
        aim = poly.representative_point()
    museum = tags["osm_id"] == MUSEUM
    if museum:
        # Aim a few centimetres inside the threshold instead of at the roof centre.
        aim = sh.Point(ENTRANCE.x + 0.07, ENTRANCE.y + 0.055)
    wanted = ADDRESS if museum else tags.get("addr:street")
    candidates = index.query(aim.buffer(95))
    if not len(candidates):
        candidates = [index.nearest(aim)]
    best = None
    offset = max(8, min(25, sqrt(poly.area) / 2))
    for i in sorted(candidates):
        road = lines[i]
        street = streets[i]
        label = street.get("name")
        cost = 0 if label else 18
        if label and label == wanted:
            cost -= 10
        if street.get("access") in ("private", "no"):
            cost += 30
        if street.get("bridge") == "yes":
            cost += 20
        if museum and label != ADDRESS:
            cost += 100
        if best and cost + road.distance(aim) >= best[0][1] and not best[0][0]:
            continue
        along = road.project(aim)
        samples = [along, max(0.0, along - offset), min(road.length, along + offset)]
        for s in dict.fromkeys(samples):
            eye = road.interpolate(s)
            if len(
                obstacles.query(
                    eye.buffer(clearance) if clearance else eye, predicate="intersects"
                )
            ):
                continue
            ray = sh.LineString((eye, aim))
            blocked = any(
                k != own for k in obstacles.query(ray, predicate="intersects")
            )
            # Prefer a frontal view of the mapped museum entrance.
            angle = 0
            if museum:
                angle = 35 * (
                    1 - ((aim.x - eye.x) * 0.78 + (aim.y - eye.y) * 0.62) / ray.length
                )
            score = (blocked, cost + ray.length + angle)
            if best is None or score < best[0]:
                best = score, i, eye
    if best is None and clearance:
        return _choose(poly, tags, streets, lines, index, obstacles, own)
    if best is None:
        raise ValueError(f"No exterior street viewpoint for {tags['osm_id']}")
    (blocked, _), i, eye = best
    lat, lon, heading = _world(eye, aim)
    label = streets[i].get("name") or "Unnamed " + streets[i]["highway"]
    return {
        "street": label,
        "eye": [eye.x, eye.y],
        "target": [aim.x, aim.y],
        "clear": not blocked,
        "lat": lat,
        "lon": lon,
        "heading": heading,
    }


def survey(features, records, *, clearance=0):
    """Return ordered building ID to camera records for district.build inputs."""
    plots = {}
    lines = []
    streets = []
    groups = defaultdict(list)
    for geom, tags in features:
        if tags.get("building") not in (None, "roof", "boat"):
            plots[tags["osm_id"]] = (geom, tags)
        if not tags.get("highway") or tags.get("tunnel") == "yes":
            continue
        line = geom.exterior if geom.geom_type == "Polygon" else geom
        if not line.length:
            continue
        streets.append(tags)
        lines.append(line)
        label = tags.get("name") or "Unnamed " + tags["highway"]
        groups[label].append(line)
    if not lines:
        raise ValueError("No mapped roads or paths")
    index = sh.STRtree(lines)
    obstacles = sh.STRtree([g for g, _ in plots.values()])
    lookup = {key: i for i, key in enumerate(plots)}
    tours = {}
    for label, parts in groups.items():
        connected = sh.line_merge(sh.MultiLineString(parts))
        tours[label] = max(sh.get_parts(connected), key=lambda g: g.length)
    result = {}
    for record in records:
        ident = record["id"]
        result[ident] = _choose(
            *plots[ident], streets, lines, index, obstacles, lookup[ident], clearance
        )

    def order(pair):
        ident, info = pair
        label = info["street"]
        at = tours[label].project(sh.Point(info["eye"]))
        return (label != ADDRESS, label.casefold(), ident != MUSEUM, at, ident)

    return dict(sorted(result.items(), key=order))
