"""Retain centimetre nDSM values at mapped buildings and useful exterior tags.

Use the same raw sources and run from the same directory as extend.py.
"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image

root = Path(__file__).parent
raw = Path("runs")
features = json.loads((root / "itchen.geojson").read_text())["features"]
ids = {f["id"] for f in features if f["properties"].get("building")}
values = []
for prefix in ["centre-", ""]:
    surface, terrain = [
        np.asarray(Image.open(raw / f"{prefix}{k}.tif"), dtype=float)
        for k in ("dsm", "dtm")
    ]
    delta = surface - terrain
    valid = (
        np.isfinite(delta)
        & (surface > -100)
        & (terrain > -100)
        & (delta >= -5)
        & (delta <= 165)
    )
    values.append(np.where(valid, np.round(delta * 100), -32768).astype("<i2"))
grid = np.hstack(values)
assert grid.shape == (2060, 3440)
sparse = np.full_like(grid, -32768)
for f in features:
    if f["id"] not in ids:
        continue
    p = sh.geometry.shape(f["geometry"])
    left, bottom, right, top = p.bounds
    r, c = np.mgrid[
        max(0, int(112440 - top)) : min(2060, int(112441 - bottom)),
        max(0, int(left - 440720)) : min(3440, int(right - 440719)),
    ]
    mask = sh.contains_xy(p, c + 440720.5, 112439.5 - r)
    sparse[r[mask], c[mask]] = grid[r[mask], c[mask]]
np.savez_compressed(root / "profiles.npz", heights=sparse)
keep = {
    "building:material",
    "building:colour",
    "roof:shape",
    "roof:material",
    "roof:colour",
    "roof:levels",
    "building:levels",
    "height",
    "shop",
    "craft",
    "industrial",
    "office",
    "tourism",
    "historic",
    "amenity",
    "disused:shop",
    "religion",
    "building:use",
    "house",
}
extra = {}
for file in ["centre", "west", "extended"]:
    for _, el in ET.iterparse(raw / f"{file}.osm"):
        if el.tag in ("way", "relation"):
            key = el.tag + "/" + el.get("id")
            if key in ids:
                extra[key] = {
                    n.get("k"): n.get("v") for n in el.iter("tag") if n.get("k") in keep
                }
        if el.tag in ("node", "way", "relation"):
            el.clear()
(root / "exterior.json").write_text(
    json.dumps(
        {k: v for k, v in extra.items() if v},
        sort_keys=True,
        indent=2,
        ensure_ascii=False,
    )
    + "\n"
)
