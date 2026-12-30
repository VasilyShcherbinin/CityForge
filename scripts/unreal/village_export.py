"""Build the Ocean Village detail layer against the pinned Survey03 map."""

import argparse
import json
from pathlib import Path

import exclude_quay
import marina_albert
import marina_corners
import marina_east
import marina_homes
import marina_north
import marina_street
import marina_trade
import numpy as np
from empress import export_block
from union_castle import Geometry

OUT = Path("unreal/CityForge/Saved/SurveyVillage")


def main(reuse):
    base = OUT.parent / "SurveyVillageBase/manifest.json"
    if not reuse:
        exclude_quay.main(sorted(marina_street.REPLACE), [], True)
    if set(json.loads(base.read_bytes())["removed"]) != marina_street.REPLACE:
        raise ValueError("Wrong face removal manifest")
    model = Geometry()
    index = {}
    sites = {}
    report = json.loads((marina_street.V2 / "report.json").read_bytes())
    rows = {b["id"]: b for b in report["buildings"] + report["extension"]}
    for source in (
        marina_street,
        marina_albert,
        marina_trade,
        marina_homes,
        marina_north,
        marina_east,
    ):
        group = source.__name__.split("_")[1]
        for key, part in source.build().items():
            if key in sites:
                raise ValueError(key)
            marina_corners.enrich(key, rows[key], part)
            tris = np.array([p for f in part.parts.values() for p, c in f], dtype="f")
            outline = np.concatenate(rows[key]["outline"])
            lo, hi = outline.min(0) - 4, outline.max(0) + 4
            if (
                not np.isfinite(tris).all()
                or np.any(tris[:, :, :2] < lo)
                or np.any(tris[:, :, :2] > hi)
            ):
                raise ValueError((key, lo, hi, tris.min((0, 1)), tris.max((0, 1))))
            sites[key] = tris
            spans = {}
            for role, faces in part.parts.items():
                if not faces:
                    continue
                start = len(model.parts[role])
                model.parts[role].extend(faces)
                spans[role] = [start, start + len(faces)]
            index[key] = {
                "group": group,
                "replace": key in marina_street.REPLACE,
                "triangles": len(tris),
                "faces": spans,
            }
        print(group, len(sites), flush=True)
    if len(sites) != 288:
        raise ValueError("Incomplete selection")
    OUT.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(OUT / "sites.npz", **sites)
    (OUT / "index.json").write_text(json.dumps(index, indent=2))
    print({r: len(f) for r, f in model.parts.items()}, flush=True)
    export_block(model, OUT, "SurveyVillage", 0)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--reuse-base", action="store_true")
    main(cli.parse_args().reuse_base)
