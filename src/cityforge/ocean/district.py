"""Map and elevation driven Southampton waterfront study."""

import itertools
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
import trimesh
from PIL import Image
from shapely.affinity import translate
from shapely.ops import split

from cityforge.scene.details import Assembly, Face

from . import albert, canute, channel, curtis, maritime, offices, streets, venues
from .boats import boat
from .cinema import cinema
from .frontage import PODIUM, promenade, retail
from .hotel import build as hotel
from .lightship import lightship
from .museum import museum
from .noc import campus, quay_shed
from .review import cells, face_ranges, inspect
from .roofs import WINGS, covered_parking, gabled, wings
from .survey import survey
from .towers import tower

HISTORIC = {
    "way/184356108": ("Canute Chambers study", canute.build),
    "way/184356095": ("Ferry House study", curtis.build),
    "way/217642288": ("Royal Albert study", albert.build),
    "way/185004144": ("Albert Road block", albert.block),
}

ROOT = Path("studies/ocean-village")
BASE = 2.6
WHITE = (229, 225, 215)
CHARCOAL = (62, 67, 70)
BRICK = (171, 88, 53)
GLAZING = [(43, 68, 78), (56, 85, 97), (69, 93, 99), (35, 55, 63), (93, 112, 119)]


def edges(line):
    pts = np.asarray(line.coords)
    for a, b in itertools.pairwise(pts):
        d = b - a
        length = np.linalg.norm(d)
        if length > 0.04:
            yield a, d / length, length


def polygons(g):
    for p in sh.get_parts(g):
        if p.geom_type == "Polygon" and p.area > 0.01:
            yield sh.orient_polygons(p)


def sheet(m, g, z, c):
    for p in polygons(g):
        t = sh.constrained_delaunay_triangles(p)
        v = (
            sh.get_coordinates(sh.orient_polygons(t))
            .reshape(-1, 4, 2)[:, :3]
            .reshape(-1, 2)
        )
        h = z(v) if callable(z) else np.full(len(v), z)
        m.put(np.column_stack([v, h]), np.arange(len(v)).reshape(-1, 3), c)


def surface(a, u, w, z, h):
    return [[*a, z], [*(a + u * w), z], [*(a + u * w), z + h], [*a, z + h]]


QUAD = [[0, 1, 2], [0, 2, 3]]


def facade(m, p, h, levels, modern, tower, color, near, base=BASE):
    step = h / levels
    for line in [p.exterior, *p.interiors]:
        for a, u, w in edges(line):
            n = np.array([u[1], -u[0]])
            m.group = "Walls"
            m.put(surface(a, u, w, base, h), QUAD, color)
            if w < 1.35:
                continue
            count = max(1, round(w / (2.2 if modern else 3.25)))
            bay = w / count
            f = Face(m, *a, math.degrees(math.atan2(u[1], u[0])))
            balcony = (
                modern
                and near
                and w > 4
                and (w < 9 if tower else n[0] > 0.3 or n[1] < -0.3)
            )
            for i in range(levels):
                z = base + i * step
                m.group = "Glass"
                for j in range(count):
                    size = bay * (0.97 if tower else 0.91 if modern else 0.5)
                    start = a + u * ((j + 0.5) * bay - size / 2) + n * 0.035
                    m.put(
                        surface(
                            start,
                            u,
                            size,
                            z + step * (0.025 if tower else 0.09 if modern else 0.26),
                            step * (0.95 if tower else 0.81 if modern else 0.5),
                        ),
                        QUAD,
                        m.rng.choice(
                            [(45, 82, 107), (48, 77, 95), (62, 105, 135), (41, 71, 95)]
                        )
                        if tower
                        else m.rng.choice(GLAZING),
                    )
                if balcony:
                    m.group = "Balconies"
                    trim = CHARCOAL if tower else WHITE
                    f.rect(w / 2, z, w, 0.17, 0, 1.24, trim)
                    f.rect(w / 2, z + 1.11, w, 0.055, 1.17, 0.075, trim)
                    m.group = "Rails"
                    m.put(
                        surface(a + n * 1.21, u, w, z + 0.2, 0.89), QUAD, (64, 101, 111)
                    )
            if tower and w > 9:
                m.group = "Frames"
                x = w * 0.64
                f.rect(x, base, 3.45, h, 0, 0.24, (152, 80, 61))
                f.rect(x + 1.55, base, 0.28, h, 0.21, 0.32, CHARCOAL)
                for i in range(levels):
                    f.rect(
                        x - 0.55,
                        base + i * step + 0.78,
                        0.92,
                        1.42,
                        0.24,
                        0.04,
                        (43, 55, 62),
                    )
            if modern and near and not tower:
                m.group = "Frames"
                for k in range(0, count + 1, 3):
                    f.rect(
                        k * bay,
                        base,
                        0.58,
                        h,
                        0,
                        1.27 if balcony else 0.22,
                        WHITE,
                    )
            if near:
                m.group = "Roofline"
                f.rect(
                    w / 2,
                    base + h - 0.16,
                    w,
                    0.19,
                    -0.09,
                    0.29,
                    CHARCOAL if not modern else WHITE,
                )


def parking(m, p, h, levels):
    """Approximate open-sided deck structure. OSM level count includes roof parking."""
    m.group = "Parking"
    for level in range(levels):
        z = BASE + (h - 1.05) * level / (levels - 1)
        sheet(m, p, z + 0.04, (103, 103, 101))
        for a, u, w in edges(p.exterior):
            f = Face(m, *a, math.degrees(math.atan2(u[1], u[0])))
            f.rect(w / 2, z - 0.04, w, 1.09, -0.25, 0.25, (190, 180, 161))
            if level == 0:
                for t in np.arange(0.15, w, 6):
                    f.rect(t, z, 0.35, h, -0.46, 0.42, (155, 151, 139))


def structure(m, p, h, tags, near, *, skin=None):
    modern = h > 16
    pitched = (
        h >= 6
        and tags.get("roof:shape") != "flat"
        and not modern
        and tags["building"] not in ("commercial", "industrial", "warehouse", "retail")
    )
    color = m.rng.choice(
        [(188, 134, 87), (182, 112, 79), (202, 157, 106), (216, 200, 170)]
    )
    if modern:
        color = m.rng.choice([WHITE, WHITE, BRICK])
    rise = min(h * 0.24, 3.7) if pitched else 0
    main = h - rise
    levels = max(1, round(main / 3.15))
    if skin:
        skin(main, levels)
    else:
        facade(m, p, main, levels, modern, False, color, near)
    top = BASE + main
    m.group = "Roofs"
    if pitched:
        a, u, w = max(edges(p.minimum_rotated_rectangle.exterior), key=lambda e: e[2])
        centre = np.array(p.minimum_rotated_rectangle.centroid.coords[0])
        n = np.array([-u[1], u[0]])
        width = abs((a - centre) @ n)
        ridge = sh.LineString([centre - u * w, centre + u * w])
        tile = m.rng.choice([(103, 71, 59), (118, 76, 58), (78, 68, 65), (79, 77, 79)])

        def roof(v):
            delta = v - centre
            return top + rise * np.maximum(
                0,
                np.minimum(
                    1 - abs(delta @ n) / width, (w / 2 - abs(delta @ u)) / width
                ),
            )

        # Add hip lines at both ends by splitting off the triangular caps.
        parts = split(p, ridge)
        for part in polygons(parts):
            for side in [-1, 1]:
                tip = centre + side * u * (w / 2 - width)
                cap = sh.Polygon(
                    [tip, tip + side * u * w + n * w, tip + side * u * w - n * w]
                )
                sheet(m, part.intersection(cap), roof, tile)
                part = part.difference(cap)
            sheet(m, part, roof, tile)
        return
    sheet(m, p, top, (107, 106, 106))
    if near and p.area > 160:
        for _ in range(10):
            x, y = (
                m.rng.uniform(p.bounds[0], p.bounds[2]),
                m.rng.uniform(p.bounds[1], p.bounds[3]),
            )
            if p.contains(sh.box(x - 2, y - 2, x + 2, y + 2)):
                m.box((x, y, top + 0.45), (2.8, 1.8, 0.9), (178, 177, 168))
                m.box((x, y, top + 0.95), (2.5, 1.5, 0.1), CHARCOAL)


def estimate(p, raster):
    _, _, samples = cells(p, raster)
    return round(float(np.percentile(samples, 90)), 2) if len(samples) else None


def marina(m, basin, lines):
    rng = m.rng
    clear = basin.buffer(-1.4).difference(sh.union_all(lines).buffer(1.14))
    sh.prepare(clear)
    hulls = []
    fingers = []
    models = {k: boat(k).parts["details"] for k in ("motor", "sail", "cruiser")}
    for line in lines:
        for a, u, w in edges(line):
            n = np.array([-u[1], u[0]])
            f = Face(m, *a, math.degrees(math.atan2(u[1], u[0])))
            m.group = "Pontoons"
            f.rect(w / 2, 0.09, w, 0.42, -1, 2, (115, 108, 99))
            for offset in [-1, 0.93]:
                f.rect(w / 2, 0.48, w, 0.075, offset, 0.07, WHITE)
            for t in np.arange(2, w, 12):
                f.rect(t, 0.51, 0.28, 0.84, -0.8, 0.26, WHITE)
                f.rect(t, 1.29, 0.31, 0.14, -0.82, 0.29, (57, 91, 127))
            for t in np.arange(0.5, w, 18):
                pt = a + t * u
                m.box((*pt, 1.25), (0.35, 0.35, 3), CHARCOAL)
                m.box((*pt, 2.82), (0.36, 0.36, 0.17), WHITE)
            if w < 14:
                continue
            spacing = 6.35 if w > 60 else 5.5
            for sign in [-1, 1]:
                for j, t in enumerate(np.arange(spacing / 2, w - 1, spacing)):
                    if rng.random() < 0.30:
                        continue
                    length = rng.uniform(9, spacing * 2.62)
                    centre = a + t * u + sign * n * (1.85 + length / 2)
                    bounds = sh.Polygon(
                        [
                            centre
                            + n * i * length * 0.53
                            + u * k * (length * 0.16 + 0.22)
                            for i, k in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                        ]
                    )
                    if (
                        not clear.contains(bounds)
                        or any(b.intersects(bounds) for b in fingers)
                        or any(b.intersects(bounds) for b in hulls)
                    ):
                        continue
                    hulls.append(bounds)
                    kind = rng.choices(list(models), weights=[42, 37, 21])[0]
                    d = sign * n * (-1 if rng.random() < 0.17 else 1)
                    rot = np.array([[*d, 0], [-d[1], d[0], 0], [0, 0, 1]])
                    m.group = "Boats"
                    for v, faces, col in models[kind]:
                        m.put((v * length) @ rot + [*centre, 0], faces, col)
                    if j % 2 == 0:
                        m.group = "Pontoons"
                        start = a + (t - spacing * 0.5) * u + sign * n
                        end = start + sign * n * length * 0.62
                        if clear.contains(
                            sh.LineString([start + sign * n * 0.3, end]).buffer(0.14)
                        ) and not any(
                            b.intersects(sh.LineString([start, end]).buffer(0.25))
                            for b in hulls
                        ):
                            fingers.append(sh.LineString([start, end]).buffer(0.28))
                            m.beam((*start, 0.32), (*end, 0.32), 0.38, (163, 153, 139))
    return len(hulls)


def landscape(m, land, water, features, blocks, *, extended=False, ground=None):
    m.group = "Water"
    sheet(m, water, 0, (20, 83, 91))
    m.group = "Land" if ground else "Quays"
    sheet(m, land, BASE, (169, 161, 145))
    m.group = "Quays"
    for poly in polygons(land):
        for line in [poly.exterior, *poly.interiors]:
            if ground:
                line = ground.segment(line)
            for a, u, w in edges(line):
                m.put(surface(a, u, w, -2, BASE + 2), QUAD, (91, 83, 76))
                if np.linalg.norm(a) > 300:
                    continue
                f = Face(m, *a, math.degrees(math.atan2(u[1], u[0])))
                f.rect(w / 2, BASE - 0.28, w, 0.38, -0.45, 0.6, (206, 196, 178))
                f.rect(w / 2, 0.1, w, 0.54, 0, 0.04, (53, 57, 49))
                for t in np.arange(0.55, w, 3):
                    f.rect(t, -0.3, 0.22, 2.6, 0, 0.23, CHARCOAL)
                    f.rect(t, BASE, 0.055, 1, 0.04, 0.055, CHARCOAL)
                f.rect(w / 2, BASE + 0.97, w, 0.055, 0.04, 0.055, CHARCOAL)
    paved = []
    for foot in [True, False]:
        m.group = "Paths" if foot else "Roads"
        shapes = []
        for g, t in features:
            if "highway" not in t:
                continue
            key = t["highway"]
            if (key in ("footway", "pedestrian", "steps", "cycleway", "path")) != foot:
                continue
            radius = 1.1 if foot else 2.25 if key == "service" else 3.55
            shapes.append(
                g if g.geom_type == "Polygon" else g.buffer(radius, quad_segs=3)
            )
        pavement = sh.union_all(shapes).intersection(land)
        paved.append(pavement)
        sheet(
            m,
            pavement,
            BASE + (0.025 if foot else 0.05),
            (202, 193, 172) if foot else (86, 86, 85),
        )
    garden = land.buffer(-5).difference(sh.union_all([*blocks, *paved]).buffer(1.6))
    plaza = promenade(m, land, blocks)
    m.group = "Grass" if ground else "Gardens"
    lawn = garden.difference(plaza)
    sheet(m, lawn.simplify(0.12) if ground else lawn, BASE + 0.01, (112, 128, 77))
    m.group = "Gardens"
    tree = trimesh.creation.icosphere(subdivisions=1)
    sh.prepare(garden)
    for i in range(27800 if extended else 4200):
        if i < 4200:
            x, y = m.rng.uniform(-390, 390), m.rng.uniform(-380, 400)
        elif i >= 18000:
            x, y = m.rng.uniform(-2240, -720), m.rng.uniform(-460, 1600)
        else:
            x, y = m.rng.uniform(-720, 1200), m.rng.uniform(-460, 1600)
            if -390 < x < 390 and -380 < y < 400:
                continue
        if not sh.contains_xy(garden, x, y):
            continue
        r = m.rng.uniform(1.5, 3.85)
        # Consume the same draws so trees outside the quay stay put.
        leaf = m.rng.choice([(71, 95, 53), (81, 104, 51), (102, 123, 64), (62, 87, 53)])
        if sh.contains_xy(plaza, x, y):
            continue
        level = ground((x, y)) if ground else BASE
        m.box((x, y, level + r), (0.35, 0.35, r * 2), (80, 67, 55))
        m.put(
            tree.vertices * [r, r, r * 1.15] + [x, y, level + r * 2],
            tree.faces,
            leaf,
        )


def build():
    features = [
        (translate(sh.geometry.shape(f["geometry"]), -442960, -110840), f["properties"])
        for f in json.loads((ROOT / "osm/ocean.geojson").read_text())["features"]
    ]
    # The outer block includes the entire separately mapped Royal Albert Hotel.
    inn = next(g for g, t in features if t["osm_id"] == "way/217642288")
    features = [
        (g.difference(inn) if t["osm_id"] == "way/185004144" else g, t)
        for g, t in features
    ]
    dsm, dtm = [
        np.array(Image.open(ROOT / "elevation" / file))
        for file in ("dsm.tif", "dtm.tif")
    ]
    heights = dsm - dtm
    basin = next(g for g, t in features if t.get("leisure") == "marina")
    water = sh.union_all([g for g, t in features if t.get("natural") == "water"])
    land = sh.box(-410, -390, 440, 410).difference(water)
    lines = [
        g for g, t in features if t.get("man_made") == "pier" and g.intersects(basin)
    ]
    m = Assembly(1843)
    blocks = []
    records = []
    offsets = {}
    tags = {}
    selected = [
        (g, t)
        for g, t in features
        if t.get("building") not in (None, "boat", "roof") and land.contains(g.centroid)
    ]
    route = survey(features, [{"id": t["osm_id"]} for g, t in selected])
    roads = {
        street: sh.union_all(
            [g for g, t in features if t.get("highway") and t.get("name") == street]
        )
        for street in streets.TERRACES
    }
    for g, t in selected:
        view = route[t["osm_id"]]
        eye = np.array(view["eye"])
        family = streets.family(t, view["street"])
        road = roads.get(t.get("addr:street"))
        if road is not None and not road.is_empty and family == "Terrace study":
            eye = sh.get_coordinates(sh.shortest_line(g.centroid, road))[-1]
        m.rng.seed(t["osm_id"])
        height = estimate(g, heights)
        source = "DSM-DTM p90"
        if height is None or height < 2.4:
            height = 6
            source = "assumed"
        # These small podiums pick up adjacent tower returns.
        if t["osm_id"] in ("way/509291787", "way/410661848", "way/519433062"):
            height = 11 if t["building"] == "apartments" else 5
            source = "estimated podium"
        tags[t["osm_id"]] = t
        model = "Generic"
        if t["osm_id"] == "way/508688901":
            model = "Hotel study"
            height = 23
            source = "hotel study"
        else:
            for p in polygons(g):
                if t["osm_id"] in HISTORIC:
                    model, construct = HISTORIC[t["osm_id"]]
                    height = construct(m, p, height, t)
                    source = "EA roof zones and photo estimates"
                elif t["osm_id"] in maritime.IDS:
                    height = maritime.build(m, p, height, t, heights)
                    model, source = "Chambers study", "EA and historic photos"
                elif t["osm_id"] in offices.IDS:
                    height = offices.build(m, p, height, t, heights)
                    model, source = "Office study", "EA roof profile"
                elif t["osm_id"] in venues.IDS:
                    height = venues.build(m, p, height, t, heights)
                    model, source = "Venue study", "EA and exterior photos"
                elif t["osm_id"] == "way/30073931":
                    height = streets.multiplex(m, p)
                    model, source = "Former multiplex", "EA and historic photos"
                elif t["osm_id"] in channel.IDS:
                    height = channel.build(m, p, height, t, heights)
                    model, source = "Channel study", "EA roof and photo estimates"
                elif t["osm_id"] == "way/31861783":
                    museum(m, p, height)
                    model = "Museum study"
                elif t["osm_id"] == "way/53669936":
                    cinema(m, p, height)
                    model = "Cinema study"
                elif t.get("parking") == "multi-storey":
                    parking(m, p, height, int(t["building:levels"]))
                    model = "Parking decks"
                elif t["osm_id"] in {"way/45421725", "way/45421726"}:
                    height = quay_shed(m, p, heights)
                    model, source = "Quay shed", "EA median"
                elif t["osm_id"] == "relation/366200":
                    height = campus(m, p, height, heights)
                    model, source = "Campus study", "EA roof zones"
                elif t["osm_id"] in ("way/184359510", "way/509291786", "way/516805504"):
                    tower(m, p, height, t, heights)
                    model = "Tower study"
                elif t["osm_id"] in PODIUM:
                    retail(m, p, height)
                    model = "Quayside retail"
                elif t["osm_id"] == "way/31861773":
                    covered_parking(m, p)
                    model, source, height = "Covered parking", "EA bay profile", 12.1
                elif t.get("roof:shape") == "gabled":
                    height = gabled(m, p, height, t, heights)
                    model, source = "Gabled", "EA ridge profile"
                elif t["osm_id"] in WINGS and (peak := wings(m, p, heights, t)):
                    model, source, height = "Stepped wings", "EA roof zones", peak
                elif (
                    family in ("Terrace study", "Quayside row")
                    and height > 5
                    and p.area / p.minimum_rotated_rectangle.area > 0.7
                    and p.area < 95
                ):
                    height = streets.townhouse(m, p, height, t, heights, eye)
                    model, source = family, "EA ridge estimate"
                elif family:
                    model = (
                        family
                        if family not in ("Terrace study", "Quayside row")
                        else "Quay apartments"
                    )
                    streets.block(m, p, height, t, eye, model, basin.distance(p) < 100)
                else:
                    structure(m, p, height, t, basin.distance(p) < 100)
        if t["osm_id"] in streets.SAPPHIRE:
            model = "Sapphire and Cobalt"
        blocks.append(g)
        records.append(
            {
                "id": t["osm_id"],
                "name": t.get("name")
                or {
                    "way/184356109": "Maritime Chambers",
                    "way/184356097": "Wight House",
                }.get(t["osm_id"]),
                "height": height,
                "source": source,
                "model": model,
                "faces": face_ranges(m, offsets),
            }
        )
    exhibit = next(g for g, t in features if t["osm_id"] == "way/1178429650")
    # Separate the rounded hull from the wall cladding along the SE normal.
    exhibit = translate(exhibit, 0.262, -0.328)
    lightship(m, exhibit)
    m.rng.seed("gardens")
    forecourt = next(g for g, t in features if t["osm_id"] == "way/31861783").buffer(12)
    # Carry the display base beneath the three complete outlines crossing the
    # survey boundary. The analysis mask remains the original raster extent.
    margin = sh.box(-485, -465, -100, 470)
    landscape(
        m,
        land.union(margin.difference(sh.box(-410, -390, 440, 410))),
        water,
        features,
        [*blocks, exhibit, forecourt],
    )
    m.rng.seed("berths")
    boats = marina(m, basin, lines)
    scene = m.scene()
    for name, mesh in scene.geometry.items():
        mesh.vertices = mesh.vertices.astype("float32")
        keep = mesh.area_faces > 1e-9
        if not keep.all():
            prefix = np.r_[0, np.cumsum(keep)]
            for row in records:
                if name in row["faces"]:
                    row["faces"][name] = prefix[row["faces"][name]].tolist()
        mesh.update_faces(keep)
        mesh.remove_unreferenced_vertices()
    building = hotel(109.3, 19.8, 23)
    matrix = trimesh.transformations.rotation_matrix(math.radians(6.5), [0, 1, 0])
    matrix[:3, 3] = [-115.1, BASE, 36.68]
    for name, mesh in building.geometry.items():
        mesh.apply_transform(matrix)
        scene.add_geometry(mesh, node_name=name, geom_name=name)
    index = {}
    for row, g in zip(records, blocks, strict=True):
        key = row["id"]
        if row["model"] == "Hotel study":
            row["faces"] = {
                k: [0, len(mesh.faces)] for k, mesh in building.geometry.items()
            }
        row.update(route[key])
        inspect(scene, row, tags[key], g, heights, BASE)
        index[key] = row
    return scene, {
        "buildings": [index[k] for k in route],
        "boats": boats,
        "piers": len(lines),
        "basin_m2": round(basin.area, 2),
        "origin_bng": [442960, 110840],
    }
