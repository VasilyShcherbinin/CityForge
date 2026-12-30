"""Export the Quay additions in the same survey frame as the release."""

import itertools
import json
import math
from pathlib import Path

import harbour_detail
import numpy as np
import pilgrim
import tower_detail
from empress import export_block
from union_castle import Geometry

OUT = Path("unreal/CityForge/Saved/Quay")


def enclosure():
    """Survey-period enclosure beside the Frog and Frigate, not a proposed building."""
    m = Geometry()
    terrain = (
        np.asarray(
            json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
                "terrain"
            ]["cm"]
        )
        / 100
    )
    a = math.atan2(23.55, 29.89)
    c, s = math.cos(a), math.sin(a)
    m.angles.append((a, -111.16, 239.01))

    def height(x, y):
        u = (2240 - 111.16 + c * x - s * y) / 8
        v = (1600 - 239.01 - s * x - c * y) / 8
        i, j = int(u), int(v)
        u, v = u - i, v - j
        return (
            terrain[j, i] * (1 - max(u, v))
            + min(u, v) * terrain[j + 1, i + 1]
            + max(u - v, 0) * terrain[j, i + 1]
            + max(v - u, 0) * terrain[j + 1, i]
        )

    corners = [(0, 0), (38.05, 0), (38.05, 27.85), (34, 27.85), (34, 17.7), (0, 17.7)]
    for x0, x1, y1 in [(0, 34, 17.7), (34, 38.05, 27.85)]:
        xx = np.linspace(x0, x1, round(x1 - x0) + 1)
        yy = np.linspace(0, y1, round(y1) + 1)
        for x, u in itertools.pairwise(xx):
            for y, v in itertools.pairwise(yy):
                p = [
                    (j, k, height(j, k) + 0.125)
                    for j, k in [(x, y), (u, y), (u, v), (x, v)]
                ]
                m.poly(p, np.array([93, 88, 80]) * m.rng.uniform(0.994, 1.006), "stone")
    b = m.box
    for edge, ((x, y), (u, v)) in enumerate(zip(corners, corners[1:] + corners[:1])):
        length = math.hypot(u - x, v - y)
        m.angles.append((math.atan2(v - y, u - x), x, y))
        n = round(length / 1.2)
        w = length / n
        for i in range(n):
            f = (i + 0.5) / n
            z = height(x + f * (u - x), y + f * (v - y))
            t = (i + 0.5) * w
            gate = edge == 0 and 20 <= i < 24
            h = 2.72 if edge == 0 and i < 4 else 2.39
            color = np.array(
                [205, 205, 198] if not gate else [177, 182, 179]
            ) * m.rng.uniform(0.93, 1.02)
            b(t, 0, z - 0.26, w - 0.006, 0.095, h + 0.26, color, "paint")
            b(
                t - w / 2,
                0.042,
                z - 0.28,
                0.078,
                0.163,
                h + 0.32,
                (126, 123, 114),
                "plain",
            )
            b(t, -0.061, z - 0.15, w, 0.055, 0.45, (102, 100, 94), "plain")
            b(t, 0, z + h, w, 0.156, 0.072, (182, 181, 173), "paint")
            if gate:
                for k in (0, 0.98):
                    b(t, -0.081, z + 0.57 + k, w, 0.068, 0.098, (98, 102, 103), "paint")
                if i in (21, 22):
                    b(
                        t + (0.52 if i == 21 else -0.52),
                        -0.103,
                        z + 0.26,
                        0.079,
                        0.105,
                        2.13,
                        (88, 89, 87),
                        "paint",
                    )
            if edge == 0 and i in [2, 8, 20]:
                b(t, -0.068, z + 1.34, 0.43, 0.032, 0.56, (242, 242, 238), "plain")
                b(
                    t,
                    -0.09,
                    z + 1.45,
                    0.357,
                    0.02,
                    0.37,
                    (38, 77, 141) if i != 8 else (171, 43, 29),
                    "plain",
                )
                b(t, -0.092, z + 1.398, 0.28, 0.028, 0.042, (240, 240, 237), "plain")
        m.angles.pop()
    return m


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    model = pilgrim.build()
    np.savez_compressed(
        OUT / "pilgrim.npz",
        triangles=np.array(
            [p for parts in model.parts.values() for p, _ in parts], dtype="f"
        ),
    )
    for study in (enclosure, harbour_detail.build, tower_detail.build):
        detail = study()
        print(study.__module__, {k: len(v) for k, v in detail.parts.items()})
        for role, faces in detail.parts.items():
            model.parts[role].extend(faces)
    export_block(model, OUT, "Quay", 0)
