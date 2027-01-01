"""Ancillary buildings with independent roof or map support.

The survey controls footprint, height, slope, facing edge and cover family.
Service openings and garden finishes remain provisional. The small inferred
fittings are shallow decals on the wall plane, with no new collision.
"""

import json
from functools import cache
from pathlib import Path

import numpy as np
from city_lakereturns import Plot as Base
from city_swiftplots import IVORY, WOOD
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/eastservice.json").read_bytes())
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


COVERS = {
    "pale": (155, 151, 143),
    "grey": (114, 112, 105),
    "dark": (78, 78, 76),
    "red": (132, 96, 77),
}
PANEL = {
    "pale": (161, 162, 159),
    "grey": (130, 133, 126),
    "dark": (79, 88, 83),
    "red": (118, 85, 69),
}


class Plot(Base):
    def strip(self, x, z, w, h, c, offset=0.012, role="paint"):
        a, b = x - w * 0.5, x + w * 0.5
        self.poly(
            [
                (a, -offset, z),
                (b, -offset, z),
                (b, -offset, z + h),
                (a, -offset, z + h),
            ],
            c,
            role,
        )

    def fit_panel(self, x, w, h, shade, wide):
        self.strip(x, -0.934, w + 0.12, h + 1.01, IVORY)
        self.strip(x, -0.958, w, h + 0.958, shade, 0.018)
        tint = tuple(max(0, t - 18) for t in shade)
        if wide:
            for z in np.arange(h - 0.164, -0.567, -0.167):
                self.strip(x, z, w, 0.017, tint, 0.025)
            self.strip(x, h - 0.862, 0.147, 0.036, IRON, 0.034)
        else:
            for xi in np.arange(x - w * 0.5 + 0.109, x + w * 0.5 - 0.078, 0.114):
                self.strip(xi, -0.491, 0.013, h + 0.488, tint, 0.025)
            self.strip(x + 0.175, h - 0.871, 0.089, 0.035, IRON, 0.034)

    def lights(self, x, w, top):
        h = min(0.742, top * 0.31)
        self.strip(x, top - h, w, h, IVORY)
        self.strip(
            x, top - h + 0.057, w - 0.092, h - 0.104, (89, 98, 101), 0.023, "glass"
        )
        for dx in np.linspace(-w * 0.5, w * 0.5, 2 + int(w / 0.683))[1:-1]:
            self.strip(x + dx, top - h, 0.047, h, IVORY, 0.037)
        self.strip(x, top - h - 0.044, w + 0.071, 0.052, GREY, 0.031)

    def generate(self, spec):
        typ = spec["unit"]
        axis = spec["axis"]
        finish = spec["cover"]
        panels = typ in ("garden", "low")
        brick = typ == "workshop" or (typ == "garage" and finish == "red")
        colour = WOOD if panels else (149, 93, 64) if brick else GREY
        peak = self.peak if self.pitch else None
        prism(
            self,
            self.shape,
            -1.71,
            self.high,
            colour,
            "brick" if brick else "paint",
            axis,
            peak,
            self.pitch,
            COVERS[finish],
        )
        left, right = -self.width * 0.5, self.width * 0.5
        top = self.high - self.pitch * max(
            abs((x if not axis else 0) - self.peak) for x in (left, right)
        )
        h = min(top - 0.184, 2.232)
        if panels:
            for z in np.arange(0.036, top - 0.034, 0.153):
                self.strip(0, z, self.width - 0.057, 0.013, (96, 70, 52), 0.008)
        if typ == "garage":
            span = self.width / spec["doors"]
            for j in range(spec["doors"]):
                x = left + (j + 0.5) * span
                self.fit_panel(x, span - 0.287, h, PANEL[finish], True)
        elif typ == "workshop":
            self.fit_panel(left + 0.842, 1.026, h, PANEL[finish], False)
            count = max(1, int((self.width - 1.793) / 2.28))
            span = (self.width - 1.692) / count
            for j in range(count):
                self.lights(left + 1.692 + (j + 0.5) * span, span - 0.441, h - 0.087)
        else:
            pos = left + 0.723 if self.width > 2.29 else 0
            self.fit_panel(pos, min(0.896, self.width - 0.314), h, (102, 76, 56), False)
            if pos:
                self.lights(0.622, min(1.253, self.width - 1.612), h - 0.082)
        self.strip(0, top - 0.091, self.width - 0.063, 0.063, DARK, 0.023)


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate(REGISTER[key])
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
