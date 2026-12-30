"""North-up basin influence for opaque water. Bake from the v2 FBXs in ENU.

UE XY in cm / 102400 + 0.5 gives UV. R is distance from shore, G the
exposure around moored boats and piers, B an illustrative turbidity field.
This is a static art direction mask, not measured hydrodynamic data.
"""

import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
from drive_ground import FRAME, MAP
from exclude_union import DATA, array
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from shapely.affinity import translate

OUT = Path("runs/tide/maps")
N = 2048
PITCH = 0.5


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def shore(water_mesh):
    # Compare horizontally against the source extract, including the quay cuts.
    polygons = [
        translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        for f in json.loads(MAP.read_bytes())["features"]
        if f["properties"].get("natural") == "water"
    ]
    mapped = sh.union_all(polygons).intersection(FRAME)
    water = sh.union_all(sh.polygons(water_mesh[:, :, :2]))
    mismatch = water.symmetric_difference(mapped).area
    if mismatch > 1 or not np.all(water_mesh[:, :, 2] == 0):
        raise ValueError("Expected the original v2 water footprint and level")
    print(f"Water mesh vs OSM symmetric difference {mismatch:.3f} square metres")
    sh.prepare(water)
    east = (np.arange(N) + 0.5 - N / 2) * PITCH
    wet = sh.contains_xy(water, east[None, :], -east[:, None])
    # Subtract half a pixel for the transition from dry to wet texel centres.
    d = (distance_transform_edt(wet) - 0.5) * PITCH
    return smooth(d / 7)


def exposure(piers, boats):
    # Rasterize the lower hulls and the floating decks, excluding the masts,
    # handrails and any elevated furniture. Supersample just the marina.
    scale, margin = 4, 384
    canvas = Image.new("1", (2 * margin * scale,) * 2)
    draw = ImageDraw.Draw(canvas)
    for tri, cutoff in [(piers, 0.7), (boats, 0.45)]:
        xy = tri[tri[:, :, 2].min(axis=1) < cutoff, :, :2]
        if not len(xy) or abs(xy).max() + 12 >= margin * PITCH:
            raise ValueError("Pontoon or boat outside the shelter bake")
        pixels = np.floor((xy * [1, -1] / PITCH + margin) * scale).astype(int)
        for face in pixels:
            draw.polygon(face.ravel().tolist(), fill=1)
    occupied = np.asarray(canvas).reshape(2 * margin, scale, 2 * margin, scale)
    near = occupied.any(axis=(1, 3))
    d = distance_transform_edt(~near) * PITCH
    result = np.ones((N, N), dtype="f")
    s = slice(N // 2 - margin, N // 2 + margin)
    result[s, s] = 0.15 + 0.85 * smooth(gaussian_filter(d, 0.7) / 12)
    return result


def turbidity():
    rng = np.random.default_rng(110840)
    y, x = np.mgrid[:N, :N].astype("f") / N

    def noise(k):
        return map_coordinates(
            rng.standard_normal((k, k), dtype="f"),
            [k * y, k * x],
            mode="grid-wrap",
            order=3,
        )

    # Broad uneven streaks with a mild flow bias along the channel.
    u = x + 0.015 * noise(10)
    y = y + 0.014 * noise(9) + 0.22 * x
    x = 1.4 * u
    field = 0.65 * noise(8) + 0.30 * noise(23) + 0.12 * noise(48)
    return 0.5 + 0.48 * np.tanh((field - field.mean()) * 0.82)


def bake():
    OUT.mkdir(exist_ok=True, parents=True)
    sources = {}

    def read(role):
        path = DATA / f"CF_Marina_{role}_00.fbx"
        raw = path.read_bytes()
        sources[path.name] = hashlib.sha256(raw).hexdigest()
        return array(raw, "Vertices").reshape(-1, 3, 3) / 100

    mask = np.stack(
        (shore(read("water")), exposure(read("pier"), read("boats")), turbidity()),
        axis=-1,
    )

    # East across Alexandra Quay and north from the basin to the promenade.
    def at(east, north):
        return mask[int(N / 2 - north / PITCH), int(N / 2 + east / PITCH)]

    if not (
        at(-142, 0)[0] == 0
        and 0.2 < at(-135, 0)[0] < 0.8
        and at(-125, 0)[0] == 1
        and at(0, 148)[0] == 0
        and at(0, 100)[0] == 1
        and at(0, -200)[0] == 0
        and 0.48 < mask[..., 2].mean() < 0.52
        and mask[..., 1].min() < 0.16
        and np.isfinite(mask).all()
    ):
        raise ValueError("Check basin alignment or packed channels")
    path = OUT / "T_T_Basin_Mask.png"
    Image.fromarray(np.rint(mask * 255).astype("u1")).save(path)
    item = {
        "role": "Basin",
        "kind": "Mask",
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    manifest = {"pitch_m": PITCH, "sources": sources, "files": [item]}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(item)


if __name__ == "__main__":
    bake()
