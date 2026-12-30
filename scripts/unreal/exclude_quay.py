"""Replay exact v2 face removal over the active Union and Empress replacements."""

import json
from collections import Counter
from pathlib import Path

import bpy
import numpy as np
import trimesh
from exclude_empress import DATA, SAVED, active_base, read, subtract_group
from export import digest
from frontages import MODEL, REPORT, detail

HOUSE = "way/96921758"
SITE = ("way/185004157", "way/185004149")
OUT = SAVED / "QuayBase"


def main(keys=None, clear=SITE, village=False):
    survey = keys is not None
    out = SAVED / "SurveyBase" if survey else OUT
    if village:
        out = SAVED / "SurveyVillageBase"
    source = Path("runs/v2/glb/CityForge")
    release = read(DATA / "manifest.json")
    trims = read(SAVED / "Frontages/manifest.json")
    union = read(SAVED / "UnionBase/manifest.json")
    empress = read(SAVED / "EmpressBase/manifest.json")
    if (
        digest(source / "report.json") != REPORT
        or digest(source / "model.glb") != MODEL
        or any(m["model"] != MODEL for m in (release, trims, union, empress))
        or empress["id"] != "way/31119372"
    ):
        raise ValueError("Mismatched source revision")
    if not survey:
        keys = [HOUSE, *SITE]
    report = read(source / "report.json")
    rows = {r["id"]: r for r in report["buildings"] + report["extension"]}
    if set(keys) & read(SAVED / "Urban/relief.json").keys():
        raise ValueError("Unexpected additive roof geometry")
    scene = trimesh.load_scene(source / "model.glb", process=False)
    panels = {
        k: scene.geometry["District_" + k].triangles
        for k in ("Glass", "Joinery", "Stonework")
    }
    shell, frame, keep = [], [], []
    counts = {}
    for key in keys:
        r = rows[key]
        previous = len(shell)
        for role, (start, end) in r["faces"].items():
            tri = scene.geometry[role].triangles[start:end, :, [0, 2, 1]].astype("f")
            tri[:, :, 1] *= -1
            (keep if role == "Foundations" and key not in clear else shell).append(
                tri * 100
            )
        counts[key] = {"shell": sum(map(len, shell[previous:])), "trim": 0}
        if key not in trims["buildings"]:
            continue
        pieces = list(detail(r, panels))
        if Counter(k for k, _ in pieces) != trims["buildings"][key]:
            raise ValueError(key)
        trim = np.concatenate([v for k, (v, c) in pieces]) * 100
        frame.append(trim)
        counts[key]["trim"] = len(trim)
    parents = {"EmpressBase": empress}
    if survey:
        parents["QuayBase"] = read(OUT / "manifest.json")
        if set(keys) & set(parents["QuayBase"]["removed"]):
            raise ValueError("Already replaced in Quay")
    if village:
        parents["SurveyBase"] = read(SAVED / "SurveyBase/manifest.json")
        if set(keys) & set(parents["SurveyBase"]["removed"]):
            raise ValueError("Already replaced in Survey")
    active = {
        name: {item["actor"]: item for item in src["files"]}
        for name, src in parents.items()
    }

    def current(inputs):
        for folder, item in inputs:
            k = item.get("replaces", Path(item["file"]).stem)
            for name, edits in active.items():
                replacement = edits.pop(k, None)
                if replacement is not None:
                    if replacement["source_sha256"] != item["sha256"]:
                        raise ValueError("Wrong parent " + k)
                    folder, item = SAVED / name, replacement
            yield folder, item

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    out.mkdir(exist_ok=True, parents=True)
    base = np.concatenate(keep)
    files = subtract_group(
        current(active_base(release, union)),
        np.concatenate(shell),
        base,
        out,
        out.name,
    )
    trim_inputs = ((SAVED / "Frontages", t) for t in trims["files"])
    files += subtract_group(
        current(trim_inputs), np.concatenate(frame), base[:0], out, out.name
    )
    if any(active.values()):
        raise ValueError("Unconsumed parent inputs")
    data = {
        "files": files,
        "removed": counts,
        "model": MODEL,
        "foundations_retained": len(base),
        "retained": sum(i["triangles"] for i in files),
    }
    (out / "manifest.json").write_text(json.dumps(data, indent=2))
    print(counts, len(files), data["retained"])


if __name__ == "__main__":
    main()
