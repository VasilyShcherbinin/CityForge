"""Rank public exterior leads for inspection. Proximity never proves identity."""

import argparse
import json
import re
from pathlib import Path

import numpy as np
import shapely as sh


def clean(title):
    return " " + re.sub("[^a-z0-9]+", " ", (title or "").lower()).strip() + " "


def rank(rows, photos):
    # Inverse survey._world, metres east and north of the local origin.
    matrix = np.array(
        [[1.42185672735e-5, 1.17053605319e-7], [-7.44050293975e-8, 8.99197488830e-6]]
    )
    locations = np.array(
        [[lon + 1.390517876387, lat - 50.895440296631] for _, _, lat, lon in photos]
    )
    eyes = sh.points(locations @ np.linalg.inv(matrix).T)
    titles = [clean(a[1]) for a in photos]
    plots = [
        sh.union_all([sh.Polygon(r).buffer(0) for r in row["outline"]]) for row in rows
    ]
    index = sh.STRtree(plots)
    cameras = sh.STRtree(eyes)
    for i, (row, p) in enumerate(zip(rows, plots, strict=True)):
        name = clean(row.get("name"))
        street = clean(row.get("street"))
        leads = []
        for j in cameras.query(p, predicate="dwithin", distance=150):
            title = titles[j]
            if re.search(
                r" (interior|indoors|organ pipes|stained glass|exhibit|ceiling|interiors|headstone|grave|floor plan|bus ticket) ",
                title,
            ):
                continue
            named = len(name.strip()) >= 5 and name in title
            same = (
                len(street.strip()) >= 6
                and not street.startswith(" unnamed")
                and street in title
            )
            eye = eyes[j]
            d = p.distance(eye)
            if d < 1 or d > (150 if named else 85 if same else 55):
                continue
            line = sh.shortest_line(eye, p)
            if any(k != i for k in index.query(line, predicate="intersects")):
                continue
            leads.append((0 if named else 1 if same else 2, round(d, 1), photos[j][0]))
        yield (
            row["id"],
            [
                {"page": pid, "metres": d, "match": ["name", "street", "sightline"][n]}
                for n, d, pid in sorted(leads)[:12]
            ],
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text())
    rows = sorted(
        report["buildings"] + report["extension"], key=lambda x: x["target"][0]
    )
    photos = json.loads(Path("studies/ocean-village/photos/commons.json").read_text())
    result = dict(rank(rows, photos))
    assert len(rows) == len(result)
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out / "candidates.json").write_text(json.dumps(result))
    for i in range(10):
        group = rows[i * len(rows) // 10 : (i + 1) * len(rows) // 10]
        dest = args.out / f"{i + 1:02}"
        dest.mkdir(exist_ok=True)
        (dest / "rows.json").write_text(json.dumps(group))
        (dest / "leads.json").write_text(
            json.dumps({b["id"]: result[b["id"]] for b in group})
        )
    print(
        len(rows),
        sum(bool(f) for f in result.values()),
        sum(len(f) >= 5 for f in result.values()),
        len({l["page"] for f in result.values() for l in f}),
    )


if __name__ == "__main__":
    main()
