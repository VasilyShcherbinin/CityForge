"""Absolute and relative elevation checks of both regenerated malls."""

import json
from pathlib import Path

import numpy as np
import quality
import roof_compare as rc
import shapely as sh
from shapely.affinity import translate


def measure():
    source = quality.SAVED / "Precinct"
    archive = quality.SAVED / "Centre"
    rows = rc.verified(rc.SOURCE)["extension"]
    previous = json.loads(Path("runs/centre/SurveyCentre10/roofs.json").read_bytes())
    survey = json.loads((quality.STUDY / rc.MAP).read_bytes())["features"]
    terrain = np.load(quality.STUDY / rc.DTM)["cm"]
    heights = np.load(quality.STUDY / rc.PROFILE)["heights"]
    results = {}
    for name, k in [("north", "way/250756944"), ("south", "way/465660355")]:
        f = next(f for f in survey if f["id"] == k)
        base = next(r["ground"] for r in rows if r["id"] == k)
        geom = translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        interior, margin = rc.inset(geom)
        xy, absolute, relative = rc.samples(interior, heights, terrain)
        tri = np.load(source / ("precinct_" + name + ".npy"))
        if name == "south":
            original = np.load(archive / "sites.npz")[k]
            # The first block for C049 in sites.npz is plain. Only its
            # horizontal roof plates survive the rebuild.
            roof = original[:422]
            faces = roof[np.ptp(roof[:, :, 2], axis=1) < 1e-5]
            if len(faces) != 138:
                raise ValueError("South roof registration")
            tri = np.concatenate([tri, faces])
        z = rc.roof_hits(tri, xy)
        stats = rc.metrics(z - base, relative)
        results[k] = {"inset": margin, "absolute": rc.metrics(z, absolute), **stats}
        print(name, stats["hits"], stats["cells"], "median relative, absolute")
        for obj in (previous[k], results[k]):
            print(
                obj["median_abs_m"],
                obj["absolute"]["median_abs_m"],
                obj["absolute"]["over_3m"],
            )
        if results[k]["hits"] != previous[k]["hits"]:
            raise ValueError("Coverage")
    return results


if __name__ == "__main__":
    Path("runs/precinct/roofs.json").write_text(json.dumps(measure(), indent=2))
