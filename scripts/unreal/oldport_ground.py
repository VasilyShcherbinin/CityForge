"""Block new freestanding fixtures only where the road grid is clear."""

import json
import sys
from pathlib import Path

from oldtown_ground import update

PAGET = "way/185010586"
PAGET_RING = [(-98.09, 648.96), (-100.54, 633.91), (-84.86, 631.37), (-82.41, 646.43)]


def city_ground(parent, geometry):
    """Remove only the proven phantom footprint, before adding new fixtures."""
    if PAGET not in geometry:
        return parent
    span = geometry[PAGET]
    if span["builder"] != "city_paget" or not span["replaced"]:
        raise ValueError("Missing Paget Street parking mesh")
    import drive_ground as drive
    import numpy as np
    import shapely as sh

    data = bytearray(parent)
    grid = np.frombuffer(data, "u1", count=int(np.prod(drive.SHAPE))).reshape(drive.SHAPE)
    mask = np.zeros_like(grid, dtype=bool)
    drive.stamp(mask, sh.Polygon(PAGET_RING), True)
    if mask.sum() != 970 or not (grid[mask] == drive.SOLID).all():
        raise ValueError("Paget Street parent grid changed")
    grid[mask] = drive.PARKING
    return bytes(data)


if __name__ == "__main__":
    p = Path("unreal/CityForge")
    west = "--oldwest" in sys.argv or "--west" in sys.argv
    match_study = "--oldmatch" in sys.argv
    core = "--oldcore" in sys.argv
    base = (
        "SurveyOldCore03"
        if match_study
        else "SurveyOldWest03"
        if core
        else "SurveyOldPort03"
        if west
        else "SurveyOldTown05"
    )
    src = p / "Content/CityForge" / base / "ground.bin"
    out = (
        p
        / "Saved"
        / (
            "OldMatch"
            if match_study
            else "OldCore"
            if core
            else "OldWest"
            if west
            else "OldPort"
        )
    )
    if "--citypass" in sys.argv:
        src = p / "Content/CityForge/SurveyOldMatch06/ground.bin"
        out = p / "Saved/CityPass"
    parent = src.read_bytes()
    if "--citypass" in sys.argv:
        parent = city_ground(parent, json.loads((out / "geometry.json").read_bytes()))
    (out / "ground.bin").write_bytes(
        update(parent, json.loads((out / "site.json").read_bytes())["obstacles"])
    )
