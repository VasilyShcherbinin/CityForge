"""Offline check of two EA 2022 composite crops. See architecture/11 for credits."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pyproj
import rasterio
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
GRID = "uk_os_OSTN15_NTv2_OSGBtoETRS.tif"
pyproj.datadir.append_data_dir(str(HERE.parents[1] / "runs"))
transform = pyproj.Transformer.from_crs(4326, 27700, always_xy=True)
footprint = HERE.parent / "st-marys" / "footprint.geojson"
coords = json.loads(footprint.read_text())["geometry"]["coordinates"][0]
plan = np.array(transform.transform(*zip(*coords))).T
if GRID not in transform.get_last_used_operation().definition:
    raise RuntimeError("Missing OSTN15 grid or unexpected coordinate operation")


def read(name):
    with rasterio.open(HERE / name) as r:
        if (r.shape != (70, 90) or r.crs.to_epsg() != 27700
                or r.transform != rasterio.Affine(1, 0, 442580, 0, -1, 111690)):
            raise ValueError("Unexpected grid")
        a = r.read(1, masked=True)
        if a.count() != a.size or not np.isfinite(a).all():
            raise ValueError("Incomplete coverage")
        return a.data.astype(float)


surface, terrain = read("dsm.tif"), read("dtm.tif")
z = surface - terrain
row, col = np.indices(z.shape)
e, n = 442580.5 + col, 111689.5 - row
axis = plan[8] - plan[7]
axis /= np.linalg.norm(axis)
x, y = np.array([axis, [-axis[1], axis[0]]]) @ (
    np.array([e, n]).reshape(2, -1) - plan[3, :, None])
x, y = x.reshape(z.shape), y.reshape(z.shape) - 6
tower = (abs(x - 5.25) < 4.35) & (abs(y + 10.4) < 4.35)
peak = np.unravel_index(np.where(tower, z, -np.inf).argmax(), z.shape)
# Sample one maximum per two-metre slice along the central nave.
ridge = [z[(x >= s) & (x < s + 2) & (abs(y) <= 2)].max() for s in range(10, 36, 2)]
print(json.dumps({
    "sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
               for f in (footprint, HERE / "dsm.tif", HERE / "dtm.tif")},
    "tower_cells": int(tower.sum()),
    "peak_EN_m": [e[peak], n[peak]],
    "surface_ODN_m": round(surface[peak], 3),
    "terrain_ODN_m": round(terrain[peak], 3),
    "peak_AGL_m": round(z[peak], 3),
    "ridge_strip_maxima_AGL_m": np.round(ridge, 3).tolist(),
    "median_ridge_AGL_m": round(np.median(ridge), 3),
}, indent=2))

# North-up nearest-neighbour image, one square per measured cell.
scale = 10
palette = np.array([[16, 32, 50], [27, 89, 113], [28, 165, 160],
                    [142, 208, 141], [255, 208, 88], [251, 107, 68]])


def colours(values):
    return np.stack([np.interp(values, [0, 6, 13, 20, 35, 55], c)
                     for c in palette.T], axis=-1).astype('uint8')


im = Image.new("RGB", (900, 680), "#102032")
im.paste(Image.fromarray(colours(z[10:60])).resize((900, 500), Image.Resampling.NEAREST), (0, 74))
draw = ImageDraw.Draw(im)


def label(x, y, text, size=18):
    draw.text((x, y), text, font=ImageFont.load_default(size=size), fill="white")


label(22, 12, "St Mary's   /   Southampton", 26)
label(22, 45, "Height above terrain     |     1 m cells     |     White line shows mapped walls", 16)
label(808, 26, "NORTH", 16)
draw.line([((a - 442580) * scale, 74 + (111680 - b) * scale) for a, b in plan],
          fill="white", width=2)
i, j = peak
u, v = (j + .5) * scale, 74 + (i - 9.5) * scale
draw.ellipse((u - 8, v - 8, u + 8, v + 8), outline="white", width=2)
draw.line([(u, v + 8), (u, 506), (u + 24, 506)], fill="white", width=2)
draw.rectangle((u + 24, 485, u + 270, 528), fill="#102032")
label(u + 34, 497, f"Tower sample   {z[peak]:.2f} m", 20)
im.paste(Image.fromarray(colours(np.linspace(0, 55, 550)[None, :])).resize((550, 14)), (25, 590))
for tick in [0, 10, 20, 30, 40, 50, 55]:
    label(20 + 10 * tick, 611, str(tick), 15)
label(597, 587, "metres")
label(22, 649, "© Environment Agency 2022   /   OGL v3.0      |      © OpenStreetMap contributors   /   ODbL", 15)
im.save(HERE / "height.png")
