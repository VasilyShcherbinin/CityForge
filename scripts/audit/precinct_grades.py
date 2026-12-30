"""Publish scoped photo reviews alongside the original city audit and precinct captures."""

import argparse
import csv
import json
import re
from collections import Counter
from html import escape
from pathlib import Path

import quality
from finish_review import digest, read
from portrait_review import require
from precinct_roofs import measure

ROOT = Path("runs/precinct")
PRIOR = Path("runs/quality/SurveyCentre10/audit.json")
PORTRAIT = Path("runs/portrait")
# Grade, observed features, remaining uncertainty and (camera, local reference,
# credit, source). Source images stay in the ignored local research directory.
CASES = {
    "C103": (
        "way/250756944",
        "P",
        "Above Bar entrance only. Three tensioned spans, the recessed central doors, Westquay sign, flanking shop fronts and advertising seat agree with the 2022 view.",
        "Other faces have individual treatments. Verify glazing curvature, signals, kerbs, service roofs and access to the upper walk separately.",
        [
            (
                "B01",
                "north/24.jpg",
                "JThomas, 2022",
                "https://www.geograph.org.uk/photo/7330988",
            ),
            (
                "B02",
                "north/34.jpg",
                "N Chadwick, 2022",
                "https://www.geograph.org.uk/photo/7680466",
            ),
            (
                "B04",
                "north/127.jpg",
                "N Chadwick, 2022",
                "https://www.geograph.org.uk/photo/7631583",
            ),
            (
                "B05",
                "north/111.jpg",
                "Stephen Craven, 2014",
                "https://www.geograph.org.uk/photo/4736352",
            ),
            (
                "B15",
                "north/126.jpg",
                "JThomas, 2022",
                "https://www.geograph.org.uk/photo/7331008",
            ),
        ],
    ),
    "C049": (
        "way/465660355",
        "P",
        "Watermark plaza elevation. The rising crease in the steel screen, deep cantilever, recessed glazed restaurants, continuous terrace and stairs agree.",
        "The tenant mix follows earlier references. Check the terrace ends, sparse outdoor seating and the transition to the original ground.",
        [
            (
                "B09",
                "south/119.jpg",
                "Jack Hobhouse / ACME",
                "https://www.archdaily.com/877000/watermark-westquay-acme",
            ),
            (
                "B08",
                "south/45.jpg",
                "Benedict Luxmoore / ACME",
                "https://www.archdaily.com/877000/watermark-westquay-acme",
            ),
            (
                "B06",
                "walk/N10.jpg",
                "Jack Hobhouse / Grant Associates",
                "https://grant-associates.uk.com/projects/watermark",
            ),
            (
                "B07",
                "walk/N12.jpg",
                "Jack Hobhouse / Grant Associates",
                "https://grant-associates.uk.com/projects/watermark",
            ),
        ],
    ),
    "C055": (
        "way/466122648",
        "P",
        "Harbour Parade crossing. Diagonal lattice, continuous glazing, thin supports, cross bracing and light strips align with the engineer's views.",
        "Glazing is faint. Trees obscure the landings. Access ends at closed doors.",
        [
            (
                "B11",
                "link/Southampton_-_geograph.org.uk_-_8073975.jpg",
                "Peter Trimming, 2025",
                "https://www.geograph.org.uk/photo/8073975",
            ),
            (
                "B12",
                "link/wwq2.jpg",
                "DDA Engineers",
                "https://dda-engineers.co.uk/project/watermark-westquay-footbridge",
            ),
            (
                "B22",
                "link/wwq3.jpg",
                "DDA Engineers",
                "https://dda-engineers.co.uk/project/watermark-westquay-footbridge",
            ),
        ],
    ),
    "C056": (
        "way/87354468",
        "B",
        "The signed stair, open parking decks, grilles and curving gallery are visible.",
        "The hotel obscures the older southern view. Confirm the stair proportions and lower deck openings from a contemporary reference.",
        [
            (
                "B13",
                "link/West_Quay_multi-storey_car_park_-_geograph.org.uk_-_1722031.jpg",
                "Rod Allday, 2010",
                "https://www.geograph.org.uk/photo/1722031",
            ),
            (
                "B12",
                "link/Harbour_Parade_Southampton_-_geograph.org.uk_-_1722226.jpg",
                "Rod Allday, 2010",
                "https://www.geograph.org.uk/photo/1722226",
            ),
        ],
    ),
    "C060": (
        "way/27050359",
        "P",
        "South face only. The pointed central passage, paired side openings, traceried windows, battlements and contrasting arch stones agree.",
        "Northern towers, stepped returns, heraldry, carving and paving joints remain approximate.",
        [
            (
                "B17",
                "bargate/Southampton-Bargate.jpg",
                "AlanFord, 2005",
                "https://commons.wikimedia.org/wiki/File:Southampton-Bargate.jpg",
            ),
            (
                "B19",
                "bargate/Southampton_-_Bargate_04.JPG",
                "Christophe.Finot, 2006",
                "https://commons.wikimedia.org/wiki/File:Southampton_-_Bargate_04.JPG",
            ),
            (
                "B18",
                "bargate/Bargate_2021.JPG",
                "Geni, 2021",
                "https://commons.wikimedia.org/wiki/File:Bargate_2021.JPG",
            ),
        ],
    ),
    "C213": (
        "way/396969423",
        "B",
        "Three poster bays, a recessed gallery entrance, City Eye lettering and a line of bollards now face the square.",
        "The upper mass and roof remain unresolved. The slit window, posters and side wall are estimates.",
        [
            (
                "B20",
                "gallery/1_3.jpg",
                "John Hansard Gallery",
                "https://jhg.art/about/",
            ),
            (
                "B21",
                "gallery/2_4.jpg",
                "CZWG",
                "https://czwg.com/projects/community-and-public-use/studio-144/",
            ),
        ],
    ),
    "C217": (
        "way/704358239",
        "B",
        "The MAST name, illuminated lettering, posters and doors read across Guildhall Place.",
        "The angled reveal is still planar. Check the upper setbacks and the theatre side wall.",
        [
            (
                "B21",
                "../centre/north/7570646.jpg",
                "David Martin, 2023",
                "https://www.geograph.org.uk/photo/7570646",
            ),
            (
                "B21",
                "gallery/2_14.jpg",
                "CZWG, earlier branding",
                "https://czwg.com/projects/community-and-public-use/studio-144/",
            ),
        ],
    ),
    "C176": (
        "way/251422067",
        "P",
        "Prudential in the Kanoo and Greggs period. Twin oriels, gables, paired lights and entrance arch agree.",
        "Saturated terracotta, simplified sculpture and mixed lease dates.",
        [
            (
                "B09",
                "../centre/highstreet/marco.jpg",
                "Marco Harris",
                "https://marcoharris.co.uk/property/above-bar-street-southampton/",
            ),
            (
                "B01",
                "../portrait/prudential/7145562.jpg",
                "Steve Daniels, 2022",
                "https://www.geograph.org.uk/photo/7145562",
            ),
        ],
    ),
    "C170": (
        "way/386398219",
        "P",
        "Park House west elevation. Banner, blue corner, brick end, tiled bays and two rows of five lights agree.",
        "Student sign simplified. Return and rear excluded.",
        [
            (
                "B02",
                "../centre/highstreet/park.jpg",
                "Savills, p. 16",
                "https://pdf.savills.com/documents/SeasidePortfolioPortsmouth%26Southampton.pdf#page=16",
            ),
            (
                "B10",
                "../portrait/park/pub.jpg",
                "Steve Pereira, 2019",
                "https://southamptonpubs.blogspot.com/2019/07/one-on-one-southampton.html?m=0",
            ),
        ],
    ),
    "C239": (
        "way/168802132",
        "P",
        "Cafe Parfait street face. Five sash axes, red lintels, central balcony, dark shop and right entry agree.",
        "Street lamp partly obscures a bay. Roof and rear unverified.",
        [
            (
                "B08",
                "../portrait/camra.jpg",
                "CAMRA",
                "https://camra.org.uk/pubs/cafe-parfait-southampton-188587",
            ),
            (
                "B04",
                "../centre/top/cafe.jpg",
                "John McGraw, 2007",
                "https://www.pubsgalore.co.uk/pubpictures/54772/",
            ),
        ],
    ),
    "C216": (
        "relation/3369797",
        "P",
        "Guildhall central portico only. Six Ionic shafts, five openings, three doors, boards, pediment and steps agree.",
        "Shallow shadows. Wing passages, belfry and separate tower IDs excluded.",
        [
            (
                "B06",
                "../portrait/guildhall/O2_Guildhall_-_geograph.org.uk_-_7330319.jpg",
                "JThomas, 2022",
                "https://www.geograph.org.uk/photo/7330319",
            ),
            (
                "B03",
                "../portrait/guildhall/Southampton_Guildhall_2017.jpg",
                "Graeme Wall, 2017",
                "https://commons.wikimedia.org/wiki/File:Southampton_Guildhall_2017.jpg",
            ),
        ],
    ),
    "C181": (
        "way/251422065",
        "B",
        "Slug and Lettuce. The shop and awnings can be identified.",
        "First-floor glazing should have four dark bays with pale piers. Tenant states differ.",
        [
            (
                "B09",
                "../portrait/slug.jpg",
                "Pete Horn, 2012",
                "https://camra.org.uk/pubs/slug-lettuce-southampton-188780",
            ),
            (
                "B01",
                "../centre/highstreet/marco.jpg",
                "Marco Harris",
                "https://marcoharris.co.uk/property/above-bar-street-southampton/",
            ),
        ],
    ),
}


def publish(level):
    require(re.fullmatch("SurveyPrecinct[A-Za-z0-9]+", level), level)
    data = read(PRIOR)
    index = {x["id"]: x for x in data["buildings"]}
    require(len(index) == 4978, "Wrong population")
    with Path("runs/centre/buildings.csv").open(
        encoding="utf-8-sig", newline=""
    ) as file:
        district = {x["camera"]: x for x in csv.DictReader(file)}
    require(len(district) == 246, "Centre population")
    verification = ROOT / level / "verified.json"
    runs = [read(verification), read(PORTRAIT / "SurveyPortrait02/verified.json")]
    require([v["level"] for v in runs] == [level, "SurveyPortrait02"], "Camera history")
    require(
        read(ROOT / level / "manifest.json")
        == read(quality.SAVED / "Precinct/manifest.json"),
        "Staging changed",
    )
    roofs = measure()
    (ROOT / "roofs.json").write_text(json.dumps(roofs, indent=2))
    data["version"] = level
    data["overlays"]["precinct"] = digest(verification)
    parts = [
        Path(__file__).with_name("precinct_photos.html").read_text(encoding="utf8")
    ]
    for key, (osm, grade, observed, limits, photos) in CASES.items():
        entry = district[key]
        row = index[osm]
        require(
            entry["id"] == osm
            and entry["evidence"] == "direct"
            and row["grade"] == "B",
            key,
        )
        portrait = key in {"C170", "C176", "C181", "C216", "C239"}
        verified = runs[int(portrait)]
        views = {v["name"]: v for v in verified["views"]}
        camera = photos[0][0]
        compare = "../portrait/index.html" if portrait else "index.html#" + camera
        name = escape(entry["name"] if key != "C181" else "Slug and Lettuce")
        label = "Photographically Matched" if grade == "P" else "Recognisable"
        parts.append(
            f'<section id="{key}"><header><strong>{key} &nbsp; {name}</strong><span>{label}</span></header><p>{escape(observed)} {escape(limits)}</p>'
        )
        for pose, filename, credit, url in photos:
            v = views[pose]
            image = ("../portrait/" if portrait else "") + v["after"]
            require(digest(ROOT / image) == v["after_hash"], image)
            photo = f'<a href="{escape(url)}">Open reference</a>'
            if (ROOT / filename).is_file():
                photo = f'<a href="{filename}"><img alt="Photograph by {escape(credit)}" src="{filename}" loading="lazy"></a>'
            parts.append(
                f'<div><figure><figcaption>Photograph &middot; <a href="{escape(url)}">{escape(credit)}</a></figcaption>{photo}</figure>'
                f'<figure><figcaption>Unreal &middot; {verified["level"]} &middot; {pose}</figcaption><a href="{image}"><img alt="{name} {pose}" src="{image}" loading="lazy"></a></figure></div>'
            )
        parts.append(
            f'<footer><a href="{compare}">Compare Unreal versions</a> &nbsp; <a href="../quality/{level}/index.html#{osm}">Building audit</a> &nbsp; <a href="#top">Back to top</a></footer></section>'
        )
        row["grade"] = grade
        row["reason"] = observed + " " + limits
        row["tags"] = sorted(
            set(row["tags"])
            | {
                "photoMatched" if grade == "P" else "photoPending",
                "photoRef",
                "precinct",
            }
        )
        row["reference"] = {
            "url": photos[0][3],
            "title": photos[0][2],
            "secondary": photos[1][3],
            "observed": observed,
            "unknown": limits,
            "scope": "direct",
        }
        row["comparison"] = "../../precinct/photos.html#" + key
        row["extras"].append(
            f"{verified['level']} public elevation review. See {key} for references and camera pairs."
        )
        if osm in roofs:
            roof = roofs[osm]
            row["precinctRoof"] = roof
            row["extras"].append(
                f"Precinct roof, median absolute error {roof['absolute']['median_abs_m']:.2f} m in ODN and {roof['median_abs_m']:.2f} m relative to terrain."
            )
            entry["roof"] = row["extras"][-1]
        entry.update(
            grade=grade,
            previous="B",
            source=photos[0][3],
            credit=photos[0][2],
            decision=observed,
            limitations=limits,
            before=("../portrait/" if portrait else "") + views[camera]["before"],
            after=("../portrait/" if portrait else "") + views[camera]["after"],
        )
    parts.append("</main>")
    (ROOT / "photos.html").write_text("\n".join(parts), encoding="utf8")
    for key, entry in district.items():
        if key not in CASES:
            for field in ("before", "after"):
                entry[field] = "../centre/" + entry[field]
        entry["photographic_review"] = "photos.html#" + key if key in CASES else ""
        require(entry["grade"] == index[entry["id"]]["grade"], key)
        for field in ("before", "after"):
            require((ROOT / entry[field]).exists(), entry[field])
    with (ROOT / "buildings.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(next(iter(district.values()))))
        writer.writeheader()
        writer.writerows(district.values())
    print("Centre", Counter(x["grade"] for x in district.values()))
    quality.write(data, Path("runs/quality") / level)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    publish(parser.parse_args().level)
