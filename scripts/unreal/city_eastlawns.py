"""Small open garden plots and yards. Surface changes only. Access rights unknown."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base

REGISTER = json.loads(Path("studies/city-pass/eastlawns.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RED = (137, 65, 46)
PALE = (166, 157, 133)
GREY = (154, 145, 129)
LIME = (189, 181, 157)
DARK = (52, 48, 43)
PINE = (41, 98, 69)
BLUE = (41, 93, 146)
IRON = (40, 43, 49)
GLASS = (86, 88, 87)
NAVY = (46, 57, 75)
ZINC = (92, 115, 138)


OPEN_YARDS = {k: v["replacement_grid"]["retire"] for k, v in REGISTER.items()}
TONES = {
    "drive": (172, 159, 137),
    "gravel": (131, 126, 111),
    "green": (81, 99, 55),
    "stone": (139, 132, 119),
    "soil": (105, 89, 66),
}


class Plot(Base):
    def generate(self):
        # Follow the source ring at the original elevation. Keep it passable,
        # including the vehicle pads, instead of inserting speculative fences.
        typ = self.label
        for triangle in sh.get_parts(
            sh.constrained_delaunay_triangles(
                self.shape.buffer(-0.349, join_style="mitre")
                if self.number == "3880"
                else self.shape
            )
        ):
            a, b, c = np.array(sh.orient_polygons(triangle).exterior.coords)[:3]
            count = max(
                3,
                int(
                    np.linalg.norm(
                        np.roll([a, b, c], 1, axis=0) - [a, b, c], axis=1
                    ).max()
                    / 0.661
                ),
            )

            def v(i, j, a=a, b=b, c=c, count=count):
                x, y = a + (b - a) * i / count + (c - a) * j / count
                return x, y, self.surface(x, y) + 0.069

            for i in range(count):
                for j in range(count - i):
                    tint = (i * 13 + j * 11) % 7 - 3
                    colour = tuple(t + tint for t in TONES[typ])
                    self.poly([v(i, j), v(i + 1, j), v(i, j + 1)], colour, "stone")
                    if i + j < count - 1:
                        self.poly(
                            [v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)], colour, "stone"
                        )


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
