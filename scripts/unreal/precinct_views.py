"""Street, plaza and roof checks. ENU metres with fixed target elevations."""

import json
from pathlib import Path

from realm_views import heights

OUT = Path("runs/precinct")
# Label, eye easting/northing, eye absolute height or None for pedestrian,
# target easting/northing/height and horizontal field of view.
VIEWS = [
    ("Above Bar entrance", -963.6, 941, None, -978, 941, 17.6, 99),
    ("John Lewis corner", -1297, 1025, None, -1259, 1005, 16.8, 84),
    ("Harbour Parade", -1260, 850, None, -1248, 882, 15, 88),
    ("Arundel Circus", -1073, 812, None, -1100, 847, 15, 80),
    ("Portland Terrace", -1076, 845, None, -1083, 889, 16, 77),
    ("North plaza", -1116, 789, 7.6, -1113, 743, 4.8, 80),
    ("Rain garden", -1115, 708, 5.2, -1118, 759, 6.2, 72),
    ("Watermark", -1100.913, 744.434, 9.38835, -1142.34, 743.86, 18.26, 73.18),
    ("Restaurant terraces", -1104, 738, 5.6, -1137, 758, 13, 83),
    ("Showcase south", -1163.5, 674.9, None, -1170, 709, 16, 76),
    ("Bridge approach", -1226.8, 759.46, None, -1238, 781, 12.9, 90),
    ("Bridge reverse", -1241, 813, None, -1249, 782, 13, 85),
    ("Multi-storey car park", -1299, 733, 10.25, -1317.9, 735.5, 14.5, 87),
    ("Western Esplanade", -1308, 923, 9, -1250, 928, 17.5, 79),
    ("Upper promenade", -1103, 811, 11.8, -1153, 783, 11, 79),
    ("Aerial", -1360, 698, 140, -1135, 871, 22, 76),
    ("Bargate south", -964.844, 762, 11.22618, -965, 792, 15.79476, 54),
    ("Bargate north", -965.8, 830, 12.13, -965.25, 805, 15.5, 59),
    ("Bargate arch", -963.85, 787, 12.13, -966, 806, 12, 80),
    ("John Hansard Gallery", -1004.97, 1381.04, 18.45, -988.96, 1380.91, 21.81, 73.18),
    ("Studio 144", -1016, 1389.7, 18.2, -989.2, 1389.7, 23.3, 78),
    ("Bridge interior", -1255.5, 781.9, 13.49, -1217.8, 779.58, 13.57, 80),
    ("Cinema approach", -1174, 694, 6.7, -1178.5, 714, 13, 82),
    ("Portland Terrace north", -1094, 961, None, -1091, 939, 18.6, 78),
]
if __name__ == "__main__":
    g = heights()
    OUT.mkdir(parents=True, exist_ok=True)
    cameras = [
        {
            "name": f"B{i:02}",
            "label": name,
            "eye": [x, y, z if z is not None else float(g([x, y])) + 1.65],
            "target": [u, v, h],
            "size": [1600, 1200],
            "fov": fov,
        }
        for i, (name, x, y, z, u, v, h, fov) in enumerate(VIEWS, 1)
    ]
    (OUT / "poses.json").write_text(json.dumps(cameras, indent=2))
