"""Check waterfront and western Old Town revisions against their reopened parent."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import citywide
import oldtown_gallery
import oldtown_review as ot
import quality
from quality import digest, read

OUT = Path("runs/oldport")
STUDY = Path("studies/old-port")
BASE = "SurveyOldTown05"
ROLLBACK = "way/183690159"


def settings(level):
    if re.fullmatch(r"SurveyCityPass[A-Za-z0-9]+", level):
        root = Path("runs/citypass")
        study = Path("studies/city-pass")
        count = len(evidence(study))
        return (
            "CityPass",
            root,
            study,
            "SurveyOldMatch06",
            "City review",
            "C",
            count,
            count + 5,
        )
    # The IDs share a single ordered register across all Old Town revisions.
    studies = {
        "OldPort": (OUT, STUDY, BASE, "Waterfront", "P", 22, 30),
        "OldWest": (
            Path("runs/oldwest"),
            Path("studies/old-west"),
            "SurveyOldPort03",
            "Western Old Town",
            "W",
            33,
            44,
        ),
        "OldMatch": (
            Path("runs/oldmatch"),
            Path("studies/old-match"),
            "SurveyOldCore03",
            "Old Town photo review",
            "M",
            200,
            211,
        ),
        "OldCore": (
            Path("runs/oldcore"),
            Path("studies/old-core"),
            "SurveyOldWest03",
            "Old Town core",
            "K",
            40,
            49,
        ),
    }
    for key, args in studies.items():
        if re.fullmatch(f"Survey{key}[A-Za-z0-9]+", level):
            return (key, *args)
    raise ValueError(level)


def verify_surfaces(parent, changes, retired, reopened):
    expected = dict(parent)
    for label, original in retired.items():
        if label in changes or label not in parent or expected.pop(label) != original:
            raise ValueError(("Unexpected retired mesh", label))
    if expected | changes != reopened:
        raise ValueError("Mesh or material")


def inventory(level):
    key, root, _, base, *_ = settings(level)
    west = key != "OldPort"
    folder = root / level
    parent = root / base
    retired = folder / "retired.json"
    verify_surfaces(
        read(parent / "surfaces.json"),
        read(folder / "expected.json"),
        read(retired) if key == "CityPass" and retired.exists() else {},
        read(folder / "surfaces.json"),
    )
    if read(parent / "sky.json") != read(folder / "sky.json"):
        raise ValueError("Sky")
    trees = read(parent / "trees.json")
    instances = read(parent / "instances.json")
    cut = read(folder / "site.json")["remove"]
    count = 0
    for k, t in cut.items():
        if "_bark_" in k:
            if cut[k.replace("_bark_", "_foliage_")] != t:
                raise ValueError(k)
            count += len(t)
        trees[k] = [r for r in trees[k] if r not in t]
        instances[k][0] -= len(t)
    actual = read(folder / "trees.json")
    planting = read(folder / "site.json").get("planting")
    if key == "CityPass" and planting is not None:
        sys.path.insert(0, str(Path("scripts/unreal").resolve()))
        from street_planting import MOVES, verify

        jobs = read(folder / "geometry.json")
        if planting != sorted({k for k, *_ in MOVES if k in jobs}):
            raise ValueError("Tree move coverage")
        verify(trees, actual, planting)
    elif actual.keys() != trees.keys() or any(
        sorted(actual[k]) != sorted(t) for k, t in trees.items()
    ):
        raise ValueError("Tree inventory")
    if count != (0 if west else 15) or instances != read(folder / "instances.json"):
        raise ValueError("Tree or instance inventory")
    content = ot.PROJECT / "Content/CityForge"
    if west:
        sys.path.insert(0, str(Path("scripts/unreal").resolve()))
        from oldtown_ground import update

        before = (content / base / "ground.bin").read_bytes()
        after = (content / level / "ground.bin").read_bytes()
        if key == "CityPass":
            from oldport_ground import city_ground

            before = city_ground(before, read(folder / "geometry.json"))
            if planting is not None:
                from street_planting import pits

                before = pits(before, planting)
        if update(before, read(folder / "site.json")["obstacles"]) != after:
            raise ValueError("Unexpected drive grid changes")
        return ot.packages(level, folder, ot.PROJECT / "Saved" / key), count
    if digest(content / level / "ground.bin") != digest(content / BASE / "ground.bin"):
        raise ValueError("Ground")
    return ot.packages(level, folder, ot.PROJECT / "Saved/OldPort"), count


def evidence(study=STUDY):
    data = {}
    for f in oldtown_gallery.study_files(study):
        if f.stem == "review":
            continue
        items = read(f)
        if data.keys() & items.keys():
            raise ValueError(f)
        data.update(items)
    return data


def validate_city(key, cam, decision, entry, fit, model, secondary=None, dated=None):
    """Only the documented post-survey terraces use a dated plan exception."""
    if (
        decision["grade"] not in {"B", "C"}
        or decision.get("camera") != cam
        or not decision["reason"].strip()
        or not entry["url"].startswith("https://")
        or not all(
            entry.get(f) for f in ("face", "era", "observed", "change", "unknown")
        )
    ):
        raise ValueError(("Incomplete review", key))
    if decision["grade"] == "C":
        return
    if decision.get("survey") == "dated":
        import city_change

        if not city_change.supports(key, dated, entry, model, fit, ot.sound):
            raise ValueError(("Unverified dated change", key))
        return
    if entry["scope"] == "direct" and ot.sound(fit):
        return
    if (
        entry["scope"] == "direct"
        and decision.get("survey") == "ea2024"
        and model["replaced"]
    ):
        import city_survey

        if city_survey.supports(fit, secondary, ot.sound):
            return
    if entry["scope"] == "plan" and model["builder"] == "city_quay":
        from woolston_rows import FILEY, HEXHAM

        if (
            key in {f"way/{n}" for n in HEXHAM + FILEY}
            and model["replaced"]
            and fit["coverage"] == 1
            and fit["hits"] >= 8
            and decision.get("exception") == "phase6"
            and entry.get("secondary")
            and "24265-development-brochure.pdf" in entry["url"]
        ):
            return
    raise ValueError(("Unresolved identity or roof", key))


def apply_address(row, entry, info):
    """Only relabel the published copy when the original audit address agrees."""
    fix = entry.get("address_correction")
    if not fix:
        return
    if (
        not row.get("address")
        or row["address"] != entry.get("audit_address")
        or not fix.get("address", "").strip()
        or not fix.get("source", "").startswith("https://")
    ):
        raise ValueError(("Unverified address correction", row["id"]))
    info["prior_address"] = row["address"]
    info["address_correction"] = fix
    row["address"] = fix["address"]


def publish(level):
    _, root, study, base, label, prefix, expected, minimum = settings(level)
    field = root.name
    folder = root / level
    pin = read(root / "baseline.json")
    audit = ot.QUALITY / base / "audit.json"
    if pin["level"] != base or digest(audit) != pin["audit_sha256"]:
        raise ValueError("Parent")
    data = read(audit)
    index = {r["id"]: r for r in data["buildings"]}
    if data["version"] != base or len(index) != 4978:
        raise ValueError(base)
    notes = evidence(study)
    decisions = read(study / "review.json")
    mesh = read(folder / "geometry.json")
    if field == "oldmatch":
        # Capture the entire pinned C cohort. Inherited references alone
        # cannot change the evidence, grade or modelling history of a site.
        if notes.keys() != mesh.keys():
            raise ValueError("Each rebuilt property needs independent documentation")
        keys = [k for k in pin["ids"] if index[k]["grade"] == "C"]
        if not mesh.keys() <= set(keys):
            raise ValueError("Outside approximate selection")
        pending = oldtown_gallery.pending_cases(study)
        if set(keys) - mesh.keys() != pending.keys():
            raise ValueError("Incomplete list of pending buildings")
        for key in keys:
            if key not in notes:
                e = index[key]["reference"]
                notes[key] = {
                    **e,
                    "scope": "unreviewed",
                    "unknown": pending[key]["need"],
                }
        for spec in read(root / "poses.json"):
            k = spec.get("id")
            if k in mesh and any(
                spec[f] != notes[k][f] for f in ("eye", "target", "fov")
            ):
                raise ValueError(("Evidence and capture disagree", k))
    else:
        keys = [key for key in pin["ids"] if key in notes]
    cams = {s["id"]: s["name"] for s in read(root / "poses.json") if s.get("id")}
    if (
        len(keys) != expected
        or set(keys) != notes.keys()
        or notes.keys() != cams.keys()
        or decisions.keys() != mesh.keys()
        or not mesh.keys() <= notes.keys()
    ):
        raise ValueError("Review scope")
    if field == "citypass":
        if (
            not notes
            or notes.keys() != mesh.keys()
            or any(index[k]["grade"] not in {"C", "D"} for k in keys)
        ):
            raise ValueError("Review changes protected buildings")
        for spec in read(root / "poses.json"):
            key = spec.get("id")
            if key and any(spec[f] != notes[key][f] for f in ("eye", "target", "fov")):
                raise ValueError(("Camera mismatch", key))
    secondary = dated = None
    if field == "citypass":
        import city_change
        import city_survey

        secondary = city_survey.samples()
        dated = city_change.samples()
    stats = ot.roofs(folder, root, secondary=secondary, dated=dated)
    files, count = inventory(level)
    views = ot.captures(level, root, base, minimum)
    report = {
        "level": level,
        "files": files,
        "views": views,
        "trees_removed": count,
        "survey": stats,
        "sources": {
            f.relative_to(study).as_posix(): digest(f)
            for f in (
                [
                    study / "active.txt",
                    study / "review.json",
                    city_survey.CSV,
                    city_change.GRID,
                    city_change.CLOUD,
                    *oldtown_gallery.study_files(study),
                ]
                if field == "citypass"
                else sorted(study.rglob("*.json"))
            )
        },
    }
    out = folder / "verified.json"
    for key in keys:
        row = index[key]
        if field == "oldmatch" and key not in mesh:
            # The CSV includes untouched cases, without modifying the audit.
            row = index[key] = dict(row)
        e = notes[key]
        cam = cams[key]
        width = 4 if field == "citypass" else 3
        if cam != f"{prefix}{pin['ids'].index(key) + 1:0{width}}":
            raise ValueError(cam)
        info = row[field] = {
            "camera": cam,
            "scope": e["scope"],
            "prior": row["grade"],
            "geometry": mesh.get(key),
            "survey": stats.get(key),
            "prior_reference": row.get("reference"),
            "prior_comparison": row.get("comparison"),
        }
        if field == "oldmatch" and key not in mesh:
            # Used by the comparison CSV only. Preserve the untouched audit row.
            continue
        row["comparison"] = f"../../{field}/index.html#" + key
        row["reference"] = {
            k: e.get(k, "")
            for k in ("title", "url", "secondary", "observed", "change", "unknown")
        }
        row["tags"] = sorted(set(row["tags"]) | {field, "reference", "comparison"})
        row["evidence"] = e["title"]
        if field == "citypass":
            apply_address(row, e, info)
        # OldPort removed a misidentified frontage. Later studies of this
        # same parcel have their own mesh and must pass the normal review.
        rollback = field == "oldport" and key == ROLLBACK
        if key in mesh or rollback:
            row["extras"] = [t for t in row["extras"] if not t.startswith("Old Town ")]
        if rollback:
            info["treatment"] = "Previous overlay removed"
            row["reason"] = e["change"]
        elif key in mesh:
            d = decisions[key]
            r = stats[key]["revised"]
            if field == "citypass":
                survey = stats[key].get("ea2024")
                history = stats[key].get("dated")
                validate_city(key, cam, d, e, r, mesh[key], survey, history)
                if history:
                    info["survey_used"] = d.get("survey", "original")
                    row["extras"].append(
                        f"20 September 2020 DSM differs from the original sample "
                        f"by at most {history['original_max_delta_m']} m."
                    )
                    for date, flight in [
                        *history["flights"].items(),
                        ("2024-05-07", history["ea2024"]),
                    ]:
                        fit = flight["fit"]
                        row["extras"].append(
                            f"EA {date} median absolute error {fit['median_abs_m']} m "
                            f"at {fit['hits']} of {fit['cells']} cells. "
                            f"{fit['over_3m']} exceed 3 m."
                        )
                if survey:
                    fit = survey["fit"]
                    row["extras"].append(
                        f"EA 7 May 2024, {survey['returns']} last returns. "
                        f"Roof median absolute error {fit['median_abs_m']} m "
                        f"at {fit['hits']} of {fit['cells']} occupied 0.5 m cells. "
                        f"{fit['over_3m']} exceed 3 m."
                    )
            elif (
                d["grade"] not in {"B", "C", "P"}
                or not e["url"]
                or not ot.sound(r)
                or d["grade"] in {"B", "P"}
                and e["scope"] != "direct"
            ):
                raise ValueError(key)
            if d["grade"] == "P" and not (e.get("eye") and e.get("secondary")):
                raise ValueError(key)
            if field in {"oldmatch", "citypass"}:
                if d["grade"] == "P" and (
                    not e["era"] or not e["face"] or e["url"] == e["secondary"]
                ):
                    raise ValueError(("Unverified photograph", key))
                row["extras"].append(f"{e['face']}, {e['era']}.")
            row.update(grade=d["grade"], reason=d["reason"])
            row["extras"].append(
                f"{label} roof median absolute error {r['median_abs_m']} m at {r['hits']} of {r['cells']} samples. {r['over_3m']} exceed 3 m."
            )
        row["extras"].append(f"{label} {cam}. " + e["unknown"])
        if field == "citypass" and row["grade"] != decisions[key]["grade"]:
            raise ValueError(("City decision missing from published audit", key))
    out.write_text(json.dumps(report, indent=1))
    data.update(version=level, defaultFilter="all")
    if field == "citypass":
        from citypass_views import ledger

        # The next baseline run regenerates the working camera list. Preserve
        # this level's checked poses alongside its capture hashes.
        (folder / "poses.json").write_bytes((root / "poses.json").read_bytes())
        ledger(pin, index, folder / "register.csv")
        data["cityPassGallery"] = "../../citypass/index.html"
    else:
        data["oldTownGallery"] = f"../../{field}/index.html"
    data["overlays"][field] = digest(out)
    ot.export_csv(
        folder / (study.name + ".csv"), keys, index, notes, mesh, stats, field, root
    )
    quality.write(data, ot.QUALITY / level)
    citywide.publish((ot.QUALITY / level).resolve())
    oldtown_gallery.write(level, root, study, base)
    for ids in [keys, pin["ids"], index]:
        print(len(ids), Counter(index[k]["grade"] for k in ids))


if __name__ == "__main__":
    publish(sys.argv[1])
