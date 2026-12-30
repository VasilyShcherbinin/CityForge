"""Build a local review register, deduplicating within each map ID."""

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scipy.fft import dctn

PHOTOS = Path("studies/ocean-village/photos")


def read(file):
    return json.loads(file.read_text())


def previous():
    for side in ("east", "west", "south"):
        for r in read(PHOTOS / side / "index.json"):
            yield r["id"], PHOTOS / side / r["file"], r["url"], r["note"]
    for key, c in read(PHOTOS / "city/checks.json").items():
        data = read(PHOTOS / c["source"])[key]
        if c.get("reference"):
            path = PHOTOS / c["reference"]["file"]
        else:
            match = re.search(r"curid=(\d+)", data["url"])
            if not match:
                continue
            path = Path("runs/facades") / (match[1] + ".jpg")
        if path.exists():
            yield key, path, data["url"], data["observed"] + " " + data["change"]


def inspect(path):
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        mat = np.asarray(im.convert("L").resize((32, 32)))
        coeff = dctn(mat, norm="ortho")[:8, :8].flatten()[1:]
        fingerprint = int.from_bytes(
            np.packbits(coeff > np.median(coeff)).tobytes(), "big"
        )
        return hashlib.sha256(im.tobytes()).hexdigest(), fingerprint


def assemble(out, report=None):
    catalogue = {page: title for page, title, *_ in read(PHOTOS / "commons.json")}
    candidates = read(out / "candidates.json")
    data = {}
    for i in range(1, 11):
        folder = out / f"{i:02}"
        risks = read(folder / "risks.json") if (folder / "risks.json").exists() else {}
        for b in read(folder / "rows.json"):
            key = b["id"]
            if key in data:
                raise ValueError(key)
            data[key] = {
                k: b.get(k)
                for k in (
                    "id",
                    "name",
                    "street",
                    "address",
                    "model",
                    "fit",
                    "target",
                    "flags",
                )
            }
            data[key].update(
                sector=i,
                risks=risks.get(key),
                photos=[],
                candidates=[
                    dict(a, title=catalogue[a["page"]]) for a in candidates[key]
                ],
            )
    if data.keys() != candidates.keys():
        raise ValueError("Missing IDs")
    thumbs = out / "thumbs"
    thumbs.mkdir(exist_ok=True)
    omissions = []

    def add(key, path, url, note, source):
        if not path.is_file():
            raise FileNotFoundError(path)
        if not url.startswith(("https://", "http://")):
            raise ValueError(url)
        sha, ph = inspect(path)
        row = data[key]
        for old in row["photos"]:
            if (
                old["pixel_hash"] == sha
                or (int(old["phash"], 16) ^ ph).bit_count() <= 5
            ):
                omissions.append([key, str(path), old["file"]])
                return
        thumb = thumbs / (sha + ".jpg")
        if not thumb.exists():
            with Image.open(path) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((480, 360))
                im.save(thumb, quality=88)
        row["photos"].append(
            {
                "file": str(path),
                "url": url,
                "note": note,
                "source": source,
                "pixel_hash": sha,
                "phash": hex(ph),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )

    for file in sorted(out.glob("*/verified.json")):
        for item in read(file):
            path = file.parent / item["file"]
            if not path.exists():
                path = Path(item["file"])
            add(item["id"], path, item["url"], item["note"], file.parent.name)
    for key, path, url, note in previous():
        if key in data:
            add(key, path, url, note, "prior")
    ground = read(out / "ground.json")
    special = {
        "way/396969423": "../../demo/ocean-village/postcheck/hansard.jpg",
        "way/184120201": "02/model/front.jpg",
        "way/1314700029": "01/wyndham.jpg",
        "way/760026636": "08/model/church.jpg",
        "way/760501791": "08/m2/beestons.jpg",
    }
    for key, r in data.items():
        r["terrain"] = ground[key]
        number = key.split("/")[-1]
        for file in [
            special.get(key, "-"),
            f"07/model/site{number}.jpg",
            f"09/model/site{number}.jpg",
            f"10/model/m{number}.jpg",
            "models/" + key.replace("/", "_") + ".jpg",
        ]:
            if (out / file).is_file():
                with Image.open(out / file) as image:
                    if np.std(np.asarray(image.convert("L"))) < 5:
                        continue
                r["preview"] = file
                break
    if report:
        from road_views import streets, views

        source = read(report)
        current = {b["id"]: b for b in source["buildings"] + source["extension"]}
        if current.keys() != data.keys():
            raise ValueError("Report and register IDs differ")
        roads = streets()
        gallery = Path("demo/ocean-village/repairs")
        previews = {key: pose for pose, key in read(gallery / "targets.json").items()}
        for key, row in data.items():
            b = current[key]
            row.update(
                model=b["model"],
                fit=b.get("fit"),
                target=b["target"],
                lift=b.get("street_lift", 0),
                views=views(b, roads),
            )
            if key in previews:
                row["preview"] = f"../../{gallery}/after/{previews[key]}.jpg"
                row["revised"] = True
            elif row["lift"]:
                row.pop("preview", None)
    rows = list(data.values())
    counts = Counter(len(r["photos"]) for r in rows)
    print(
        "screened",
        sum(r["risks"] is not None for r in rows),
        "photos",
        sum(k * v for k, v in counts.items()),
        "unique",
        len({f["pixel_hash"] for r in rows for f in r["photos"]}),
        "counts",
        counts,
        "at least five",
        sum(len(r["photos"]) >= 5 for r in rows),
        "outstanding",
        sum(max(0, 5 - len(r["photos"])) for r in rows),
    )
    (out / "register.json").write_text(json.dumps(rows, ensure_ascii=False))
    (out / "duplicates.json").write_text(json.dumps(omissions, indent=2))
    with (out / "coverage.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "osm_id",
                "sector",
                "name",
                "address",
                "street",
                "model",
                "checked_photos",
                "still_needed",
                "candidate_leads",
                "nearest_edge_terrain_minus_base_m",
                "initial_risk_flags",
                "shopfront_lift_m",
            ]
        )
        for r in rows:
            n = len(r["photos"])
            writer.writerow(
                [
                    r["id"],
                    r["sector"],
                    r["name"],
                    r["address"],
                    r["street"],
                    r["model"],
                    n,
                    max(0, 5 - n),
                    len(r["candidates"]),
                    r["terrain"]["street"],
                    json.dumps(r["risks"], ensure_ascii=False),
                    r.get("lift", ""),
                ]
            )
    template = Path(__file__).with_name("review.html")
    if template.exists():
        (out / "index.html").write_text(
            template.read_text().replace(
                "/*RECORDS*/",
                json.dumps(rows, ensure_ascii=False).replace("<", "\\u003c"),
            )
        )


if __name__ == "__main__":
    assemble(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
