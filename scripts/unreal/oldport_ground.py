"""Block new freestanding fixtures only where the road grid is clear."""

import json
import sys
from pathlib import Path

from oldtown_ground import update

PAGET = "way/185010586"
PAGET_RING = [(-98.09, 648.96), (-100.54, 633.91), (-84.86, 631.37), (-82.41, 646.43)]


MILLBANK = "way/289406013"


OPEN_YARDS = {"way/809969858": 137, "way/759907254": 128}


EAST_LAWNS = {
    "way/809469130": 38,
    "way/809469113": 45,
    "way/809942673": 68,
    "way/813252333": 17,
    "way/813252332": 35,
    "way/813436789": 41,
    "way/809288599": 44,
    "way/810506905": 18,
    "way/808801711": 63,
    "way/809288612": 70,
    "way/808804136": 25,
    "way/810496707": 21,
    "way/810835370": 61,
    "way/810835372": 83,
    "way/810251059": 53,
    "way/810851793": 41,
    "way/809957109": 90,
    "way/814926733": 49,
    "way/760501773": 45,
    "way/761824973": 67,
    "way/761824971": 65,
    "way/761824975": 39,
}

SURREY_YARDS = {"way/810517511": 45, "way/810517510": 30, "way/810517538": 49}
HOTEL = "way/30074273"
WING = "way/183772290"
ARCH = "way/183772305"
SWIFT = {"way/809575652": 16, "way/809942684": 26, "way/809699507": 32}
CHURCH = "way/810496694"
UNILIFE = {"way/183691887", "way/183691883", "way/53562046"}
ADMIRALS = "way/183691509"
SCHOOL = "way/183691506"
HORIZON = "way/1237218979"
SHAMROCK_YARD = "way/760258617"
SHAMROCK_HOUSE = "way/760026694"
MARKET = {
    "way/129851881": 169,
    "way/129851884": 140,
    "way/183497595": 169,
    "way/183497602": 147,
    "way/183497600": 52,
}
ITCHEN_WORKS = "way/265076855"
FLORENCE_GATE = "way/810851792"
WINKLE = {"way/183691401": (494, 534), "way/183691394": (3313, 3188)}
MAYFLOWER_PORTAL = "way/184121097"
VICTORIA_YARD = "way/690061544"
PORTMERE = "way/690061550"
# Surface replacements for the shared service yards and overhanging blocks.
# Counts pin the surveyed parent and selected cells, excluding all traffic.
PARENT_OVERLAP = {"way/53541759": 31, "way/184117635": 1}
YARD_CHANGES = {
    "way/1146025879": ("mirabella", 129, 0),
    "way/1146025880": ("mirabella", 51, 0),
    "way/1195888716": ("waverley", 0, 3),
    "way/1195888721": ("waverley", 0, 11),
    "way/1195895679": ("waverley", 0, 3),
    "way/1195895680": ("waverley", 0, 2),
    "way/176231391": ("laurel", 0, 2),
    "way/176231402": ("laurel", 0, 45),
    "way/176231405": ("laurel", 0, 20),
    "way/185318669": ("northam", 0, 3),
    "way/185318670": ("northam", 0, 8),
    "way/185318676": ("northam", 0, 18),
    "way/185318679": ("northam", 0, 14),
    "way/185318687": ("northam", 0, 16),
    "way/185318691": ("northam", 0, 77),
    "way/185318694": ("northam", 0, 15),
    "way/185318695": ("northam", 0, 5),
    "way/185318697": ("northam", 0, 6),
    "way/185318698": ("northam", 0, 4),
    "way/185318699": ("northam", 0, 7),
    "way/185318700": ("northam", 0, 5),
    "way/188329468": ("northumberland", 0, 11),
    "way/188329473": ("northumberland", 0, 6),
    "way/190012067": ("northumberland", 0, 6),
    "way/190012069": ("northumberland", 0, 10),
    "way/190012073": ("northumberland", 0, 5),
    "way/190012075": ("northumberland", 0, 19),
    "way/235886211": ("mandela", 0, 3),
    "way/235886227": ("mandela", 0, 4),
    "way/235886231": ("mandela", 0, 13),
    "way/235886237": ("mandela", 0, 5),
    "way/235886238": ("mandela", 0, 3),
    "way/235886240": ("mandela", 0, 4),
    "way/235886247": ("mandela", 0, 5),
    "way/693100224": ("millbrook", 0, 17),
    "way/760026660": ("ailsa", 0, 3),
    "way/761505749": ("vineyard", 0, 8),
    "way/761744067": ("gainsford", 0, 16),
    "way/761808648": ("gainsford", 0, 19),
    "way/772537082": ("obelisk", 0, 237),
    "way/235886230": ("mandela", 0, 66),
    "way/235886239": ("mandela", 0, 67),
    "way/235886245": ("mandela", 0, 66),
    "way/235886279": ("mandela", 0, 68),
    "way/235886287": ("mandela", 0, 67),
    "way/380000345": ("johns", 30, 0),
    "way/587470495": ("stmary", 0, 534),
    "way/760245181": ("bridge", 49, 0),
    "way/760258626": ("bridge", 0, 8),
    "way/760501763": ("radstock", 0, 5),
    "way/760501766": ("radstock", 28, 5),
    "way/761483332": ("peartree", 19, 0),
    "way/809942661": ("church", 31, 0),
    "way/23230406": ("victoria_shops", 1234, 620),
    "way/187160763": ("argyleends", 0, 70),
    "way/758320417": ("norton", 0, 6),
    "way/758320427": ("norton", 0, 8),
    "way/758320428": ("norton", 0, 1),
    "way/758320434": ("norton", 0, 1),
    "way/758320441": ("norton", 0, 25),
    "way/758320444": ("norton", 0, 36),
    "way/759907243": ("manor", 0, 10),
    "way/759907261": ("manor", 0, 2),
    "way/759907267": ("manor", 0, 5),
    "way/760026681": ("defender", 0, 22),
    "way/761569153": ("manor", 0, 86),
    "way/761569154": ("manor", 0, 15),
    "way/809957131": ("oak", 0, 9),
    "way/810506900": ("surrey", 0, 8),
    "way/810506902": ("surrey", 0, 5),
    "way/810251038": ("inkerman", 0, 55),
    "way/761796783": ("gainsford", 0, 104),
    "way/692992425": ("saxon", 109, 0),
    "way/692992422": ("saxon", 0, 164),
    "way/692992460": ("saxon", 0, 105),
    "way/692992423": ("saxon", 0, 40),
    "way/810835330": ("johns", 0, 7),
    "way/810835358": ("johns", 0, 7),
    "way/808540784": ("college", 0, 10),
    "way/808509726": ("college", 42, 0),
    "way/808540813": ("college", 38, 0),
    "way/284526643": ("shirley", 0, 183),
    "way/189141397": ("wintoncourt", 0, 82),
    "way/241096361": ("carpathia", 87, 0),
    "way/809551865": ("swift", 66, 0),
    "way/809622045": ("swift", 0, 40),
    "way/814926737": ("portsmouth", 0, 12),
    "way/145391833": ("northamreturns", 61, 20),
    "way/1482370310": ("eastreturn", 0, 109),
    "way/183772292": ("innyards", 203, 0),
    "way/183772293": ("innyards", 104, 1),
    "way/184267141": ("limeyard", 0, 252),
    "way/190393799": ("gladstone", 193, 1),
    "way/289405951": ("oceanquay", 49, 114),
    "way/289405979": ("oceanquay", 0, 95),
    "way/289405988": ("oceanquay", 129, 84),
    "way/289405997": ("oceanquay", 80, 5375),
    "way/289406006": ("oceanquay", 187, 528),
    "way/368692981": ("victoria_shops", 285, 0),
    "way/460205755": ("anchorage", 0, 31),
    "way/690061541": ("britannia", 0, 737),
    "way/808430620": ("gardenfaces", 5, 56),
    "way/809622062": ("swift", 20, 0),
    "way/809622063": ("swift", 13, 0),
    "way/1472467124": ("serviceyard", 131, 0),
    "way/235886209": ("hilllane", 0, 62),
    "way/235886249": ("hilllane", 0, 66),
    "way/235886241": ("hilllane", 0, 65),
    "way/1043481071": ("hamwic", 679, 536),
    "way/1043481072": ("hamwic", 277, 275),
    "way/397547291": ("enginerooms", 0, 2219),
    "way/184117635": ("buglewest", 500, 1),
    "way/171622992": ("southfront", 584, 0),
    "way/184122074": ("tradeyards", 963, 0),
    "way/184122060": ("tradeyards", 340, 0),
    "way/184120208": ("upperpair", 0, 33),
    "way/184120214": ("upperpair", 0, 28),
    "way/183497593": ("britonflats", 62, 0),
    "way/164432696": ("point", 1500, 0),
    "way/183691884": ("churchwalk", 79, 0),
    "way/183691885": ("churchwalk", 74, 0),
    "way/184117629": ("churchwalk", 79, 0),
    "way/190393833": ("northfront", 163, 0),
    "way/185308994": ("northfront", 192, 0),
    "way/184118532": ("cement", 392, 0),
    "way/761323893": ("hazel", 0, 85),
    "way/761698729": ("itchenworks", 181, 115),
    "way/146620419": ("britonflats", 282, 0),
    "way/53541759": ("britonwest", 0, 450),
    "way/183497588": ("britonflats", 141, 0),
    "way/146620423": ("britonflats", 0, 78),
    "way/445594426": ("crosshouse", 33, 30),
    "way/345727074": ("oxfordmews", 166, 382),
    "way/761698720": ("willments", 891, 0),
    "way/31119357": ("terminus", 772, 0),
    "way/211762754": ("endle", 126, 0),
}
SITES = {
    **{k: "city_" + g for k, (g, _, _) in YARD_CHANGES.items()},
    MAYFLOWER_PORTAL: "city_buglemews",
    VICTORIA_YARD: "city_northamworks",
    PORTMERE: "city_northamworks",
    **dict.fromkeys(WINKLE, "city_winklecourt"),
    ITCHEN_WORKS: "city_itchenworks",
    FLORENCE_GATE: "city_longmoreplots",
    ADMIRALS: "city_lowercanal",
    SCHOOL: "city_highcastle",
    HORIZON: "city_horizon",
    SHAMROCK_HOUSE: "city_shamrock",
    SHAMROCK_YARD: "city_shamrock",
    **dict.fromkeys(MARKET, "city_marketquay"),
    **dict.fromkeys([*SWIFT, CHURCH], "city_swiftplots"),
    **dict.fromkeys(UNILIFE, "city_unilife119"),
    **dict.fromkeys(EAST_LAWNS, "city_eastlawns"),
    **dict.fromkeys(OPEN_YARDS, "city_openyards"),
    **dict.fromkeys(SURREY_YARDS, "city_surrey_yards"),
    HOTEL: "city_voco",
    WING: "city_eastgate",
    ARCH: "city_eastgate",
}


def horizon_lanes(ring):
    """Free the covered set-down only, including the timber roof footprint."""
    import numpy as np
    import shapely as sh
    from shapely.affinity import affine_transform

    import horizon_frame as truss

    posts = [sh.Point(u, truss.DEPTH).buffer(0.46) for u in truss.COLUMNS]
    posts.extend(sh.Point(u, truss.DEPTH).buffer(0.52) for _, u, _ in truss.BRACES)
    clear = sh.box(-1, 74.35, 115, 107).difference(sh.union_all(posts))
    angle = np.arctan2(-17.25, 33.51)
    u, v = np.cos(angle), np.sin(angle)
    return ring.intersection(affine_transform(clear, [u, -v, v, u, -2061.56, 690.83]))


def hotel_drive(ring):
    """Only open the approach inside the existing porte cochere, retaining four piers."""
    import numpy as np
    import shapely as sh

    def local(x, y):
        dx, dy = 0.46237675, 0.88668356
        return np.array(
            [-1329.55189171 + dx * x - dy * y, 425.17513408 + dy * x + dx * y]
        )

    passage = ring.intersection(
        sh.Polygon(
            [
                local(x, y)
                for x, y in [
                    (1.66, -14.5),
                    (14.87, -14.5),
                    (14.87, -5.14),
                    (1.66, -5.14),
                ]
            ]
        )
    )
    posts = sh.union_all(
        [
            sh.Point(local(x, y)).buffer(0.641)
            for x in (3.293, 13.357)
            for y in (-5.842, -12.418)
        ]
    )
    return passage.difference(posts)


def footprint_changes(grid, geometry):
    """Restore the surveyed yard and replacement warehouse, in the v2 grid frame."""
    import city_polystar
    import drive_ground as drive
    import numpy as np
    import shapely as sh
    from shapely.affinity import translate

    expected = {k: SITES[k] for k in SITES.keys() & geometry.keys()}
    if UNILIFE & geometry.keys():
        expected.update(dict.fromkeys(UNILIFE, "city_unilife119"))
    if MILLBANK in geometry:
        expected[MILLBANK] = "city_millbank_yard"
    if city_polystar.KEYS & geometry.keys():
        expected.update(dict.fromkeys(city_polystar.KEYS, "city_polystar"))
    for key, builder in expected.items():
        row = geometry.get(key, {})
        if row.get("builder") != builder or not row.get("replaced"):
            raise ValueError(f"Missing site replacement {key}")
    # The report rounds to centimetres. Use the original polygons for cell edges.
    rings = {
        f["id"]: translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        for f in json.loads(drive.MAP.read_bytes())["features"]
        if f["id"] in expected
    }
    if rings.keys() != expected.keys():
        raise ValueError("Incomplete original footprints")

    def mask(shape, count):
        layer = np.zeros_like(grid, dtype=bool)
        drive.stamp(layer, shape, True)
        if layer.sum() != count or (grid[layer] > drive.SOLID).any():
            raise ValueError("Site footprint or traffic surface changed")
        return layer

    def retire(shape, count):
        layer = mask(shape, count)
        if (grid[layer] != drive.SOLID).any():
            raise ValueError("Site parent grid changed")
        grid[layer] = 0

    for key, count in (OPEN_YARDS | EAST_LAWNS | SURREY_YARDS | SWIFT).items():
        if key in rings:
            retire(rings[key], count)
    # Street-side limits of the two enclosed gardens from city_surrey_yards.
    for key, line, count in [
        ("way/810517511", [(818.445, -193.167), (820.465, -188.942)], 16),
        ("way/810517510", [(790.385, -175.045), (793.484, -176.389)], 11),
    ]:
        if key in rings:
            grid[mask(sh.LineString(line).buffer(0.345), count)] = drive.SOLID
    if HOTEL in rings:
        retire(hotel_drive(rings[HOTEL]), 413)
    if WING in rings:
        retire(rings[WING], 905)
        wing = sh.Polygon(
            [(-902.4, 534.14), (-864.3, 534.1), (-864.3, 547.65), (-903.03, 546.77)]
        )
        grid[mask(wing, 2023)] = drive.SOLID
    if ARCH in rings:
        arch = sh.Polygon(
            [
                (-864.568945, 579.446403),
                (-864.690748, 586.615369),
                (-873.989406, 586.457382),
                (-873.867603, 579.288417),
            ]
        )
        retire(arch.intersection(rings[ARCH]), 224)
    if CHURCH in rings:
        retire(rings[CHURCH], 854)
        house = sh.Polygon(
            [
                (943.099, -32.842),
                (944.043, -29.397),
                (943.533, -29.257),
                (945.016, -23.846),
                (939.077, -22.219),
                (938.405, -24.671),
                (936.235, -24.076),
                (934.48, -30.48),
            ]
        )
        grid[mask(house, 293)] = drive.SOLID
    if UNILIFE & rings.keys():
        # The 119 High Street wings cross two parts of the former vehicle loop.
        # Only consume obsolete road cells directly underneath the new building.
        retire(sh.union_all([rings[k] for k in UNILIFE]), 5776)
        register = json.loads(Path("studies/city-pass/unilife119.json").read_bytes())
        plan = sh.union_all([sh.Polygon(register[k]["wing"]) for k in UNILIFE])
        layer = np.zeros_like(grid, dtype=bool)
        drive.stamp(layer, plan, True)
        old_loop = np.zeros_like(layer)
        for f in json.loads(drive.MAP.read_bytes())["features"]:
            if f["id"] in {"way/30791461", "way/1148290648"}:
                line = translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
                drive.stamp(old_loop, line.buffer(3.55, quad_segs=3), True)
        removed = layer & old_loop & (grid == drive.ROAD)
        if (
            removed.sum() != 847
            or layer.sum() != 6390
            or np.any(grid[layer & ~removed] > drive.SOLID)
        ):
            raise ValueError("119 High Street site or road loop changed")
        grid[layer] = drive.SOLID
    for key, field, count in [
        (MAYFLOWER_PORTAL, "portal_ring", 95),
        (VICTORIA_YARD, "clearance", 486),
        (PORTMERE, "additional_solid", 545),
    ]:
        if key not in rings:
            continue
        filename = SITES[key].removeprefix("city_") + ".json"
        spec = json.loads((Path("studies/city-pass") / filename).read_bytes())[key]
        area = sh.Polygon(spec[field])
        if key == PORTMERE:
            extension = mask(area, count)
            if (grid[extension] == 0).sum() != 532:
                raise ValueError("Portmere yard changed")
            grid[extension] = drive.SOLID
        else:
            retire(rings[key].intersection(area), count)
    for key in sorted(YARD_CHANGES.keys() & rings.keys()):
        group, opened, added = YARD_CHANGES[key]
        file = Path("studies/city-pass") / (group + ".json")
        spec = json.loads(file.read_bytes())[key]
        previous = rings[key]
        if "portal_ring" in spec:
            revised = previous.difference(sh.Polygon(spec["portal_ring"]))
        elif "solid_ring" in spec:
            revised = sh.Polygon(spec["solid_ring"])
        elif "solid_rings" in spec:
            revised = sh.union_all([sh.Polygon(r) for r in spec["solid_rings"]])
        else:
            revised = previous
        extras = [sh.Polygon(r) for r in spec.get("additional_solid_rings", [])]
        extras.extend(
            sh.Point(x, y).buffer(r) for x, y, r in spec.get("post_xy_radius_m", [])
        )
        revised = sh.union_all([revised, *extras])
        retire(previous.difference(revised), opened)
        extension = mask(revised.difference(previous), added)
        # Friary House and Bugle Street touch existing solid cells.
        # Reject any other overlap instead of silently double-counting.
        if (grid[extension] == drive.SOLID).sum() != (PARENT_OVERLAP.get(key, 0)):
            raise ValueError("Unexpected existing solid at yard extension")
        grid[extension] = drive.SOLID
    if ITCHEN_WORKS in rings:
        # The high bay and cased silos lie outside the old factory outline.
        file = Path("studies/city-pass/itchenworks.json")
        spec = json.loads(file.read_bytes())[ITCHEN_WORKS]
        extras = sh.union_all(
            [sh.Polygon(points) for points in spec["additional_solids"]]
        )
        extended = mask(extras, 8054)
        if (grid[extended] == 0).sum() != 4184:
            raise ValueError("Itchen Works yard changed")
        grid[extended] = drive.SOLID
    if FLORENCE_GATE in rings:
        retire(rings[FLORENCE_GATE], 83)
        gate = sh.LineString([(885.639, 112.278), (882.628, 113.527)])
        grid[mask(gate.buffer(0.254), 8)] = drive.SOLID
    for key in WINKLE.keys() & rings.keys():
        old, new = WINKLE[key]
        spec = json.loads(Path("studies/city-pass/winklecourt.json").read_bytes())[key]
        retire(rings[key], old)
        grid[mask(sh.Polygon(spec["solid_ring"]), new)] = drive.SOLID
    if ADMIRALS in rings:
        # Walk-through vault between the two residential entrances.
        portal = sh.Polygon(
            [
                [-831.283621, 181.259998],
                [-831.249176, 185.117845],
                [-849.248458, 185.278553],
                [-849.282903, 181.420706],
            ]
        )
        retire(rings[ADMIRALS].intersection(portal), 218)
    if HORIZON in rings:
        retire(horizon_lanes(rings[HORIZON]), 14352)
    if SCHOOL in rings:
        main = sh.Polygon(
            [
                [-979.696641, 243.801434],
                [-977.705548, 255.199836],
                [-993.709217, 257.995385],
                [-995.70031, 246.596983],
            ]
        )
        retire(rings[SCHOOL].difference(main), 196)
    if SHAMROCK_YARD in rings:
        retire(rings[SHAMROCK_YARD], 66)
        fence = sh.LineString([(909.24, 623.685), (909.549, 625.933)])
        grid[mask(fence.buffer(0.254), 5)] = drive.SOLID
    if SHAMROCK_HOUSE in rings:
        retire(rings[SHAMROCK_HOUSE], 423)
        house = sh.Polygon(
            [
                (923.343, 641.049),
                (911.972, 639.62),
                (912.838, 632.73),
                (924.209, 634.159),
            ]
        )
        grid[mask(house, 318)] = drive.SOLID
    for key in MARKET.keys() & rings.keys():
        filename = SITES[key].removeprefix("city_") + ".json"
        spec = json.loads((Path("studies/city-pass") / filename).read_bytes())[key][
            "solid_ring"
        ]
        kept = sh.Polygon(spec)
        retire(rings[key].difference(kept), MARKET[key])

    if MILLBANK in rings:
        retire(rings[MILLBANK], 462)
        # Bent palisade and closed gate in city_millbank_yard.Plot.generate.
        line = [
            (303.684, 1562.946),
            (297.509, 1553.909),
            (296.921, 1551.181),
            (290.531, 1542.015),
            (288.674, 1541.293),
        ]
        grid[mask(sh.LineString(line).buffer(0.411), 91)] = drive.SOLID
    if city_polystar.KEYS & rings.keys():
        retire(sh.union_all([rings[k] for k in city_polystar.KEYS]), 6538)
        grid[mask(city_polystar.footprint(), 11071)] = drive.SOLID

    restore_holland_edges(grid, geometry)


def restore_holland_edges(grid, geometry):
    """Mark short front walls and the right porch at 6 Holland Road.

    The generic road buffer covers each boundary. Check the original
    grid counts and keep both 1.25 m lane axes clear. The other yard
    cutouts retain their stricter no-road-contact rule.
    """
    import drive_ground as drive
    import numpy as np
    import shapely as sh
    from shapely.affinity import translate

    totals = {
        "way/810496710": (2, 9),
        "way/810506867": (27, 13),
        "way/810506868": (2, 15),
    }
    if not geometry.keys() & totals.keys():
        return
    if not all(
        geometry.get(key, {}).get("builder") == "city_holland"
        and geometry[key].get("replaced")
        for key in totals
    ):
        raise ValueError("Holland Road replacement missing")
    register = json.loads(Path("studies/city-pass/holland.json").read_bytes())
    axis_id = "way/23221764"
    outlines = {
        f["id"]: translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        for f in json.loads(drive.MAP.read_bytes())["features"]
        if f["id"] in totals or f["id"] == axis_id
    }
    for key, (land, road) in totals.items():
        extra = sh.union_all(
            [sh.Polygon(r) for r in register[key]["additional_solid_rings"]]
        )
        mask = np.zeros_like(grid, dtype=bool)
        drive.stamp(mask, extra.difference(outlines[key]), True)
        values = grid[mask]
        if (
            len(values) != land + road
            or np.count_nonzero(values == 0) != land
            or np.count_nonzero(values == drive.ROAD) != road
        ):
            raise ValueError(f"Holland Road threshold changed {key}")
        grid[mask] = drive.SOLID

    # Sweep both lanes using the same 3.90 x 1.74 m probe rectangle
    # as CityDrivePawn::Blocked over the 65.7 m street at 5 cm intervals.
    a, b = np.asarray(outlines[axis_id].coords)
    span = np.linalg.norm(b - a)
    travel = (b - a) / span
    side = np.array([-travel[1], travel[0]])
    line = a + np.arange(0, span, 0.05)[:, None] * travel
    probes = np.array(
        [
            x * 0.39 * travel + y * 0.435 * side
            for x in range(-5, 6)
            for y in range(-2, 3)
        ]
    )
    for offset in (-1.25, 1.25):
        p = line[:, None, :] + offset * side + probes
        x = (2 * (p[:, :, 0] - drive.WEST)).astype(int)
        y = (2 * (drive.NORTH - p[:, :, 1])).astype(int)
        if (grid[y, x] == drive.SOLID).any():
            raise ValueError("Holland Road blocked")


def city_ground(parent, geometry):
    """Apply only the footprint changes backed by replacement meshes."""
    yards = (
        MILLBANK in geometry
        or bool(geometry.keys() & SITES.keys())
        or any(v.get("builder") == "city_holland" for v in geometry.values())
        or any(v.get("builder") == "city_polystar" for v in geometry.values())
    )
    if PAGET not in geometry and not yards:
        return parent
    import drive_ground as drive
    import numpy as np
    import shapely as sh

    data = bytearray(parent)
    grid = np.frombuffer(data, "u1", count=int(np.prod(drive.SHAPE))).reshape(
        drive.SHAPE
    )
    if yards:
        footprint_changes(grid, geometry)
    if HORIZON in geometry:
        from horizon_apron import correct

        heights = np.frombuffer(data, "<f4", offset=grid.size).reshape(drive.ELEVATION)
        correct(heights)
    if PAGET in geometry:
        span = geometry[PAGET]
        if span["builder"] != "city_paget" or not span["replaced"]:
            raise ValueError("Missing Paget Street parking mesh")
        mask = np.zeros_like(grid, dtype=bool)
        drive.stamp(mask, sh.Polygon(PAGET_RING), True)
        if mask.sum() != 970 or not (grid[mask] == drive.SOLID).all():
            raise ValueError("Paget Street parent grid changed")
        grid[mask] = drive.PARKING
    return bytes(data)


if __name__ == "__main__":
    p = Path("unreal/CityForge")
    west = "--oldwest" in sys.argv or "--west" in sys.argv
    match_study = "--oldmatch" in sys.argv
    core = "--oldcore" in sys.argv
    base = (
        "SurveyOldCore03"
        if match_study
        else "SurveyOldWest03"
        if core
        else "SurveyOldPort03"
        if west
        else "SurveyOldTown05"
    )
    src = p / "Content/CityForge" / base / "ground.bin"
    out = (
        p
        / "Saved"
        / (
            "OldMatch"
            if match_study
            else "OldCore"
            if core
            else "OldWest"
            if west
            else "OldPort"
        )
    )
    if "--citypass" in sys.argv:
        src = p / "Content/CityForge/SurveyOldMatch06/ground.bin"
        out = p / "Saved/CityPass"
    parent = src.read_bytes()
    if "--citypass" in sys.argv:
        parent = city_ground(parent, json.loads((out / "geometry.json").read_bytes()))
        from street_planting import pits

        parent = pits(parent, json.loads((out / "site.json").read_bytes())["planting"])
    (out / "ground.bin").write_bytes(
        update(parent, json.loads((out / "site.json").read_bytes())["obstacles"])
    )
