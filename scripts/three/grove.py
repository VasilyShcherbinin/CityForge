"""Pack Above Bar's staged geometry and CC0 scans for the offline Three.js viewer."""

import argparse
import gzip
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/unreal"))
import benchmark_textures as benchmark
import grove_textures as grove
from exclude_union import array, attributes

RUNS = ROOT / "runs"
OUT = RUNS / "three"
SAVED = ROOT / "unreal/CityForge/Saved"
WEST, SOUTH, EAST, NORTH = -1260, 945, -760, 1600


def read(path):
    return json.loads(path.read_bytes())


def placements(bounds=(WEST, SOUTH, EAST, NORTH)):
    west, south, east, north = bounds
    # The Urban and Parking passes supersede the original trees and cars.
    groups = read(SAVED / "StreetInputs/layout.json")
    groups.update(read(SAVED / "Urban/trees.json"))
    groups.update(read(SAVED / "Parking/cars.json"))
    for group, rows in read(RUNS / "realm/layout.json").items():
        groups.setdefault(group, []).extend(rows)
    for i in range(4):
        for row in groups[f"Tree{i}"]:
            mature = 0.5 + 0.5 * math.sin(row[0] * 1.87 - row[1] * 1.03)
            row.append(row[6] * (1.16 + 0.32 * mature))
            row[6] *= 1.015 + 0.085 * mature
    for item in read(RUNS / "autumn/avenue.json"):
        x, y, z, yaw, w, h = item["pose"]
        groups[f"Tree{item['tree']}"].append([x, y, z, yaw, 0, 0, w, h])
    for file in ("tide/layout", "areas/layout", "areas/plants"):
        for group, rows in read(RUNS / (file + ".json")).items():
            groups.setdefault(group, []).extend(rows)

    for i in range(4):
        group = f"Tree{i}"
        original = groups.pop(group)
        for row in original:
            x, y = row[:2]
            key = group
            if -1105 <= x <= -890 and 1090 <= y <= 1560:
                park = -978 < x < -890 and 1290 < y < 1460
                key = f"TreeG{4 + i % 2 if park else i}"
            groups.setdefault(key, []).append(row)
    for i, x, y, z, yaw, w, h in read(SAVED / "Grove/sites.json"):
        groups[f"TreeG{i}"].append([x, y, z, yaw, 0, 0, w, h])
    return {
        group: [r for r in rows if west <= r[0] <= east and south <= r[1] <= north]
        for group, rows in groups.items()
    }


def sources():
    # Resolve replacements by the original mesh label, before spatial filtering.
    meshes = {}
    for folder in (
        "../Data",
        "StreetInputs",
        "Urban",
        "Parking",
        "Frontages",
        "SurveyBase",
        "Survey",
        "Realm",
        "Tide",
        "Autumn/Litter",
        "Areas/Street",
        "Centre",
        "Benchmark",
        "Portrait",
        "Grove",
    ):
        name = "street.json" if folder == "StreetInputs" else "manifest.json"
        manifest = read(SAVED / folder / name)
        items = manifest["files"] if isinstance(manifest, dict) else manifest
        if folder == "Centre":
            items += read(SAVED / "Centre/replaced.json")
        for item in items:
            stem = Path(item["file"]).stem
            role = item["role"]
            if role == "garden":  # Replaced by the Street and Urban planting.
                continue
            group = item.get("group")
            key = item.get("actor", item.get("replaces", stem))
            if role in ("foliage", "cloth") and folder == "Benchmark":
                group = stem.split("_")[-1]
                key = f"SM_CF_{group}_{role}_0"
            if "form" in item:
                group = f"TreeG{item['form']}"
            if key != stem and key not in meshes:
                raise ValueError(f"Missing parent for {stem}")
            meshes[key] = (SAVED / folder / item["file"], item, group)
    return meshes.values()


def project(xyz, period):
    # Project by triangle in double precision before converting to GPU floats.
    a, b, c = xyz.transpose(1, 0, 2)
    n = np.cross(b - a, c - a)
    wall = abs(n[:, 2]) < 0.65 * np.linalg.norm(n, axis=1)
    t = np.stack([-n[wall, 1], n[wall, 0]], axis=1)
    t /= np.maximum(1e-12, np.linalg.norm(t, axis=1, keepdims=True))
    uv = xyz[:, :, :2].copy()
    uv[wall, :, 0] = np.einsum("ijk,ik->ij", xyz[wall, :, :2], t)
    uv[wall, :, 1] = xyz[wall, :, 2]
    return uv / period


def openings(raw, keep):
    # FBX V is up. The dimensions layer encodes height as 1-h.
    layers = raw.split(b"\x02UVd")
    if len(layers) != 5:
        raise ValueError("Expected four glazing channels")
    result = []
    for part in layers[2:]:
        block = b"\x02UVd" + part
        values = array(block, "UV").reshape(-1, 2)
        indices = array(block, "UVIndex", indices=True)
        result.append(values[indices.reshape(-1, 3)[keep]])
    result[1][:, :, 1] = 1 - result[1][:, :, 1]
    return np.concatenate(result, axis=2)


def geometry(path, item, instanced, bounds=(WEST, SOUTH, EAST, NORTH)):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != item["sha256"]:
        raise ValueError(f"Stale geometry {path}")
    xyz = array(raw, "Vertices").reshape(item["triangles"], 3, 3) / 100
    keep = np.ones(len(xyz), dtype=bool)
    if not instanced and bounds is not None:
        west, south, east, north = bounds
        lo, hi = xyz.min(axis=1), xyz.max(axis=1)
        keep = (
            (lo[:, 0] <= east)
            & (hi[:, 0] >= west)
            & (lo[:, 1] <= north)
            & (hi[:, 1] >= south)
        )
    if not keep.any():
        return None
    xyz = xyz[keep]
    uv, rgba = attributes(raw)
    rgb = rgba[keep, :, :3]
    role = item["role"]
    channels = {}
    if role in ("bark", "foliage"):
        channels["uv"] = uv[keep]
    elif role in ("brick", "buff", "ashlar", "ground", "paving", "grass"):
        period = {"brick": 3, "buff": 3, "ashlar": 2}.get(role, 1.8)
        channels["uv"] = project(xyz, period)
    elif role in ("asphalt", "roadpaint", "line", "yellow"):
        channels["uv"] = xyz[:, :, :2] / 4.8
    elif role == "glass":
        panes = openings(raw, keep)
        channels["uv"] = panes[:, :, :2]
        channels["opening"] = panes[:, :, 2:]
    pos = xyz[:, :, [0, 2, 1]]
    pos[:, :, 2] *= -1
    if not all(np.isfinite(a).all() for a in [pos, rgb, *channels.values()]):
        raise ValueError(path)
    return {
        "position": pos.astype("<f4"),
        **{key: a.astype("<f4") for key, a in channels.items()},
        "color": np.rint(rgb.clip(0, 1) * 255).astype("u1"),
    }


def distant_leaves(channels, detailed):
    # One enlarged diamond per small cluster at distance. Keep the leaf's
    # original orientation, light access and pigment.
    stride, step = (18, 12) if detailed else (6, 8)
    corners = [0, 6, 15, 6, 9, 15] if detailed else list(range(6))
    reduced = {}
    for key, data in channels.items():
        values = data.reshape(-1, stride, data.shape[2])[::step, corners]
        if key == "position":
            centre = values.mean(axis=1, keepdims=True)
            values = centre + (values - centre) * math.sqrt(step)
        reduced[key] = values.reshape(-1, 3, data.shape[2])
    return reduced


def build_scene():
    layout = placements()
    meshes = []
    with gzip.GzipFile(OUT / "scene.bin.gz", "wb", compresslevel=3, mtime=0) as stream:
        for path, item, group in sources():
            if group in layout:
                if not layout[group]:
                    continue
            else:
                group = None
                (x, y, _), (u, v, _) = item["bounds_m"]
                if x > EAST or u < WEST or y > NORTH or v < SOUTH:
                    continue
            channels = geometry(path, item, group is not None)
            if not channels:
                continue
            levels = {"all": channels}
            if item["role"] == "foliage":
                levels = {
                    "near": channels,
                    "far": distant_leaves(channels, "form" in item),
                }
            for level, buffers in levels.items():
                attrs = {}
                for key, data in buffers.items():
                    stream.write(bytes(-stream.tell() % 4))
                    attrs[key] = [stream.tell(), data.shape[2]]
                    stream.write(data.tobytes())
                meshes.append(
                    {
                        "name": path.stem,
                        "group": group,
                        "role": item["role"],
                        "level": level,
                        "count": len(buffers["position"]) * 3,
                        "attrs": attrs,
                    }
                )
    poses = read(RUNS / "grove/poses.json")
    if len(poses) != 12 or not all(
        WEST < p["eye"][0] < EAST and SOUTH < p["eye"][1] < NORTH for p in poses
    ):
        raise ValueError("Expected the twelve Above Bar cameras")
    scene = {
        "meshes": meshes,
        "layout": layout,
        "poses": poses,
        "bounds": [WEST, SOUTH, EAST, NORTH],
    }
    (OUT / "scene.json").write_text(json.dumps(scene, separators=(",", ":")))
    print(len(meshes), "meshes,", sum(len(v) for v in layout.values()), "placements")


def scans(offline, out=OUT, bounds=(WEST, SOUTH, EAST, NORTH)):
    west, south, east, north = bounds
    # Reuse the pinned source readers. Only the browser outputs are written here.
    benchmark.CACHE.mkdir(parents=True, exist_ok=True)
    grove.CACHE.mkdir(parents=True, exist_ok=True)
    for key, (albedo, normal, rough) in {
        "brick": benchmark.polyhaven("brick_wall_006", benchmark.BRICK, offline),
        "ashlar": benchmark.limestone(offline),
        "paving": benchmark.polyhaven("concrete_pavement", benchmark.PAVING, offline),
        "bark": tuple(
            grove.channel_map(k, offline) for k in ("diff", "nor_dx", "rough")
        ),
    }.items():
        packed = Image.merge(
            "RGB", (normal.getchannel("R"), normal.getchannel("G"), rough.getchannel(0))
        )
        albedo.save(out / f"{key}.jpg", quality=93, subsampling=0)
        packed.save(out / f"{key}.png", compress_level=3)

    # Red = paving, green = service yards, blue = ballast. Source is north-up
    # with a half-metre pixel and the NW corner at (-2560, 2560).
    with Image.open(SAVED / "Urban/T_LandUse.png") as image:
        crop = image.crop(
            (
                (west + 2560) * 2,
                (2560 - north) * 2,
                (east + 2560) * 2,
                (2560 - south) * 2,
            )
        )
        crop.save(out / "land.png")
    folder = RUNS / "realm/maps"
    for item in read(folder / "manifest.json")["files"]:
        if item["role"] != "asphalt":
            continue
        path = folder / item["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(path)
        with Image.open(path) as image:
            image.resize((1024, 1024), Image.Resampling.LANCZOS).save(
                out / (item["kind"] + ".png")
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Use only cached scans")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    build_scene()
    scans(args.offline)
    subprocess.run(["node", "demo/grove/bundle.mjs"], cwd=ROOT, check=True)
