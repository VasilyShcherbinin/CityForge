"""Export a validated, local Y-up GLB and district evidence summary."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import trimesh

from cityforge.compiler.artifacts import validate_glb

from .district import ROOT, build


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Screen roof proposals and produce the ranked inspection queue",
    )
    parser.add_argument(
        "--reviews", type=Path, help="Import reviewer JSON for this model revision"
    )
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    scene, report = build()
    model = out / "model.glb"
    scene.export(model)
    issues = validate_glb(model)["issues"]
    replay = trimesh.load_scene(model, process=False)
    if replay.geometry.keys() != scene.geometry.keys() or any(
        mesh.area_faces.min() <= 1e-12 for mesh in replay.geometry.values()
    ):
        raise ValueError("Invalid district export")
    report.update(
        glb_sha256=sha256(model.read_bytes()).hexdigest(),
        triangles=sum(len(m.faces) for m in replay.geometry.values()),
        errors=issues["numErrors"],
        warnings=issues["numWarnings"],
        inputs={
            p: sha256((ROOT / p).read_bytes()).hexdigest()
            for p in ["osm/ocean.geojson", "elevation/dsm.tif", "elevation/dtm.tif"]
        },
    )
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    if args.benchmark or args.reviews:
        from .benchmark import run

        run(out, report, replay, args.reviews)
    print({**report, "buildings": len(report["buildings"])})


if __name__ == "__main__":
    main()
