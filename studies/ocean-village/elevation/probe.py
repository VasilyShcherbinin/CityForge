"""Check paired 1 m rasters against selected mapped Ocean Village buildings."""

import hashlib
import json
from pathlib import Path

import numpy as np
import shapely
from PIL import Image
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
PLAN = HERE.parent / "osm/ocean.geojson"
BOUNDS = (442550, 110450, 443400, 111250)
WEST, SOUTH, EAST, NORTH = BOUNDS
IDS = {
    "way/184359510",
    "way/509291786",
    "way/516805504",
    "way/508688901",
    "way/53669936",
    "way/184359507",
    "way/395874324",
    "way/89935280",
}


def load(path):
    with Image.open(path) as image:
        matrix = np.array(image.tag_v2[34264]).reshape(4, 4)
        keys = np.array(image.tag_v2[34735][4:]).reshape(-1, 4).tolist()
        if (
            image.size != (EAST - WEST, NORTH - SOUTH)
            or image.mode != "F"
            or [3072, 0, 1, 27700] not in keys
            or [1025, 0, 1, 1] not in keys
            or matrix[:2].tolist() != [[1, 0, 0, WEST], [0, -1, 0, NORTH]]
        ):
            raise ValueError(f"Unexpected GeoTIFF frame in {path}")
        z = np.asarray(image, dtype=np.float64)
        if not np.isfinite(z).all() or np.any(z == float(image.tag_v2[42113])):
            raise ValueError(f"Missing coverage in {path}")
        return z


def stats(values):
    return {
        "count": int(values.size),
        "below_2m": int((values < 2).sum()),
        "p10_p50_p90_m": np.percentile(values, [10, 50, 90]).round(3).tolist(),
        "max_m": round(float(values.max()), 3),
    }


def report():
    files = [HERE / "dsm.tif", HERE / "dtm.tif", PLAN]
    heights = load(files[0]) - load(files[1])
    doc = json.loads(PLAN.read_text())
    if doc["crs"]["properties"]["name"] != "EPSG:27700":
        raise ValueError("Wrong outline CRS")
    x = np.arange(WEST + 0.5, EAST)
    y = np.arange(NORTH - 0.5, SOUTH, -1)
    buildings = {}
    for feature in doc["features"]:
        key = feature["id"]
        if key not in IDS:
            continue
        plan = shape(feature["geometry"])
        if not shapely.box(*BOUNDS).covers(plan):
            raise ValueError(f"Incomplete footprint {key}")
        mask = shapely.contains_xy(plan, x, y[:, None])
        core = shapely.contains_xy(plan.buffer(-1.5), x, y[:, None])
        buildings[key] = {
            "name": feature["properties"]["name"],
            "all": stats(heights[mask]),
            "core": stats(heights[core]),
        }
    if set(buildings) != IDS:
        raise ValueError("Missing buildings")
    return {
        "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        "bounds_EN_m": BOUNDS,
        "shape": heights.shape,
        "crs": "EPSG:27700",
        "cell_size_m": 1,
        "valid_pairs": int(heights.size),
        "values": "DSM minus DTM, metres above modelled terrain",
        "core_inset_m": 1.5,
        "buildings": buildings,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, allow_nan=False))
