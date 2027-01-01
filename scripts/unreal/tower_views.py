"""Fixed before/after cameras. ENU metres, elevations in ODN."""

import json
from pathlib import Path

from precinct_walk import paving

ROOT = Path("runs/tower")
VIEWS = [
    ("South", -1200, 1260, 36, -1200, 1388, 44, 26),
    ("Level", -1300, 1388, 44, -1200, 1388, 44, 31),
    ("Havelock", -1249, 1422, None, -1207, 1390, 34, 66),
    ("Museum", -1244, 1373, None, -1211, 1389, 29, 81),
    ("Dial", -1244, 1359, 55, -1200, 1389, 58, 24),
    ("Square", -1017, 1386, 18, -1100, 1387, 30, 47),
    ("Skyline", -1462, 1243, 34, -1200, 1389, 43, 24),
    ("North", -1195, 1510, 36, -1200, 1390, 43, 28),
]

if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    poses = [
        {
            "name": name,
            "eye": [x, y, z if z is not None else paving(x, y) + 1.65],
            "target": [u, v, h],
            "size": [1280, 1240],
            "fov": fov,
        }
        for name, x, y, z, u, v, h, fov in VIEWS
    ]
    (ROOT / "poses.json").write_text(json.dumps(poses, indent=2))
