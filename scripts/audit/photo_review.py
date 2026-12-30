"""Reconcile the reopened map, inspection renders and explicit elevation judgements."""

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from photo_views import OUT, STUDY, key
from PIL import Image
from quality import read, write

BASE = "SurveyTide03"
FRONTS = False
BEFORE = BASE
UE = Path("unreal/CityForge")
MODEL = UE / "Saved/Photo"


def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def retained_digest(folder):
    # FBX export timestamps change. Bind reviews to the ordered mesh data.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
    try:
        from exclude_union import array
    finally:
        sys.path.pop(0)
    h = hashlib.sha256()
    for item in sorted(read(folder / "replaced.json"), key=lambda x: x["actor"]):
        h.update(item["actor"].encode())
        raw = (folder / item["file"]).read_bytes()
        for name in ("Vertices", "Normals", "Colors", "ColorIndex"):
            h.update(array(raw, name, indices=name.endswith("Index")))
        pos = 0
        for _ in range(4 if item["role"] == "glass" else 1):
            layer = raw.index(b"\x02UVd", pos)
            pos = raw.index(b"\x07UVIndexi", layer) + 9
            h.update(array(raw[layer:], "UV"))
            h.update(array(raw[layer:], "UVIndex", indices=True))
    return h.hexdigest()


def require(ok, what):
    if not ok:
        raise ValueError(what)


def relative(p):
    return Path(os.path.relpath(p, OUT)).as_posix()


def verify(level):
    before = Path("runs/photo") / BASE if FRONTS else OUT / BASE
    after = OUT / level
    content = UE / "Content/CityForge"
    assets = content / level
    require(
        digest(assets / "ground.bin") == digest(content / BASE / "ground.bin"),
        "Drive surface",
    )
    require(read(before / "sky.json") == read(after / "sky.json"), "Sky changed")
    stock = read(before / "surfaces.json")
    changes = read(after / "expected.json")
    new = read(after / "surfaces.json")
    require(stock | changes == new, "Saved material or triangle inventory")
    instances = read(before / "instances.json")
    for role in ("bark", "foliage"):
        instances[f"SM_CF_Tree3_{role}_0"][0] -= 3
    require(instances == read(after / "instances.json"), "Tree inventory")
    models = read(MODEL / "manifest.json")["files"]
    replacements = read(MODEL / "replaced.json")
    require(
        sum(x["removed"] for x in replacements) == (54982 if FRONTS else 184)
        and sum(x.get("mirrored", 0) for x in replacements) == (0 if FRONTS else 1162),
        "Stock edits",
    )
    require(
        len(models + replacements) == len(changes) == (19 if FRONTS else 17),
        "Photo manifest",
    )
    index = read(after / "index.json")
    require(
        index == read(MODEL / "index.json") and len(index) == (165 if FRONTS else 161),
        "Address index",
    )
    for rec in models + replacements:
        f = MODEL / rec["file"]
        name = rec.get("actor", f.stem)
        require(
            digest(f) == rec["sha256"]
            and changes[name][0] == f.stem
            and changes[name][2] == rec["triangles"],
            name,
        )
        if name in stock:
            require(
                stock[name]
                == [
                    rec["replaces"],
                    changes[name][1],
                    rec["triangles"] + rec["removed"],
                ],
                name,
            )
        else:
            spans = sorted(
                v for site in index.values() for v in site.get(rec["role"], [])
            )
            cursor = 0
            for start, count in spans:
                require(start == cursor and count > 0, name)
                cursor += count
            require(cursor == rec["triangles"], name)
    before = OUT / BEFORE
    views = {}
    for pose in read(OUT / "poses.json"):
        name = pose["name"]
        w, h = pose["size"]
        scale = 2 if w < 1000 else 1
        item = {"name": name, "size": [w * scale, h * scale]}
        for slot, folder in [("before", before), ("after", after)]:
            path = folder / (name + ".png")
            with Image.open(path) as im:
                require(list(im.size) == item["size"], path)
                im.verify()
            item[slot] = relative(path)
            item[slot + "Hash"] = digest(path)
        views[name] = item
    require(len(views) == 357, "Coverage")
    files = [
        {"name": f.relative_to(assets).as_posix(), "sha256": digest(f)}
        for f in sorted(assets.rglob("*"))
        if f.is_file()
    ]
    require(
        len(files) == len(changes) + 2 and (assets / f"L_{level}.umap").is_file(),
        "Level files",
    )
    return views, index, files


def evidence(items, shared=False):
    photos = {}

    def add(ident, path, cam, url, caption, sha=None):
        path = Path(path)
        if not path.exists() and not sha:
            return
        if sha:
            require(digest(path) == sha, path)
        with Image.open(path) as im:
            im.verify()
        photos.setdefault(ident, []).append(
            {
                "path": relative(path),
                "camera": cam,
                "source": url,
                "credit": caption,
                "sha256": digest(path),
            }
        )

    for ident, record in read(STUDY / "photos/results.json")["checks"].items():
        p = record.get("photo", {})
        if p.get("file"):
            add(
                ident,
                STUDY / "photos" / p["file"],
                p["camera"],
                p["url"],
                p["author"] + " · " + p["license"],
                p["sha256"],
            )
    for slug in ("harbour", "pilgrim"):
        spec = read(STUDY / (slug + "-poses.json"))
        for r in spec["references"]:
            add(
                spec["id"],
                Path("runs/quay") / Path(r["url"]).name,
                r["name"],
                r.get("page", r["url"]),
                r.get("author", r["url"].split("/")[2]),
                r["sha256"],
            )
    refs = read(STUDY / "photo-homes.json")
    for ident, p in refs.items():
        add(
            ident,
            p["path"],
            key(ident),
            p["source"],
            "Rightmove · " + p["address"] + " · " + p["view"],
            p["sha256"],
        )
    term = read(STUDY / "photo-terminus.json")
    for ident, p in term.items():
        if p["path"]:
            add(ident, p["path"], key(ident), p["url"], "Terminus study · see source")
    for number, file, cam in [
        (185004148, "con1.jpg", "Consulate"),
        (184359514, "WILTS_AND_DORSET_BANK.JPG", "Bank"),
        (
            184354994,
            "Canute_Hotel_on_Canute_Road_-_geograph.org.uk_-_1723003.jpg",
            "Castle",
        ),
        (185004145, "marsh.jpg", "Marsh"),
        *(
            (n, "b2959800_10.jpg", "BridgeTerrace")
            for n in (185004165, 185004158, 185004163, 185004150, 185004160)
        ),
    ]:
        ident = "way/" + str(number)
        add(
            ident,
            Path("runs/village") / file,
            cam,
            items[ident]["ref"]["url"],
            items[ident]["ref"]["title"],
        )
    for ident, p in read(STUDY / "photo-extras.json").items():
        if ident not in photos:
            source = items[ident]["ref"]
            add(
                ident,
                p["path"],
                key(ident),
                source["url"],
                source["title"],
                p["sha256"],
            )
    if shared:
        # Some listings show the garden. Prefer a clear street view of the
        # same plot in the adjoining listing for the street-facing camera.
        for target, source in read(STUDY / "fronts-shared.json").items():
            p = refs[source]
            require(
                target in items and target != source and p["view"] == "street", target
            )
            if target in photos:
                require(refs[target]["view"] == "garden", target)
                del photos[target]
            add(
                target,
                p["path"],
                key(target),
                p["source"],
                "Rightmove / shared street view from " + p["address"],
                p["sha256"],
            )
    return photos, refs, term


def main(level):
    global OUT, MODEL, FRONTS, BEFORE
    require(re.fullmatch("Survey(?:Photo|Fronts)[A-Za-z0-9]+", level), level)
    FRONTS = level.startswith("SurveyFronts")
    study = "fronts" if FRONTS else "photo"
    BEFORE = "SurveyPhoto05" if FRONTS else BASE
    MODEL = UE / "Saved" / study.capitalize()
    OUT = Path("runs") / study
    views, index, files = verify(level)
    rows = read(Path("runs/village/comparison.json"))["entries"]
    items = {r["id"]: r for r in rows if r["group"] != "Historic plot"}
    require(len(items) == 324 and set(index) <= items.keys(), "Footprints")
    photos, refs, term = evidence(items, FRONTS)
    review = read(STUDY / "photo-review.json")
    if FRONTS:
        review.update(read(STUDY / "fronts-review.json"))
    inputs = read(STUDY / f"{study}-inputs.json")
    current = {
        "additions": digest(MODEL / "geometry.npz"),
        "addressIndex": digest(MODEL / "index.json"),
        "cameras": digest(OUT / "poses.json"),
    }
    if FRONTS:
        current["retained"] = retained_digest(MODEL)
        current["shared"] = digest(STUDY / "fronts-shared.json")
    same_study = inputs == current
    previous = read(STUDY / "photo-terrace-review.json")
    city = read(Path("runs/quality/SurveyVillage03/audit.json"))
    city["version"] = level
    city["overlays"][study.capitalize() + "/index.json"] = digest(MODEL / "index.json")
    city["overlays"]["Photo/review.json"] = digest(STUDY / "photo-review.json")
    if FRONTS:
        city["overlays"]["Fronts/review.json"] = digest(STUDY / "fronts-review.json")
        city["overlays"]["Fronts/shared.json"] = digest(STUDY / "fronts-shared.json")
    lookup = {r["id"]: r for r in city["buildings"]}
    require(
        len(lookup) == 4978 and review.keys() <= items.keys(), "Unexpected review scope"
    )
    records = []
    for ident, item in items.items():
        row = lookup[ident]
        require(row["grade"] == "B" and key(ident) in views, ident)
        source = item["ref"] or {}
        evidence_list = photos.get(ident, [])
        note = review.get(ident, {})
        passed = same_study and note.get("match", False)
        if passed:
            require(
                note.get("observed")
                and note.get("limits")
                and any(
                    x["camera"] == note["camera"] and x["sha256"] == note["sha256"]
                    for x in evidence_list
                ),
                ident + " needs a reviewed reference",
            )
            evidence_list.sort(key=lambda x: x["camera"] != note["camera"])
        status = "P" if passed else "B"
        if not note:
            if ident in term:
                note = term[ident]
            elif ident in previous:
                note = previous[ident]
            elif ident in refs:
                note = refs[ident]
        memo = note.get("observed") or source.get("observed") or item["reason"]
        limits = (
            note.get("limits")
            or source.get("unknown")
            or "Verify the principal frontage against an address-specific photograph."
        )
        if not same_study:
            limits = "A model or camera input has changed. Recheck this view. " + limits
        record = {
            "id": ident,
            "name": item["name"],
            "street": row["street"],
            "grade": status,
            "camera": key(ident),
            "photos": evidence_list,
            "ref": source.get("url"),
            "title": source.get("title"),
            "changed": ident in index,
            "notes": memo,
            "limits": limits,
            "study": item["group"],
        }
        records.append(record)
        row["grade"] = status
        row["comparison"] = f"../../{study}/index.html#" + ident
        row["tags"] = sorted(
            set(row["tags"])
            | {"comparison", "photoMatched" if passed else "photoPending"}
            | ({"photoDetail"} if ident in index else set())
            | ({"photoRef"} if evidence_list else set())
        )
        row["reason"] = (
            "Reviewed elevation. " if passed else "Photographic review open. "
        ) + memo
        row["extras"].append(limits)
        if evidence_list:
            photo = evidence_list[0]
            row["reference"] = {
                "url": photo["source"],
                "title": photo["credit"],
                "observed": memo,
                "unknown": limits,
                "guided": True,
            }
    stats = {
        "matched": sum(x["grade"] == "P" for x in records),
        "revised": len(index),
        "referenced": len(photos),
        "buildings": len(items),
    }
    data = {"level": level, "stats": stats, "records": records, "views": views}
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False).replace(
        "<", r"\u003c"
    )
    template = Path(__file__).with_name("photo_review.html").read_text(encoding="utf8")
    if FRONTS:
        template = template.replace("SurveyTide03", BEFORE).replace("PASS 4", "PASS 4B")
    (OUT / "index.html").write_text(
        template.replace("__DATA__", payload), encoding="utf8"
    )
    (OUT / "comparison.json").write_text(payload, encoding="utf8")
    write(city, Path("runs/quality") / level)
    (OUT / level / "verified.json").write_text(
        json.dumps(
            {
                "level": level,
                "files": files,
                "stats": stats,
                "views": list(views.values()),
            },
            indent=2,
        )
    )
    print(stats)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("level")
    main(p.parse_args().level)
