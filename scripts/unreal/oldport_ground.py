"""Block new freestanding fixtures only where the road grid is clear."""

import json
import sys
from pathlib import Path

from oldtown_ground import update

PAGET = "way/185010586"
PAGET_RING = [(-98.09, 648.96), (-100.54, 633.91), (-84.86, 631.37), (-82.41, 646.43)]


MILLBANK = "way/289406013"


OPEN_YARDS = {"way/809969858": 137, "way/759907254": 128}


SURREY_YARDS = {"way/810517511": 45, "way/810517510": 30, "way/810517538": 49}
HOTEL = "way/30074273"
WING = "way/183772290"
ARCH = "way/183772305"
SWIFT = {"way/809575652": 16, "way/809942684": 26, "way/809699507": 32}
CHURCH = "way/810496694"
UNILIFE = {"way/183691887", "way/183691883", "way/53562046"}
SITES = {
    **dict.fromkeys([*SWIFT, CHURCH], "city_swiftplots"),
    **dict.fromkeys(UNILIFE, "city_unilife119"),
    **dict.fromkeys(OPEN_YARDS, "city_openyards"),
    **dict.fromkeys(SURREY_YARDS, "city_surrey_yards"),
    HOTEL: "city_voco",
    WING: "city_eastgate",
    ARCH: "city_eastgate",
}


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

    for key, count in (OPEN_YARDS | SURREY_YARDS | SWIFT).items():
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


def city_ground(parent, geometry):
    """Apply only the footprint changes backed by replacement meshes."""
    yards = (
        MILLBANK in geometry
        or bool(geometry.keys() & SITES.keys())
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
    (out / "ground.bin").write_bytes(
        update(parent, json.loads((out / "site.json").read_bytes())["obstacles"])
    )
