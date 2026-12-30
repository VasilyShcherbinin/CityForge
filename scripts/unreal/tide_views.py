"""Repeat street, shoreline and skyline poses using the unchanged ENU origin."""

import json
from pathlib import Path

from realm_views import heights

OUT = Path("runs/tide")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    g = heights()
    poses = []
    for name, eye, target, fov in [
        ("Waterline", (4, 41, 1.85), (-60, 118, 8), 75),
        ("Pontoon", (-87, 51, 2.2), (-101, 10, 1.5), 75),
        ("Reflections", (-54, 82, 3.9), (-114, 65, 5), 76),
        ("HarbourFront", (-4, -16, 3.5), (-75, -56, 7), 73),
        ("Itchen", (236, -126, 7.3), (84, 35, 8), 68),
        ("Marina", (69, -268, 104), (-74, 44, 3), 71),
        ("Trees", (82, -139, g([82, -139]) + 1.7), (74, -133, 6.5), 79),
        ("Edge", (-325, 48, g([-325, 48]) + 1.68), (-337, 53, g([-337, 53]) + 1.0), 77),
        (
            "Verge",
            (-83, -229, g([-83, -229]) + 1.55),
            (-76, -219, g([-76, -219]) + 0.7),
            79,
        ),
        ("Canopy", (-260, 174, g([-260, 174]) + 1.82), (-250, 175, 7.5), 78),
    ]:
        poses.append(
            {
                "name": name,
                "eye": eye,
                "target": target,
                "fov": fov,
                "size": [1600, 1000],
            }
        )
    poses.extend(
        v
        for v in json.loads(Path("runs/realm/poses.json").read_bytes())
        if v["name"]
        in {
            "Pacific",
            "Atlantic",
            "Admirals",
            "Harbour",
            "Quay",
            "Canute",
            "Aerial",
            "Approach",
            "Promenade",
            "Shore",
            "Seating",
            "ChannelRoad",
        }
    )
    (OUT / "poses.json").write_text(json.dumps(poses, indent=2))


if __name__ == "__main__":
    main()
