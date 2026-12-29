"""National Oceanography Centre, Southampton. See noc.md and noc-update.md."""

import itertools
import math

import numpy as np
import shapely as sh
from shapely.affinity import affine_transform

from cityforge.scene.details import Assembly, Face

from .review import cells

BUFF = (197, 161, 110)
SAND = (217, 185, 144)
EARTH = (145, 101, 72)
SLATE = (62, 70, 80)
TEAL = (41, 91, 96)
STEEL = (105, 119, 125)
SILVER = (194, 205, 201)
DARK = (51, 54, 53)
QUAD = [[0, 1, 2], [0, 2, 3]]


def _panel(f, x, z, w, h, d, colour):
    f.assembly.put(
        [
            f.pos(x + u * w, z + v * h, d)
            for u, v in [(-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1)]
        ],
        QUAD,
        colour,
    )


def _lights(f, x, z, w, d=0.08):
    f.assembly.group = "Glass"
    _panel(f, x, z, w, 1.68, d, TEAL)
    f.assembly.group = "Campus_steel"
    for u in (-0.25, 0, 0.25):
        _panel(f, x + w * u, z, 0.065, 1.68, d + 0.02, STEEL)
    _panel(f, x, z + 1.15, w, 0.06, d + 0.04, STEEL)


def _tower_face(m, f, base, height, *, arch=True):
    """Face centred at the outer masonry, viewed from outside the lab wing."""
    m.group = "Campus_brick"
    f.rect(0, base, 13.65, height, -2.5, 2.5, BUFF)
    for x in (-6.67, 6.67):
        f.rect(x, base, 0.34, height, 0, 0.18, EARTH)
    m.group = "Campus_stone"
    f.rect(0, base + height - 0.34, 14, 0.34, 0, 0.45, SAND)
    for x in (-3.5, 0, 3.5):
        _panel(f, x, base + height - 2.4, 0.3, 0.46, 0.08, DARK)
    if not arch:
        return
    # Set a shallow raised brick surround around a darker inset panel.
    m.group = "Campus_brick"

    def outline(r):
        return [
            (-r, base + 0.2),
            *(
                (r * math.sin(t), base + 15.8 + r * math.cos(t))
                for t in np.linspace(-math.pi / 2, math.pi / 2, 17)
            ),
            (r, base + 0.2),
        ]

    f.shape(outline(2.7), 0, 0.05, EARTH)
    f.shape(outline(2.94) + outline(2.7)[::-1], 0, 0.22, BUFF)
    _lights(f, 0, base + 13.55, 4.82, 0.09)
    for z in (4.5, 7.2, 10, 12.7, 17.3):
        _panel(f, -4.62, base + z, 0.58, 1.28, 0.05, TEAL)
    # Oriel. Three glass faces, metal spandrels and shallow slate hood.
    m.group = "Campus_steel"
    z = base + 6.28
    pts = [(-2.45, 0.08), (2.45, 0.08), (1.55, 1.75), (-1.55, 1.75)]
    a = [f.pos(u, z, d) for u, d in pts]
    b = [f.pos(u, z + 3.65, d) for u, d in pts]
    m.put(a, QUAD, SILVER)
    r = [f.pos(u, z + 4.93, 0.07) for u in (-1, 1)]
    m.put(b + r, [[0, 5, 1], [1, 5, 2], [2, 5, 4], [2, 4, 3], [3, 4, 0]], SLATE)
    for i in (1, 2, 3):
        j = (i + 1) % 4
        m.put([a[j], a[i], b[i], b[j]], QUAD, TEAL)
        for k in (i, j):
            m.beam(a[k], b[k], 0.12, SILVER)
        for y in (0, 0.84, 2.66, 3.6):
            m.beam(a[i] + [0, 0, y], a[j] + [0, 0, y], 0.12, SILVER)
    f.rect(0, z + 0.02, 3.1, 0.8, 1.74, 0.04, SILVER)
    for x in (-0.65, 0.65):
        f.rect(x, z + 0.8, 0.08, 2.8, 1.74, 0.07, SILVER)


def _plant(m, centre, base, cap, samples, heights):
    """Orient exhaust banks from the distribution of elevated LiDAR returns."""
    x, y = centre
    m.group = "Campus_stone"
    crest = cap + 1.18
    m.box(
        (x, y, (base + cap - 0.62) / 2), (8.9, 8.9, cap - 0.62 - base), (221, 216, 195)
    )
    a = [
        [x + i * 4.65, y + j * 4.65, cap - 0.62]
        for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    m.put(
        [*a, [x, y, crest]],
        [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]],
        (195, 202, 190),
    )
    high = samples[heights > cap + 1.5]
    if len(high) < 2:
        return crest
    peak = float(np.max(heights))
    m.group = "Campus_steel"
    across = int(np.argmax(np.mean(abs(high - centre), axis=0)))
    for sign in (-1, 1):
        f = Face(m, x, y, 90 if across == 0 else 0)
        centre_d = sign * 5.27
        for u in (-3.1, -1.55, 0, 1.55, 3.1):
            m.beam(f.pos(u, base, centre_d), f.pos(u, peak, centre_d), 0.42, SLATE)
        for d in (centre_d - 0.83, centre_d + 0.83):
            for u in (-4, -1.33, 1.33, 4):
                f.rect(u, base, 0.12, peak - base, d, 0.12, STEEL)
            for z in np.linspace(base + 0.28, peak - 0.08, 8):
                f.rect(0, z, 8.14, 0.10, d, 0.12, STEEL)
        for z in np.linspace(base + 0.14, peak - 0.1, 8):
            for u in (-4, 4):
                f.rect(u, z, 0.1, 0.1, centre_d - 0.82, 1.77, STEEL)
        f.rect(0, peak - 0.16, 8.18, 0.16, centre_d - 0.89, 1.9, STEEL)
    return peak


def _quay(m, base, tops):
    # East and north faces run along two nearly straight surveyed edges.
    def run(a, b, locations):
        u = np.subtract(b, a)
        u = u / np.linalg.norm(u)
        angle = math.degrees(math.atan2(u[1], u[0]))
        for offset, key in locations:
            if key == (79, 7.4):
                # The SE tower abuts the service spur rather than an oriel.
                continue
            f = Face(m, *(a + offset * u), angle)
            _tower_face(m, f, base, tops[key])
        for (start, _), (end, _) in itertools.pairwise(locations):
            f = Face(m, *(a + u * ((start + end) / 2)), angle)
            width = end - start - 13.6
            m.group = "Campus_brick"
            f.rect(0, base, width, 15.74, -0.85, 0.38, BUFF)
            f.rect(0, base, width, 4.85, -0.45, 0.035, EARTH)
            m.group = "Campus_steel"
            f.rect(0, base + 15.71, width, 0.26, -0.68, 0.56, SLATE)
            for k in range(5):
                x = (k - 2) * width / 5
                for z in (7.85, 13.55):
                    _lights(f, x, base + z, width / 5 - 0.72, -0.36)
                if k != 4:
                    f.rect(x + width / 10, base, 0.14, 15.7, -0.41, 0.14, STEEL)
                if k == 0:
                    _panel(f, x, base, width / 5 - 0.55, 4.24, -0.35, DARK)
                else:
                    _lights(f, x, base + 0.64, 2.15, -0.36)
                for z in (5.6, 11.2):
                    _panel(f, x, base + z, 0.24, 0.28, -0.36, DARK)

    run(
        np.array([88.28, 14.17]),
        [86.9, 132.73],
        [(y - 14.17, (79, y)) for y in (7.4, 46, 85.4, 124.7)],
    )
    run(
        np.array([86.19, 133.45]),
        [27.16, 133.45],
        [(86.19 - x, (x, 124.7)) for x in (79, 34.5)],
    )
    _tower_face(m, Face(m, 87.68, 7.4, 90), base, tops[(79, 7.4)], arch=False)
    # Screen plant above the service spur at the end of the quay.
    m.group = "Campus_steel"
    m.box((130.2, 7.4, base + 17.97), (10, 10, 1.62), SLATE)
    for z in np.arange(17.45, 18.86, 0.32):
        m.box((130.2, 7.4, base + z), (10.2, 10.2, 0.07), STEEL)


def _profile(xy, heights, normal, ridge):
    """Robust symmetric pitched roof, returning crest height and fall per metre."""
    distance = abs(xy @ normal - ridge)
    # Use bin medians so dense returns on one flank do not dominate.
    groups = np.floor(distance)
    pairs = [
        (np.median(distance[groups == k]), np.median(heights[groups == k]))
        for k in np.unique(groups)
        if np.count_nonzero(groups == k) >= 5
    ]
    if len(pairs) < 3:
        return np.median(heights), 0.0
    d, z = np.array(pairs).T
    i, j = np.triu_indices(len(d), 1)
    fall = np.clip(np.median((z[i] - z[j]) / (d[j] - d[i])), 0, 0.65)
    return np.median(z + fall * d), fall


def campus(m, p, h, raster):
    """Trace reviewed roof breaks in the mapped wings. Return the highest roof."""
    from .district import BASE, edges, polygons, sheet, surface

    # Local origin at the outer corner by the southernmost courtyard.
    # The four parallel laboratory wings run 35.35 degrees south of east.
    origin = np.array([-324.98, -346.90])
    angle = math.radians(-35.35)
    u = np.array([math.cos(angle), math.sin(angle)])
    basis = np.array([u, [-u[1], u[0]]])
    plan = sh.set_precision(
        affine_transform(p, [*basis.ravel(), *(-basis @ origin)]), 0.001
    )
    x, y, observed = cells(p, raster)
    xy = (np.column_stack((x, y)) - origin) @ basis.T
    work = Assembly()
    remaining = plan
    peak = 0
    tops = {}

    def zone(window, kind, ridge=0, normal=(0, 1)):
        nonlocal remaining, peak
        region = remaining.intersection(window)
        remaining = remaining.difference(window)
        selected = sh.contains_xy(region, *xy.T) & (observed > 3)
        values = observed[selected]
        if values.size < 8:
            raise ValueError(f"Insufficient NOC roof samples for {kind}")
        core = kind == "core"
        if core:
            # Identify the high service block separately from the adjacent
            # pitched roofs, then distinguish its penthouse from its parapet.
            high = selected & (observed > 0.9 * h)
            if high.sum() < 20:
                raise ValueError("Missing NOC service core")
            centre = np.median(xy[high], axis=0)
            radius = np.max(abs(xy - centre), axis=1)
            outer = observed[high & (radius > 5)]
            inner = observed[high & (radius < 4.5)]
            if min(outer.size, inner.size) < 5:
                raise ValueError("Insufficient NOC parapet or crown coverage")
            top = np.median(outer)
            cap = np.median(inner)
            centre = np.array([window.centroid.x, window.centroid.y])
            tops[tuple(centre.round(1))] = top
            if cap > top + 0.7:
                peak = max(
                    peak,
                    _plant(
                        work,
                        centre,
                        BASE + top,
                        BASE + cap,
                        xy[high],
                        observed[high] + BASE,
                    )
                    - BASE,
                )
            fall = 0
        elif kind in {"west", "spur"}:
            top = np.median(values)
            fall = 0
        else:
            top, fall = _profile(xy[selected], values, normal, ridge)
        peak = max(peak, top)

        def roof(v):
            return BASE + top - abs(v @ normal - ridge) * fall

        # Cutting at the ridge keeps each roof facet planar even around holes.
        if fall > 0:
            nx, ny = normal
            half = sh.Polygon(
                [
                    np.array([nx, ny]) * d + np.array([ny, -nx]) * s
                    for d, s in [(ridge, -300), (ridge, 300), (300, 300), (300, -300)]
                ]
            )
            facets = [region.intersection(half), region.difference(half)]
        else:
            facets = [region]
        for facet in facets:
            for area in polygons(facet):
                work.group = "Roofs"
                sheet(work, area, roof, (111, 117, 120) if core else SLATE)
                for ring in (area.exterior, *area.interiors):
                    for a, direction, width in edges(ring):
                        b = a + width * direction
                        ha, hb = roof(np.array([a, b]))
                        work.group = "Campus_brick"
                        work.put(
                            [[*a, BASE], [*b, BASE], [*b, hb], [*a, ha]],
                            QUAD,
                            BUFF,
                        )
                        if width < 2:
                            continue
                        outward = np.array([direction[1], -direction[0]])
                        exterior = not plan.contains(
                            sh.Point((a + b) / 2 + 0.05 * outward)
                        )
                        if not exterior or core:
                            continue
                        mx, my = (a + b) / 2
                        if (85 < mx < 89 and my > 14.25 and outward[0] > 0.9) or (
                            my > 132 and outward[1] > 0.9
                        ):
                            continue
                        eave = min(ha, hb) - BASE
                        floors = max(1, min(3, round(eave / 5.2)))
                        bays = max(1, round(width / 4.65))
                        pitch = width / bays
                        work.group = "Glass"
                        for level in range(floors):
                            for bay in range(bays):
                                start = (
                                    a + direction * pitch * (bay + 0.1) + outward * 0.04
                                )
                                work.put(
                                    surface(
                                        start,
                                        direction,
                                        pitch * 0.8,
                                        BASE + (level + 0.41) * eave / floors,
                                        min(1.78, eave / floors * 0.46),
                                    ),
                                    QUAD,
                                    TEAL,
                                )

    zone(sh.box(-150, -10, -8.5, 85), "west")
    for i, (lo, hi, ridge) in enumerate(
        [(-5, 15, 6.4), (38, 54.5, 46), (77.5, 94, 85), (117, 135, 124.5)]
    ):
        left = 34.5 if i == 3 else 7.5
        centre = [7.4, 46, 85.4, 124.7][i]
        for cx in (left, 79):
            zone(sh.box(cx - 7, centre - 7, cx + 7, centre + 7), "core")
        zone(sh.box(left - 7.5, lo, 87.7, hi), "wing", ridge)
    zone(sh.box(87.7, -5, 150, 15), "spur")
    zone(sh.box(60, -5, 87.7, 140), "link", 79, (1, 0))
    zone(sh.box(26, 90, 60, 140), "link", 34.5, (1, 0))
    zone(sh.box(-35, 93, 26, 140), "diagonal", 68, (2**-0.5, 2**-0.5))
    zone(remaining, "spine", 7.5, (1, 0))

    _quay(work, BASE, tops)
    old = m.group
    for name, parts in work.parts.items():
        m.group = name
        for vertices, faces, colour in parts:
            vertices[:, :2] = vertices[:, :2] @ basis + origin
            m.put(vertices, faces, colour)
    m.group = old
    return round(float(peak), 2)


def quay_shed(m, p, raster):
    """Two low mapped structures in front of the campus. Doors unresolved."""
    from .district import BASE, edges, sheet
    from .review import cells
    from .streets import drawing, panel

    height = round(float(np.median(cells(p, raster)[2])), 2)
    for a, u, w in edges(p.exterior):
        f = drawing(m, a, u)
        panel(f, w / 2, BASE, w, height, 0, (143, 136, 114), "Campus_cladding")
        panel(f, w / 2, BASE, w, 0.72, 0.024, DARK, "Campus_steel")
        for x in np.arange(0.15, w, 2.6):
            panel(f, x, BASE + 0.72, 0.065, height - 0.72, 0.035, STEEL, "Campus_steel")
        m.group = "Campus_steel"
        f.rect(w / 2, BASE + height - 0.27, w, 0.27, 0, 0.16, SLATE)
    sheet(m, p, BASE + height, SLATE)
    return height
