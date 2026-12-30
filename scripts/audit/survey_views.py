"""Fixed cameras for the 64 Quay03 suspects. Use one overhead diagnostic per other footprint."""

import json
import math
from pathlib import Path

OUT = Path("runs/suspects")
VIEWS = [
    ("Thornycroft", [532, -328, 8.5], [564, -346, 10.6], 79),
    ("VictoriaNorth", [638, -277, 8.2], [610, -296, 10.3], 73),
    ("VictoriaSouth", [597, -347, 7.1], [568, -372, 9.5], 72),
    ("WoolstonRows", [647, -420, 72], [566, -340, 7], 70),
    ("Palace", [-974, 151.5, 5.52], [-1008, 161, 7.8], 56),
    ("Watergate", [-965, 123, 5.35], [-986, 138, 7.3], 62),
    ("OldTown", [-963, 126, 31], [-1000, 153, 5.6], 66),
    ("Dock", [-781, -329, 13], [-763, -298, 3.2], 74),
    ("WestquayLink", [-1225, 750, 5.35], [-1236, 780.8, 12], 80),
    ("Holyrood", [-939, 439, 8.65], [-919.8, 458.86, 16], 65),
    ("CrossHouse", [166, 463, 4.44], [159.13, 467.83, 4.47], 52),
    ("Pavilion", [-612.95, 917.2, 6.14], [-631.415, 927.255, 7.63], 59),
    ("Police", [-1763, 1127, 49], [-1829, 1193, 15], 75),
    ("Solent", [-846, 1322, 85], [-722, 1393, 24], 72),
    ("Nelson", [-1610, 1322, 83], [-1677, 1419, 29], 59),
]
SPECIAL = {
    1331428377: "Pavilion",
    262730631: "Palace",
    262730624: "Watergate",
    345043303: "Dock",
    466122648: "WestquayLink",
    1315223105: "Holyrood",
    445594426: "CrossHouse",
    190710068: "Police",
    58951144: "Nelson",
}


def make():
    rows = json.loads((OUT / "sites.json").read_bytes())
    poses = [
        {
            "name": name,
            "eye": eye,
            "target": target,
            "fov": angle,
            "size": [1440, 1080]
            if name in {"Holyrood", "CrossHouse", "WestquayLink"}
            else [1440, 900],
        }
        for name, eye, target, angle in VIEWS
    ]
    lookup = {}
    for k, b in rows.items():
        no = int(k.split("/")[1])
        if str(no).startswith(("152286", "13542")):
            lookup[k] = "WoolstonRows"
            continue
        if no in SPECIAL:
            lookup[k] = SPECIAL[no]
            continue
        x, y, r, t = b["bounds"]
        cx = (x + r) / 2
        cy = (y + t) / 2
        w = math.hypot(r - x, t - y)
        h = max(6, b["percentiles"][-1])
        z = b["ground"]
        name = "Way" + str(no)
        poses.append(
            {
                "name": name,
                "eye": [cx + 0.39 * w, cy - 0.62 * w, z + h + 0.99 * w + 8],
                "target": [cx, cy, z + h * 0.62],
                "fov": 61,
                "size": [1120, 840],
            }
        )
        lookup[k] = name
    (OUT / "views.json").write_text(json.dumps(lookup, indent=2))
    (OUT / "poses.json").write_text(json.dumps(poses, indent=2))
    print(len(poses), "cameras")


if __name__ == "__main__":
    make()
