"""Replace selected Old Town bodies and earlier facade treatments in the western batches."""

import json
from pathlib import Path

import core_bank
import core_bugle
import core_high
import core_square
from oldport_export import assemble, prepare, read, retain
from photo_mirror import flat_normals
from precinct_export import new_meshes

OUT = Path("unreal/CityForge/Saved/OldCore")
BASE = Path("runs/oldwest/SurveyOldWest03")
RUN = Path("runs/oldcore")
MODULES = (core_bank, core_bugle, core_square, core_high)


def main():
    scene, rows = prepare(OUT)
    keys = set().union(*(m.KEYS for m in MODULES))
    cameras = {c["id"] for c in read(RUN / "poses.json") if "id" in c}
    if not keys <= cameras:
        raise ValueError(("Missing building camera", keys - cameras))
    if keys & (
        read(BASE / "geometry.json").keys()
        | read(Path("runs/oldport/SurveyOldPort03/geometry.json")).keys()
    ):
        raise ValueError("Already revised in OldPort or OldWest")
    m, replace = assemble(MODULES, run=RUN, saved=OUT)
    with flat_normals():
        files = list(
            retain(
                scene,
                [rows[k] for k in replace],
                parent=BASE,
                saved=OUT,
                prefix="SM_OCX",
                extra=[("Saved/OldPort", "manifest"), ("Saved/OldWest", "manifest")],
                retire=keys,
            )
        )
        files.extend(new_meshes(m, OUT, "SM_OCX"))
    (OUT / "manifest.json").write_text(json.dumps(files, indent=1))


if __name__ == "__main__":
    main()
