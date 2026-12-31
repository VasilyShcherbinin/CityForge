"""Fixed before/after cameras. ENU metres, elevations in ODN."""

import json
from pathlib import Path

from precinct_walk import paving

ROOT = Path("runs/station/fit")
VIEWS = [
    ("Entrance", -1761.28, 1181.24, None, -1797.86, 1194.61, 19, 58),
    ("Junction", -1752.17, 1198.02, None, -1811.77, 1201.74, 18, 66),
    ("Frontage", -1773.64, 1284.22, 25, -1823.38, 1210.38, 19, 52),
    ("Approach", -1777.99, 1184.83, None, -1797.05, 1195.87, 10, 53),
    ("Return", -1791.09, 1125.52, 18, -1818.14, 1196.33, 17, 65),
    ("West", -1869.9, 1284.18, 30, -1830.65, 1213.86, 19, 54),
    ("Roof", -1751.17, 1221.09, 96, -1834.12, 1189.95, 15, 58),
    ("Louvres", -1776.02, 1199.01, 26, -1800.42, 1198.03, 24, 51),
]

if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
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
    # Level camera and a taller sensor to accommodate the vertical shift
    # in the photographs. The comparison page shows the upper crop.
    for name, x, y, z, u, v, fov, w, h in [
        ("Facey", -1752.13, 1188.89, 7.84, -1801.91, 1193.53, 51.48, 1174, 1854),
        ("Flank", -1707.81, 1249.36, 8.25, -1755.30, 1233.72, 43.1, 1280, 1200),
        ("Crossing", -1725.54, 1191.28, 8.04, -1775.48, 1193.70, 74.5, 1280, 896),
    ]:
        poses.append(
            {
                "name": name,
                "eye": [x, y, z],
                "target": [u, v, z],
                "fov": fov,
                "size": [w, h],
            }
        )
    (ROOT / "poses.json").write_text(json.dumps(poses, indent=2))
