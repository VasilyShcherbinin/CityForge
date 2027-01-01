"""Export a city-wide revision using only individually documented open IDs."""

from importlib import import_module
from pathlib import Path

from oldmatch_export import HISTORY, export_study
from oldport_export import read

RUN = Path("runs/citypass")
STUDY = Path("studies/city-pass")
OUT = Path("unreal/CityForge/Saved/CityPass")
BASE = Path("runs/oldmatch/SurveyOldMatch06")

if __name__ == "__main__":
    pin = read(RUN / "baseline.json")
    if pin["level"] != BASE.name:
        raise ValueError("Invalid parent")
    eligible = {r["id"] for r in pin["buildings"] if r["grade"] in {"C", "D"}}
    modules = []
    for f in (
        STUDY / (name + ".json") for name in (STUDY / "active.txt").read_text().split()
    ):
        if f.stem == "review":
            continue
        m = import_module("city_" + f.stem)
        if not m.KEYS == read(f).keys() <= eligible:
            raise ValueError(f)
        modules.append(m)
    if {k for m in modules for k in m.KEYS} != {
        c["id"] for c in read(RUN / "poses.json") if "id" in c
    }:
        raise ValueError("Missing or stale cameras")
    revise = None
    if "way/1237218979" in {k for m in modules for k in m.KEYS}:
        from horizon_apron import adjust_stone

        revise = adjust_stone
    export_study(
        modules,
        OUT,
        RUN,
        BASE,
        {**HISTORY, "OldMatch": BASE.name},
        "SM_CP",
        remove_details=True,
        revise_retained=revise,
    )

    import json
    from street_planting import MOVES

    site = read(OUT / "site.json")
    rows = read(OUT / "geometry.json")
    site["planting"] = sorted({key for key, *_ in MOVES if key in rows})
    (OUT / "site.json").write_text(json.dumps(site, indent=1))

    if revise is not None:
        from horizon_apron import append_surfaces

        append_surfaces(OUT, BASE)
