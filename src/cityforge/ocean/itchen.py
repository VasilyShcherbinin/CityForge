"""Extend the pinned marina scene through central Southampton and across the Itchen."""

import argparse
import itertools
import json
import math
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely as sh
import trimesh
from shapely.affinity import translate

from cityforge.compiler.artifacts import validate_glb
from cityforge.scene.details import Assembly, unit

from . import centre, citywide, commercial, profiles, repairs, terminus, terrain
from .district import (
    BASE,
    QUAD,
    ROOT,
    edges,
    landscape,
    polygons,
    sheet,
    surface,
)
from .review import face_ranges, roof_check
from .survey import survey

MAP = ROOT / "osm/itchen.geojson"
CHURCH = ROOT.parent / "st-marys/st-marys.glb"
FRAME = sh.box(-2240, -460, 1200, 1600)
DECK = "way/9703382"
STADIUM = "relation/7299940"
SPIRE = "way/185281223"


def crossing(m, by_id, ground=None):
    """Sweep a concrete box girder and paths along the mapped road centre."""
    axis, tags = by_id[DECK]
    west = sh.line_merge(
        sh.MultiLineString(
            [by_id["way/" + k][0] for k in ("154260056", "262289410", "865392363")]
        )
    )
    east = sh.line_merge(
        sh.MultiLineString(
            [
                by_id["way/" + k][0]
                for k in (
                    "865392362",
                    "127678562",
                    "865392361",
                    "9660165",
                    "300713852",
                    "979561312",
                )
            ]
        )
    )
    if west.coords[-1] != axis.coords[0]:
        west = sh.reverse(west)
    if east.coords[0] != axis.coords[-1]:
        east = sh.reverse(east)
    line = sh.LineString([*west.coords[:-1], *axis.coords, *east.coords[1:]])
    # Suppress isolated vehicle returns. Blend the surveyed heights into the flat site.
    z = np.array(tags["deck"])
    z[1:-1] = np.median([z[:-2], z[1:-1], z[2:]], axis=0)
    stations = np.linspace(west.length, west.length + axis.length, len(z))
    distances = np.r_[0, stations, line.length]
    if ground:
        # The survey deck is already in ODN. Only the approach ramps meet terrain.
        heights = np.r_[
            ground(line.coords[0]) + 0.07, z, ground(line.coords[-1]) + 0.07
        ]
    else:
        heights = np.r_[BASE + 0.07, z - 2.8, BASE + 0.07]

    def point(s, d=0, h=0):
        p = line.interpolate(s)
        a = line.interpolate(max(0, s - 0.5))
        b = line.interpolate(s + 0.5)
        u = np.array([a.y - b.y, b.x - a.x]) / a.distance(b)
        return np.array(
            [*(np.array(p.coords[0]) + d * u), np.interp(s, distances, heights) + h]
        )

    m.group = "Itchen_Bridge"
    concrete = (185, 179, 165)
    steel = (68, 100, 109)
    # Each section follows the ramp gradient, including the parapets.
    steps = np.linspace(0, line.length, 201)
    for i, (a, b) in enumerate(itertools.pairwise(steps)):
        p, q = point(a), point(b)
        direction = q - p
        sideways = np.array([-direction[1], direction[0], 0]) / np.linalg.norm(
            direction[:2]
        )

        def strip(
            offset,
            width,
            level,
            depth,
            color,
            center=(p + q) / 2,
            along=direction,
            across=sideways,
        ):
            v = unit.vertices
            m.put(
                center
                + v[:, 0, None] * along
                + (offset + width * v[:, 1, None]) * across
                + (level + depth * (v[:, 2, None] - 0.5)) * [0, 0, 1],
                unit.faces,
                color,
            )

        strip(0, 13.7, -0.15, 0.85, concrete)
        strip(0, 10.4, 0, 0.18, (72, 75, 76))
        if a >= west.length and b <= stations[-1]:
            strip(0, 7.6, -0.98, 2.65, (149, 146, 136))
        else:
            strip(0, 10, -0.98, max(p[2], q[2]), concrete)
        for sign in (-1, 1):
            strip(sign * 5.95, 1.78, 0.16, 0.29, (205, 201, 187))
            strip(sign * 3.5, 0.13, 0.012, 0.02, (240, 234, 206))
            for level in (0.64, 1.27):
                strip(sign * 6.73, 0.12, level, 0.12, steel)
            m.box(point(a, sign * 6.73, 0.68), (0.13, 0.13, 1.18), steel)
        if i % 2 == 0:
            strip(0, 0.16, 0.012, 0.02, (249, 242, 219))
    m.group = "Itchen_Piers"
    # Leave an open navigation span at the crest.
    for x in (38, 96, 154, 212, 277, 344, 475, 548, 618, 684, 739):
        p = point(west.length + x)
        for side in (-1, 1):
            m.box(
                (*point(west.length + x, side * 2.5)[:2], (p[2] - 3) / 2),
                (2.6, 2.1, p[2] - 3),
                concrete,
            )
        m.box((*p[:2], p[2] - 3.7), (5, 10, 2), concrete)
        m.box((*p[:2], 0.4), (5, 10, 1.6), (113, 116, 109))
    m.group = "Itchen_Lights"
    for i, s in enumerate(np.arange(14, line.length, 29)):
        sign = (-1) ** i
        p = point(s, sign * 6.4)
        m.box(p + [0, 0, 4.4], (0.16, 0.16, 8.8), steel)
        m.beam(p + [0, 0, 8.76], point(s, sign * 4.7, 9), 0.14, steel)
        m.box(point(s, sign * 4.7, 9), (0.38, 0.9, 0.18), (238, 232, 203))


def stadium(m, ring, pitch, h):
    m.group = "St_Marys_Stadium"
    # The inner roof edge follows the mapped aperture. Raked red seating below.
    field = sh.Polygon(ring.interiors[0])
    sheet(m, field.buffer(22), BASE + 0.09, (62, 123, 67))
    for i in range(12):
        slab = field.buffer(3 + i * 1.55).difference(field.buffer(3 + (i - 1) * 1.55))
        sheet(m, slab, BASE + 1 + i * 1.04, (187, 42, 46) if i % 4 else (228, 208, 186))
    for a, u, w in edges(ring.exterior):
        for z, depth, color in [
            (0, 4, (207, 205, 192)),
            (4, h - 6, (176, 178, 175)),
            (h - 2, 2, (178, 184, 189)),
        ]:
            m.put(surface(a, u, w, BASE + z, depth), QUAD, color)
        normal = np.array([u[1], -u[0]])
        for z in np.arange(5, h - 0.5, 0.65):
            m.put(
                surface(a + 0.12 * normal, u, w, BASE + z, 0.115), QUAD, (102, 108, 110)
            )
        if w > 90 and abs(u[1]) > 0.9:
            repairs.reception(m, a, u, w, h)
            m.group = "St_Marys_Stadium"
        for t in np.arange(0, w, 7):
            pt = a + t * u
            m.beam(
                (*pt, BASE + h - 4),
                (*(pt + normal * 2.5), BASE + h + 1),
                0.21,
                (228, 230, 225),
            )
            m.beam(
                (*(pt + normal * 2.5), BASE + h + 1),
                (*pt, BASE + h),
                0.21,
                (228, 230, 225),
            )
            m.box((*(a + t * u), BASE + h / 2), (0.52, 0.52, h + 1), (226, 224, 209))
    sheet(m, ring, BASE + h, (206, 210, 207))
    for edge in (field.boundary, ring.exterior):
        for a, u, w in edges(edge):
            m.beam((*a, BASE + h), (*(a + w * u), BASE + h), 0.68, (248, 243, 225))
    for a, u, w in edges(field.exterior):
        for t in np.arange(0, w, 9):
            p = a + t * u
            q = sh.shortest_line(sh.Point(p), ring.exterior).coords[-1]
            mid = (p + q) / 2
            m.beam((*p, BASE + h), (*mid, BASE + h + 2), 0.44, (250, 247, 237))
            m.beam((*mid, BASE + h + 2), (*q, BASE + h), 0.44, (250, 247, 237))
    a, b, c, *_ = np.array(pitch.exterior.coords)
    u, v = b - a, c - b
    for i in range(0, 12, 2):
        p = a + v * i / 12
        sheet(
            m,
            sh.Polygon([p, p + u, p + u + v / 12, p + v / 12]),
            BASE + 0.12,
            (80, 148, 78),
        )
    markings = [
        pitch.boundary,
        sh.LineString([a + v / 2, b + v / 2]),
        pitch.centroid.buffer(9.15).boundary,
    ]
    for end, d in [(a, v), (a + v, -v)]:
        for width, depth in [(40.3, 16.5), (18.3, 5.5)]:
            l = end + u * (0.5 - width / 2 / np.linalg.norm(u))
            r = 2 * end + u - l
            step = d * depth / np.linalg.norm(d)
            markings.append(sh.LineString([l, l + step, r + step, r]))
    sheet(m, sh.union_all(markings).buffer(0.16), BASE + 0.16, (245, 244, 218))


def church(scene, footprint):
    # The west front runs from local (0,6) to (0,-6) in the authored model.
    a, b = np.array(footprint.exterior.coords)[2:4]
    north = (a - b) / np.linalg.norm(a - b)
    east = np.array([north[1], -north[0]])
    origin = (a + b) / 2
    rotation = trimesh.transformations.rotation_matrix(
        math.atan2(east[1], east[0]), [0, 1, 0]
    )
    rotation[:3, 3] = [origin[0], BASE, -origin[1]]
    mesh = trimesh.load_scene(CHURCH, process=False).to_geometry()
    mesh.apply_transform(rotation)
    scene.add_geometry(mesh, node_name="St_Marys_Church", geom_name="St_Marys_Church")
    return {"St_Marys_Church": [0, len(mesh.faces)]}


def retire_envelopes(scene, rows, replacing):
    """Remove only the old generic marina faces in the combined scene."""
    for name in {n for row in replacing for n in row["faces"]}:
        mesh = scene.geometry[name]
        keep = np.ones(len(mesh.faces), dtype=bool)
        for row in replacing:
            if name in row["faces"]:
                lo, hi = row["faces"][name]
                keep[lo:hi] = False
        prefix = np.r_[0, np.cumsum(keep)]
        for row in rows:
            if name in row["faces"]:
                row["faces"][name] = prefix[row["faces"][name]].tolist()
        mesh.update_faces(keep)
        mesh.remove_unreferenced_vertices()


def extend(scene, report, *, comparison=None):
    report["marina_sha256"] = report["glb_sha256"]
    by_id = {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            dict(f["properties"], osm_id=f["id"]),
        )
        for f in json.loads(MAP.read_text())["features"]
    }
    terminus.partition(by_id)
    water = sh.union_all(
        [g for g, t in by_id.values() if t.get("natural") == "water"]
    ).intersection(FRAME)
    land = FRAME.difference(water)
    ground = terrain.Terrain(water, by_id["way/497396512"][0])
    existing = {row["id"] for row in report["buildings"]}
    blocks = [by_id[key][0] for key in sorted(existing)]
    streets = [
        (g, t)
        for key, (g, t) in by_id.items()
        if key != DECK and t.get("tunnel") != "yes"
    ]
    keys = [
        key
        for key, (g, t) in by_id.items()
        if key not in existing and t.get("building") and land.contains(g.centroid)
    ]
    route = survey(streets, [{"id": key} for key in keys], clearance=0.8)
    index = sh.STRtree([by_id[key][0] for key in [*existing, *keys]])
    grid = np.load(profiles.DATA / "profiles.npz")["heights"]
    extra = json.loads((profiles.DATA / "exterior.json").read_text())
    prior = json.loads((profiles.DATA / "prior-fit.json").read_text())
    report["prior_sha256"] = prior["baseline"]
    m = Assembly()
    records = []
    offsets = {}
    replacing = [row for row in report["buildings"] if row["model"] == "Generic"]
    for row in replacing:
        row["before"] = roof_check(
            scene, row["faces"], profiles.samples(by_id[row["id"]][0], grid), BASE
        )
    retire_envelopes(scene, report["buildings"], replacing)
    for row in replacing:
        key = row["id"]
        g, t = by_id[key]
        m.rng.seed(key)
        h, model, source, _ = citywide.build(
            m, g, t | extra.get(key, {}), row, grid, index
        )
        row.update(
            height=h,
            model=model,
            source=source,
            evidence="Unresolved exterior",
            flags=["Height estimated manually"] if source == "assumed" else [],
            faces={"District_" + k: v for k, v in face_ranges(m, offsets).items()},
        )
    occupants = json.loads((profiles.DATA / "occupants.json").read_text())
    for key in keys:
        g, t = by_id[key]
        t = t | extra.get(key, {})
        occupant = occupants.get(key)
        if occupant:
            t = t | {k: v for k, v in occupant.items() if k not in ("id", "name")}
        evidence = "Individual study"
        blocks.append(g)
        m.rng.seed(key)
        height = t.get("p90", 6)
        source = "DSM-DTM p90" if "p90" in t else "assumed"
        model = "Generic"
        if key == centre.GATE:
            height, faces = centre.gate(scene, g)
            model, source = "Bargate", "Architectural study"
        elif key == SPIRE:
            height, model, source = 61, "St Mary’s Church", "Authored study"
            faces = church(scene, g)
        else:
            if key == STADIUM:
                model = "St Mary’s Stadium"
                stadium(m, g, by_id["way/497396512"][0], height)
            elif landmark := centre.build(m, key, g, height):
                model = landmark
                if key == centre.NORTH:
                    source = "Estimated roof zones"
            else:
                height, model, source, evidence = citywide.build(
                    m, g, t, route[key], grid, index, ground
                )
            faces = {"District_" + k: v for k, v in face_ranges(m, offsets).items()}
        records.append(
            {
                "id": key,
                "name": t.get("name") or (occupant or {}).get("name"),
                **({"occupant": occupant} if occupant else {}),
                "height": height,
                **({"street_lift": t["street_lift"]} if t.get("street_lift") else {}),
                "source": source,
                "model": model,
                "faces": faces,
                "use": next(
                    (
                        occupant[field]
                        for field in ("shop", "amenity", "office", "craft", "leisure")
                        if occupant and field in occupant
                    ),
                    t.get("amenity", t["building"]),
                ),
                "address": " ".join(
                    t[k] for k in ("addr:housenumber", "addr:street") if k in t
                ),
                "before": prior["fits"].get(key),
                "evidence": "Mapped occupant"
                if occupant and evidence != "Individual study"
                else evidence,
                "flags": ["Height estimated manually"] if source == "assumed" else [],
                "outline": [
                    np.round(p.exterior.coords, 2).tolist() for p in polygons(g)
                ],
            }
        )
    for name, mesh in m.scene().geometry.items():
        group = "District_" + name
        scene.add_geometry(mesh, node_name=group, geom_name=group)
    for row in records:
        row.update(route[row["id"]])
        if not row["clear"]:
            row["flags"].append("Street sightline uncertain")
    report["bounds"] = FRAME.bounds
    report["extension"] = sorted(records, key=lambda row: row["street"])
    # Recreate the archived comparison scene before introducing vertical offsets.
    groups = install_landscape(scene, by_id, land, water, streets, blocks)
    groups.update(k for k in scene.geometry if k.startswith(("District_", "St_Marys_")))
    clean_meshes(scene, groups, records + replacing)
    for row in records + replacing:
        if row["model"] == "Vantage Tower":
            row["flags"].append("Tower study conflicts with older surface data")
        obs = profiles.samples(by_id[row["id"]][0], grid)
        fit = row["fit"] = roof_check(scene, row["faces"], obs, BASE)
        if row["id"] in commercial.COURT_SHOPS:
            row["source"] = "Ground-floor unit beneath Wyndham Court"
            row["fit"] = {"median": None, "large": 0, "hits": 0, "cells": 0}
            continue
        if fit["hits"] < 4:
            row["flags"].append("Sparse roof samples")
        elif fit["median"] > 2:
            row["flags"].append("Roof discrepancy over 2 m")
        if (
            row["before"]
            and row["before"]["median"] is not None
            and fit["hits"]
            and round(fit["median"] - row["before"]["median"], 2) > 0.5
        ):
            row["flags"].append("Roof error increased over 0.5 m")

    flat = scene.export(file_type="glb")
    report["flat_sha256"] = sha256(flat).hexdigest()
    if comparison is not None:
        comparison.write_bytes(flat)
    del flat
    groups = install_landscape(scene, by_id, land, water, streets, blocks, ground)
    clean_meshes(scene, groups, [])
    terrain.place(scene, report, ground, by_id)


def install_landscape(scene, by_id, land, water, streets, blocks, ground=None):
    m = Assembly("gardens")
    blocks = blocks.copy()
    blocks.extend(
        [
            by_id["way/31861783"][0].buffer(12),
            by_id[DECK][0].buffer(8),
            sh.Polygon(by_id[STADIUM][0].exterior),
        ]
    )
    rails = sh.union_all(
        [g for g, t in streets if t.get("railway") == "rail"]
    ).intersection(land)
    blocks = [*blocks, *centre.public_space(m, streets, land, ground)]
    landscape(
        m,
        land,
        water,
        streets,
        [*blocks, rails.buffer(2)],
        extended=True,
        ground=ground,
    )
    m.group = "Railway"
    sheet(m, rails.buffer(1.75), BASE + 0.055, (116, 107, 94))
    sheet(
        m, rails.buffer(0.83).difference(rails.buffer(0.66)), BASE + 0.08, (56, 55, 52)
    )
    crossing(m, by_id, ground)
    for name, mesh in m.scene().geometry.items():
        if ground and name in terrain.SHEETS:
            mesh = terrain.drape(mesh, ground)
        elif ground and name in ("Quays", "Terraces"):
            terrain.furniture(mesh, ground, name)
        if name in scene.geometry:
            scene.delete_geometry(name)
        scene.add_geometry(mesh, node_name=name, geom_name=name)
    return set(m.parts)


def clean_meshes(scene, groups, rows):
    for name, mesh in scene.geometry.items():
        if name not in groups:
            continue
        mesh.vertices = mesh.vertices.astype("float32")
        keep = mesh.area_faces > 1e-9
        if keep.all():
            continue
        prefix = np.r_[0, np.cumsum(keep)]
        for row in rows:
            if name in row["faces"]:
                row["faces"][name] = prefix[row["faces"][name]].tolist()
        mesh.update_faces(keep)
        mesh.remove_unreferenced_vertices()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("marina", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--save-comparison",
        action="store_true",
        help="Also save the level model used for the archived camera poses",
    )
    args = parser.parse_args()
    source = args.marina / "model.glb"
    report = json.loads((args.marina / "report.json").read_text())
    if args.out.resolve() == args.marina.resolve() or "extension" in report:
        parser.error("Use a marina build as input and a separate output directory")
    if sha256(source.read_bytes()).hexdigest() != report["glb_sha256"]:
        raise ValueError("Marina report does not match its GLB")
    scene = trimesh.load_scene(source, process=False)
    args.out.mkdir(exist_ok=True, parents=True)
    extend(
        scene,
        report,
        comparison=args.out / "comparison.glb" if args.save_comparison else None,
    )
    model = args.out / "model.glb"
    scene.export(model)
    issues = validate_glb(model)["issues"]
    report.update(
        glb_sha256=sha256(model.read_bytes()).hexdigest(),
        triangles=sum(len(m.faces) for m in scene.geometry.values()),
        errors=issues["numErrors"],
        warnings=issues["numWarnings"],
    )
    for key, path in [
        ("osm/itchen.geojson", MAP),
        *(
            (f"osm/{name}", profiles.DATA / name)
            for name in (
                "exterior.json",
                "profiles.npz",
                "prior-fit.json",
                "occupants.json",
            )
        ),
        ("../st-marys/st-marys.glb", CHURCH),
    ]:
        report["inputs"][key] = sha256(path.read_bytes()).hexdigest()
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(len(report["extension"]), "additional buildings", report["glb_sha256"])


if __name__ == "__main__":
    main()
