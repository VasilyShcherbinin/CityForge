"""City centre landmarks in the marina's east, north, up frame."""

import math
from itertools import pairwise

import numpy as np
import shapely as sh
import trimesh

from cityforge.architecture import template
from cityforge.scene.details import Face

from .district import BASE, QUAD, edges, parking, polygons, sheet, surface

GATE = "way/27050359"
STORE = "way/30914400"
NORTH = "way/250756944"
SOUTH = "way/465660355"
DECKS = {"way/87354468", "relation/3367404"}
BLUE = (19, 76, 147)
YELLOW = (255, 205, 18)
GLASS = (50, 86, 103)
SILVER = (195, 200, 196)
STONE = (191, 172, 142)


def gate(scene, outline):
    result, model = template("bargate")
    mesh = model.to_geometry()
    # Fit uses the SW corner and the line along the southern archways.
    coords = np.array(outline.exterior.coords)
    origin = coords[2]
    direction = coords[4] - origin
    transform = trimesh.transformations.rotation_matrix(
        math.atan2(direction[1], direction[0]), [0, 1, 0]
    )
    transform[:3, 3] = [origin[0], BASE, -origin[1]]
    mesh.apply_transform(transform)
    scene.add_geometry(mesh, node_name="District_Bargate", geom_name="District_Bargate")
    return result["params"]["peak"], {"District_Bargate": [0, len(mesh.faces)]}


def sign(f, word, z, scale, color):
    strokes = {
        "I": "0040 2024 0444",
        "K": "0004 0244 0240",
        "E": "44040040 0232",
        "A": "002440 1232",
        "W": "0410223044",
        "S": "440402424000",
        "T": "0444 2420",
        "Q": "0004444000 2140",
        "U": "04004044",
        "Y": "042244 2220",
    }
    for i, char in enumerate(word):
        x = 6 * (i - (len(word) - 1) / 2) - 2
        for path in strokes[char].split():
            points = [
                ((x + int(a)) * scale, z + int(b) * scale)
                for a, b in zip(path[::2], path[1::2], strict=True)
            ]
            for a, b in pairwise(points):
                f.line(a, b, 0.52, scale * 0.79, color)


def walls(m, p, h, color):
    for ring in [p.exterior, *p.interiors]:
        for a, u, w in edges(ring):
            m.put(surface(a, u, w, BASE, h), QUAD, color)
            yield Face(m, *(a + u * w / 2), math.degrees(math.atan2(u[1], u[0]))), w


def store(m, p, h):
    m.group = "IKEA"
    for f, w in walls(m, p, h, BLUE):
        f.rect(0, BASE, w, 6.2, 0, 0.08, GLASS)
        for x in np.arange(-w / 2, w / 2, 4.2):
            f.rect(x, BASE, 0.38, 6.3, 0, 0.28, SILVER)
        f.rect(0, BASE + 6.1, w, 0.45, 0, 0.31, YELLOW)
        f.rect(0, BASE + h - 0.5, w, 0.52, 0, 0.2, (36, 67, 104))
        if w > 30:
            sign(f, "IKEA", BASE + h - 10, min(w / 34, 1.58), YELLOW)
        if w > 85:
            f.rect(w * 0.32, BASE, 13, h - 0.6, 0.1, 0.24, YELLOW)
            f.rect(w * 0.32, BASE, 11, 5, 0.35, 0.1, GLASS)
            f.rect(w * 0.32, BASE + 5, 15, 0.58, 0.35, 4, YELLOW)
    sheet(m, p, BASE + h, (146, 153, 155))
    plant(m, p, BASE + h)


def plant(m, p, z):
    for _ in range(40):
        x, y = [
            m.rng.uniform(a, b) for a, b in zip(p.bounds[:2], p.bounds[2:], strict=True)
        ]
        if p.contains(sh.box(x - 4, y - 3, x + 4, y + 3)):
            m.box((x, y, z + 0.62), (5, 3, 1.25), (166, 172, 169))
            m.box((x, y, z + 1.27), (4.3, 2.4, 0.08), (86, 95, 95))


def shopping(m, p, h, south):
    m.group = "Westquay_South" if south else "Westquay_North"
    # The shopping floors step down towards Above Bar Street.
    parts = (
        [(p, h)]
        if south
        else [
            (p.intersection(sh.box(x, 750, X, 1060)), level)
            for x, X, level in [
                (-1300, -1140, 28),
                (-1140, -1075, 21),
                (-1075, -950, 15),
            ]
        ]
    )
    for shape, level in parts:
        for block in polygons(shape):
            for f, w in walls(
                m, block, level, (71, 77, 82) if south else (192, 166, 141)
            ):
                f.rect(0, BASE, w, 11, 0, 0.08, GLASS)
                for i in (0, 5.5, 10.8):
                    f.rect(0, BASE + i, w, 0.35, 0.09, 0.42, SILVER)
                for x in np.arange(-w / 2, w / 2, 3):
                    f.rect(x, BASE, 0.15, 11, 0.1, 0.18, SILVER)
                if south:
                    for i in np.arange(11.3, level, 0.82):
                        f.rect(0, BASE + i, w, 0.39, 0.08, 0.19, SILVER)
                elif w > 52:
                    sign(f, "WESTQUAY", BASE + level - 6, 0.85, (250, 249, 228))
                f.rect(0, BASE + level - 0.35, w, 0.4, 0, 0.33, SILVER)
            sheet(m, block, BASE + level, (139, 145, 144))
            plant(m, block, BASE + level)
    if not south:
        # Raised central atrium over the broad western wing.
        for y in range(862, 922, 12):
            for i in range(10):
                x = -1225 + 8 * i
                z = BASE + h - 5 * ((i - 4.5) / 5) ** 2
                m.box((x, y, z - 3), (8, 12, 6), (100, 146, 158))
                m.box((x, y, z), (8, 0.4, 0.35), SILVER)


def build(m, key, g, h):
    if key == STORE:
        store(m, g, h)
        return "IKEA Southampton"
    if key in (NORTH, SOUTH):
        shopping(m, g, h, key == SOUTH)
        return "Westquay South" if key == SOUTH else "Westquay North"
    if key in DECKS:
        parking(m, g, h, max(2, round(h / 3) + 1))
        return "Parking decks"
    return None


def public_space(m, features, land, ground=None):
    m.group = "Town_Walls"
    exclusions = []
    for g, t in features:
        if t.get("barrier") != "city_wall":
            continue
        exclusions.append(g.buffer(1.3))
        for a, u, w in edges(g.segmentize(4) if ground else g):
            f = Face(m, *a, math.degrees(math.atan2(u[1], u[0])))
            low = high = BASE
            if ground:
                # Retain the rise behind the medieval walls bordering Westquay.
                across = np.array([-u[1], u[0]])
                samples = ground(a + u * w / 2 + np.arange(-5, 6)[:, None] * across)
                low, high = samples.min() - 0.65, samples.max()
            f.rect(w / 2, low, w + 0.12, 4.8 + high - low, -0.9, 1.8, STONE)
            f.rect(w / 2, high + 4.8, w + 0.12, 0.24, -0.98, 1.96, (221, 208, 182))
            for x in np.arange(0.55, w, 2.4):
                f.rect(x, high + 5, 1.1, 0.72, -0.94, 1.88, STONE)
    lots = sh.union_all(
        [
            g
            for g, t in features
            if t.get("amenity") == "parking"
            and not t.get("building")
            and g.geom_type == "Polygon"
        ]
    ).intersection(land)
    m.group = "Car_Parks"
    sheet(m, lots, BASE + 0.015, (117, 117, 111))
    # Keep the forecourts clear of procedural trees.
    plaza = sh.union_all(
        [sh.box(-991, 771, -939, 850), sh.box(-1150, 695, -1090, 800)]
    ).intersection(land)
    m.group = "Precinct"
    sheet(m, plaza, BASE + 0.018, (201, 190, 168))
    return [*exclusions, lots, plaza]
