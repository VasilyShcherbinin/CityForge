"""Retire matched v2 bodies and their Old Town treatments from the live port batches."""

import json
from pathlib import Path

import west_bugle
import west_french
import west_gate
import west_high
from oldport_export import assemble, prepare, read, retain
from photo_mirror import flat_normals
from precinct_export import new_meshes

OUT = Path("unreal/CityForge/Saved/OldWest")
BASE = Path("runs/oldport/SurveyOldPort03")
RUN = Path("runs/oldwest")
MODULES = (west_bugle, west_gate, west_french, west_high)


def main():
    scene, rows = prepare(OUT)
    keys = set().union(*(m.KEYS for m in MODULES))
    cameras = {c["id"] for c in read(RUN / "poses.json") if "id" in c}
    if not keys <= cameras:
        raise ValueError(("Missing building camera", keys - cameras))
    if keys & read(BASE / "geometry.json").keys():
        raise ValueError("Already rebuilt on the pier")
    m, replace = assemble(MODULES, run=RUN, saved=OUT)
    with flat_normals():
        files = list(
            retain(
                scene,
                [rows[k] for k in replace],
                parent=BASE,
                saved=OUT,
                prefix="SM_OW",
                extra=[("Saved/OldPort", "manifest")],
                retire=keys,
            )
        )
        files.extend(new_meshes(m, OUT, "SM_OW"))
    (OUT / "manifest.json").write_text(json.dumps(files, indent=1))


if __name__ == "__main__":
    main()
