"""Freeze the 200 approximate Old Town buildings and inherit the latest camera per ID."""

import json
from pathlib import Path

from oldcore_views import SEQUENCE

OUT = Path("runs/oldmatch")
STUDY = Path("studies/old-match")
PARENT = "SurveyOldCore03"
EXTRA = {
    "Bugle": (114, [-1091.3, 363.8, 9.87], [-1082.8, 373.55, 12.3], 78),
    "Opposite": (128, [-1083.7, 381, 10.18], [-1094, 384.2, 13.41], 97),
    "Westgate": (116, [-1103, 362, 9.19], [-1122, 371, 13.49], 74),
    "Gate": (103, [-1113, 368, 8.51], [-1116, 359, 10.45], 87),
    "Chambers": (230, [-1055, 586, 17.5], [-1060, 600, 16.9], 86),
    "Bernard": (144, [-943, 416, 8.35], [-928, 405, 10.75], 83),
    "Ferry": (60, [-1104.5, 270, 8.16], [-1095, 285, 12.55], 74),
    "Shanghai": (272, [-948.6, 666, 11.4], [-966, 665.7, 17], 66),
    "Terminal": (16, [-1036.23, 94.85, 4.86], [-1028.9, 87.18, 6.48], 72),
    "Control": (None, [-928, 441.8, 8.68], [-954, 451.9, 15.55], 56),
    "Aerial": (None, [-1005, 321, 117], [-1044, 463, 7], 68),
}


def read(path):
    return json.loads(path.read_bytes())


def selection(pin):
    if pin["level"] != PARENT or pin["sequence_sha256"] != SEQUENCE:
        raise ValueError("Old Town parent changed")
    grades = {r["id"]: r["grade"] for r in pin["buildings"]}
    selected = {i: k for i, k in enumerate(pin["ids"], 1) if grades[k] == "C"}
    if len(selected) != 200:
        raise ValueError("Old Town selection changed")
    return selected


def poses():
    pin = read(OUT / "baseline.json")
    previous = {}
    for study in ("oldtown", "oldport", "oldwest", "oldcore"):
        previous.update(
            {v["id"]: v for v in read(OUT.parent / study / "poses.json") if v.get("id")}
        )
    for path in sorted(STUDY.glob("*.json")):
        if path.stem != "review":
            previous.update(read(path))
    for i, key in selection(pin).items():
        c = previous[key]
        yield {
            "name": f"M{i:03}",
            "id": key,
            "eye": c["eye"],
            "target": c["target"],
            "fov": c["fov"],
            "size": [1400, 1100],
            "occluded": c.get("occluded", False),
        }
    for name, (i, eye, target, fov) in EXTRA.items():
        yield {
            "name": name,
            "building": pin["ids"][i - 1] if i else None,
            "eye": eye,
            "target": target,
            "fov": fov,
            "size": [1600, 1000],
        }


if __name__ == "__main__":
    (OUT / "poses.json").write_text(json.dumps(list(poses()), indent=1))
