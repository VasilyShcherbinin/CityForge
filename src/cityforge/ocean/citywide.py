"""Exterior reconstruction beyond the pinned Ocean Village neighbourhood."""

import numpy as np
import shapely as sh

from . import (
    blocks,
    civic,
    commercial,
    conversions,
    fronts,
    historic,
    homes,
    inns,
    landmarks,
    modern,
    peartree,
    repairs,
    shops,
    terminus,
    terrain,
    tudor,
)
from .district import BASE, edges, polygons, sheet
from .profiles import samples
from .roofs import _pitch
from .streets import DARK, GLASS, WHITE, drawing, panel

HOMES = {
    "house",
    "semidetached_house",
    "detached",
    "bungalow",
    "terrace",
    "residential",
}
SHOPS = {
    "retail",
    "pub",
    "bar",
    "cafe",
    "restaurant",
    "fast_food",
    "bank",
    "pharmacy",
    "post_office",
    "nightclub",
    "ice_cream",
    "gambling",
}
WORKS = {
    "industrial",
    "warehouse",
    "manufacture",
    "post_depot",
    "garage",
    "garages",
    "car_wash",
}
ROADS = {
    "Above Bar Street",
    "Victoria Road",
    "St Mary Street",
    "Northam Road",
    "Oxford Street",
    "High Street",
}


def profile(p, t, obs):
    x, y, z = obs
    good = z >= 1.8
    if good.sum() < max(4, len(z) * 0.55):
        count = str(t.get("building:levels", ""))
        if count.isdigit() and 0 < int(count) < 50:
            return 3 * int(count), None, "Mapped storeys"
        if "p90" in t and t["p90"] >= 2:
            return t["p90"], None, "DSM-DTM p90"
        return (2.6 if p.area < 30 else 6), None, "assumed"
    z = z[good]
    h = float(np.median(z))
    best = np.median(abs(h - z))
    roof = None
    if len(z) >= 10 and p.area < 1800 and best > 0.16 and t.get("roof:shape") != "flat":
        xy = np.column_stack((x[good], y[good]))
        v = np.asarray(p.minimum_rotated_rectangle.exterior.coords)
        for vec in np.diff(v[:3], axis=0):
            half = np.linalg.norm(vec) / 2
            if half < 1.5:
                continue
            axis = vec / (2 * half)
            offset = v[:4].mean(axis=0) @ axis
            shape = 1 - abs(xy @ axis - offset) / half
            rises = np.arange(0.6, min(5, half * 0.86), 0.3)[:, None]
            if not len(rises):
                continue
            residual = z - shape * rises
            eaves = np.median(residual, axis=1)
            cost = (
                np.median(abs(residual - eaves[:, None]), axis=1)
                + 0.09
                + 0.018 * rises[:, 0]
            )
            i = cost.argmin()
            if cost[i] < best and eaves[i] >= 2.0:
                best = cost[i]
                roof = {
                    "axis": axis,
                    "offset": offset,
                    "half": half,
                    "eave": eaves[i],
                    "rise": rises[i, 0],
                }
                h = float(eaves[i] + rises[i, 0])
    return h, roof, "EA ridge fit" if roof else "EA median"


def frontage(m, p, t, eye, shared, h, ground=None):
    road = t.get("addr:street") or t["survey_street"]
    use = t.get("amenity", t["building"])
    trade = use in SHOPS or t.get("shop") not in (None, "no", "vacant")
    works = use in WORKS
    small = (
        p.area < 22 or h < 3 or use in {"shed", "service", "canopy", "shelter", "ruins"}
    )
    unknown = use == "yes" and not trade and not t.get("office")
    pale = road in homes.CLASSICAL or (road == "Northam Road" and m.rng.random() < 0.4)
    color = (
        (163, 169, 169)
        if works
        else homes.CREAM
        if pale
        else m.rng.choice([homes.RED, homes.BUFF, homes.BRICK])
    )
    if t.get("building:material") == "brick":
        color = homes.BRICK
        pale = False
    trim = m.rng.choice([DARK, (30, 73, 70), (107, 47, 41), (40, 64, 90)])
    faces = []
    for ring in (p.exterior, *p.interiors):
        for a, u, w in edges(ring):
            f = drawing(m, a, u)
            panel(
                f,
                w / 2,
                BASE,
                w,
                h,
                0,
                color,
                "Cladding" if works or pale else "Masonry",
            )
            if w < 1.5 or shared(a, u, w):
                continue
            delta = eye - a - u * w / 2
            score = (
                delta @ np.array([u[1], -u[0]]) / max(0.01, np.linalg.norm(delta))
                - 0.02 * np.linalg.norm(delta)
                + min(w, 6) * 0.08
            )
            faces.append((score, f, w))
    for j, (_, f, w) in enumerate(sorted(faces, key=lambda v: -v[0])):
        panel(f, w / 2, BASE + h - 0.17, w, 0.16, 0.035, trim)
        if works:
            if j == 0:
                n = max(1, round(w / (3 if use.startswith("garage") else 12)))
                for x in (np.arange(n) + 0.5) * w / n:
                    width = min(4.6, w / n * 0.84)
                    high = min(h * 0.84, 4.7)
                    panel(f, x, BASE, width, high, 0.05, DARK)
                    for y in np.arange(0.08, high - 0.2, 0.26):
                        panel(f, x, BASE + y, width - 0.13, 0.21, 0.07, (124, 135, 143))
            if h > 5:
                for x in np.arange(0.4, w, 2.4):
                    panel(f, x, BASE, 0.09, h, 0.09, WHITE)
            continue
        if small and not trade:
            if j == 0 and w > 2 and use not in {"canopy", "shelter", "ruins"}:
                panel(f, w / 2, BASE, 1, min(h * 0.86, 2.1), 0.04, trim)
            continue
        levels = str(t.get("building:levels", ""))
        n = (
            int(levels)
            if levels.isdigit() and 2.3 * int(levels) <= h <= 5 * int(levels)
            else max(1, round(h / 3.25))
        )
        step = h / n
        shop = j == 0 and trade and w >= 2.7
        if shop:
            if ground is not None:
                lift = repairs.threshold(f, w, h, ground, terrain.site_datum(p, ground))
                if lift:
                    t["street_lift"] = lift
                    n = max(1, min(n, int((h - lift) / 2.45)))
                    step = (h - lift) / n
                    f.origin[2] += lift
            panel(f, w / 2, BASE, w, step, 0.04, trim)
            panel(
                f,
                w / 2,
                BASE + 0.25,
                w - 0.32,
                0.67 * step,
                0.06,
                m.rng.choice(GLASS),
                "Glass",
            )
            panel(f, w / 2, BASE + 0.76 * step, w, 0.07, 0.08, WHITE)
            panel(f, 0.81, BASE, 1.17, 0.73 * step, 0.08, trim)
            panel(f, 0.81, BASE + 0.19, 0.9, 0.58 * step, 0.1, GLASS[1], "Glass")
            for x in np.arange(1.5, w, 1.9):
                panel(f, x, BASE, 0.08, 0.72 * step, 0.09, WHITE)
        cols = max(1, round(w / (3.1 if trade or pale else 3.8)))
        span = w / cols
        for level in range(int(shop), n):
            for i in range(cols):
                x = (i + 0.5) * span
                z = BASE + level * step
                if j == 0 and not i and not level:
                    panel(f, x, z, min(span * 0.73, 1.5), step * 0.73, 0.04, trim)
                    continue
                width = span * (0.46 if pale else 0.61)
                panel(f, x, z + step * 0.21, width + 0.12, step * 0.59, 0.03, WHITE)
                panel(
                    f,
                    x,
                    z + step * 0.21 + 0.06,
                    width,
                    step * 0.59 - 0.12,
                    0.05,
                    m.rng.choice(GLASS),
                    "Glass",
                )
                if j < 2:
                    panel(f, x, z + step * 0.51, width, 0.065, 0.07, WHITE)
    model = (
        "Workshop / vehicle bays"
        if works
        else "Shopfront"
        if trade
        else "Utility envelope"
        if small
        else "Street block"
    )
    return (
        color,
        model,
        "Unresolved use"
        if unknown
        else "Street / area inference"
        if trade and road in ROADS
        else "Mapped use",
    )


def build(m, g, t, view, grid, index, ground=None):
    key = t["osm_id"]
    eye = np.asarray(view["eye"])
    t["survey_street"] = view["street"]

    def shared(a, u, w):
        point = sh.Point(a + u * w * 0.5 + np.array([u[1], -u[0]]) * 0.15)
        return bool(len(index.query(point, predicate="within")))

    peak = 0
    summary = None
    for p in polygons(g):
        obs = samples(p, grid)
        h, roof, source = profile(p, t, obs)
        study = next(
            (
                module
                for module in (
                    landmarks,
                    civic,
                    inns,
                    modern,
                    commercial,
                    shops,
                    historic,
                    fronts,
                )
                if key in module.IDS
            ),
            None,
        )
        if key in repairs.IDS:
            if key == repairs.CHAPEL:
                h, model = repairs.chapel(m, p), "Peartree Green United Reformed Church"
            elif key == repairs.BEESTONS:
                h, model = repairs.beestons(m, p, h), "Beestons Funeral Directors"
            else:
                datum = terrain.site_datum(g, ground) if ground is not None else 0
                if roof and len(obs[2]):
                    h = float(np.median(obs[2][obs[2] >= 1.8]))
                repairs.shop(m, p, key, h, eye, ground, datum, t)
                model = "Woolston shopfront"
            source, evidence = "Photo and height study", "Individual study"
        elif key in tudor.IDS or key in peartree.IDS:
            module = tudor if key in tudor.IDS else peartree
            h, model = module.build(m, p, t, h, roof)
            source, evidence = "Photo and height study", "Individual study"
        elif key in terminus.IDS:
            h, model = terminus.build(m, p, t, h, roof)
            source, evidence = "EA and street study", "Individual study"
        elif key in conversions.PROFILES:
            if roof:
                h = float(np.median(obs[2][obs[2] >= 1.8]))
                source = "EA median"
            conversions.build(m, p, h, eye, conversions.PROFILES[key])
            model, evidence = "Converted office · retained grid", "Individual study"
        elif study:
            h = study.build(m, p, h, t, eye)
            model = t.get("name") or "Landmark"
            source = "Architectural estimate"
            evidence = "Individual study"
        elif blocks.matches(t, p):
            if roof:
                h = float(np.median(obs[2][obs[2] >= 1.8]))
                source = "EA median"
            h = blocks.build(m, p, h, t, eye)
            model = blocks.PROFILES.get(key, "Apartment or campus block")
            evidence = "Individual study" if key in blocks.SOURCES else "Mapped use"
            if key in blocks.IDS:
                source = "Block study"

        else:
            if (
                t["building"] in HOMES
                and not t.get("shop")
                and t.get("amenity") not in SHOPS
            ):
                color = homes.build(m, p, h, t, eye, roof, shared)
                road = t.get("addr:street") or view["street"]
                model = "Pitched home" if roof else "Flat-top home"
                evidence = (
                    "Street / area inference"
                    if road
                    in homes.CLASSICAL | homes.QUAY | homes.MODERN | homes.BAY_STREETS
                    else "Mapped use"
                )
            else:
                color, model, evidence = frontage(
                    m, p, t, eye, shared, roof["eave"] if roof else h, ground
                )
            if roof:
                _pitch(
                    m,
                    p,
                    roof["axis"],
                    roof["offset"],
                    roof["half"],
                    roof["eave"],
                    roof["rise"],
                    m.rng.choice([(122, 76, 58), (82, 78, 76), (94, 86, 84)]),
                    color,
                    group="Roof_tiles",
                )
            else:
                m.group = "Roofs"
                sheet(m, p, BASE + h, (91, 89, 88))
        if h > peak:
            peak = h
            summary = (peak, model, source, evidence)
    if summary is None:
        raise ValueError(f"Empty building {key}")
    return summary
