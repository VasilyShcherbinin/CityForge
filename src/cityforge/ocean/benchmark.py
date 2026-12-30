"""Evidence, model inspection and a revision-specific handoff for Ocean Village."""

import json
from collections import Counter
from hashlib import sha256

import numpy as np
import shapely as sh
import trimesh
from PIL import Image
from shapely.affinity import translate

from cityforge.compiler.artifacts import validate_glb

from .district import ROOT
from .proposals import propose

PHOTOS = ROOT / "photos"
CRITERIA = ("silhouette", "openings", "materials")
GRADES = {"match", "partial", "mismatch", "unseen"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def sources(ids, folder=PHOTOS):
    cameras = json.loads((folder / "cameras.json").read_text())
    result = {}
    for manifest in sorted(folder.glob("*/index.json")):
        for ref in json.loads(manifest.read_text()):
            key = ref["id"]
            file = manifest.parent / ref["file"]
            name = file.stem.replace("-", "_")
            if (
                key not in ids
                or key in result
                or file.parent != manifest.parent
                or not name.isidentifier()
            ):
                raise ValueError(f"Bad photo assignment {key}")
            if not (
                ref["url"].startswith("https://commons.wikimedia.org/wiki/File:")
                and ref["author"]
                and ref["title"]
                and ref["note"]
                and isinstance(ref["independent"], bool)
            ):
                raise ValueError(f"Missing photo attribution {key}")
            if (ref["license"], ref["license_url"]) not in {
                (
                    "CC BY-SA " + v,
                    "https://creativecommons.org/licenses/by-sa/" + v + "/",
                )
                for v in ("2.0", "3.0", "4.0")
            }:
                raise ValueError(f"Check photo licence {key}")
            with Image.open(file) as im:
                im.verify()
                w, h = im.size
            camera = cameras[name]
            if (
                abs(h / w - camera["aspect"]) > 0.001
                or not 5 <= camera["lens"] <= 300
                or np.linalg.norm(np.subtract(camera["eye"], camera["target"])) < 1
            ):
                raise ValueError(f"Check camera {name}")
            result[key] = {
                **ref,
                "camera": name,
                "file": file.relative_to(folder).as_posix(),
                "sha256": digest(file),
            }
    if set(cameras) != {r["camera"] for r in result.values()} or len(cameras) != len(
        result
    ):
        raise ValueError("Each photo must have one distinct camera")
    return result


def decisions(path, model_hash, ids):
    if not path:
        return {}
    raw = json.loads(path.read_text())
    if raw["glb_sha256"] != model_hash:
        raise ValueError("Review is for a different GLB")
    result = {}
    for item in raw["reviews"]:
        k = item["id"]
        if (
            k not in ids
            or k in result
            or item["status"] not in {"open", "fix", "ok", "unknown"}
        ):
            raise ValueError("Unknown or duplicate review")
        result[k] = {"status": item["status"], "notes": item.get("notes", "")}
    return result


def action(row, trial, assessment, decision):
    """Return priority, routing and a concrete follow-up. Never certify a façade."""
    if decision.get("status") == "fix":
        return (
            0,
            "Requested correction",
            decision.get("notes") or "Inspect flagged building",
        )
    if assessment and "mismatch" in (assessment[k] for k in CRITERIA):
        return 1, "Visual discrepancy", assessment["action"]
    if row["flags"]:
        return 2, "Evidence conflict", " · ".join(row["flags"])
    if trial["state"] == "review":
        return (
            3,
            "Roof proposal",
            "Check the candidate against a separate view before adopting it.",
        )
    if decision.get("status") == "unknown":
        return 3, "More evidence", "Obtain a second angle."
    if assessment:
        return 4, "Visual follow-up", assessment["action"]
    return 5, "No photo check", "Source a dated exterior view."


def evidence(row, photo):
    """Distinguish individual sources from street examples and use-based inference."""
    model = row["model"]
    if model == "Generic":
        return "Unresolved exterior"
    if (
        photo
        or model in {"Chambers study", "Venue study", "Former multiplex"}
        or row["id"]
        in {"way/53669904", "way/53669914", "way/218461028", "way/395874324"}
    ):
        return "Building photograph"
    if model in {
        "Channel study",
        "Sapphire and Cobalt",
        "Terrace study",
        "Quayside row",
        "Albert Road block",
    }:
        return "Area reference"
    return "Map and elevation"


def run(out, report, scene, review_path=None):
    rows = report["buildings"]
    ids = {r["id"] for r in rows}
    photos = sources(ids)
    inspection = json.loads((PHOTOS / "inspection.json").read_text())
    annotations = inspection["grades"]
    if (
        inspection["glb_sha256"] != report["glb_sha256"]
        or inspection["cameras_sha256"] != digest(PHOTOS / "cameras.json")
        or inspection["photos"] != {k: v["sha256"] for k, v in photos.items()}
    ):
        raise ValueError(
            "Reinspect the changed model, cameras or photos before grading"
        )
    if set(annotations) != set(photos):
        raise ValueError("Missing visual assessments")
    for a in annotations.values():
        if (
            any(a[k] not in GRADES for k in CRITERIA)
            or not a["action"]
            or not a["finding"]
        ):
            raise ValueError("Invalid visual assessment")
    decisions_by_id = decisions(review_path, report["glb_sha256"], ids)
    features = {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            f["properties"],
        )
        for f in json.loads((ROOT / "osm/ocean.geojson").read_text())["features"]
        if f["id"] in ids
    }
    dsm, dtm = [
        np.array(Image.open(ROOT / "elevation" / f)) for f in ("dsm.tif", "dtm.tif")
    ]
    raster = dsm - dtm
    alternatives = trimesh.Scene()
    queue = []
    revision = json.loads((ROOT / "batch.json").read_text())
    change = json.loads((PHOTOS / "rebuild.json").read_text())
    coverage = json.loads((PHOTOS / "coverage.json").read_text())
    if (
        coverage["revision"] != report["glb_sha256"]
        or coverage["previous"] != revision["previous"]
        or change["revision"] != coverage["revision"]
        or set(coverage["buildings"]) != ids
    ):
        raise ValueError("Rebuild history does not match this benchmark")
    for row in rows:
        k = row["id"]
        p, t = features[k]
        if k == "way/185004144":
            p = p.difference(features["way/217642288"][0])
        trial = propose(scene, row, p, t, raster)
        if "mesh" in trial:
            trial["groups"] = []
            for name, mesh in trial.pop("mesh").geometry.items():
                label = k.replace("/", "_") + "_" + name
                alternatives.add_geometry(mesh, node_name=label, geom_name=label)
                trial["groups"].append(label)
        decision = decisions_by_id.get(k, {})
        assessment = annotations.get(k)
        priority, route, next_check = action(row, trial, assessment, decision)
        queue.append(
            {
                "id": k,
                "name": row["name"] or row["address"] or row["street"],
                "priority": priority,
                "route": route,
                "next": next_check,
                "model": row["model"],
                "height": row["height"],
                "height_source": row["source"],
                "use": row["use"],
                "osm_version": t["osm_version"],
                "street": row["street"],
                "flags": row["flags"],
                "roof": row["fit"],
                "candidate": trial,
                "visual": assessment,
                "visual_evidence": (
                    "unseen"
                    if not assessment
                    else "independent single view"
                    if photos[k]["independent"]
                    else "reused modelling view"
                ),
                "photo": photos.get(k),
                "decision": decision,
                "previous": coverage["buildings"][k]["before"],
                "updated": coverage["buildings"][k]["updated"],
                "evidence": evidence(row, photos.get(k)),
                "second_view": change["buildings"].get(k, {}).get("check"),
            }
        )
    queue.sort(key=lambda a: (a["priority"], -a["roof"]["large"], a["id"]))
    candidate_hash = None
    if alternatives.geometry:
        file = out / "candidates.glb"
        alternatives.export(file)
        validate_glb(file)
        candidate_hash = digest(file)
    result = {
        "glb_sha256": report["glb_sha256"],
        "inputs": report["inputs"],
        "prior_glb_sha256": coverage["previous"],
        "inspection_sha256": digest(PHOTOS / "inspection.json"),
        "cameras_sha256": digest(PHOTOS / "cameras.json"),
        "candidates_sha256": candidate_hash,
        "routes": dict(Counter(r["route"] for r in queue)),
        "proposals": dict(Counter(r["candidate"]["state"] for r in queue)),
        "references": len(photos),
        "independent": sum(p["independent"] for p in photos.values()),
        "queue": queue,
    }
    (out / "benchmark.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    )
    if not review_path:
        summary = {
            "glb_sha256": result["glb_sha256"],
            "cameras_sha256": result["cameras_sha256"],
            "checks": {
                r["id"]: {
                    "route": r["route"],
                    "evidence": r["evidence"],
                    "updated": r["updated"],
                    "before": r["previous"]["median"],
                    "proposal": r["candidate"]["state"],
                    **(
                        {"photo": r["photo"], "visual": r["visual"]}
                        if r["photo"]
                        else {}
                    ),
                }
                for r in queue
            },
        }
        (out / "summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
        )
    print(result["routes"], result["proposals"])
    return result
