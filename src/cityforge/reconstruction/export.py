"""Publish separate draft files after GLB validation and numerical checks."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import trimesh

from cityforge.compiler import digest
from cityforge.compiler.artifacts import validate_glb
from cityforge.contracts.base import AXIS, require
from cityforge.runtime import exclusive
from cityforge.scene import check_meshes

from . import reconstruct, sensitivity
from .sites import load_site


def build(site, root, grid_dir):
    plan, z, meta = load_site(site, Path(grid_dir))
    mesh, scores, samples = reconstruct(plan, z)
    asset = trimesh.Scene()
    mesh.apply_transform(AXIS)
    asset.add_geometry(mesh, node_name=site, geom_name=site)
    root = Path(root).absolute()
    with exclusive(root / (".lock-" + site)):
        dest = root / site
        require(not dest.exists(), "use a fresh output directory")
        with TemporaryDirectory(dir=root) as work:
            folder = Path(work)
            path = folder / "draft.glb"
            asset.export(path)
            issues = validate_glb(path)["issues"]
            scene = trimesh.load_scene(path, process=False)
            counts = check_meshes(scene, asset)
            require(scene.geometry[site].is_volume, "open GLB")
            # x east, y north, observed AGL, held-out surface and baseline AGL.
            cells = folder / "cells.json"
            cells.write_text(
                json.dumps(samples.round(4).tolist(), separators=(",", ":")) + "\n"
            )
            report = meta | {
                "status": "draft",
                "method": "triangulated-roof-v1",
                "model_height_m": float(scene.bounds[1, 1]),
                "observed_peak_m": float(samples[:, 2].max()),
                "scores": scores,
                "shift_check": sensitivity(plan, z),
                "triangles": counts[site],
                "errors": issues["numErrors"],
                "warnings": issues["numWarnings"],
                "glb_sha256": digest(path),
                "cells_sha256": digest(cells),
                "credit": "© OpenStreetMap contributors (ODbL 1.0). Contains Environment Agency data © Environment Agency copyright and/or database right 2022 (OGL v3.0).",
            }
            (folder / "report.json").write_text(
                json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
            )
            folder.rename(dest)
            return report
