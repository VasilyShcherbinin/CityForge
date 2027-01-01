"""Rebuild selected elevations on SurveyOldCore03, retiring their exact live triangles."""

import json
from pathlib import Path

import export
import match_briton
import match_castle
import match_ferry
import match_forest
import match_heritage
import match_market
import match_north
import match_quay
import match_queens
import match_vault
import numpy as np
from oldmatch_views import selection
from oldport_export import assemble, prepare, read, retain
from photo_mirror import flat_normals
from precinct_export import new_meshes

OUT = Path("unreal/CityForge/Saved/OldMatch")
RUN = Path("runs/oldmatch")
BASE = Path("runs/oldcore/SurveyOldCore03")
HISTORY = {
    "OldPort": "SurveyOldPort03",
    "OldWest": "SurveyOldWest03",
    "OldCore": "SurveyOldCore03",
}
MODULES = (
    match_castle,
    match_market,
    match_north,
    match_heritage,
    match_briton,
    match_queens,
    match_forest,
    match_ferry,
    match_vault,
    match_quay,
)


def surface_uv(xyz, role):
    # The editor normally packs UVs in half precision after flipping V.
    # Tiny fittings can collapse near the end of a tile. Test that precise
    # conversion, then change only the integer repeat offset where possible.
    uv = export.texture_coordinates(xyz, role)

    def collapse(values, flip):
        ue = values.copy()
        if flip:
            ue[:, :, 1] = 1 - ue[:, :, 1]
        a, b, c = ue.astype("float16").astype("f").transpose(1, 0, 2)
        return (
            abs(
                (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1])
                - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
            )
            <= 1.0e-8
        )

    def lost(values):
        return collapse(values, False) | collapse(values, True)

    mask = lost(uv)
    if mask.any():
        tiles = uv[mask].copy()
        tiles -= np.rint(tiles[:, 0:1] - [0, 1])
        small = lost(tiles)
        # A non-integer offset affects only the phase of the tiny feature.
        tiles[small] -= tiles[small, 0:1]
        unresolved = lost(tiles)
        if unresolved.any():
            tiles[unresolved] *= 4
        if lost(tiles).any():
            raise ValueError(("Collapsed UV", role))
        print("Rebased", role, len(tiles), int(small.sum()))
        uv[mask] = tiles
    return uv


def export_study(modules, out, run, base, history, prefix, *, remove_details=False, revise_retained=None):
    keys = set().union(*(m.KEYS for m in modules))
    scene, rows = prepare(out)
    m, replace = assemble(modules, run=run, saved=out)
    replace = set(replace)
    previous = {}
    survey = out.parent / "Survey"
    previous[survey] = keys & read(survey / "index.json").keys()
    done = set()
    bodies = set(previous[survey])
    for study, level in history.items():
        folder = Path("runs") / study.lower() / level
        index = read(folder / "geometry.json")
        previous[folder] = keys & index.keys()
        if done & previous[folder]:
            raise ValueError("Ambiguous treatment history")
        done.update(previous[folder])
        bodies.update(k for k in previous[folder] if index[k]["replaced"])
    # The west office is still the OldTown05 body. Do not include the
    # whole Old Town study in history: many of its overlays were superseded.
    office = "way/184117635"
    if prefix == "SM_CP" and office in keys and office not in done:
        old = Path("runs/oldtown/SurveyOldTown05")
        row = read(old / "geometry.json")[office]
        if row != dict(builder="old_west", replaced=True, start=56973, end=58339):
            raise ValueError("Unexpected west office history")
        previous[old] = {office}
        done.add(office)
        bodies.add(office)
    if not bodies <= replace:
        raise ValueError("Cannot remove an earlier body to apply a facade")
    templates = read(base / "surfaces.json")
    for role, triangles in m.parts.items():
        if (
            triangles
            and "SM_CF_Centre_" + role not in templates
            and role not in ("lamp", "pane", "room", "jade")
        ):
            raise ValueError(("No material template", role))
    sources=[*history,"Survey","Station"]
    if remove_details:
        sources.extend(["Frontages","EmpressBase","QuayBase","SurveyVillageBase"])
    with flat_normals():
        files = list(
            retain(
                scene,
                [rows[k] for k in sorted(replace - bodies)],
                parent=base,
                saved=out,
                prefix=prefix,
                extra=[
                    ("Saved/" + s, "manifest") for s in sources
                ],
                retire=keys - done,
                previous=previous,remove_details=remove_details,
                revise_retained=revise_retained,
            )
        )
        files.extend(new_meshes(m, out, prefix, uv_builder=surface_uv))
    (out / "manifest.json").write_text(json.dumps(files, indent=1))


def main():
    keys = set().union(*(m.KEYS for m in MODULES))
    if not keys <= set(selection(read(RUN / "baseline.json")).values()):
        raise ValueError("Building outside selection")
    export_study(MODULES, OUT, RUN, BASE, HISTORY, "SM_OM")


if __name__ == "__main__":
    main()
