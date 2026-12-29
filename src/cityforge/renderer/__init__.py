"""CPU renders and independent image-space acceptance."""

import subprocess
import time
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image
from shapely import MultiPoint

from cityforge.compiler import digest, hashes, inputs, outcome, regular_tree
from cityforge.compiler.oracle import check
from cityforge.contracts import AssetManifest, RenderReport
from cityforge.contracts.base import require
from cityforge.contracts.reports import Version, View

SCRIPT = Path(__file__).with_name("blender.py")


def inspect_image(path, camera):
    with Image.open(path) as image:
        require(
            image.size == camera.resolution and image.format == "PNG", "PNG dimensions"
        )
        a = np.asarray(image.convert("RGB")).mean(axis=2)
    # Reconstruct the orthographic silhouette from the eight envelope corners.
    d = np.subtract(camera.target, camera.eye)
    d /= np.linalg.norm(d)
    up = camera.image_up()
    right = np.cross(d, up)
    scale = camera.resolution[0] / camera.horizontal_span_m
    corners = np.array(list(product((0, 12), (0, 8), (0, 9)))) - camera.target
    pixels = (
        corners @ np.array([right, -np.array(up)]).T * scale
        + np.array(camera.resolution) / 2
    )
    expected = MultiPoint(pixels).convex_hull
    mask = np.abs(a - a[0, 0]) > 10
    y, x = np.where(mask)
    require(
        len(x) > 50000 and not mask[[0, -1]].any() and not mask[:, [0, -1]].any(),
        "empty or clipped",
    )
    # Hull of the occupied scanline endpoints.
    rows = np.unique(y)
    edges = np.r_[
        np.c_[mask[rows].argmax(1) + 0.5, rows + 0.5],
        np.c_[a.shape[1] - 0.5 - mask[rows, ::-1].argmax(1), rows + 0.5],
    ]
    error = MultiPoint(edges).convex_hull.hausdorff_distance(expected)
    require(error <= 2, f"{camera.id} silhouette {error}")
    # Symmetric elevations need the pinned off-centre key light to disambiguate flips.
    left_patch = a[365:401, 208:232].mean()
    right_patch = a[365:401, 792:816].mean()
    sign = -1 if camera.id == "southeast" else 1
    require(sign * (left_patch - right_patch) > 10, "mirrored or wrong view")
    if camera.id == "south":
        for floor, u in product(range(3), (2, 6, 10)):
            door = floor == 0 and u == 6
            z = floor * 3 + (1.05 if door else 1.5)
            col, row = round(512 + (u - 6) * scale), round(384 + (4.5 - z) * scale)
            line = a[row]
            threshold = (line[col] + min(line[col - 40], line[col + 40])) / 2
            require(threshold > line[col] + 10, "aperture contrast")
            left = np.where(line[:col] > threshold)[0][-1] + 1
            right = col + np.where(line[col:] > threshold)[0][0]
            require(
                max(
                    abs(left - (512 + (u - 6.6) * scale)),
                    abs(right - (512 + (u - 5.4) * scale)),
                )
                <= 2,
                "jamb projection",
            )
    return check(camera.id, float(error), 0, 2)


def views(output, cameras):
    regular_tree(output)
    checks = []
    images = []
    for c in cameras.cameras:
        path = output / (c.id + ".png")
        require(path.is_file(), "missing " + c.id)
        checks.append(inspect_image(path, c))
        images.append(
            View(id=c.id, path=path.name, digest=digest(path), resolution=c.resolution)
        )
    require(len({i.digest for i in images}) == 4, "duplicate views")
    return tuple(checks), tuple(images)


def render(artifact_root, manifest, cameras, verification, output_dir):
    start = time.monotonic()
    attempt = verification.attempt_id
    try:
        regular_tree(artifact_root)
        require(
            verification.status == "pass"
            and AssetManifest.read(artifact_root / "manifest.json") == manifest
            and digest(artifact_root / "asset.glb") == manifest.glb_hash
            and inputs(artifact_root / "inputs")[2] == cameras,
            "render inputs",
        )
        output_dir.mkdir()
        with (output_dir / "blender.log").open("w") as log:
            subprocess.run(
                [
                    "blender",
                    "--background",
                    "--factory-startup",
                    "--offline-mode",
                    "--python-exit-code",
                    "1",
                    "--python",
                    str(SCRIPT),
                    "--",
                    str(artifact_root.absolute()),
                    str(output_dir.absolute()),
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
                timeout=120,
            )
        checks, images = views(output_dir, cameras)
        data = outcome(attempt, "render", start)
        data.update(
            checks=checks,
            inputs=hashes(verification=verification.digest()),
            outputs=hashes(**{i.id: i.digest for i in images}),
            tools=data["tools"]
            + (Version(id="blender", version="5.3.1-6dba84d904e6"),),
        )
        return RenderReport(
            **data,
            verification_hash=verification.digest(),
            glb_hash=manifest.glb_hash,
            cameras_hash=cameras.digest(),
            settings_hash=digest(SCRIPT),
            views=images,
        )
    except Exception as e:  # noqa: BLE001 - translate stage errors into reports
        return RenderReport(
            **outcome(attempt, "render", start, e),
            verification_hash=None,
            glb_hash=None,
            cameras_hash=None,
            settings_hash=None,
            views=(),
        )
