"""Validate changed mesh assignments, captures and exact source revision."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image

OUT = Path("runs/finish")
PROJECT = Path("unreal/CityForge")
BASE = "SurveyVillage03"


def read(file):
    return json.loads(file.read_bytes())


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def check(level):
    if not re.fullmatch("SurveyFinish[A-Za-z0-9]+", level):
        raise ValueError(level)
    dest = OUT / level
    poses = read(OUT / "poses.json")
    old = read(OUT / BASE / "surfaces.json")
    changed = read(dest / "expected.json")
    new = read(dest / "surfaces.json")
    if read(dest / "detail/surfaces.json") != new:
        raise ValueError("Different shadow variant")
    if (
        len(changed) != 30
        or len(old) != 99
        or old.keys() != new.keys()
        or (old | changed) != new
        or any(old[k] == v for k, v in changed.items())
    ):
        raise ValueError("Assignment mismatch")
    if any(old[k][2] != v[2] for k, v in new.items()):
        raise ValueError("Unexpected triangle edit")
    fbxs = PROJECT / "Saved/Finish"
    windows = read(fbxs / "manifest.json")["files"]
    if len(windows) != 4:
        raise ValueError("Missing glazing")
    for w in windows:
        if (
            digest(fbxs / w["file"]) != w["sha256"]
            or old[w["actor"]][0] != w["replaces"]
            or new[w["actor"]][0] != Path(w["file"]).stem
        ):
            raise ValueError(w["actor"])
    assets = PROJECT / "Content/CityForge" / level
    files = []
    wanted = {"ground.bin", "L_" + level + ".umap"} | {
        "Materials/" + v[1].split(".")[-1] + ".uasset" for v in changed.values()
    }
    wanted.update("Meshes/" + Path(w["file"]).stem + ".uasset" for w in windows)
    maps = read(OUT / "maps/manifest.json")
    if maps["modules_sha256"] != digest(Path("demo/ocean-village/surfaces.json")):
        raise ValueError("Material module dimensions changed")
    for t in maps["files"]:
        if digest(OUT / "maps" / t["file"]) != t["sha256"]:
            raise ValueError(t["file"])
        wanted.add("Textures/" + Path(t["file"]).stem + ".uasset")
    if digest(assets / "ground.bin") != digest(assets.parent / BASE / "ground.bin"):
        raise ValueError("Different driving grid")
    for f in sorted(assets.rglob("*")):
        if f.is_file():
            files.append(
                {"name": f.relative_to(assets).as_posix(), "sha256": digest(f)}
            )
    if {f["name"] for f in files} != wanted:
        raise ValueError("Content mismatch")
    views = []
    for cam in poses:
        entry = {"name": cam["name"]}
        for phase, rev in [
            ("before", BASE),
            ("after", level),
            ("detail", level + "/detail"),
        ]:
            p = OUT / rev / (cam["name"] + ".png")
            with Image.open(p) as im:
                if (
                    im.size != tuple(cam["size"])
                    or im.convert("L").getextrema()[1] < 65
                ):
                    raise ValueError(p)
            entry[phase] = p.relative_to(OUT).as_posix()
            entry[phase + "_hash"] = digest(p)
        views.append(entry)
    if len(views) != 20:
        raise ValueError("Incomplete camera set")
    summary = {
        "level": level,
        "panels": sum(f["panels"] for f in windows),
        "files": files,
        "views": views,
    }
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(
        level,
        len(changed),
        "assignments",
        summary["panels"],
        "panels",
        len(files),
        "files",
        len(views),
        "camera pairs",
    )
    return summary


def publish(
    summary,
    out=OUT,
    profiles=None,
    cameras=("Canute", "Atlantic", "Admirals", "Aerial"),
):
    dest = out / summary["level"]
    runs = {}
    for label, path in profiles or [
        ("Original", OUT / BASE / "perf-repeat.json"),
        ("Materials", dest / "perf-street.json"),
        ("Detailed shadows", dest / "perf-detail.json"),
    ]:
        bench = read(path)
        if bench["poses_sha256"] != digest(out / "poses.json"):
            raise ValueError("Different viewpoints")
        reference = next(iter(runs.values()), bench)
        if (
            bench["level"] != path.parent.name
            or bench["hardware"] != reference["hardware"]
            or (label == "Districts" and bench["commands"] != reference["commands"])
            or set(bench["views"]) != set(cameras)
            or "r.Shadow.Virtual.Clipmap.FirstLevel "
            + ("9" if label == "Detailed shadows" else "13")
            not in bench["commands"]
        ):
            raise ValueError("Unexpected profile settings")
        for name, v in bench["views"].items():
            if v["frames"] != 180 or any(
                v[k] != reference["views"][name][k] for k in ("viewport_px", "fov")
            ):
                raise ValueError("Incompatible frame samples")
            if (
                v["frames_with_basepass"] < 160
                or digest(PROJECT / "Saved" / v["csv"]) != v["sha256"]
            ):
                raise ValueError("Check performance data")
        runs[label] = bench
    template = Path(__file__).with_name("finish_review.html").read_text(encoding="utf8")
    data = json.dumps({**summary, "bench": runs}, ensure_ascii=False, allow_nan=False)
    (out / "index.html").write_text(
        template.replace("__DATA__", data.replace("<", r"\u003c")), encoding="utf8"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("level")
    cli.add_argument("--check-only", action="store_true")
    args = cli.parse_args()
    report = check(args.level)
    if not args.check_only:
        publish(report)
