"""Publish a Three.js-only quality overlay after the street comparisons are reviewed."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/audit"))
import quality

OUTPUT = ROOT / "runs/three/Centre01"
STUDY = ROOT / "studies/city-centre/three"
APP = ROOT / "demo/grove/centre"
LEVEL = "ThreeCentre01"


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def publish():
    pin = read(OUTPUT / "baseline.json")
    source = ROOT / "runs/quality/SurveyTower02/audit.json"
    if digest(source) != pin["audit_sha256"]:
        raise ValueError("Parent audit changed")
    city = read(source)
    rows = {r["id"]: r for r in city["buildings"]}
    decisions = read(STUDY / "review.json")
    ids = {d["id"] for d in decisions}
    if len(ids) != len(decisions) or not ids.issubset(pin["ids"]):
        raise ValueError("Duplicate or out-of-scope building")
    manifest = {}
    for stage in ["before", "after"]:
        folder = OUTPUT / stage
        manifest[stage] = {}
        for view in read(folder / "verified.json"):
            name = view["name"]
            sha = digest(folder / (name + ".jpg"))
            if view["sha256"] != sha:
                raise ValueError(f"Render changed: {name}")
            manifest[stage][name] = sha
    if len(manifest["before"]) != 2 * len(decisions) + 4:
        raise ValueError("Missing frontage decisions or context views")
    if set(manifest["before"]) != set(manifest["after"]):
        raise ValueError("Unpaired views")
    for d in decisions:
        key = d["key"]
        for view in (key, key + "-side"):
            if manifest["before"][view] == manifest["after"][view]:
                raise ValueError(f"Unchanged view: {view}")
        text = (APP / (key + ".js")).read_text(encoding="utf8")
        if hashlib.sha256(text.encode()).hexdigest() != d["model"]:
            raise ValueError(f"Review the changed street elevation: {key}")
        row = rows[d["id"]]
        if row["grade"] != "B" or d["grade"] not in ("P", "B"):
            raise ValueError(d["id"])
        record = STUDY / (key + ".md")
        if d["url"] not in record.read_text(encoding="utf8"):
            raise ValueError(f"Missing photographic citation for {key}")
        row["threeCentre"] = {
            "previous": row["grade"],
            "viewer": "../../three/Centre01/index.html#" + key,
            "study": digest(record),
            "model": digest(APP / (key + ".js")),
            "render": manifest["after"][key],
            "reference": row["reference"],
            "reason": row["reason"],
            "comparison": row["comparison"],
        }
        row["grade"] = d["grade"]
        row["reason"] = d["reason"] + " " + d["limits"]
        row["comparison"] = "../../three/Centre01/compare.html#" + key
        face = "east" if key in {"slug", "dao"} else "west"
        row["reference"] = {
            "title": d["label"] + f" · {face} elevation",
            "url": d["url"],
            "observed": d["reason"],
            "unknown": d["limits"],
        }
        row["extras"].append(
            "Three.js street elevation review. Roof metrics and warnings refer to the earlier geometry."
        )
        row["tags"] = sorted(
            set(row["tags"]) | {"threeCentre", "comparison", "reference"}
        )
    manifest["viewer"] = digest(OUTPUT / "index.html")
    manifest["decisions"] = digest(STUDY / "review.json")
    manifest["population"] = len(pin["ids"])
    manifest["reviewed"] = len(ids)
    manifest["matched"] = sum(rows[i]["grade"] == "P" for i in pin["ids"])
    manifest["unreviewed"] = [
        i for i in pin["ids"] if i not in ids and rows[i]["grade"] != "P"
    ]
    report = OUTPUT / "verified.json"
    report.write_text(json.dumps(manifest, indent=2))
    city["version"] = LEVEL
    city["overlays"]["threeCentre"] = digest(report)
    quality.write(city, ROOT / "runs/quality" / LEVEL)
    page = (APP / "compare.html").read_text(encoding="utf8")
    (OUTPUT / "compare.html").write_text(
        page.replace("__REVIEWS__", json.dumps(decisions).replace("<", r"\u003c")),
        encoding="utf8",
    )
    print(manifest["matched"], "matched of", len(pin["ids"]))


if __name__ == "__main__":
    publish()
