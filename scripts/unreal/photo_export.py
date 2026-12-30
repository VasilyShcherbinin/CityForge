"""Build indexed corrections and replacement mesh copies for photographic review."""

import argparse
import json
from pathlib import Path

import numpy as np
import photo_andes
import photo_canute
import photo_chambers
import photo_homes
import photo_mirror
import photo_museum
import photo_terminus
import photo_waterfront
from empress import export_block
from exclude_empress import subtract_group
from union_castle import Geometry

OUT = Path("unreal/CityForge/Saved/Photo")


def main(fronts=False):
    out = OUT.with_name("Fronts") if fronts else OUT
    rows = json.loads(Path("runs/village/comparison.json").read_bytes())["entries"]
    ids = {r["id"] for r in rows if r["group"] != "Historic plot"}
    layer = Geometry()
    index = {}
    modules = [
        photo_terminus,
        photo_andes,
        photo_chambers,
        photo_canute,
        photo_homes,
        photo_museum,
        photo_waterfront,
    ]
    suppress = {}
    if fronts:
        import fronts_cut
        import photo_bays
        import photo_courts
        import photo_heritage
        import photo_steps

        modules.remove(photo_andes)
        modules.extend([photo_bays, photo_steps, photo_heritage, photo_courts])
        suppress[photo_homes] = set(fronts_cut.selection()[0]) | set(
            photo_courts.suppress_homes
        )
        suppress[photo_canute] = set(photo_heritage.suppress_canute)
    for module in modules:
        buildings = module.build(fronts) if module is photo_homes else module.build()
        for ident, m in buildings.items():
            if ident in suppress.get(module, ()):
                continue
            if ident not in ids or not m.parts:
                raise ValueError(ident)
            if module is photo_homes:
                photo_mirror.overlay(ident, m)
            partition = index.setdefault(ident, {})
            for role, parts in m.parts.items():
                xyz, rgb = map(np.asarray, zip(*parts))
                norms = np.linalg.norm(
                    np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0]), axis=1
                )
                if (
                    not np.isfinite(xyz).all()
                    or not np.isfinite(rgb).all()
                    or np.min(norms) < 1e-7
                    or rgb.min() < 0
                    or rgb.max() > 255
                ):
                    raise ValueError((ident, role, norms.min(), rgb.min(), rgb.max()))
                partition.setdefault(role, []).append(
                    [len(layer.parts[role]), len(parts)]
                )
                layer.parts[role].extend(parts)
    export_block(layer, out, "Fronts" if fronts else "Photo", 0)
    if fronts:
        replacements = fronts_cut.build(out)
    else:
        replacements = original()
    (out / "replaced.json").write_text(json.dumps(replacements, indent=2))
    print("Retired", [(item["actor"], item["removed"]) for item in replacements])
    (out / "index.json").write_text(json.dumps(index, indent=2))
    print(len(index), "footprints", {k: len(v) for k, v in layer.parts.items()})


def original():
    current = OUT.parent / "SurveyVillageBase"
    targets = photo_andes.removals()
    sources = [
        (current, r)
        for r in json.loads((current / "manifest.json").read_bytes())["files"]
        if r["actor"].startswith("CF_Marina_") and r["role"] != "glass"
    ]
    replacements = subtract_group(sources, targets, targets[:0], OUT, "PhotoBase")
    return photo_mirror.build(replacements, OUT)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fronts", action="store_true")
    main(p.parse_args().fronts)
