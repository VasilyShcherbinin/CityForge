"""Compare projected building profiles with reviewed photo skyline traces."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

if __package__:
    from .photo_pose import project, verify
    from .quality import digest
    from .roof_compare import SOURCE, baseline, verified
else:
    from photo_pose import project, verify
    from quality import digest
    from roof_compare import SOURCE, baseline, verified


def skyline(segments, width):
    """Minimum image y among all projected edges per pixel column."""
    values = np.full(width, np.inf)
    a, b = segments.transpose(1, 0, 2)
    u, v = (b - a).T
    start = np.ceil(np.minimum(a[:, 0], b[:, 0])).astype(int).clip(0, width)
    end = (np.floor(np.maximum(a[:, 0], b[:, 0])).astype(int) + 1).clip(0, width)
    for i in np.flatnonzero((end > start) & (np.abs(u) > 1e-6)):
        x = np.arange(start[i], end[i])
        values[x] = np.minimum(values[x], a[i, 1] + (x - a[i, 0]) * v[i] / u[i])
    return values


def compare_profile(trace, camera, models):
    w, _h = camera["size"]
    src = np.asarray(trace)
    reference = skyline(np.stack((src[:-1], src[1:]), axis=1), w)
    profiles = []
    for tri in models:
        pts = project(tri, camera["pose"], camera["size"])
        edges = np.stack((pts, np.roll(pts, -1, axis=1)), axis=2).reshape(-1, 2, 2)
        profiles.append(skyline(edges, w))
    mask = np.all(np.isfinite([reference, *profiles]), axis=0)
    if mask.sum() < 0.75 * np.isfinite(reference).sum() or not mask.any():
        raise ValueError("Too little shared image coverage")
    metrics = []
    for pred in profiles:
        error = np.abs(pred[mask] - reference[mask])
        metrics.append(
            {
                "median_px": round(float(np.median(error)), 2),
                "mean_px": round(float(error.mean()), 2),
                "p90_px": round(float(np.percentile(error, 90)), 2),
            }
        )
    return {
        "shared_columns": int(mask.sum()),
        "reference_columns": int(np.isfinite(reference).sum()),
        "before": metrics[0],
        "after": metrics[1],
        "profile": [
            [int(i), round(reference[i], 1), *[round(p[i], 1) for p in profiles]]
            for i in np.flatnonzero(mask)
        ],
    }


def build(spec_path, folder, mesh, level, previous="Drive", annotate=None):
    study = json.loads(spec_path.read_bytes())
    report = verified(SOURCE)
    (row,) = [
        r for r in report["buildings"] + report["extension"] if r["id"] == study["id"]
    ]
    roof = json.loads((folder / "roof.json").read_bytes())
    if roof["id"] != row["id"] or roof["revised_sha256"] != digest(mesh):
        raise ValueError("Run roof_compare.py on the same revision first")
    with np.load(mesh, allow_pickle=False) as source:
        models = [baseline(SOURCE / "model.glb", row), source["triangles"]]
    refs = {r["name"]: r for r in study["references"]}
    views = []
    for camera in json.loads((folder / "poses.json").read_bytes()):
        name = camera["name"]
        item = {"name": name, "size": camera["size"]}
        for stage, k in [(previous, "before"), (level, "after")]:
            path = folder / stage / (name + ".png")
            with Image.open(path) as im:
                w, h = camera["size"]
                if abs(im.width / im.height - w / h) > 0.002:
                    raise ValueError("Mismatched capture dimensions")
                im.verify()
            item[k] = path.relative_to(folder).as_posix()
            item[k + "_sha256"] = digest(path)
        if name in refs:
            ref = refs[name]
            verify(ref, folder, False)
            item.update(
                photo=Path(ref["url"]).name,
                credit=study["credit"],
                url=study["page"],
                camera_rmse=camera["rmse_px"],
            )
            if ref.get("skyline"):
                item["skyline"] = compare_profile(ref["skyline"], camera, models)
                print(
                    name, {k: v for k, v in item["skyline"].items() if k != "profile"}
                )
        if annotate:
            annotate(camera, item)
        views.append(item)
    result = {
        "name": study["name"],
        "id": row["id"],
        "views": views,
        "level": level,
        "metrics": roof["inset"]["paired"],
        "geometry": digest(mesh),
    }
    payload = json.dumps(result, ensure_ascii=False, allow_nan=False)
    (folder / "comparison.json").write_text(payload, encoding="utf8")
    template = Path(__file__).with_name("facade_compare.html")
    (folder / "index.html").write_text(
        template.read_text(encoding="utf8").replace(
            "__DATA__", payload.replace("<", r"\u003c")
        ),
        encoding="utf8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("mesh", type=Path)
    parser.add_argument("level")
    args = parser.parse_args()
    build(args.spec, args.folder, args.mesh, args.level)
