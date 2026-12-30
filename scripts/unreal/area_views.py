"""District groups for the installed Southampton extent. Coordinates in metres ENU."""

import json
from pathlib import Path

import drive_ground as dg
import numpy as np
import shapely as sh
from realm_views import heights
from shapely.affinity import translate

OUT = Path("runs/areas")
BASE = "SurveyAutumn03"
AREAS = {
    "Terminus": "Terminus Terrace, Oxford Street and Queen's Park",
    "OldTown": "Old Town and Town Quay",
    "Centre": "Bargate, Above Bar and the Civic Centre",
    "West": "West Quay Road, Western Esplanade and Central Station",
    "Chapel": "Chapel, Albert Road and the bridge approaches",
    "Mary": "St Mary's, the stadium and Northam",
    "Woolston": "Woolston and Victoria Road",
    "PearTree": "Pear Tree and the east bank",
    "Marina": "Ocean Village control",
}


def area(x, y):
    if x > 520:
        return "PearTree" if y > 585 else "Woolston"
    if x < -1315 or (x < -1210 and y < 635):
        return "West"
    if x < -720:
        return "OldTown" if y < 680 else "Centre"
    if y > 705:
        return "Mary"
    if -478 <= x <= 218 and -240 <= y <= 246:
        return "Marina"
    if x < -283:
        return "Terminus"
    return "Chapel"


def roads():
    result = []
    for f in json.loads(dg.MAP.read_bytes())["features"]:
        t = f["properties"]
        if f["geometry"]["type"] != "LineString" or "tunnel" in t or "bridge" in t:
            continue
        if t.get("highway") not in dg.MOTOR | {"pedestrian"}:
            continue
        g = translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        if g.length > 0:
            result.append((g, t, f["id"]))
    return result


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    ground = heights()
    lanes = roads()
    poses = []

    def add(name, a, b, fov=78):
        a, b = np.array(a, float), np.array(b, float)
        poses.append(
            {
                "name": name,
                "eye": [*a, ground(a) + 1.71],
                "target": [*b, ground(b) + 2.65],
                "fov": fov,
                "size": [1600, 1000],
            }
        )

    for name, street, x, y, sign in [
        ("Terminus", "Terminus Terrace", -401, 389, 1),
        ("Oxford", "Oxford Street", -593, 333, -1),
        ("Queens", "Queen's Terrace", -640, 250, 1),
        ("Platform", "Platform Road", -631, 150, -1),
        ("High", "High Street", -957, 470, 1),
        ("Bugle", "Bugle Street", -1103, 305, -1),
        ("QuayRoad", "Town Quay", -1022, 108, 1),
        ("French", "French Street", -1050, 250, -1),
        ("AboveBar", "Above Bar Street", -984, 1107, 1),
        ("Civic", "Havelock Road", -1235, 1367, -1),
        ("Portland", "Portland Terrace", -1139, 1132, 1),
        ("East", "East Street", -783, 700, -1),
        ("Station", "Blechynden Terrace", -1490, 1375, -1),
        ("WestQuay", "West Quay Road", -1565, 823, 1),
        ("Esplanade", "Western Esplanade", -1362, 1139, -1),
        ("Millbrook", "Millbrook Road East", -1995, 1471, 1),
        ("Albert", "Albert Road North", -70, 474, 1),
        ("Floating", "Floating Bridge Road", 116, 352, 1),
        ("Endle", "Endle Street", 44, 489, -1),
        ("Bridge", "Central Bridge", -219, 405, 1),
        ("StMary", "St Mary Street", -447, 953, 1),
        ("NewRoad", "New Road", -682, 1324, -1),
        ("Northam", "Northam Road", -280, 1391, 1),
        ("Melbourne", "Melbourne Street", -58, 920, 1),
        ("Victoria", "Victoria Road", 684, -89, -1),
        ("Johns", "John's Road", 836, 187, 1),
        ("BridgeRoad", "Bridge Road", 895, 478, 1),
        ("Peartree", "Peartree Road", 1062, 872, 1),
        ("Sea", "Sea Road", 849, 788, -1),
    ]:
        centre = sh.Point(x, y)
        candidates = [
            g for g, t, _ in lanes if t.get("name") == street and g.length > 6
        ]
        if not candidates:
            print("Missing", street)
            continue
        g = min(candidates, key=lambda g: g.distance(centre))
        d = np.clip(g.project(centre), 3, g.length - 3)
        a = sh.get_coordinates(g.interpolate(d))[0]
        along = (
            sh.get_coordinates(g.interpolate(d + 2))[0]
            - sh.get_coordinates(g.interpolate(d - 2))[0]
        )
        f = along / np.linalg.norm(along) * sign
        add(name, a + f[::-1] * [-1.2, 1.2], a + f * 23)
    add("Church", [1113, 926], [1134, 961])
    add("Tudor", [-1066, 450], [-1089, 442])
    add("Wyndham", [-1515, 1366], [-1512, 1408])
    add("Stadium", [-158, 1060], [-104, 1117])
    for p in poses[-4:]:
        p["eye"][2] += 1.2
        p["target"][2] += 6 if p["name"] in ("Wyndham", "Stadium") else 2.1
    poses.extend(
        p
        for p in json.loads(Path("runs/autumn/poses.json").read_bytes())
        if p["name"] in {"Aerial", "Admirals", "Atlantic", "Canute", "Approach"}
    )
    for p in poses:
        p["area"] = area(*p["eye"][:2])
        print(p["name"], p["area"], np.round(p["eye"], 1))
    (OUT / "poses.json").write_text(json.dumps(poses, indent=2))


if __name__ == "__main__":
    main()
