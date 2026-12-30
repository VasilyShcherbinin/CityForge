"""Street and quay checks in project ENU, including the original Pass 1 cameras."""

import json
from pathlib import Path

import numpy as np
from drive_ground import ELEVATION, SHAPE, Terrain

BASE = "SurveyFinish03"
PROJECT = Path("unreal/CityForge")
OUT = Path("runs/realm")
INPUT = PROJECT / "Content/CityForge" / BASE / "ground.bin"


def heights():
    ground = Terrain.__new__(Terrain)
    ground.grid = np.fromfile(INPUT, dtype="<f4", offset=int(np.prod(SHAPE))).reshape(
        ELEVATION
    )
    return ground


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ground = heights()
    poses = []
    for name, x, y, u, v, pitch in [
        ("Approach", -472, 175, -442, 171, 1),
        ("Parade", -313, 172.3, -268, 175, 1),
        ("Frontage", -276, 175.8, -254, 176, 1.1),
        ("Corner", -226, 169, -193, 175, 1),
        ("Ocean", -325.4, 34, -289, 35, 1.1),
        ("Promenade", -145, 66, -118, 85, 0.55),
        ("Seating", -123, 74, -134, 70, 0.05),
        ("Basin", -138.4, 2, -141, 32, 0.7),
        ("Parking", -311, 49, -288, 52, 0.6),
        ("Gardens", -241, 81, -230, 100, 0.9),
        ("ChannelRoad", 145, 127, 136, 98, 1.0),
        ("Close", -37.5, -216, -37, -187, 1.8),
        ("PacificRoad", 101, -215, 113, -181, 1.5),
        ("Shore", -184, -198, -142, -210, 0.35),
    ]:
        z = float(ground([x, y]))
        poses.append(
            {
                "name": name,
                "eye": [x, y, z + 1.63],
                "target": [u, v, z + 1.63 + pitch],
                "fov": 84,
                "size": [1600, 1000],
            }
        )
    for view in json.loads(Path("runs/finish/poses.json").read_bytes()):
        if view["name"] in {
            "Canute",
            "Shops",
            "Atlantic",
            "Admirals",
            "Harbour",
            "Quay",
            "Pacific",
            "Aerial",
        }:
            poses.append(view)
    (OUT / "poses.json").write_text(json.dumps(poses, indent=2))


if __name__ == "__main__":
    main()
