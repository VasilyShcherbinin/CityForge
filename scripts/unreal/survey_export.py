"""Build the survey replacements, key each model by way and retire only matching faces."""

import argparse
import json
from pathlib import Path

import exclude_quay
import numpy as np
import shapely as sh
import special_sites
import survey_blocks
import watergate
import woolston_rows
from empress import export_block
from union_castle import Geometry

OUT = Path("unreal/CityForge/Saved/Survey")


def main(reuse):
    sites = json.loads(Path("runs/suspects/sites.json").read_bytes())
    result = Geometry()
    records = {}
    meshes = {}
    clear = set()
    for name, models in [
        ("special", special_sites.build()),
        ("watergate", watergate.build()),
        ("homes", woolston_rows.build()),
        ("plates", survey_blocks.build(sites)),
    ]:
        for key, model in models.items():
            if key in records or key not in sites:
                raise ValueError(key)
            if name in ("special", "watergate"):
                clear.add(key)
            rec = {}
            for role, faces in model.parts.items():
                if role not in (
                    "paint",
                    "plain",
                    "buff",
                    "brick",
                    "glass",
                    "tile",
                    "clay",
                    "ashlar",
                    "stone",
                ):
                    raise ValueError(role)
                start = len(result.parts[role])
                result.parts[role].extend(faces)
                rec[role] = [start, start + len(faces)]
            records[key] = {"method": name, "faces": rec}
            pts = np.array(
                [p for parts in model.parts.values() for p, c in parts], dtype="f"
            )
            if not np.isfinite(pts).all():
                raise ValueError(key)
            x0, y0, x1, y1 = sh.from_wkt(sites[key]["geometry"]).bounds
            if (pts[:, :, :2].min((0, 1)) < [x0 - 3, y0 - 3]).any() or (
                pts[:, :, :2].max((0, 1)) > [x1 + 3, y1 + 3]
            ).any():
                raise ValueError((key, "Outside site"))
            meshes[key] = pts
    print("Surface triangles", {k: len(v) for k, v in result.parts.items()})
    OUT.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(OUT / "sites.npz", **meshes)
    (OUT / "index.json").write_text(json.dumps(records, indent=2))
    export_block(result, OUT, "Survey", 0)
    if reuse:
        if set(records) != set(
            json.loads((OUT.parent / "SurveyBase/manifest.json").read_bytes())[
                "removed"
            ]
        ):
            raise ValueError("Regenerate cleaned base")
    else:
        exclude_quay.main(sorted(records), clear)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--reuse-base", action="store_true")
    main(p.parse_args().reuse_base)
