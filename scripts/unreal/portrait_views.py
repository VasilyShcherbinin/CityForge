"""Fixed pedestrian cameras on Above Bar Street and Guildhall Square."""

import json
import sys
from pathlib import Path

from benchmark_views import VIEWS as ORIGINAL
from realm_views import heights

OUT = Path("runs/portrait")
VIEWS = [
    *ORIGINAL,
    ("Guildhall portico", -1052, 1372, -1096, 1386, 6.2, 67),
    ("Prudential shops", -991.0, 1179.0, -1003.0, 1179.7, 0.51, 78),
    ("Former White House", -1016.1, 1509.7, -1003.0, 1509.8, 4.10, 76),
    ("Prudential elevation", -984.5, 1179.4, -1003.0, 1179.4, 5.71, 76),
    ("Park House elevation", -995.4, 1149.2, -975.0, 1154.5, 4.36, 80),
]


def main(views=VIEWS, out=OUT):
    terrain = heights()
    poses = []
    for j, (label, x, y, u, v, rise, fov) in enumerate(views, 1):
        z = float(terrain([x, y])) + 1.65
        poses.append(
            {
                "name": f"B{j:02}",
                "label": label,
                "eye": [x, y, z],
                "target": [u, v, z + rise],
                "size": [1600, 1200],
                "fov": fov,
            }
        )
    out.mkdir(exist_ok=True, parents=True)
    (out / "poses.json").write_text(json.dumps(poses, indent=2))


if __name__ == "__main__":
    if "--roof" in sys.argv:
        folder = OUT / "angles"
        folder.mkdir(exist_ok=True, parents=True)
        shots = [
            {
                "name": "Tower",
                "eye": [-1168, 1362, 78],
                "target": [-1200, 1388, 60],
                "size": [1600, 1200],
                "fov": 55,
            },
            {
                "name": "Square",
                "eye": [-1012, 1406, 54],
                "target": [-1104, 1385, 27],
                "size": [1600, 1200],
                "fov": 73,
            },
        ]
        (folder / "poses.json").write_text(json.dumps(shots, indent=2))
    else:
        main()
