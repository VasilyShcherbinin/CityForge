"""One named street inspection per active footprint plus the source-photo cameras."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
import trimesh
from photo_pose import solve
from quality import read

OUT = Path("runs/photo")
STUDY = Path("studies/ocean-village")


def key(ident):
    return ident[0].upper() + ident.split("/")[1]


def framing(row, scene, tree):
    rings = row["outline"]
    footprint = sh.Polygon(rings[0]).buffer(0)
    centre = np.array(footprint.representative_point().coords[0])
    current = np.asarray(row["eye"])
    sight = current - np.array(row["target"])
    sight /= np.linalg.norm(sight)
    doors = []
    if "Glass" in row["faces"] and row["address"].endswith(
        (
            "Andes Close",
            "Alcantara Crescent",
            "Captains Place",
            "Atlantic Close",
            "Pacific Close",
        )
    ):
        first, last = row["faces"]["Glass"]
        for a, b, c in scene.geometry["Glass"].triangles[first:last:2, :, [0, 2, 1]] * [
            1,
            -1,
            1,
        ]:
            if abs(np.linalg.norm(b - a) - 0.63) < 0.002:
                doors.append(((a + b)[:2] / 2, (b - a)[:2][::-1] * [1, -1] / 0.63))
    height = row["height"]
    ground = row["ground"]
    best = None
    for a, b in zip(rings[0], rings[0][1:]):
        delta = np.subtract(b, a)
        length = np.linalg.norm(delta)
        if length < 1.5:
            continue
        tangent = delta / length
        normal = tangent[::-1] * [1, -1]
        mid = (np.array(a) + b) * 0.5
        if footprint.contains(sh.Point(mid + 0.15 * normal)):
            normal *= -1
        if footprint.contains(sh.Point(mid + 0.15 * normal)):
            continue
        door = any(
            n @ normal > 0.95 and np.linalg.norm(mid - pt) < length * 0.65
            for pt, n in doors
        )
        score = (normal @ sight) * (1 if doors else 2) + door * 8 + min(1, length / 7)
        ideal = min(45, max(11, height * 1.12, length * 0.65))
        for d in [ideal, ideal * 0.78, ideal * 0.58, ideal * 0.41, 4, 3]:
            eye = mid + d * normal
            if len(
                tree.query(
                    sh.LineString([mid + 0.15 * normal, eye + 0.46 * normal]),
                    predicate="intersects",
                )
            ):
                continue
            rank = score + 3 * d / ideal
            if best is None or best[0] < rank:
                best = (rank, eye, mid, d, length)
            break
    if best:
        _, eye, mid, d, length = best
    else:
        eye, mid = current, centre
        d = max(2, footprint.distance(sh.Point(eye)))
        length = 7
    z = ground + max(1.75, 0.46 * height - 0.24 * d)
    low = math.atan2(ground - z - 0.6, d)
    high = math.atan2(ground + height - z + 1, d)
    pitch = (low + high) / 2
    width = max(1.55 * math.tan((high - low) * 0.54), min(1.23, length * 0.58 / d))
    fov = math.degrees(2 * math.atan(width))
    return [*eye, z], [*mid, z + d * math.tan(pitch)], min(111, max(51, fov))


def main(fronts=False):
    out = Path("runs/fronts") if fronts else OUT
    out.mkdir(exist_ok=True, parents=True)
    src = read(Path("runs/v2/glb/CityForge/report.json"))
    rows = {r["id"]: r for r in src["buildings"] + src["extension"]}
    items = [
        r
        for r in read(Path("runs/village/comparison.json"))["entries"]
        if r["group"] != "Historic plot"
    ]
    poses = []
    archive = read(STUDY / "photos/results.json")["checks"]
    cams = read(STUDY / "photos/cameras.json")
    for ident, rec in archive.items():
        image = rec.get("photo", {})
        if not image.get("file"):
            continue
        spec = cams[image["camera"]]
        ratio = spec["aspect"]
        width = round(1500 / max(1, ratio))
        fov = math.degrees(2 * math.atan(18 / spec["lens"] / max(1, ratio)))
        if image["camera"] == "canute":
            spec = {"eye": [-262.1, 172, 4.3], "target": [-264.05, 158, 9.1]}
            fov = 49
        if image["camera"] == "harbour_lights":
            spec = {"eye": [-164, -70, 5.85], "target": [-179, -81, 9.75]}
            fov = 78
        if image["camera"] == "solent_sky":
            spec = {"eye": [-211.5, 296, 4.42], "target": [-200.65, 280.2, 8.71]}
            fov = 60
        poses.append(
            {
                "name": image["camera"],
                "eye": spec["eye"],
                "target": spec["target"],
                "fov": fov,
                "size": [width, round(width * ratio)],
                "id": ident,
            }
        )
    for file in ["pilgrim", "harbour"]:
        spec = read(STUDY / f"{file}-poses.json")
        for ref in spec["references"]:
            pose = solve(ref, spec["datum"])
            pose["id"] = spec["id"]
            poses.append(pose)
    for cam in read(Path("runs/village/poses.json")):
        if cam["name"] in {
            "Bank",
            "Castle",
            "Marsh",
            "Ship",
            "CanuteWest",
            "Captains",
            "AtlanticRow",
            "PacificRow",
            "AndesRow",
            "AlcantaraRow",
            "NorthQuay",
            "HotelDetail",
            "ChannelEast",
            "CanuteShops",
            "Sapphire",
            "Terminus",
            "CanuteCorner",
        }:
            poses.append(cam)
    for name, eye, target, fov in [
        ("Consulate", [-32, 281, 6.5], [-33, 302, 8.3], 90),
        ("BridgeTerrace", [-28, 353, 8.5], [-30, 340, 8], 102),
    ]:
        poses.append(
            {
                "name": name,
                "eye": eye,
                "target": target,
                "fov": fov,
                "size": [1500, 1000],
            }
        )
    scene = trimesh.load_scene("runs/v2/glb/CityForge/model.glb", process=False)
    tree = sh.STRtree(
        [sh.Polygon(ring).buffer(0) for b in rows.values() for ring in b["outline"]]
    )
    for e in items:
        r = rows[e["id"]]
        if not r["clear"]:
            raise ValueError(r["id"])
        eye, target, fov = framing(r, scene, tree)
        if r["id"] in {
            "way/185004165",
            "way/185004158",
            "way/185004163",
            "way/185004150",
            "way/185004160",
        }:
            eye[2] = 8.65
            target[2] = 8
        if r["id"] == "way/184356095":
            eye, target, fov = [-241.5, 172, 6], [-242, 157.5, 8.1], 75
        if r["id"] == "way/184356108":
            eye, target, fov = [-262.5, 166, 6.3], [-264.5, 158, 9.25], 108
        if r["id"] in {"way/1285063344", "way/53669904"}:
            eye[2] = 19
        if r["id"] in {"way/184939104", "way/184939114", "way/184939123"}:
            eye[1] += 5
            eye[2] = 8.7
            fov = 104
        if r["id"] in {
            "way/509291788",
            "way/184939112",
            "way/188728646",
            "way/188728639",
        }:
            eye = [(x + y) / 2 for x, y in zip(eye, target)]
            eye[2] = 12.6
            fov = 86
        if fronts:
            if r["id"] == "way/184356099":
                eye, target, fov = [-329, 178, 5.5], [-329, 160.7, 10.5], 72
            if r["id"] == "way/184354998":
                eye, target, fov = [-310, 166, 5.5], [-296, 180, 9.2], 54
            if r["address"] in {
                "43 Alcantara Crescent",
                "44 Alcantara Crescent",
                "45 Alcantara Crescent",
                "46 Alcantara Crescent",
            }:
                eye[1] += 4
                eye[2] = 8.4
                fov = 101
        poses.append(
            {
                "name": key(r["id"]),
                "id": r["id"],
                "eye": eye,
                "target": target,
                "fov": fov,
                "size": [1200, 840],
            }
        )
    if len(items) != 324 or len({p["name"] for p in poses}) != len(poses):
        raise ValueError("Incomplete register or duplicate view")
    (out / "poses.json").write_text(json.dumps(poses, indent=2))
    print(len(poses), "views")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--fronts", action="store_true")
    main(cli.parse_args().fronts)
