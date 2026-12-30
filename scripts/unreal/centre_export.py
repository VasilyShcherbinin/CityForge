"""Per-address street elevations, anchored to the archived CityForge wall triangles."""

import itertools
import json
import math
import re
from functools import lru_cache
from pathlib import Path

import bpy
import export
import numpy as np
import shapely as sh
import trimesh
from centre_cut import FLAT, OVERHEAD, cut, overhead
from centre_details import cylinder, details, guildhall
from centre_kiosk import kiosk
from centre_large import plates, shopping
from centre_link import link, ogle, thai
from centre_newroad import newroad
from centre_parade import parade
from centre_pavilion import pavilion
from centre_sections import SECTIONS, hanover, stepped
from centre_terrace import terrace
from finish_windows import openings
from frontages import MODEL, REPORT
from photo_mirror import flat_normals
from union_castle import Geometry

V2 = Path("runs/v2/glb/CityForge")
OUT = Path("unreal/CityForge/Saved/Centre")
STUDY = Path("studies/city-centre")
COLOURS = {
    "buff": (189, 158, 113),
    "cream": (216, 203, 176),
    "red": (157, 82, 58),
    "brown": (121, 83, 64),
    "white": (221, 220, 211),
    "grey": (153, 152, 143),
    "dark": (62, 63, 65),
    "glass": (68, 89, 99),
}
SIGN = [
    (37, 61, 78),
    (31, 52, 48),
    (119, 40, 39),
    (48, 49, 52),
    (39, 73, 103),
    (82, 52, 68),
    (42, 43, 38),
]
TRIM = (222, 219, 207)
METAL = (49, 52, 54)
SLATE = (77, 80, 81)
STONE = (190, 182, 161)


def read(p):
    return json.loads(p.read_bytes())


def evidence():
    d = {}
    for part in ("south", "mid", "north"):
        sheet = read(STUDY / (part + ".json"))
        if d.keys() & sheet.keys():
            raise ValueError("Duplicate survey ID")
        d.update(sheet)
    return d


@lru_cache(None)
def glyph(c):
    # Blender's built-in typeface. No external font, brand marks or image textures.
    font = bpy.data.curves.new("letter", "FONT")
    font.body = c
    font.resolution_u = 4
    obj = bpy.data.objects.new("type", font)
    bpy.context.collection.objects.link(obj)
    mesh = bpy.data.meshes.new_from_object(
        obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    )
    pts = np.array(
        [[mesh.vertices[i].co[:2] for i in t.vertices] for t in mesh.loop_triangles]
    )
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    bpy.data.curves.remove(font)
    lo = pts[:, :, 0].min()
    pts[:, :, 0] -= lo
    return pts, pts[:, :, 0].max() + 0.1


def letters(m, text, width, z, h, depth):
    text = re.sub("[^A-Z0-9 &'./+-]", "", text.upper().replace("\u2019", "'")).strip()
    if not text:
        return
    shapes = []
    x = 0
    for char in text:
        if char == " ":
            x += 0.34
            continue
        tri, w = glyph(char)
        shapes.append(tri + [x, 0])
        x += w
    scale = min((width - 0.45) / x, h * 0.91)
    for tri in np.concatenate(shapes):
        # Facing -Y. Discard submillimetre slivers at long names.
        p = (tri - [x / 2, 0.35]) * scale
        a, b, c = p
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) > 0.00004:
            m.poly(
                [(u, -depth, z + v) for u, v in (p if area > 0 else p[::-1])],
                (249, 241, 214),
                "plain",
            )


def candidates(scene, r, entry, pose):
    target = np.array(pose["target"][:2])
    eye = np.array(pose["eye"][:2])
    angle = entry["front"]
    desired = (
        np.array(
            [
                int("E" in angle) - int("W" in angle),
                int("N" in angle) - int("S" in angle),
            ]
        )
        if angle
        else eye - target
    )
    desired = desired / np.linalg.norm(desired)
    choices = []
    for role, (i, j) in r["faces"].items():
        if role not in ("District_Masonry", "District_Cladding", "District_Stonework"):
            continue
        mesh = scene.geometry[role]
        tri = mesh.vertices[mesh.faces[i:j]][:, :, [0, 2, 1]] * [1, -1, 1]
        for a, b, c in tri:
            width = np.linalg.norm(b[:2] - a[:2])
            height = c[2] - a[2]
            if (
                width < 1.35
                or height < 2.35
                or abs(a[2] - b[2]) > 0.005
                or abs(a[2] - r["ground"]) > 1
                or np.linalg.norm(c[:2] - b[:2]) > 0.01
            ):
                continue
            t = (b[:2] - a[:2]) / width
            n = t[::-1] * [1, -1]
            centre = (b[:2] + a[:2]) / 2
            side = centre - n * 0.25
            if not any(inside(poly, side) for poly in r["outline"]):
                continue
            offset = abs((centre - target) @ n) + max(
                0, abs((centre - target) @ t) - width / 2
            )
            score = 6 * (n @ desired) + min(width, 20) * 0.12 - min(offset, 45) * 0.21
            if n @ desired < 0.35:
                score -= 7
            choices.append((float(score), centre, t, width, height, a[2]))
    return sorted(choices, key=lambda x: x[0], reverse=True)


def inside(poly, p):
    x, y = p
    return (
        sum(
            (a[1] > y) != (b[1] > y)
            and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
            for a, b in itertools.pairwise(poly)
        )
        % 2
    )


def facade(m, r, e, wall, terrain, j):
    _, centre, t, w, h, z = wall
    m.angles.append((math.atan2(t[1], t[0]), *centre))

    def bar(x, y, base, width, depth, height, color, role="paint"):
        m.box(x, -y, z + base, width, depth, height, color, role)

    def pane(x, width, base, height, tint):
        m.poly(
            [
                (x - width / 2, -0.159, z + base),
                (x + width / 2, -0.159, z + base),
                (x + width / 2, -0.159, z + base + height),
                (x - width / 2, -0.159, z + base + height),
            ],
            tint,
            "glass",
        )

    style = e["style"]
    wallcolour = COLOURS[e["wall"]]
    role = (
        "brick"
        if e["wall"] in ("red", "brown", "buff")
        else "ashlar"
        if style == "heritage"
        else "plain"
    )
    ident = int(r["id"].split("/")[1])
    if j in (145, 169, 175, 207, 16):
        style = "shop"
    levels = max(1, min(int(e["floors"]), round(h / 2.55)))
    if j in (98, 109, 163, 164, 161, 89, 91, 16):
        levels = 3
    if j == 174:
        levels = 4
    if j in (228, 229):
        levels = 3
    if j == 26:
        levels = 2
    if j in (44, 68, 116, 210, 228, 157, 147, 149, 150, 152, 71, 87, 166):
        levels = 3
    if j in (169, 175):
        levels = 1
    shop = style == "shop" or (
        style in ("terrace", "heritage") and r["model"] == "Shopfront"
    )
    classic = style in ("terrace", "heritage")
    ribbon = style in ("glass", "office", "parking", "hotel") or (
        shop and ("band" in e["observed"] or "strip" in e["observed"])
    )
    frame = TRIM if classic or (shop and ident % 2) else METAL
    sill = STONE if classic else SLATE
    floor = min(h - 0.12, min(4.7, max(2.75, h / levels + 0.29))) if shop else 0
    if j in (223, 224):
        floor = 6.78
    if levels == 1 and shop:
        floor = min(h - 0.12, 4.4)
    thickness = max(0, min(0.96, z - terrain))
    bar(0, 0.069, -thickness, w - 0.008, 0.15, h + thickness, wallcolour, role)
    bar(0, 0.14, h - 0.12, w + 0.025, 0.24, 0.13, sill)
    if classic:
        bar(0, 0.15, h - 0.29, w, 0.18, 0.12, TRIM)
    signtext = ""
    if shop:
        hue = SIGN[ident % len(SIGN)]
        name = r.get("name") or ""
        if name:
            hue = next(
                (
                    color
                    for brand, color in [
                        ("primark", (17, 132, 161)),
                        ("boots", (22, 48, 105)),
                        ("nationwide", (24, 63, 117)),
                        ("paddy power", (24, 94, 56)),
                        ("natwest", (83, 48, 99)),
                        ("asda", (82, 139, 44)),
                        ("holland", (53, 94, 50)),
                        ("poundland", (31, 123, 137)),
                    ]
                    if brand in name.lower()
                ),
                hue,
            )
        hue = {
            50: (34, 31, 31),
            174: (36, 37, 38),
            181: (52, 60, 63),
            182: (26, 26, 28),
            197: (22, 48, 137),
            229: (31, 35, 37),
            226: (28, 32, 34),
            68: (104, 101, 90),
            44: (47, 84, 126),
            19: (34, 97, 56),
            20: (155, 29, 29),
            21: (29, 68, 56),
            24: (155, 29, 29),
            53: (117, 32, 50),
            54: (19, 114, 145),
            67: (51, 43, 38),
            99: (54, 54, 55),
            244: (162, 31, 36),
        }.get(j, hue)
        signtext = {
            226: "Scholars Arms",
            9: "ADS Recruitment",
            19: "Subway",
            23: "Oxfam Music",
            54: "Poundland",
            65: "Cafe Thrive",
            66: "Zento Sushi",
            145: "",
            175: "National Express",
            207: "Sharkeys",
            204: "",
            181: "Slug & Lettuce",
        }.get(j, name)
        if e.get("secondary"):
            signtext = ""
        if not signtext and r.get("address") and r["address"][0].isdigit():
            letters(
                m, r["address"].split()[0], min(w, 1.25), z + floor - 0.36, 0.27, 0.312
            )
        n = max(2, round((w - 0.22) / 1.44))
        unit = (w - 0.22) / n
        fh = min(0.93, 0.215 * floor)
        top = floor - fh
        bar(0, 0.14, -thickness, w, 0.028, top + thickness, hue)
        doorway = n // 2 if n > 4 else (n - 1 if ident % 2 else 0)
        for k in range(n):
            x = (k - (n - 1) / 2) * unit
            door = k == doorway
            bottom = (0.04 if door else 0.28) - thickness
            pane(
                x,
                unit - 0.092,
                bottom,
                top - bottom - 0.08,
                (61, 77, 82) if door else (77, 95, 100),
            )
            bar(x, 0.204, top - 0.47, unit, 0.052, 0.049, frame)
            if door:
                bar(x + unit * 0.33, 0.228, 0.88 - thickness, 0.039, 0.055, 0.57, TRIM)
                bar(x, 0.19, -thickness, unit, 0.23, 0.065, SLATE)
            else:
                bar(x, 0.193, bottom - 0.063, unit, 0.12, 0.068, STONE)
            bar(x - unit / 2, 0.195, -thickness, 0.072, 0.065, top + thickness, frame)
        for side in (-1, 1):
            bar(
                side * (w / 2 - 0.08),
                0.155,
                -thickness,
                0.16,
                0.17,
                floor + thickness,
                wallcolour,
                role,
            )
        bar(0, 0.21, top, w, 0.18, fh, hue)
        bar(0, 0.23, floor - 0.046, w + 0.02, 0.29, 0.075, SLATE)
        bar(0, 0.225, top, w, 0.19, 0.044, TRIM)
        forward = 0.89 if j in (54, 67) else 0.312
        if forward > 0.4:
            bar(0, 0.54, top, w, 0.65, fh, hue)
        letters(m, signtext, min(w, 14), z + top + fh * 0.57, fh * 0.78, forward)
    if j == 169:
        # Service side on Portland Terrace. A single entrance interrupts
        # the broad pale fascia rather than a continuous glazed shop.
        for sign in (-1, 1):
            span = (w - 11.6) / 2
            bar(
                sign * (5.8 + span / 2),
                0.47,
                -thickness,
                span,
                0.18,
                4.69 + thickness,
                TRIM,
                "plain",
            )
            for dx in np.arange(6.4, w / 2, 3.05):
                bar(sign * dx, 0.58, 0, 0.058, 0.05, 4.68, STONE)
        bar(0, 0.51, 4.72, w, 0.26, 1.57, TRIM, "plain")
        bar(0, 0.689, 4.75, 8.16, 0.14, 1.49, (71, 133, 46))
        letters(m, "ASDA", 7.5, z + 5.49, 1.42, 0.79)
    tailored = j in (161, 164, 166, 167, 171, 174, 181, 182, 204, 223, 224, 228, 229)
    if tailored:
        # Ribbon windows and panel spacing from the Above Bar research images.
        panel = {
            161: (159, 64, 54),
            164: (71, 91, 128),
            174: (185, 155, 122),
            181: SLATE,
            204: METAL,
            223: (152, 143, 134),
            224: (152, 143, 134),
            229: (148, 72, 49),
        }.get(j, TRIM)
        if j == 171 and centre[1] < 1157:
            panel = (141, 178, 187)
        bar(
            0,
            0.179,
            floor,
            w - 0.02,
            0.115,
            h - floor - 0.16,
            panel,
            "brick" if j == 229 else "plain",
        )
        narrow = j in (174, 223, 224)
        rows = levels - 1
        for i in range(rows):
            pitch = (h - floor) / rows
            strip = (
                j in (161, 164, 181, 182, 228)
                or (j == 229 and i == 0)
                or (j == 171 and centre[1] < 1157)
            )
            bays = 1 if strip else 3 if j in (174, 229) else 2 if narrow else 1
            unit = w / bays
            for k in range(bays):
                x = (k - (bays - 1) / 2) * unit
                span = unit * (
                    0.92 if strip else 0.48 if narrow else 0.62 if bays > 1 else 0.72
                )
                bottom = floor + i * pitch + pitch * (0.12 if j == 182 else 0.23)
                height = pitch * (0.79 if j == 182 else 0.60)
                bar(x, 0.25, bottom, span, 0.052, height, (64, 82, 94), "glass")
                n = (
                    2
                    if narrow
                    else max(1, round(span / (0.69 if j in (166, 171) else 1.14)))
                )
                trim = METAL if j in (167, 204, 223, 224, 228) else TRIM
                for u in np.linspace(x - span / 2, x + span / 2, n + 1):
                    bar(u, 0.29, bottom, 0.067, 0.061, height, trim)
                for v in (0, 0.74, 1):
                    bar(x, 0.29, bottom + height * v, span + 0.07, 0.061, 0.067, trim)
            if j in (181, 182) and (i == 0 or j == 182):
                bar(0, 0.45, floor + i * pitch + 1.1, w, 0.064, 0.06, TRIM)
                for x in np.linspace(-w / 2, w / 2, round(w / 0.15)):
                    bar(x, 0.45, floor + i * pitch + 0.13, 0.027, 0.03, 0.97, TRIM)
        for x in np.linspace(
            -w / 2 + 0.063, w / 2 - 0.063, 5 if j in (161, 164, 167, 171) else 2
        ):
            bar(
                x,
                0.315,
                floor,
                0.085,
                0.077,
                h - floor,
                METAL if j == 171 and centre[1] < 1157 else TRIM,
            )
        bar(0, 0.272, floor, w, 0.28, 0.126, SLATE)
        bar(0, 0.272, h - 0.18, w, 0.28, 0.164, TRIM)
        if j == 229:
            for x in (-w / 2 + 0.19, w / 2 - 0.19):
                bar(x, 0.288, 0, 0.29, 0.16, h * 0.65, TRIM)
    count = 0 if tailored else levels - int(shop)
    if count > 0:
        pitch = (h - floor) / count
        n = max(1, round(w / (1.85 if ribbon else 2.42 if classic else 2.72)))
        if j in (53, 16, 174):
            n = 3
        if j in (21, 76, 80):
            n = 2
        unit = (w - 0.22) / n
        for i in range(count):
            base = floor + i * pitch
            if ribbon or classic:
                bar(0, 0.16, base + 0.09, w, 0.13, 0.102, sill)
            for k in range(n):
                x = unit * (k - (n - 1) / 2)
                door = not shop and i == 0 and k == n // 2
                width = unit * (0.94 if ribbon else 0.49 if classic else 0.73)
                bottom = base + (0.05 - thickness if door else pitch * 0.24)
                top = base + pitch * (0.91 if ribbon else 0.83)
                if style == "parking":
                    bar(
                        x,
                        0.15,
                        base + pitch * 0.39,
                        unit * 0.95,
                        0.055,
                        pitch * 0.49,
                        METAL,
                    )
                    for k2 in range(3):
                        bar(
                            x,
                            0.185,
                            base + pitch * (0.4 + k2 * 0.14),
                            unit,
                            0.062,
                            0.043,
                            SLATE,
                        )
                    continue
                if style == "service":
                    if door:
                        for k2 in range(14):
                            bar(
                                x,
                                0.169,
                                bottom + (top - bottom) * k2 / 14,
                                width,
                                0.065,
                                (top - bottom) / 14 - 0.009,
                                SLATE,
                            )
                    continue
                bar(
                    x,
                    0.146,
                    bottom - 0.052,
                    width + 0.094,
                    0.021,
                    top - bottom + 0.108,
                    frame,
                )
                pane(
                    x,
                    width,
                    bottom,
                    top - bottom,
                    (60, 84, 93) if ribbon else (86, 106, 119),
                )
                if width > 1.39:
                    bar(x, 0.18, bottom, 0.051, 0.055, top - bottom, frame)
                bar(
                    x,
                    0.183,
                    bottom + (top - bottom) * (0.51 if classic else 0.73),
                    width,
                    0.049,
                    0.048,
                    frame,
                )
                if not door:
                    bar(x, 0.165, bottom - 0.094, width + 0.14, 0.18, 0.085, sill)
                if classic:
                    bar(x, 0.17, top + 0.041, width + 0.21, 0.17, 0.102, TRIM)
                if style == "flats" and i and k % 2 == 0 and unit > 1.8:
                    bar(x, 0.28, base, width + 0.14, 0.46, 0.097, SLATE)
                    bar(x, 0.49, base + 0.99, width + 0.1, 0.052, 0.051, METAL)
                    for dx in np.linspace(-width / 2, width / 2, 8):
                        bar(x + dx, 0.49, base + 0.08, 0.027, 0.033, 0.91, METAL)
    if not e.get("secondary") or j in (0, 15, 132, 68):
        details(m, j, w, z, h, bar, letters)
    m.angles.pop()
    return {
        "width": round(w, 2),
        "height": round(h, 2),
        "centre": centre.tolist(),
        "floors": levels,
        "sign": signtext,
    }


# Street end height and depth, in metres, from cross-sections of the EA grid.
RISES = {
    166: (10.49, 6.7),
    116: (10.15, 9.4),
    26: (6.7, 9),
    35: (7.9, 7),
    37: (7.85, 7.8),
    38: (7.82, 8),
    41: (7.76, 12),
    51: (10.94, 8.6),
    64: (13, 6.8),
    65: (12.75, 6.8),
    66: (12.86, 7),
    69: (10.98, 6.4),
    70: (11, 6.4),
    98: (11.4, 14.7),
    100: (10.89, 12),
    109: (9.82, 9),
    163: (11.6, 12),
    164: (10.6, 6),
    241: (8.26, 6),
}


def rise(m, r, wall, j, e):
    height, depth = RISES[j]
    score, centre, t, w, h, z = wall
    n = t[::-1] * [1, -1]
    shape = sh.Polygon(r["outline"][0]).buffer(0)
    slab = shape.intersection(
        sh.Polygon(
            [
                centre + t * dx - n * dy
                for dx, dy in [(-100, -1), (100, -1), (100, depth), (-100, depth)]
            ]
        )
    )
    if slab.area < 5 or height < h:
        raise ValueError(j)
    for part in sh.get_parts(slab):
        if part.area < 0.25:
            continue
        ring = sh.orient_polygons(part).exterior.coords
        for a, b in itertools.pairwise(ring):
            m.poly(
                [
                    (*a, z + h - 0.25),
                    (*b, z + h - 0.25),
                    (*b, z + height),
                    (*a, z + height),
                ],
                COLOURS[e["wall"]],
                "plain",
            )
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            m.poly(
                [
                    (*a, z + height)
                    for a in sh.orient_polygons(tri).exterior.coords[:-1]
                ],
                SLATE,
                "plain",
            )
    return score, centre, t, w, height, z


def main():
    if (
        export.digest(V2 / "model.glb") != MODEL
        or export.digest(V2 / "report.json") != REPORT
    ):
        raise ValueError("Pinned v2 release required")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    rows = read(Path("runs/centre/selection.json"))
    poses = read(Path("runs/centre/poses.json"))
    refs = evidence()
    if len(rows) != 246 or set(refs) != {r["id"] for r in rows}:
        raise ValueError("Evidence coverage")
    originals = {r["id"]: r for r in read(V2 / "report.json")["extension"]}
    OUT.mkdir(exist_ok=True, parents=True)
    cut(scene, rows, originals, OUT.resolve())
    model = Geometry()
    terrain = np.fromfile(
        "runs/centre/ground.bin", dtype="<f4", offset=4120 * 6880
    ).reshape(259, 431)

    def ground(point):
        x, y = (point - [-2240, 1600]) * [0.125, -0.125]
        i, k = int(x), int(y)
        return float(
            np.array([1 - y + k, y - k])
            @ terrain[k : k + 2, i : i + 2]
            @ np.array([1 - x + i, x - i])
        )

    index = {}
    sites = {}
    for j, (row, pose) in enumerate(zip(rows, poses, strict=True)):
        key = row["id"]
        if pose["id"] != key:
            raise ValueError(key)
        e = refs[key]
        r = originals[key]
        m = Geometry()
        record = {"faces": {}, "camera": pose["name"], "style": e["style"]}
        index[key] = record
        if j in (108, 112, 115, 118):
            e = dict(e, front="E")
        if j == 126:
            e = dict(e, style="office", wall="white")
        if j == 57:
            e = dict(e, style="service")
        if j in (237, 196, 238):
            e = dict(e, wall="red")
        if j in (80, 161, 164, 166, 167, 171, 174, 181, 182, 193, 197, 224, 228, 229):
            finish = {
                80: "grey",
                174: "red",
                193: "red",
                197: "red",
                224: "grey",
                228: "cream",
                229: "red",
            }
            e = dict(e, wall=finish.get(j, "white"))
        if j in (170, 176):
            e = dict(e, wall="red")
        if j == 14:
            thai(m, r, letters)
        elif j == 142:
            ogle(m, r)
        elif j in (49, 103):
            shopping(m, r, j, letters)
            record["replace"] = True
        elif j == 188:
            link(m, r)
            record["replace"] = True
        elif j == 52:
            kiosk(m, r, letters)
            record["replace"] = True
        elif j == 209:
            pavilion(m, r)
            record["replace"] = True
        elif j == 216:
            guildhall(m)
        elif j == 226:
            record.update(
                facade(
                    m,
                    r,
                    dict(e, style="shop"),
                    (
                        1,
                        np.array([-995.76, 1448.53]),
                        np.array([0.0718, -0.99742]),
                        20.69,
                        12.84,
                        17.45,
                    ),
                    17.43,
                    j,
                )
            )
        elif j == 134:
            cylinder(m, r["ground"])
            for a, c in m.parts.pop("Castle"):
                m.parts["glass" if c == (53, 88, 104) else "paint"].append((a, c))
        elif j in OVERHEAD:
            overhead(m, r, j)
            record["replace"] = True
        elif j not in SECTIONS and (
            e["style"] == "keep" or row["grade"] == "B" or j in (156, 160)
        ):
            record["retained"] = True
            continue
        else:
            walls = candidates(scene, r, e, pose)
            if not walls:
                print("No suitable wall", j, key)
                continue
            if j == 0:
                # The west wall of this Pitched home has real window cuts. No
                # single triangle spans the elevation, unlike the shop blocks.
                left, right = np.array(r["outline"][0][:2])
                w = np.linalg.norm(right - left)
                walls = [
                    (1, (left + right) / 2, (right - left) / w, w, 6.74, r["ground"])
                ]
                e = dict(e, floors=2)
            wall = walls[0]
            if j in (54, 67, 174, 210, 206):
                wall = (
                    *wall[:4],
                    {54: 10.98, 67: 12.66, 174: 13.46, 210: 12.34, 206: 20.76}[j],
                    wall[5],
                )
            if j in (186, 210):
                plates(m, r, j)
                record["replace"] = True
                record["survey"] = True
            if j in SECTIONS:
                if j in (61, 160):
                    a, b = np.array(r["outline"][0])[([0, 1] if j == 61 else [6, 7])]
                    length = np.linalg.norm(b - a)
                    wall = (
                        1,
                        (a + b) / 2,
                        (b - a) / length,
                        length,
                        wall[4],
                        r["ground"],
                    )
                wall = stepped(
                    m,
                    j,
                    r,
                    wall,
                    COLOURS[e["wall"]],
                    "brick" if e["wall"] in ("red", "brown", "buff") else "plain",
                )
                record["replace"] = True
                record["section"] = SECTIONS[j]
                if j == 61:
                    hanover(m, r, scene, wall)
            elif j in FLAT:
                poly = sh.Polygon(r["outline"][0])
                for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
                    m.poly(
                        [
                            (*a, wall[5] + wall[4])
                            for a in sh.orient_polygons(tri).exterior.coords[:-1]
                        ],
                        SLATE,
                        "plain",
                    )
            if j in RISES and j not in SECTIONS:
                wall = rise(m, r, wall, j, e)
                record["rise"] = RISES[j]

            def apply(face, profile, j=j, row=row, m=m, r=r):
                score, c, t, w, h, z = face
                pavement = ground(c + t[::-1] * [0.48, -0.48])
                delta = float(np.clip(pavement - z - 0.02, -1.45, h - 2.84))
                if j in (63, 73):
                    delta = max(delta, row["edge"])
                return facade(
                    m, r, profile, (score, c, t, w, h - delta, z + delta), pavement, j
                )

            if j in (170, 176):
                parade(m, r, j, letters)
            elif j in (235, 236, 238, 239, 240, 241):
                terrace(m, r, j, letters)
            elif j in (193, 194, 195, 196, 197):
                newroad(m, r, j, letters)
            elif j not in (61, 160):
                record.update(apply(wall, e))
            if j in (0, 15):
                for other in walls[1:]:
                    if other[2][1] < -0.64 and other[3] > 3.8:
                        apply(other, dict(e, secondary=True))
            if j in (171, 44, 54, 68, 94, 99, 106, 132, 145, 152, 163, 175, 199, 245):
                for other in walls[1:]:
                    if (
                        other[2] @ wall[2] > 0.93
                        and abs((other[1] - wall[1]) @ (wall[2][::-1] * [1, -1]))
                        < (4.8 if j == 44 else 2.4)
                        and other[3] > 2.2
                    ):
                        apply((*other[:4], wall[4], other[5]), dict(e, secondary=True))
        sites[key] = np.array([a for f in m.parts.values() for a, c in f], dtype="f")
        if not np.isfinite(sites[key]).all():
            raise ValueError(key)
        for role, faces in m.parts.items():
            start = len(model.parts[role])
            model.parts[role].extend(faces)
            record["faces"][role] = [start, start + len(faces)]
    OUT.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(OUT / "sites.npz", **sites)
    (OUT / "index.json").write_text(json.dumps(index, indent=1))
    print(len(sites), "changed")
    files = []
    with flat_normals():
        for role, parts in model.parts.items():
            xyz, rgb = map(np.array, zip(*parts))
            xyz = xyz.astype("f")
            colour = rgb.astype("f") / 255
            rgba = np.ones((len(xyz), 3, 4), "f")
            rgba[:, :, :3] = np.where(
                colour <= 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4
            )[:, None, :]
            extra = openings(xyz)[0] if role == "glass" else None
            files.append(
                export.export_piece(
                    (OUT / f"SM_CF_Centre_{role}.fbx").resolve(),
                    xyz,
                    rgba,
                    role,
                    extra_uvs=extra,
                )
            )
    (OUT / "manifest.json").write_text(json.dumps({"files": files}, indent=1))
    print(sum(f["triangles"] for f in files), "triangles")


if __name__ == "__main__":
    main()
