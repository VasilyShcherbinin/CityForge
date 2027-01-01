"""Publish an all-buildings copy of a district audit and a flat, linked register."""

import argparse
import csv
import json
import sys
from pathlib import Path
from urllib.parse import urljoin

import shapely as sh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
from area_views import AREAS, area

GRADES = {
    "P": "Photographically Matched",
    "A": "Photorealistic",
    "B": "Recognisable",
    "C": "Approximate",
    "D": "Suspect",
    "E": "Missing",
}


def record(row, url):
    ref = row.get("reference") or {}
    name = (row.get("parade") or {}).get("label") or row["name"]
    return {
        "District": AREAS[row["district"]],
        "Building ID": row["id"],
        "Building or premises": name,
        "Address": row["address"],
        "Nearest street": row["street"],
        "Use": row["use"],
        "Grade": row["grade"],
        "Assessment": GRADES[row["grade"]],
        "Reason": row["reason"],
        "Latitude": row["lat"],
        "Longitude": row["lon"],
        "Audit record": url + "#" + row["id"],
        "OSM": "https://www.openstreetmap.org/" + row["id"],
        "Reference": ref.get("url"),
        "Reference notes": ref.get("observed"),
        "Unresolved details": ref.get("unknown"),
        "Comparison": urljoin(url, row["comparison"]) if row["comparison"] else "",
        "Original v2 flags": " | ".join(row["flags"]),
        "Study notes": " | ".join(row["extras"]),
    }


def cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def publish(folder):
    data = json.loads((folder / "audit.json").read_bytes())
    rows = data["buildings"]
    if (
        not rows
        or data["version"] != folder.name
        or len({r["id"] for r in rows}) != len(rows)
    ):
        raise ValueError("Check the version and building IDs")
    # Reuse the published map in its original directory to preserve relative links.
    page = (folder / "index.html").read_text(encoding="utf8")
    head, marker, rest = page.partition('<script type="application/json" id="data">')
    payload, end, tail = rest.partition("</script>")
    if not end or json.loads(payload) != data:
        raise ValueError("Map and register differ")
    out = folder / "all-buildings.html"
    data["defaultFilter"] = "all"
    data["districts"] = AREAS
    for row in rows:
        shell, *holes = row["outline"]
        point = sh.Polygon(shell, holes).centroid
        row["district"] = area(point.x, point.y)
    records = [record(row, out.as_uri()) for row in rows]
    records.sort(
        key=lambda r: (
            r["District"],
            r["Nearest street"],
            r["Address"] or "",
            r["Building ID"],
        )
    )
    with out.with_suffix(".csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(records[0].keys())
        writer.writerows([cell(v) for v in r.values()] for r in records)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    controls = """
<script>
const districts = document.createElement("optgroup")
districts.label = "Geographic districts"
for (const [key, label] of Object.entries(city.districts)) {
  districts.append(new Option(label, "district-"+key))
}
$("filter").insertBefore(districts, $("filter").options[1])
$("filter").setAttribute("aria-label","Filter by district or evidence")
for(const row of rows){
  row.tags.push("district-"+row.district)
  row.search += " "+normal(city.districts[row.district])
}
const downloadAll = element("a","CSV","minor")
downloadAll.title = "Download all buildings as CSV"
downloadAll.setAttribute("aria-label", downloadAll.title)
downloadAll.href="all-buildings.csv"
downloadAll.download="Southampton-"+city.version+"-all-buildings.csv"
$("count").after(downloadAll)
</script>
"""
    out.write_text(
        head + marker + payload + end + tail.replace("</html>", controls + "</html>"),
        encoding="utf8",
    )
    print(out, len(records))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    args = parser.parse_args()
    publish((Path("runs/quality") / args.level).resolve())
