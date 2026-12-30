"""Independent street views and obliques for the follow-up. No changes to the 246 primary poses."""

import json
import sys
from pathlib import Path

from realm_review import captures

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
from centre_views import OUT, read

ANGLES = {
    209: ([-824.9, 1337.7, 16.6], [-822.6, 1355.7, 17.9], 77),
    176: ([-990, 1177.3, 22], [-1003, 1179, 23.6], 91),
    52: ([-1034.2, 766, 12.7], [-1039, 756, 12.3], 73),
    14: ([-1025, 688.3, 13.6], [-1013.5, 693.6, 14.1], 70),
    164: ([-983, 1154, 17.6], [-1001.4, 1143.6, 20.9], 79),
    170: ([-996, 1147, 18.9], [-975, 1152, 21.2], 83),
    196: ([-738.1, 1298.3, 13.4], [-739, 1287, 14.1], 83),
    239: ([-1014.5, 1512.4, 21.4], [-1003, 1508.2, 23.2], 92),
    147: ([-1052, 1030, 104], [-947, 1101, 20], 53),
    61: ([-842, 753, 72], [-830, 815, 16], 54),
    207: ([-1091, 1309, 94], [-970, 1366, 36], 52),
    103: ([-1382, 762, 205], [-1153, 911, 30], 65),
    245: ([-705, 1580, 90], [-751, 1546, 26], 62),
}
folder = OUT / "angles"


def main(level):
    folder.mkdir(exist_ok=True)
    poses = [
        {"name": f"A{j:03}", "eye": p, "target": t, "fov": f, "size": [1440, 1080]}
        for j, (p, t, f) in ANGLES.items()
    ]
    if level == "prepare":
        (folder / "poses.json").write_text(json.dumps(poses, indent=1))
        return
    source = read(OUT / "comparison.json")
    if level != source["level"] or read(folder / "poses.json") != poses:
        raise ValueError(level)
    checked = captures(folder, "SurveyCentre06", level, count=len(poses))
    rows = []
    for j, v in zip(ANGLES, checked, strict=True):
        item = dict(source["rows"][j], **v)
        if item["camera"] != f"C{j:03}":
            raise ValueError(j)
        item.update(
            camera=v["name"],
            before="angles/" + v["before"],
            after="angles/" + v["after"],
        )
        rows.append(item)
    body = Path(__file__).with_name("centre_review.html").read_text(encoding="utf8")
    data = json.dumps({"rows": rows, "level": level})
    (folder / level / "verified.json").write_text(json.dumps(checked, indent=1))
    (OUT / "angles.html").write_text(
        body.replace("__DATA__", data.replace("<", r"\u003c"))
        .replace("<h1>City Centre</h1>", "<h1>Additional views</h1>")
        .replace(
            "<span>Before</span><span>After</span>",
            f"<span>SurveyCentre06</span><span>{level}</span>",
        ),
        encoding="utf8",
    )
    print("Verified paired additional views", len(rows))


if __name__ == "__main__":
    main(sys.argv[1])
