"""Replace only the former Westquay building cells, preserving every other drive cell."""

import argparse
import json
import re
from pathlib import Path

import drive_ground as drive
import numpy as np
import shapely as sh
from shapely.affinity import translate


def build(level):
    if not re.fullmatch("Survey[A-Za-z0-9]+", level):
        raise ValueError(level)
    source = Path("unreal/CityForge/Content/CityForge")
    original = (source / "Drive/ground.bin").read_bytes()
    count = int(np.prod(drive.SHAPE))
    grid = np.frombuffer(original, dtype="u1", count=count).reshape(drive.SHAPE).copy()
    features = {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            f["properties"],
        )
        for f in json.loads(drive.MAP.read_bytes())["features"]
    }
    link, _ = features.pop("way/466122648")
    water = sh.union_all(
        [g for g, t in features.values() if t.get("natural") == "water"]
    ).intersection(drive.FRAME)
    revised = drive.classify(features, water)
    with np.load(drive.SAVED / "Urban/boundary.npz") as mesh:
        drive.add_props(
            revised,
            *(
                json.loads((drive.SAVED / f).read_bytes())
                for f in [
                    "Parking/cars.json",
                    "Urban/trees.json",
                    "StreetInputs/layout.json",
                ]
            ),
            mesh["tri"],
        )
    support = np.arctan2(-2.64, 42.85)
    c, s = np.cos(support), np.sin(support)
    for u in (-10.9, 19.1):
        for v in (-1.38, 1.38):
            drive.stamp(
                revised,
                sh.Point(-1237.53 + c * u - s * v, 780.79 + s * u + c * v).buffer(0.52),
                drive.SOLID,
            )
    region = np.zeros_like(grid)
    drive.stamp(region, link, 1)
    mask = (region == 1) & (revised != drive.SOLID)
    if (
        not (grid[mask] == drive.SOLID).all()
        or (revised[mask] == drive.ROAD).sum() < 60
    ):
        raise ValueError("Expected blocked Harbour Parade")
    grid[mask] = revised[mask]
    out = source / level / "ground.bin"
    body = grid.tobytes() + original[count:]
    if out.exists() and out.read_bytes() != body:
        raise ValueError("Existing layout differs")
    out.write_bytes(body)
    print(
        "Changed",
        mask.sum(),
        "cells including",
        (revised[mask] == drive.ROAD).sum(),
        "road cells",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("level")
    build(cli.parse_args().level)
