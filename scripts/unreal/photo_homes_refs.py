"""Fetch the reviewed terrace thumbnails to an ignored local study directory.
Run with --discover for the *current* address candidates. Discovery never
changes the checked-in selection or carries forward a visual assessment.
"""

import argparse
import hashlib
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path("runs/photo-homes")
STUDY = Path("studies/ocean-village")
SOURCES = STUDY / "photo-homes.json"
ROOT = "https://www.rightmove.co.uk/house-prices/"
CDN = "https://media.rightmove.co.uk/dir/property-photo/"


def read(url, dest):
    if not dest.exists():
        with urllib.request.urlopen(url, timeout=12) as response:
            data = response.read()
        dest.write_bytes(data)
    return dest.read_bytes()


def discover():
    rows = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
        "buildings"
    ]
    ids = json.loads((STUDY / "marina-homes.json").read_bytes())
    homes = {r["address"]: r["id"] for r in rows if r["id"] in ids and r["address"]}
    candidates = {}
    for street in sorted({k.partition(" ")[2] for k in homes}):
        slug = street.lower().replace(" ", "-")
        for page in range(1, 12):
            index = ROOT + "so14/" + slug + ".html"
            name = slug
            if page > 1:
                index += f"?pageNumber={page}"
                name += f"-{page}"
            html = read(index, OUT / (name + ".html")).decode()
            for card in html.split('data-testid="propertyCard" href="')[1:]:
                title = re.search(r"<h2[^>]*>(.*?)</h2>", card)
                img = re.search(r'<img [^>]*?src="([^"]+)"', card)
                if not title or not img or not img[1].startswith(CDN):
                    continue
                key = title[1].split(", Southampton")[0].replace(", ", " ")
                if key in homes:
                    candidates[homes[key]] = {
                        "address": key,
                        "index": index,
                        "source": card.split('"')[0],
                        "image": img[1],
                    }
            pages = re.search(r'name="paginationDropdown">(.*?)</select>', html)
            if not pages or page >= pages[1].count("<option"):
                break
    return candidates


def download(item):
    ident, row = item
    path = OUT / ("house" + ident.split("/")[1] + ".jpg")
    if not row["image"].startswith(CDN):
        raise ValueError(ident)
    if "sha256" not in row:
        # Later sales can change the thumbnail for a given address. Keep
        # discovery separate so a fresh search cannot relabel an old photo.
        path = OUT / (hashlib.sha256(row["image"].encode()).hexdigest() + ".jpg")
    data = read(row["image"], path)
    digest = hashlib.sha256(data).hexdigest()
    if ("sha256" in row and row["sha256"] != digest) or not data.startswith(
        (b"\xff\xd8", b"\x89PNG", b"RIFF")
    ):
        raise ValueError(f"Review changed image for {ident}")
    row.update(path=path.as_posix(), sha256=digest)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--discover", action="store_true")
    OUT.mkdir(parents=True, exist_ok=True)
    discover_new = cli.parse_args().discover
    rows = discover() if discover_new else json.loads(SOURCES.read_bytes())
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(download, rows.items()))
    if discover_new:
        (OUT / "candidates.json").write_text(json.dumps(rows, indent=2, sort_keys=True))
    print(len(rows), "address images")


if __name__ == "__main__":
    main()
