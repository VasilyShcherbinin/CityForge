"""Fit reproducible architectural camera poses from measured reference points in ENU."""

import argparse
import hashlib
import json
import math
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import shapely as sh
from PIL import Image
from scipy.optimize import least_squares


def axes(pose):
    a, b = np.deg2rad(pose[3:5])
    east = np.array([np.sin(a), -np.cos(a), 0])
    forward = np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)])
    return np.array([east, -np.cross(east, forward), forward])


def project(xyz, pose, size):
    camera = (np.asarray(xyz) - pose[:3]) @ axes(pose).T
    if np.any(camera[..., 2] <= 0):
        raise ValueError("Points behind the camera")
    focus = size[0] / (2 * math.tan(math.radians(pose[5] / 2)))
    return (camera[..., :2] / camera[..., 2:]) * focus + np.array(size) / 2


def solve(ref, datum):
    seed = np.array(ref["seed"])
    points = np.array(ref["controls"], float)
    points[:, 2] += datum

    def residual(p):
        try:
            errors = project(points[:, :3], p, ref["size"]) - points[:, 3:]
            return np.r_[errors.ravel(), (p[2] - seed[2]) * 35]
        except ValueError:
            return np.full(len(points) * 2 + 1, 1e5)

    spread = np.array([*ref.get("position_margin", [12, 12]), 0.6, 27, 17, 32])
    fitted = least_squares(
        residual,
        seed,
        bounds=(seed - spread, seed + spread),
        loss="soft_l1",
        f_scale=10,
    )
    if not fitted.success:
        raise RuntimeError(fitted.message)
    pose = fitted.x
    delta = residual(pose)[:-1].reshape(-1, 2)
    return {
        "name": ref["name"],
        "size": ref["size"],
        "pose": pose.tolist(),
        "eye": pose[:3].tolist(),
        "target": (pose[:3] + 25 * axes(pose)[2]).tolist(),
        "fov": pose[5],
        "residual_px": delta.round(1).tolist(),
        "rmse_px": round(float(np.sqrt(np.mean(np.sum(delta**2, axis=1)))), 2),
    }


def photograph(url):
    agent = "CityForge/1.0 (https://github.com/VasilyShcherbinin/CityForge)"
    with urlopen(Request(url, headers={"User-Agent": agent}), timeout=45) as response:
        return response.read()


def verify(ref, out, fetch):
    path = out / Path(ref["url"]).name
    if not path.exists() and fetch:
        body = photograph(ref["url"])
        if hashlib.sha256(body).hexdigest() != ref["sha256"]:
            raise ValueError("Changed image, check controls before reuse")
        path.write_bytes(body)
    if hashlib.sha256(path.read_bytes()).hexdigest() != ref["sha256"]:
        raise ValueError(path)
    with Image.open(path) as im:
        w, h = ref["size"]
        if abs(im.width / im.height - w / h) > 0.003:
            raise ValueError("Reference framing changed")


def check_eyes(cameras, rows):
    """Reject fitted street positions that would render from inside mapped walls."""
    for camera in cameras:
        east, north, z = camera["eye"]
        for row in rows:
            if row["ground"] <= z <= row["ground"] + row["height"] and any(
                sh.contains_xy(sh.Polygon(ring), east, north) for ring in row["outline"]
            ):
                raise ValueError(f"{camera['name']} camera inside {row['id']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument(
        "--report", type=Path, default=Path("runs/v2/glb/CityForge/report.json")
    )
    args = parser.parse_args()
    spec = json.loads(args.study.read_bytes())
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    cameras = []
    for ref in spec["references"]:
        verify(ref, out, args.fetch)
        camera = solve(ref, spec["datum"])
        if camera["rmse_px"] > 0.05 * ref["size"][0]:
            raise ValueError(camera)
        print(camera["name"], np.round(camera["pose"], 2), camera["rmse_px"])
        cameras.append(camera)
    cameras.extend(spec.get("survey", []))
    report = json.loads(args.report.read_bytes())
    check_eyes(cameras, report["buildings"] + report["extension"])
    (out / "poses.json").write_text(json.dumps(cameras, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
