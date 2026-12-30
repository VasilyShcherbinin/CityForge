"""Build independent district overlays without editing original FBX geometry."""

import json
from pathlib import Path

import numpy as np
from exclude_union import array, attributes
from finish_windows import SAVED, build
from photo_mirror import flat_normals
from realm_export import export_assets

OUT = SAVED / "Areas"
SOURCES = {
    "SurveyBase_00": "SM_CF_SurveyBase_CF_Outer_glass_00",
    "SurveyBase_01": "SM_CF_SurveyBase_CF_Outer_glass_01",
    "Survey": "SM_CF_Survey_glass",
    "Empress": "SM_CF_Empress_glass",
}


def main():
    build(SOURCES, OUT / "Windows")
    assets = {}
    for group, roles in [("kerbs", ["cast", "paving"]), ("leaves", ["plain"])]:
        with np.load(Path("runs/areas") / (group + ".npz")) as data:
            for role in roles:
                tri, rgb = data[role], data[role + "_rgb"]
                if rgb.shape != (len(tri), 3) or rgb.min() < 0 or rgb.max() > 255:
                    raise ValueError(role)
                for i, start in enumerate(range(0, len(tri), 140000)):
                    batch = slice(start, start + 140000)
                    assets.setdefault(f"Areas{i}", {})[role] = (tri[batch], rgb[batch])
    with flat_normals():
        export_assets(assets, (OUT / "Street").resolve())
    for f in json.loads((OUT / "Street/manifest.json").read_bytes()):
        raw = (OUT / "Street" / f["file"]).read_bytes()
        v = array(raw, "Vertices").reshape(-1, 3, 3) / 100
        if not np.allclose(
            np.linalg.norm(array(raw, "Normals").reshape(-1, 3), axis=1), 1, atol=0.0001
        ):
            raise ValueError("Missing normals")
        uv, c = attributes(raw)
        if (
            not np.allclose(v, assets[f["group"]][f["role"]][0], rtol=0, atol=0.0003)
            or not np.isfinite(uv).all()
            or not np.isfinite(c).all()
        ):
            raise ValueError(f["file"])


if __name__ == "__main__":
    main()
