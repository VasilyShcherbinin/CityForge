"""Cache candidate photographs for private examination. Stop on throttling."""

import argparse
import hashlib
import json
import subprocess
import time
import urllib.parse
from collections import Counter
from pathlib import Path

from PIL import Image


def usable(path):
    if not path.is_file():
        return False
    try:
        with Image.open(path) as image:
            image.verify()
        return True
    except (OSError, ValueError, SyntaxError):
        return False


def url(title):
    name = title.replace(" ", "_")
    digest = hashlib.md5(name.encode()).hexdigest()
    file = urllib.parse.quote(name, safe="(),-")
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{digest[0]}/{digest[:2]}/{file}/500px-{file}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--limit", type=int, default=0)
    args = p.parse_args()
    photos = {
        a[0]: a[1]
        for a in json.loads(
            Path("studies/ocean-village/photos/commons.json").read_text()
        )
    }
    leads = json.loads((args.out / "candidates.json").read_text())
    counts = Counter()
    for rows in leads.values():
        for rank, item in enumerate(rows):
            counts[item["page"]] += (12 - rank) * {
                "name": 10,
                "street": 4,
                "sightline": 1,
            }[item["match"]]
    dest = args.out / "cache"
    dest.mkdir(exist_ok=True)
    for folder in [
        Path("runs/facades"),
        Path("runs/terminus"),
        *args.out.glob("[0-9][0-9]"),
    ]:
        for file in folder.glob("*.jpg"):
            if not file.stem.isdecimal() or int(file.stem) not in counts:
                continue
            out = dest / file.name
            if not out.exists() and usable(file):
                out.write_bytes(file.read_bytes())
    log = args.out / "fetch.jsonl"
    tried = set()
    if log.exists():
        tried = {
            x["page"]
            for x in map(json.loads, log.read_text().splitlines())
            if x["status"] in ["404", "410"]
        }
    attempts = 0
    for page, _ in counts.most_common():
        if attempts >= args.limit:
            break
        path = dest / f"{page}.jpg"
        if path.exists() or page in tried:
            continue
        tmp = path.with_suffix(".part")
        link = url(photos[page])
        resp = subprocess.run(
            [
                "curl",
                "-sSL",
                "-A",
                "CityForge-local/1.0 (https://github.com/VasilyShcherbinin/CityForge)",
                "--max-time",
                "25",
                "-o",
                str(tmp),
                "-w",
                "%{http_code}",
                link,
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        status = resp.stdout
        if status == "200" and usable(tmp):
            tmp.replace(path)
        with log.open("a") as stream:
            print(
                json.dumps(
                    {
                        "page": page,
                        "url": link,
                        "status": status,
                        "time": time.time(),
                        "saved": path.exists(),
                    }
                ),
                file=stream,
            )
        attempts += 1
        print(page, status, path.exists(), flush=True)
        if status in ("429", "403", "503", "451", "000"):
            break
        time.sleep(2)
    print("cache", len(list(dest.glob("*.jpg"))))


if __name__ == "__main__":
    main()
