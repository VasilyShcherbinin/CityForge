"""Screen the perimeter and road-facing edge against the exported terrain."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh

from cityforge.ocean.terrain import Terrain


def check(report):
    ground = Terrain.__new__(Terrain)
    ground.grid = np.array(report["terrain"]["cm"]) / 100
    out = {}
    for row in report["buildings"] + report["extension"]:
        eye = sh.Point(row["eye"])
        points = np.vstack(
            [np.array(sh.LineString(r).segmentize(0.5).coords) for r in row["outline"]]
        )
        level = ground(points) - row["ground"]
        near = level[
            np.argmin(np.linalg.norm(points - np.asarray(eye.coords[0]), axis=1))
        ]
        out[row["id"]] = dict(
            zip(
                ("street", "maximum", "minimum"),
                np.round([near, level.max(), level.min()], 2).tolist(),
                strict=True,
            )
        )
    return out


if __name__ == "__main__":
    r = check(json.loads(Path(sys.argv[1]).read_text()))
    Path(sys.argv[2]).write_text(json.dumps(r))
    print(
        "Near street >1 m",
        sum(x["street"] > 1 for x in r.values()),
        "Perimeter >1 m",
        sum(x["maximum"] > 1 for x in r.values()),
    )
    for k in ["way/815018153", "way/815054449"]:
        print(k, r[k])
