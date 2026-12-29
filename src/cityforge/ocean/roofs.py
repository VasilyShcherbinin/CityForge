"""Roof profiles for the Ocean Village review. Fit only the nominated footprints."""

import numpy as np
import shapely as sh
from shapely.ops import split

from .review import cells

# Roof breaks with sustained differences in the inset samples. Exclude tiny
# footprints, tower-adjacent podiums, and known pitched or unobserved roofs.
WINGS = {
    "way/509291790",
    "way/184342425",
    "way/184342424",
    "way/53669908",
    "way/184356105",
    "way/218462038",
    "way/184359516",
    "way/184354994",
    "way/184356099",
    "way/185004145",
    "way/218462091",
    "way/185004144",
    "way/217754455",
    "relation/3522567",
    "way/184360461",
    "way/185004166",
    "way/184354993",
    "way/218461147",
}


def _partition(poly, xy, z, axes, depth=0):
    """At most four roof plates. Prefer the split reducing median-based L1 loss."""
    centre = float(np.median(z))
    best = None
    loss = abs(z - centre).sum()
    if depth < 2:
        for axis in axes:
            along = xy @ axis
            for cut in np.arange(np.ceil(along.min() + 3), along.max() - 3, 1.0):
                left = along < cut
                if min(left.sum(), (~left).sum()) < max(18, len(z) * 0.13):
                    continue
                a, b = z[left], z[~left]
                ha, hb = np.median(a), np.median(b)
                if abs(ha - hb) < 2.4:
                    continue
                gain = loss - abs(a - ha).sum() - abs(b - hb).sum()
                if gain > max(25, 0.17 * loss) and (best is None or gain > best[0]):
                    best = gain, axis, cut, left
    if best is None:
        return [(poly, round(centre, 2))]
    _, axis, cut, left = best
    n = np.array([-axis[1], axis[0]])
    mask = sh.Polygon(
        [
            axis * x + n * y
            for x, y in [(-1000, -1000), (cut, -1000), (cut, 1000), (-1000, 1000)]
        ]
    )
    return _partition(
        poly.intersection(mask), xy[left], z[left], axes, depth + 1
    ) + _partition(poly.difference(mask), xy[~left], z[~left], axes, depth + 1)


def wings(m, p, raster, tags):
    from .district import BASE, edges, facade, polygons, sheet
    from .streets import SAPPHIRE, courts

    x, y, z = cells(p, raster)
    valid = z > 2.5
    if valid.sum() < 36:
        return None
    _, u, _ = max(edges(p.minimum_rotated_rectangle.exterior), key=lambda e: e[2])
    axes = (u, np.array([-u[1], u[0]]))
    parts = _partition(p, np.c_[x, y][valid], z[valid], axes)
    if len(parts) == 1:
        return None
    # Only emit walls at the outer boundary of each successive storey band.
    # Snap the unions to a centimetre to dissolve floating point seams.
    previous = 0
    color = (186, 131, 91) if tags.get("building") == "dormitory" else (201, 190, 169)
    for h in sorted({h for _, h in parts}):
        skin = sh.union_all([g for g, top in parts if top >= h], grid_size=0.01)
        for section in polygons(skin):
            if tags["osm_id"] in SAPPHIRE:
                courts(
                    m,
                    section,
                    h - previous,
                    max(1, round((h - previous) / 3.2)),
                    BASE + previous,
                )
                continue
            facade(
                m,
                section,
                h - previous,
                max(1, round((h - previous) / 3.2)),
                h > 17,
                False,
                color,
                False,
                BASE + previous,
            )
        previous = h
    m.group = "Roofs"
    for g, h in parts:
        sheet(m, g, BASE + h, (118, 116, 111))
    return previous


def _pitch(m, p, axis, offset, width, eave, rise, tile, color, group="Roofs"):
    from .district import BASE, QUAD, edges, polygons, sheet

    n = np.array([-axis[1], axis[0]])
    span = max(1000, np.max(abs(np.asarray(p.exterior.coords) @ n)) + 1)
    ridge = sh.LineString([axis * offset - n * span, axis * offset + n * span])

    def roof(v):
        return BASE + eave + rise * np.maximum(0, 1 - abs(v @ axis - offset) / width)

    m.group = group
    for side in polygons(split(p, ridge)):
        sheet(m, side, roof, tile)
        for a, u, w in edges(side.exterior):
            b = a + u * w
            if max(abs(a @ axis - offset), abs(b @ axis - offset)) < 0.001:
                continue
            h, k = roof(np.array([a, b]))
            m.put([(*a, BASE + eave), (*b, BASE + eave), (*b, k), (*a, h)], QUAD, color)


def gabled(m, p, h, t, raster):
    from .district import BASE, edges, facade, polygons

    brick = (164, 101, 73)
    if t["osm_id"] == "way/53669937":
        # West wing, south wing and taller joint, following the three profiles.
        facade(m, p, 10.2, 3, False, False, brick, True)
        west = sh.box(-300, -50, -214, 50)
        south = sh.box(-214, -50, -150, 9)
        corner = p.difference(west.union(south))
        for piece, axis, pos, w, eave, rise in [
            (p.intersection(west), (0, 1), 16, 8.5, 10.2, 3.7),
            (p.intersection(south), (1, 0), -201.6, 13.2, 10.2, 3.3),
            (corner, (1, 0), -205.6, 8.5, 14, 4),
        ]:
            for section in polygons(piece):
                if eave > 10.2:
                    facade(
                        m,
                        section,
                        eave - 10.2,
                        1,
                        False,
                        False,
                        brick,
                        False,
                        10.2 + BASE,
                    )
                _pitch(
                    m, section, np.array(axis), pos, w, eave, rise, (85, 80, 78), brick
                )
        return 18.0
    rect = p.minimum_rotated_rectangle
    _, u, _ = max(edges(rect.exterior), key=lambda e: e[2])
    x, y, z = cells(p, raster)

    def profile(axis):
        q = np.array(rect.centroid.coords[0]) @ axis
        w = max(abs(np.array(rect.exterior.coords) @ axis - q))
        shape = 1 - abs(np.c_[x, y] @ axis - q) / w
        rise = float(
            np.clip(
                np.linalg.lstsq(np.c_[shape, np.ones(len(z))], z, rcond=None)[0][0],
                0.9,
                3.3,
            )
        )
        eave = float(np.median(z - rise * shape))
        return float(np.median(abs(z - rise * shape - eave))), axis, q, w, eave, rise

    _, axis, q, w, eave, rise = min(
        [profile(u), profile(np.array([-u[1], u[0]]))], key=lambda item: item[0]
    )
    facade(
        m,
        p,
        eave,
        int(t.get("building:levels", round(h / 3))),
        False,
        False,
        brick,
        True,
    )
    _pitch(m, p, axis, q, w, eave, rise, (115, 71, 52), brick)
    return round(eave + rise, 2)


def covered_parking(m, p):
    """Repeated 9.1 m bays in the Lucia Foster Welch parking footprint."""
    from .district import BASE, QUAD, edges, polygons, sheet, surface

    a = np.array([-220.419, 318.331])
    u = np.array([-0.343061, -0.939313])
    n = np.array([-u[1], u[0]])
    wall = (166, 119, 83)
    m.group = "Parking"
    annex = sh.Polygon(
        [
            a + x * u - y * n
            for x, y in [(36.9, -1), (74.4, -1), (74.4, 5.6), (36.9, 5.6)]
        ]
    )
    for section in polygons(p.intersection(annex)):
        sheet(m, section, BASE + 6.8, (109, 107, 100))
        for start, direction, width in edges(section.exterior):
            m.put(surface(start, direction, width, BASE, 6.8), QUAD, wall)
    p = max(polygons(p.difference(annex)), key=lambda polygon: polygon.area)
    for a0, d, w in edges(p.exterior):
        m.put(surface(a0, d, w, BASE, 10), QUAD, wall)
        for t in np.arange(0.4, w - 1.6, 3.1):
            m.put(
                surface(
                    a0 + t * d + np.array([d[1], -d[0]]) * 0.04, d, 1.6, BASE + 7, 1.5
                ),
                QUAD,
                (59, 65, 68),
            )
    for k in range(10):
        q = a @ u + 5.3 + 9.1 * k
        half = 5.5 if k == 0 else 4.55
        bay = sh.Polygon(
            [
                u * x + n * y
                for x, y in [
                    (q - half, -600),
                    (q + 4.55, -600),
                    (q + 4.55, 600),
                    (q - half, 600),
                ]
            ]
        )
        for part in polygons(p.intersection(bay)):
            _pitch(m, part, u, q, 4.55, 10, 2.1, (86, 91, 94), wall)
