"""Block new freestanding fixtures only where the road grid is clear."""

import json
import sys
from pathlib import Path

from oldtown_ground import update

PAGET = "way/185010586"
PAGET_RING = [(-98.09, 648.96), (-100.54, 633.91), (-84.86, 631.37), (-82.41, 646.43)]


MILLBANK = "way/289406013"


OPEN_YARDS = {"way/809969858": 137, "way/759907254": 128}


def footprint_changes(grid, geometry):
    """Restore the surveyed yard and replacement warehouse, in the v2 grid frame."""
    import city_polystar
    import drive_ground as drive
    import numpy as np
    import shapely as sh
    from shapely.affinity import translate

    expected = {k: "city_openyards" for k in OPEN_YARDS if k in geometry}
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

    for key, count in OPEN_YARDS.items():
        if key in rings:
            retire(rings[key], count)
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
        or bool(geometry.keys() & OPEN_YARDS.keys())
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
