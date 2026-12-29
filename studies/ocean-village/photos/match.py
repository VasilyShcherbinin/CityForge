"""Shortlist possible Commons views by exact street/name text, proximity and sightline.

Run from the repo root with a report directory and optional geosearch response
directory. No candidate implies that the camera actually faces the subject.
"""

import argparse
import json
import re
from pathlib import Path

import numpy as np
import shapely as sh

ROOT = Path(__file__).parent


def words(s):
    return " " + re.sub("[^a-z0-9]+", " ", (s or "").lower()).strip() + " "


def rank(rows, photos):
    shapes = [
        sh.union_all([sh.Polygon(r).buffer(0) for r in item["outline"]])
        for item in rows
    ]
    buildings = sh.STRtree(shapes)
    # Invert the study's local survey._world transform.
    matrix = np.array(
        [[1.42185672735e-5, 1.17053605319e-7], [-7.44050293975e-8, 8.99197488830e-6]]
    )
    coordinates = np.asarray(
        [[lon + 1.390517876387, lat - 50.895440296631] for _, _, lat, lon in photos]
    )
    points = sh.points(coordinates @ np.linalg.inv(matrix).T)
    index = sh.STRtree(points)
    result = {}
    titles = [words(t) for _, t, _, _ in photos]
    for i, (r, plot) in enumerate(zip(rows, shapes, strict=True)):
        name = words(r["name"])
        street = words(r["street"])
        candidates = []
        for j in index.query(plot, predicate="dwithin", distance=135):
            title = titles[j]
            ident = len(name.strip()) >= 6 and name in title
            same = (
                not street.startswith(" unnamed")
                and len(street.strip()) >= 6
                and street in title
            )
            if not ident and not same:
                continue
            eye = points[j]
            d = eye.distance(plot)
            if d < 1 or (not ident and d > 55):
                continue
            target = sh.shortest_line(eye, plot)
            if any(k != i for k in buildings.query(target, predicate="intersects")):
                continue
            candidates.append((not ident, round(d), photos[j][0]))
        if candidates:
            result[r["id"]] = [
                {
                    "page": page,
                    "distance": d,
                    "match": "street" if street_only else "name",
                }
                for street_only, d, page in sorted(candidates)[:3]
            ]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--extract", type=Path)
    args = parser.parse_args()
    path = ROOT / "commons.json"
    if args.extract:
        pages = {}
        for f in [args.extract / "geo.json", *sorted(args.extract.glob("map??.json"))]:
            for p in json.loads(f.read_text())["query"]["geosearch"]:
                if p["title"].lower().endswith((".jpg", ".jpeg", ".png")):
                    pages[p["pageid"]] = [p["title"][5:], p["lat"], p["lon"]]
        path.write_text(
            json.dumps([[k, *v] for k, v in sorted(pages.items())], ensure_ascii=False)
            + "\n"
        )
    photos = json.loads(path.read_text())
    report = json.loads((args.directory / "report.json").read_text())
    rows = report["buildings"] + report["extension"]
    results = rank(rows, photos)
    (ROOT / "shortlist.json").write_text(
        json.dumps(results, sort_keys=True, indent=1) + "\n"
    )
    print(
        len(photos),
        "images",
        len(results),
        "shortlisted buildings",
        sum(v[0]["match"] == "name" for v in results.values()),
        "name matches",
    )


if __name__ == "__main__":
    main()
