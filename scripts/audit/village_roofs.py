"""Remeasure survey roofs on both sides of the historic Ocean Village boundary."""

import json
from pathlib import Path

import numpy as np
import quality
import roof_compare as rc
import shapely as sh
import trimesh
from shapely.affinity import translate

from cityforge.ocean import terminus

OUT = Path("runs/village")
BASE = Path("runs/quality/Survey03/audit.json")
SAVED = quality.SAVED / "SurveyVillage"
APPROACH = set(terminus.IDS) | {
    "way/367779305",
    "relation/2848473",
    "way/184359502",
    "way/96921758",
    "way/184359514",
}
PLOTS = {"way/185004149", "way/185004157"}


def scan():
    OUT.mkdir(parents=True, exist_ok=True)
    report = rc.verified(rc.SOURCE)
    core = {b["id"] for b in report["buildings"]}
    parent = quality.read(BASE)
    if (
        len(core) != 306
        or len(core | APPROACH) != 326
        or parent["version"] != "Survey03"
        or parent["model"] != report["glb_sha256"]
    ):
        raise ValueError("Wrong parent")
    keys = {
        b["id"]
        for b in parent["buildings"]
        if b["id"] in core | APPROACH and b["grade"] == "C"
    } - PLOTS
    if len(keys) != 289:
        raise ValueError(len(keys))
    rows = {b["id"]: b for b in report["buildings"] + report["extension"]}
    scene = trimesh.load_scene(rc.SOURCE / "model.glb", process=False)
    sites = {
        f["id"]: translate(
            sh.geometry.shape(f["geometry"]),
            -report["origin_bng"][0],
            -report["origin_bng"][1],
        )
        for f in quality.read(quality.STUDY / rc.MAP)["features"]
        if f["id"] in keys or f["id"] == "way/217642288"
    }
    # See district.build. The Royal Albert has its own footprint inside the block.
    sites["way/185004144"] = sites["way/185004144"].difference(sites["way/217642288"])
    terrain = np.load(quality.STUDY / rc.DTM)["cm"]
    heights = np.load(quality.STUDY / rc.PROFILE)["heights"]
    revised = np.load(SAVED / "sites.npz")
    changes = quality.read(SAVED / "index.json")
    if set(changes) != keys - {"way/368690485"} or set(revised) != set(changes):
        raise ValueError("Model coverage mismatch")
    checks = {}
    for k in sorted(keys):
        row = rows[k]
        site = sites[k]
        old = rc.indexed(scene, row)
        inner, margin = rc.inset(site)
        metrics = {"margin": margin}
        for name, shape in [
            ("inset", inner),
            ("narrow", site.buffer(-0.35)),
            ("full", site),
        ]:
            if (
                name != "inset"
                and row["fit"]["hits"] >= 8
                and row["fit"]["large"] <= row["fit"]["hits"] * 0.25
            ):
                continue
            xy, z, h = rc.samples(shape, heights, terrain)
            actual = rc.roof_hits(old, xy)
            if name == "inset":
                metrics["original"] = rc.metrics(actual - row["ground"], h)
            if k in revised:
                new = rc.roof_hits(revised[k], xy)
                actual = new if changes[k]["replace"] else np.maximum(actual, new)
            metrics[name] = rc.metrics(actual - row["ground"], h)
            if name == "inset" and (
                row["fit"]["large"] > row["fit"]["hits"] * 0.25
                or row["fit"]["hits"] < 8
            ):
                np.save(
                    OUT / (k.split("/")[1] + ".npy"),
                    np.column_stack([xy, z, h, actual]),
                )
        checks[k] = metrics
    (OUT / "roofs.json").write_text(json.dumps(checks, indent=2))
    (OUT / "inputs.json").write_text(
        json.dumps(
            {
                str(p): quality.digest(p)
                for p in [
                    BASE,
                    SAVED / "sites.npz",
                    SAVED / "index.json",
                    SAVED / "manifest.json",
                    SAVED.parent / "SurveyVillageBase/manifest.json",
                    OUT / "roofs.json",
                ]
            },
            indent=2,
        )
    )
    print(len(checks), "building checks")


if __name__ == "__main__":
    scan()
