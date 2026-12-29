"""Editable architectural studies. Built-ins only, with data-only control files."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import trimesh

from cityforge.compiler.artifacts import ROOT, digest, validate_glb
from cityforge.contracts.base import object_pairs, require
from cityforge.runtime import exclusive
from cityforge.scene import check_meshes

from . import church
from .check import compare
from .fit import fit

LIMITS = {
    "st_marys": {
        "peak": ("Finial", 49, 63),
        "tower_height": ("Tower shoulder", 31, 39),
        "ridge": ("Nave ridge", 17, 21),
    },
    "bargate": {
        "arch_width": ("Passage width", 3.4, 4.5),
        "arch_height": ("Passage crown", 4.2, 5.6),
        "peak": ("Battlements", 11.9, 14),
    },
}
TOWER = {"Tower", "Stair", "Spire", "SouthDoor"}


def template(site):
    result = fit(site)
    params = result["params"]
    if site == "st_marys":
        from . import photo

        path = ROOT / "studies/st-marys/east-lancets.json"
        record = json.loads(path.read_text())
        require(record["photo_sha256"] == photo.PHOTO, "unknown photo")
        params.update(photo.proportions(record))
        result["diagnostics"]["lancets_sha256"] = digest(path)
        scene = church.build(params)
    else:
        from . import bargate

        params.update(arch_width=3.6, arch_height=4.6)
        scene = bargate.build(params)
    return result, scene


def controls(site, result):
    p = result["params"]
    return {
        "version": 1,
        "site": site,
        "source": result["diagnostics"]["cells_sha256"],
        "values": {name: p[name] for name in LIMITS[site]},
    }


def read_controls(path, expected):
    require(path.stat().st_size <= 4096, "oversized controls")
    data = json.loads(path.read_bytes(), object_pairs_hook=object_pairs)
    require(
        isinstance(data, dict)
        and set(data) == set(expected)
        and all(data[k] == expected[k] for k in ("site", "source", "version")),
        "stale or mismatched controls",
    )
    values = data["values"]
    require(
        isinstance(values, dict) and set(values) == set(expected["values"]),
        "unknown control",
    )
    for name, value in values.items():
        _, lo, hi = LIMITS[expected["site"]][name]
        require(type(value) in (int, float) and lo <= value <= hi, "invalid " + name)
    return data


def deform(scene, site, p, v):
    """Map shared anchor planes together, including trim crossing those planes."""
    for name, mesh in scene.geometry.items():
        x, h, s = mesh.vertices.copy().T
        if site == "st_marys":
            if name in TOWER:
                h = church.linear(
                    h,
                    [0, p["tower_height"], p["peak"]],
                    [0, v["tower_height"], v["peak"]],
                )
            else:
                h = church.linear(
                    h, [0, p["eaves"], p["ridge"]], [0, p["eaves"], v["ridge"]]
                )
        else:
            center = p["width"] / 2
            x = center + np.sign(x - center) * church.linear(
                abs(x - center),
                [0, p["arch_width"] / 2, center],
                [0, v["arch_width"] / 2, center],
            )
            h = church.linear(
                h,
                [0, p["arch_height"], p["wall_height"], p["peak"]],
                [0, v["arch_height"], p["wall_height"], v["peak"]],
            )
        mesh.vertices = np.column_stack([x, h, s])


def compile_study(site, root, edits=None):
    require(site in LIMITS, "unknown site")
    root = Path(root).absolute()
    with exclusive(root / (".lock-" + site)):
        dest = root / site
        require(not dest.exists(), "use a fresh output directory")
        result, scene = template(site)
        initial = controls(site, result)
        chosen = read_controls(Path(edits), initial) if edits else initial
        if chosen != initial:
            deform(scene, site, result["params"], chosen["values"])
        with TemporaryDirectory(dir=root) as work:
            folder = Path(work)
            path = folder / "model.glb"
            scene.export(path)
            issues = validate_glb(path)["issues"]
            loaded = trimesh.load_scene(path, process=False)
            counts = check_meshes(loaded, scene)
            require(
                np.isclose(loaded.bounds[1, 1], chosen["values"]["peak"], atol=0.01),
                "peak mismatch",
            )
            cells = np.array(
                json.loads(
                    (ROOT / "demo/reconstruction" / site / "cells.json").read_text()
                )
            )
            report = result | {
                "site": site,
                "status": "study",
                "controls": chosen,
                "limits": LIMITS[site],
                "glb_sha256": digest(path),
                "triangles": counts,
                "errors": issues["numErrors"],
                "warnings": issues["numWarnings"],
                "in_sample": compare(loaded, cells, result["diagnostics"]),
            }
            for key, obj in [("report", report), ("controls", chosen)]:
                (folder / (key + ".json")).write_text(
                    json.dumps(obj, indent=2, allow_nan=False) + "\n"
                )
            folder.rename(dest)
            return report
