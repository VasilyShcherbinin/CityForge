"""Pin the City Centre inventory and choose one street or oblique view per footprint."""

import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
from area_views import area
from realm_views import heights

BASE = "SurveyAreas03"
AUDIT = Path("runs/quality/SurveyFronts01/audit.json")
OUT = Path("runs/centre")
STUDY = Path("studies/city-centre")
V2 = Path("runs/v2/glb/CityForge")


def read(path):
    return json.loads(path.read_bytes())


def sites():
    rows = []
    for row in read(AUDIT)["buildings"]:
        c = sh.Polygon(row["outline"][0], row["outline"][1:]).centroid
        if area(c.x, c.y) == "Centre":
            rows.append(dict(row, xy=[round(c.x), round(c.y)], district="Centre"))
    rows.sort(key=lambda r: r["xy"][1])
    if len({r["id"] for r in rows}) != 246:
        raise ValueError("Review the new boundary")
    # Keep camera-number exceptions tied to this exact south-to-north OSM sequence.
    sequence = "\n".join(r["id"] for r in rows).encode()
    if (
        hashlib.sha256(sequence).hexdigest()
        != "965cef7226ab08cac60fa8de09c74ace8d0c140360264e06c5375d6d62042784"
    ):
        raise ValueError("Reconcile camera IDs before applying the district profile")
    return rows


def main():
    rows = sites()
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "selection.json").write_text(json.dumps(rows, indent=1))
    original = {r["id"]: r for r in read(V2 / "report.json")["extension"]}
    obstacles = sh.STRtree(
        [
            sh.Polygon(outline)
            for r in read(AUDIT)["buildings"]
            for outline in r["outline"]
        ]
    )
    trees = read(Path("runs/areas") / BASE / "trees.json")
    grove = sh.STRtree(
        [sh.Point(x, y) for k, v in trees.items() if "bark" in k for x, y, *_ in v]
    )
    terrain = heights()
    poses = []
    for j, row in enumerate(rows):
        r = original[row["id"]]
        # Public approaches instead of loading docks or the rear park path.
        eye = np.array(
            {
                60: [-965, 762],
                99: [-973, 892],
                106: [-974, 935],
                173: [-987, 1148],
                205: [-1000, 1340],
                207: [-1000, 1352],
                210: [-1000, 1368],
                213: [-1000, 1381],
                217: [-1000, 1400],
                220: [-1000, 1410],
                221: [-1001, 1417],
                223: [-1002, 1426],
                215: [-1256, 1385],
                214: [-1256, 1385],
                216: [-1047, 1391],
            }.get(j, r["eye"]),
            float,
        )
        shape = sh.Polygon(row["outline"][0]).buffer(0)
        mid = np.array(r["target"])
        if not shape.contains(sh.Point(mid)):
            mid = np.array(shape.representative_point().coords[0])
        d = eye - mid
        d /= np.linalg.norm(d)
        ray = sh.LineString([mid, mid + d * 250])
        point = sh.get_coordinates(ray.intersection(shape.boundary))
        at = point[np.argmax(point @ d)]
        if j == 60:
            at = np.array([-965.0, 792.0])
        best = None
        height = r["height"]
        for turn in [0, -0.28, 0.28, -0.56, 0.56, -0.88, 0.88]:
            heading = d + turn * d[::-1] * [1, -1]
            heading /= np.linalg.norm(heading)
            distance = min(76, max(10.5, height * 1.32, np.linalg.norm(at - eye)))
            for mult in [1, 0.8, 0.62, 1.23, 0.43]:
                p = at + distance * mult * heading
                line = sh.LineString([p, at + heading * 0.4])
                penalty = (
                    len(obstacles.query(line, predicate="intersects")) * 20
                    + len(grove.query(line, predicate="dwithin", distance=1.65)) * 2
                )
                score = penalty + abs(turn) * 0.9 + abs(mult - 1)
                if best is None or score < best[0]:
                    best = (score, p)
        score, p = best
        if score >= 20:
            p = at + d * max(16, height * 1.4)
        # Correct inaccessible v2 survey eyes, wall occlusions and shops with two fronts.
        eyes = {
            0: (-1098, 662),
            14: (-1029, 695),
            15: (-1104, 725),
            17: (-1243, 656),
            27: (-961, 712),
            44: (-959, 734),
            54: (-965, 772),
            55: (-1238, 751),
            63: (-927, 810),
            68: (-858, 841),
            75: (-907, 844),
            82: (-1234, 811),
            85: (-1086, 847),
            106: (-976, 936),
            103: (-975, 941),
            108: (-1143, 951),
            112: (-1143, 969),
            113: (-844, 977),
            115: (-1144, 977),
            116: (-970, 989),
            118: (-1144, 983),
            123: (-970, 1011),
            124: (-1134, 1009),
            132: (-975, 1041),
            133: (-1127, 1045),
            134: (-983, 1043),
            139: (-1142, 1084),
            145: (-975, 1078),
            153: (-1294, 1045),
            154: (-980, 1101),
            158: (-989, 1116),
            160: (-989, 1122),
            163: (-990, 1132),
            168: (-1131, 1146),
            169: (-1131, 1153),
            173: (-1140, 1160),
            175: (-1325, 1152),
            189: (-1028, 1270),
            190: (-1064, 1289),
            192: (-782, 1270),
            195: (-725, 1301),
            199: (-993, 1298),
            200: (-1000, 1303),
            203: (-1000, 1333),
            204: (-1000, 1338),
            205: (-1035, 1385),
            206: (-738, 1294),
            207: (-1005, 1353),
            208: (-798, 1344),
            210: (-1008, 1369),
            216: (-1032, 1382),
            222: (-790, 1396),
            232: (-807, 1479),
        }
        if j in eyes:
            p = np.array(eyes[j], float)
            mid = np.array(row["xy"], float)
            ray = sh.LineString([p, mid])
            hits = sh.get_coordinates(ray.intersection(shape.boundary))
            at = hits[np.argmin(np.linalg.norm(hits - p, axis=1))] if len(hits) else mid
            at = np.array(
                {
                    55: [-1238, 781],
                    82: [-1252, 838],
                    103: [-983, 940],
                    134: [-967, 1052],
                    199: [-1011, 1298],
                    216: [-1087, 1386],
                }.get(j, at),
                float,
            )
            score = 0
        if j in (51, 53, 54, 69, 70, 71, 98, 163, 164, 174):
            height = max(height, 11.1)
        if j in (64, 65, 66, 67):
            height = 13
        if j in (35, 37, 38, 41, 241):
            height = 8

        dist = np.linalg.norm(p - at)
        z = terrain(p) + max(1.8, height * 0.47 - dist * 0.22)
        if score >= 20:
            z += 21
        if j in (0, 14, 15, 55, 82, 103, 153, 173, 190, 199, 206, 216):
            z += 6
        # Tight urban gaps require explicit camera altitude, especially at Westquay.
        specific = {
            0: ([-1124, 679, 26], [-1099, 681, 15], 55),
            15: ([-1118, 718, 25], [-1094, 703, 15], 64),
            44: ([-964, 723, 15], [-975, 722, 16], 91),
            103: ([-1360, 698, 140], [-1135, 911, 22], 71),
            106: ([-971, 935, 16], [-960, 932, 18], 91),
            108: ([-1089, 955, 16], [-1105, 959, 17], 83),
            112: ([-1092, 967, 15], [-1108, 972, 17], 82),
            115: ([-1094, 975, 15], [-1109, 979, 17], 84),
            118: ([-1095, 982, 15], [-1111, 987, 17], 84),
            126: ([-1037, 1003, 18], [-1049, 1015, 20], 84),
            136: ([-1321, 1046, 7], [-1301, 1055, 7], 72),
            153: ([-1280, 1069, 8.3], [-1269, 1076, 10], 93),
            161: ([-983, 1126, 17], [-1000, 1129, 20], 64),
            216: ([-1048, 1385, 19], [-1096, 1386, 24], 57),
        }
        if j in specific:
            eye, aim, lens = specific[j]
            poses.append(
                {
                    "name": f"C{j:03}",
                    "id": row["id"],
                    "eye": eye,
                    "target": aim,
                    "fov": lens,
                    "size": [1024, 768],
                    "blocked": False,
                }
            )
            continue
        poses.append(
            {
                "name": f"C{j:03}",
                "id": row["id"],
                "eye": [*p, float(z)],
                "target": [*at, r["ground"] + height * 0.44],
                "fov": round(
                    float(
                        np.clip(
                            np.degrees(2 * np.arctan2(max(5.1, height * 0.98), dist)),
                            54,
                            98,
                        )
                    ),
                    2,
                ),
                "size": [1024, 768],
                "blocked": bool(score >= 20),
            }
        )
    (OUT / "poses.json").write_text(json.dumps(poses, indent=1))
    print(len(poses), "views", sum(p["blocked"] for p in poses), "elevated")


if __name__ == "__main__":
    main()
