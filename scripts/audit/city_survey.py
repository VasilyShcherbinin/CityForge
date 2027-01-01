"""Independent checks of sparse city roofs against the EA flight on 7 May 2024.

Contains Environment Agency information © Environment Agency copyright and/or
database right 2019. All rights reserved. Open Government Licence v3.0.
See studies/city-pass/survey/README.md for provenance and regeneration.
"""

import csv
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import roof_compare as rc
import shapely as sh

URL = "https://environment.data.gov.uk/tiles/collections/survey/lidar_point_cloud/2024/NaN/SU4010"
CACHE = Path("runs/citypass/references/ea-survey")
STUDY = Path("studies/city-pass/survey")
CSV = STUDY / "ea2024.csv"
ORIGIN = (442960, 110840)
TILES = {
    "SU4010": "cb5bdaf00c5dfd34f0e0f5480598de00dc82f94b37d240b5a2cfdea2886428fc",
    "SU4012": "a9c2f2ee59e4bb46f2d8bb783e94ebf7764b17c4bc52ab6792fdb1138ca7d98a",
    "SU4210": "db065830aaf5f02dbcfb41e4718bceaab8827e4beaf14756c41f30496ac8b835",
    "SU4212": "f6d6cb19460959479feb2d8feba9124a8824bff42293159fba48f30b1c2fdca3",
    "SU4410": "85f8f6d0ddfe194774da464168a5289936d2d6f63762821b7eaa334b3e6126a9",
    "SU4412": "1cc241d075e92a466920c7b18e15df1c9c440cd6e4358fbbc5f8dedc2cf0583d",
}
HEADER = ["id", "east_mm", "north_mm", "odn_mm", "classification"]
SHA = "e7638c1b614f7f495ce661f61d4982f535d2601a8fa1ac6f3b082e766d2fc697"


def fetch():
    import shutil
    import urllib.request
    import zipfile

    CACHE.mkdir(exist_ok=True, parents=True)
    target = CACHE / "SU4010_2024.zip"
    if not target.exists():
        temp = target.with_suffix(".download")
        with (
            urllib.request.urlopen(URL, timeout=180) as response,
            temp.open("wb") as dst,
        ):
            shutil.copyfileobj(response, dst)
        with zipfile.ZipFile(temp) as archive:
            if not all(filename(t) in archive.namelist() for t in TILES):
                raise ValueError("Unexpected EA archive")
        temp.replace(target)
    with zipfile.ZipFile(target) as archive:
        for tile, sha in TILES.items():
            f = CACHE / filename(tile)
            if not f.exists():
                with (
                    archive.open(f.name) as src,
                    f.with_suffix(".part").open("wb") as dst,
                ):
                    shutil.copyfileobj(src, dst)
                if rc.digest(f.with_suffix(".part")) != sha:
                    raise ValueError(tile)
                f.with_suffix(".part").replace(f)


def filename(tile):
    return f"{tile}_P_13093_20240507_20240507.laz"


def sparse_sites():
    pin = json.loads(Path("runs/citypass/baseline.json").read_bytes())
    keys = {r["id"] for r in pin["buildings"] if r["grade"] in {"C", "D"}}
    rc.verified(rc.SOURCE)
    outlines = rc.footprints(keys, ORIGIN)
    sites = {}
    with np.load(rc.STUDY / rc.DTM) as a, np.load(rc.STUDY / rc.PROFILE) as b:
        dtm, h = a["cm"], b["heights"]
    for key in sorted(keys):
        site, _ = rc.inset(outlines[key])
        xy, _, _ = rc.samples(site, h, dtm)
        if 0 < len(xy) < 8:
            sites[key] = site
    return sites


def extract(sites=None):
    """Select by the pinned survey mask alone, before looking at mesh or photos."""
    import laspy

    if sites is None:
        sites = sparse_sites()
    points = []
    for tile, sha in TILES.items():
        path = CACHE / filename(tile)
        if rc.digest(path) != sha:
            raise ValueError(f"Different point cloud: {path}")
        with laspy.open(path) as stream:
            h = stream.header
            region = sh.box(*(h.mins[:2] - ORIGIN), *(h.maxs[:2] - ORIGIN))
            selected = {k: site for k, site in sites.items() if site.intersects(region)}
            if not selected:
                continue
            shapes = list(selected.values())
            tree = sh.STRtree(shapes)
            labels = list(selected)
            # Pre-filter by bounds before testing the exact inset polygons.
            bounds = sh.bounds(shapes)
            for p in stream.chunk_iterator(800000):
                mask = (
                    (p.return_number == p.number_of_returns)
                    & (p.return_number > 0)
                    & ~np.isin(p.classification, [7, 18])
                )
                x = np.asarray(p.x)[mask] - ORIGIN[0]
                y = np.asarray(p.y)[mask] - ORIGIN[1]
                z = np.asarray(p.z)[mask]
                cls = np.asarray(p.classification)[mask]
                if not len(x):
                    continue
                coverage = sh.box(x.min(), y.min(), x.max(), y.max())
                for j in tree.query(coverage):
                    u, v, w, t = bounds[j]
                    ids = np.flatnonzero((x >= u) & (x <= w) & (y >= v) & (y <= t))
                    valid = ids[sh.contains_xy(shapes[j], x[ids], y[ids])]
                    for i in valid:
                        points.append(
                            (
                                labels[j],
                                round(x[i] * 1000),
                                round(y[i] * 1000),
                                round(z[i] * 1000),
                                int(cls[i]),
                            )
                        )
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(sorted(points))
    print(len(sites), "survey sites,", len(points), "returns")
    return out.getvalue().encode("ascii")


def samples(path=None, expected=None):
    if path is None:
        path = CSV
    if expected is None:
        expected = SHA
    content = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError("EA return sample hash mismatch")
    rows = csv.reader(io.StringIO(content.decode("ascii")))
    if next(rows) != HEADER:
        raise ValueError("EA return columns")
    groups = defaultdict(list)
    for key, x, y, z, c in rows:
        groups[key].append((int(x) / 1000, int(y) / 1000, int(z) / 1000, int(c)))
    return {k: np.array(g) for k, g in groups.items()}


def compare(site, points, triangles, *, sample_sha=SHA):
    """Give every occupied half-metre square one vote, including non-roof returns."""
    if not len(points) or not np.all(
        sh.contains_xy(site.buffer(0.001), *points[:, :2].T)
    ):
        raise ValueError("EA measurements outside survey inset")
    # Choose the observation nearest the cell's median height to retain actual
    # return positions. No extrapolation or interpolation across empty cells.
    ij = np.floor(points[:, :2] * 2).astype(int)
    _, index = np.unique(ij, axis=0, return_inverse=True)
    representatives = []
    for cell in range(int(index.max()) + 1):
        part = points[index == cell]
        representatives.append(
            part[np.argmin(np.abs(part[:, 2] - np.median(part[:, 2])))]
        )
    cells = np.asarray(representatives)
    fit = rc.metrics(rc.roof_hits(triangles, cells[:, :2]), cells[:, 2])
    return {
        "fit": fit,
        "returns": len(points),
        "building_returns": int((points[:, 3] == 6).sum()),
        "area_m2": round(site.area, 4),
        "source": URL,
        "date": "2024-05-07",
        "sample_sha256": sample_sha,
    }


def supports(primary, cloud, sound):
    """Both surveys must agree. Never substitute for missing mesh or poor fit."""
    if not cloud or not (
        0 < primary["hits"] < 8 and primary["hits"] == primary["cells"]
    ):
        return False
    return (
        primary["coverage"] == 1
        and primary["median_abs_m"] <= 2
        and primary["fraction_over_3m"] <= 0.25
        and cloud["sample_sha256"] == SHA
        and cloud["building_returns"] >= 0.9 * cloud["returns"]
        and cloud["fit"]["cells"] >= 2 * cloud["area_m2"]
        and sound(cloud["fit"])
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.download:
        fetch()
    data = extract()
    generated = CACHE / "ea2024.csv"
    generated.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    print(generated, digest)
    if (
        digest != SHA
        or not CSV.exists()
        or data != CSV.read_bytes().replace(b"\r\n", b"\n")
    ):
        raise SystemExit("Check generated measurements against the pinned sample")
