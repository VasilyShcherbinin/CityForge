"""Fixed pedestrian cameras on Above Bar Street and Guildhall Square."""

import json
from pathlib import Path

from realm_views import heights

OUT = Path("runs/benchmark")
VIEWS = [
    ("Prudential Buildings", -989.4, 1169.7, -1003.0, 1181, 3.95, 77),
    ("Park House", -996.1, 1161.1, -975.1, 1149, 3.55, 78),
    ("Guildhall Square", -1015, 1380, -1101, 1387, 7.6, 62),
    ("Cafe Parfait", -1014.3, 1514, -1002.9, 1505.7, 2.27, 79),
    ("Above Bar Street", -988.8, 1120, -992.2, 1162.4, 3.15, 77),
]


def main():
    terrain = heights()
    poses = []
    for j, (label, x, y, u, v, rise, fov) in enumerate(VIEWS, 1):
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
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "poses.json").write_text(json.dumps(poses, indent=2))


if __name__ == "__main__":
    main()
