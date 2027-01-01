"""Compare the dated EA flights at sites where the composite shows an earlier use.

Environment Agency data under OGL v3.0. See studies/city-pass/survey.
Regenerate with uv run --frozen --with laspy --with lazrs --with rasterio
python scripts/audit/city_change.py --download
"""

import csv
import hashlib
import io
import zipfile

import city_survey as cs
import numpy as np
import roof_compare as rc

ROOT = "https://environment.data.gov.uk/tiles/collections/survey/lidar_tiles_dsm/"
FLIGHTS = {
    "2020-09-20": (
        "DSM_D0218134_20200920_20200920.tif",
        "74138d85cfadbb860d8cb394a53419a815bd0d2f22d0eca7d16aeaf949da554e",
    ),
    "2022-03-19": (
        "DSM_D0225170_20220319_20220319.tif",
        "da24c46751099393bd75a6129434b64cf29c8364ffd0fe227a554d73eb4568c4",
    ),
    "2022-03-04": (
        "DSM_D0223958_20220304_20220304.tif",
        "e9e1641222cf4098a77ad1b7dbea98163601f4d55715499bf5953166062999d1",
    ),
}
# Preserve both March flights where they cover every cell. Canal Walk is
# only partially present in the 19 March acquisition.
FIRST = "2020-09-20"
NINETEENTH = "2022-03-19"
FOURTH = "2022-03-04"
ELM_FLIGHTS = {
    FIRST: (
        "DSM_D0218130_20200920_20200920.tif",
        "f374f9c328e9d33c7d9450ce2a9d5843792187de3b39530d1140aed3d9f34b26",
    ),
    FOURTH: (
        "DSM_D0223952_20220304_20220304.tif",
        "f4b639e4ee97125547f061b5eb4e8f3e5ebe403fb16ddc29ce9c55cc5270341d",
    ),
}
ELM_PHOTOS = {
    "way/284716572": "7360ed145ad2f6446a4a293635fcfbd4e0c34b2766036aae8620540d3aaf9341",
    "way/284716570": "cce15b2083f1aa5d2bfc3a30f94999a3999ac824745024a8d0339f3723fa4c83",
}
SITES = {
    **{k: (FOURTH,) for k in ELM_PHOTOS},
    "way/1351664650": (FOURTH, NINETEENTH),
    "way/211762699": (NINETEENTH,),
    "way/185305613": (NINETEENTH,),
    "way/185305673": (NINETEENTH,),
    "way/1482370313": (FOURTH,),
}
GRID = cs.STUDY / "dated-dsm.csv"
CLOUD = cs.STUDY / "dated-cloud.csv"
GRID_SHA = "270b4a2b562ce2ea26ac8e122613d38a872dc8a6e0558c15ec62365890117f9e"
CLOUD_SHA = "ccc8a4f3216473bed0ffa1ccfd4223912329628c92d73066fffd070169125142"
HEADER = ["id", "date", "east_dm", "north_dm", "odn_mm"]
CASITA_PHOTOS = {
    "way/185305613": "53f311a2169d4d4100ab7096ec0d329b5c6cad33cfff1a773b39f973770dc5c4",
    "way/185305673": "4067eabcd39a8a1a4177c73ba1be27409b7e16eb3f6cdb50ad8366144f31a712",
}


def url(date):
    return ROOT + date[:4] + "/1/SU4010"


def fetch():
    import urllib.request

    cs.fetch()
    for date in FLIGHTS:
        path = cs.CACHE / (date[:4] + "dsm.zip")
        if not path.exists():
            with urllib.request.urlopen(url(date), timeout=120) as resp:
                path.with_suffix(".part").write_bytes(resp.read())
            path.with_suffix(".part").replace(path)


def extract():
    import rasterio as rio

    rc.verified(rc.SOURCE)
    outlines = rc.footprints(SITES, cs.ORIGIN)
    areas = {k: rc.inset(outlines[k])[0] for k in SITES}
    with np.load(rc.STUDY / rc.DTM) as a, np.load(rc.STUDY / rc.PROFILE) as b:
        samples = {
            k: rc.samples(o, b["heights"], a["cm"])[:2] for k, o in areas.items()
        }
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(HEADER)
    for date, (name, sha) in (*FLIGHTS.items(), *ELM_FLIGHTS.items()):
        path = cs.CACHE / (date[:4] + "dsm.zip")
        with zipfile.ZipFile(path) as z:
            data = z.read(name)
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(name)
        with rio.MemoryFile(data) as fp, fp.open() as ds:
            if ds.crs.to_epsg() != 27700 or ds.res != (1, 1):
                raise ValueError("Changed grid")
            band = ds.read(1, masked=True)
            for k, dates in SITES.items():
                if (k in ELM_PHOTOS) != (name == ELM_FLIGHTS.get(date, ("",))[0]):
                    continue
                if date not in (FIRST, *dates):
                    continue
                xy, _ = samples[k]
                i, j = rio.transform.rowcol(ds.transform, *(xy + cs.ORIGIN).T)
                if (
                    min(i) < 0
                    or min(j) < 0
                    or max(i) >= ds.height
                    or max(j) >= ds.width
                ):
                    raise ValueError("Flight does not cover this site")
                q = band[i, j]
                if q.count() != len(xy) or not np.allclose(
                    np.column_stack(ds.xy(i, j)), xy + cs.ORIGIN, rtol=0, atol=0.0001
                ):
                    raise ValueError("Incomplete or offset DSM")
                for (x, y), z in zip(xy, q, strict=True):
                    writer.writerow(
                        (k, date, round(x * 10), round(y * 10), round(float(z) * 1000))
                    )
    return text.getvalue().encode("ascii"), cs.extract(areas)


def samples():
    raw = GRID.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != GRID_SHA:
        raise ValueError("Dated DSM hash")
    rows = csv.reader(io.StringIO(raw.decode("ascii")))
    if next(rows) != HEADER:
        raise ValueError("Dated DSM columns")
    cloud = cs.samples(CLOUD, CLOUD_SHA)
    if set(cloud) != set(SITES):
        raise ValueError("Point survey extent")
    result = {
        k: {"cloud": cloud[k], "flights": {d: [] for d in (FIRST, *dates)}}
        for k, dates in SITES.items()
    }
    for k, date, x, y, z in rows:
        result[k]["flights"][date].append((int(x) / 10, int(y) / 10, int(z) / 1000))
    return result


def compare(site, xy, original, triangles, sample):
    recent = cs.compare(site, sample["cloud"], triangles, sample_sha=CLOUD_SHA)
    rays = rc.roof_hits(triangles, xy)
    record = {"flights": {}, "ea2024": recent, "sample_sha256": GRID_SHA}
    for date, rows in sample["flights"].items():
        a = np.array(rows)
        if not np.array_equal(a[:, :2], xy):
            raise ValueError("Date comparison positions")
        z = a[:, 2]
        if date == FIRST:
            record["original_max_delta_m"] = round(
                float(np.max(np.abs(z - original))), 5
            )
        else:
            record["flights"][date] = {
                "fit": rc.metrics(rays, z),
                "median_odn_m": round(float(np.median(z)), 3),
                "source": url(date),
            }
    record["composite_match"] = {
        "date": FIRST,
        "source": url(FIRST),
        "median_odn_m": round(float(np.median(original)), 3),
    }
    # Use the median of all building returns, including lower roof zones.
    survey = sample["cloud"]
    buildings = survey[survey[:, 3] == 6]
    if len(buildings):
        hits = rc.roof_hits(triangles, buildings[:, :2])
        record["roof_plateau_m"] = round(float(np.median(buildings[:, 2])), 3)
        record["model_plateau_m"] = round(float(np.median(hits)), 3)
    return record


def supports(key, record, entry, model, primary, sound):
    """Require evidence for each change, including dated upper-floor extensions."""
    if key not in {*CASITA_PHOTOS, *ELM_PHOTOS, "way/1482370313"} or not record:
        return False
    if not (
        entry["scope"] == "direct"
        and entry.get("image_url", "").startswith("https://")
        and model["replaced"]
        and primary["hits"] >= 8
        and primary["coverage"] == 1
        and record["sample_sha256"] == GRID_SHA
        and record["original_max_delta_m"] <= 0.011
        and record["composite_match"]["date"] == FIRST
        and set(record["flights"]) == set(SITES[key])
    ):
        return False
    recent = record["ea2024"]
    if not (
        recent["sample_sha256"] == CLOUD_SHA
        and recent["date"] == "2024-05-07"
        and recent["fit"]["cells"] >= 2 * recent["area_m2"]
        and sound(recent["fit"])
        and recent["building_returns"] >= recent["area_m2"] * 2
    ):
        return False
    if key in ELM_PHOTOS:
        # The 2020 and March 2022 flights measure the original three storeys.
        # Require independent evidence for the new fourth storey, not just a
        # planning proposal or a surface full of high vegetation returns.
        early = record["composite_match"]["median_odn_m"]
        march = record["flights"][FOURTH]["median_odn_m"]
        measured = record.get("roof_plateau_m", 0)
        return (
            model["builder"] == "city_elmfield"
            and entry.get("photo_sha256") == ELM_PHOTOS[key]
            and any(
                doc.get("reference") == "23/00357/MMA"
                and doc.get("previous") == "20/01413/FUL"
                and doc.get("url")
                == "https://www.southampton.gov.uk/moderngov/documents/s62124/panel%20elmfield.pdf"
                for doc in entry.get("planning", [])
            )
            and abs(march - early) < 0.2
            and 2.8 < measured - march < 3.3
            and abs(record.get("model_plateau_m", 0) - measured) < 0.25
            and recent["fit"]["coverage"] == 1
            and recent["fit"]["median_abs_m"] < 0.25
        )
    if key == "way/1482370313":
        # Canal House went up after the March 2022 DSM. A planning drawing
        # gives an independent top slab elevation in the same ODN frame.
        return (
            model["builder"] == "city_canalwalk"
            and entry.get("photo_sha256")
            == "66aee07a7d85bd1ecf3bf656382989226a9c22a9733ebb3bf869797cb8e4dcb9"
            and any(
                doc.get("doc_sha256")
                == "b3010d12a749aa2e68f2b8053bc70170d90f678f3cee6f74f4425fc801c535dd"
                for doc in entry.get("planning", [])
            )
            and abs(
                record["flights"][FOURTH]["median_odn_m"]
                - record["composite_match"]["median_odn_m"]
            )
            < 0.5
            and abs(record["roof_plateau_m"] - 20.190) < 0.25
            and abs(record["model_plateau_m"] - 20.190) < 0.25
        )
    dated = record["flights"][NINETEENTH]
    return (
        model["builder"] == "city_bawar"
        and entry.get("sha256") == CASITA_PHOTOS[key]
        and all(
            entry.get(f, "").startswith("https://")
            for f in ("plan", "verification", "status")
        )
        and bool(entry.get("survey_history"))
        and dated["median_odn_m"] - record["composite_match"]["median_odn_m"] > 3
        and sound(dated["fit"])
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.download:
        fetch()
    grid, cloud = extract()
    errors = []
    for content, pin, expected in [(grid, GRID, GRID_SHA), (cloud, CLOUD, CLOUD_SHA)]:
        target = cs.CACHE / pin.name
        target.write_bytes(content)
        print(target, len(content), hashlib.sha256(content).hexdigest())
        if (
            hashlib.sha256(content).hexdigest() != expected
            or not pin.exists()
            or pin.read_bytes().replace(b"\r\n", b"\n") != content
        ):
            errors.append(pin.name)
    if errors:
        raise SystemExit("Check pinned measurements: " + str(errors))
