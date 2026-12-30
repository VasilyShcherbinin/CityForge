"""Collect fixed ENU camera poses for the seasonal lighting comparison."""

import json
from pathlib import Path

OUT = Path("runs/autumn")


def main():
    OUT.mkdir(exist_ok=True)
    views = json.loads(Path("runs/tide/poses.json").read_bytes())
    views.extend(
        {"name": k, "eye": eye, "target": target, "fov": fov, "size": [1600, 1000]}
        for k, eye, target, fov in [
            ("Crossing", [-415, 174, 4.7], [-373, 174, 6.4], 79),
            ("HighStreet", [-317, 171, 5.05], [-273, 172, 6.9], 81),
            ("West", [-239, 172, 5.3], [-303, 175, 7.8], 79),
            ("Corner", [-309, 166, 5.2], [-298, 184, 9.2], 79),
            ("Parade", [-405, 169, 4.8], [-442, 174, 7.25], 81),
        ]
    )
    (OUT / "poses.json").write_text(json.dumps(views, indent=2))


if __name__ == "__main__":
    main()
