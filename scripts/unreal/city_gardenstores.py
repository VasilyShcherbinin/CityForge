"""Garden stores and garages off Gainsford Road and Surrey Road."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import DARK, FRAME, IVORY, WHITE
from city_stmary import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/gardenstores.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


# Register roof triples hold a peak height, ridge offset and pitch for
# gables. Mono-pitches use intercept, x gradient and y gradient.
GABLES = {"wide", "ash", "red", "coal"}
CEDAR = (140, 91, 66)
RUSSET = (136, 56, 38)
FELT = (86, 85, 81)
MOSS = (76, 92, 77)
GLINT = (170, 168, 160)
CHARCOAL = (59, 59, 62)
PALE = (197, 193, 180)
WALL = {
    "cedar": CEDAR,
    "long": (143, 119, 91),
    "hut": (128, 93, 58),
    "deckhut": (126, 106, 86),
    "wide": PALE,
    "grey": (115, 130, 141),
    "small": (115, 88, 68),
    "ash": (163, 143, 114),
    "lean": (118, 97, 76),
    "red": RUSSET,
    "coal": IVORY,
    "roller": WHITE,
    "neighbour": PALE,
    "rust": (126, 71, 57),
    "render": (193, 189, 173),
    "wood": (103, 90, 71),
}
DOOR = {
    "coal": CHARCOAL,
    "red": (155, 53, 34),
    "wide": MOSS,
    "roller": (205, 206, 201),
    "neighbour": (68, 59, 47),
    "ash": (84, 81, 77),
    "cedar": (152, 107, 80),
    "rust": (119, 61, 43),
}


class Plot(Terrace):
    def surface_level(self, x, y):
        if self.style in GABLES:
            return self.high - abs(x - self.peak) * self.pitch
        return self.high + x * self.peak + y * self.pitch

    def sides(self, y):
        wall = WALL[self.style]
        level = self.surface_level
        w = self.width / 2
        if self.style in GABLES:
            prism(
                self,
                self.shape,
                -1.565,
                self.high,
                wall,
                "paint",
                0,
                self.peak,
                self.pitch,
                (112, 105, 99) if self.style == "red" else FELT,
            )
            # Deep verge around the front gable. Return each edge over the face.
            for x in (-w - 0.056, w + 0.056):
                pts = [(x, 0, level(x, 0)), (self.peak, 0, self.high)]
                beam(self, *pts, 0.067, CHARCOAL, 6)
                a, b = sorted((x, self.peak))
                self.poly(
                    [
                        (i, j, level(i, j) + 0.011)
                        for i, j in ((a, -0.124), (b, -0.124), (b, 0.017), (a, 0.017))
                    ],
                    FELT,
                    "paint",
                )
                self.poly(
                    [
                        (i, -0.125, level(i, 0) + dz)
                        for i, dz in ((a, -0.092), (b, -0.092), (b, 0.018), (a, 0.018))
                    ],
                    DARK,
                    "paint",
                )
            if self.style == "red":
                for j in np.arange(0.16, 5.63, 0.303):
                    for x in (-w, w):
                        beam(
                            self,
                            (self.peak, j, self.high),
                            (x, j, level(x, j)),
                            0.024,
                            FELT,
                            5,
                        )
            return
        # Clip front yard polygons first. Open paving in the survey should
        # not be swallowed by the shed roof in the rear of the same parcel.
        clip = self.shape
        if y:
            clip = clip.intersection(sh.box(-5, y, 5, 10))
            for i, j in pairwise(np.linspace(-w + 0.021, w - 0.021, 5)):
                for a, b in pairwise(np.linspace(0.017, y, 4)):
                    self.poly(
                        [
                            (x, t, self.surface(x, t) + 0.064)
                            for x, t in ((i, a), (j, a), (j, b), (i, b))
                        ],
                        (157, 151, 137),
                        "stone",
                    )
        ring = sh.orient_polygons(clip).exterior.coords
        for a, b in pairwise(ring):
            self.poly(
                [(*a, -1.689), (*b, -1.689), (*b, level(*b)), (*a, level(*a))],
                wall,
                "paint",
            )
            beam(
                self,
                (*a, level(*a)),
                (*b, level(*b)),
                0.051,
                GLINT if self.style in ("roller", "rust", "cedar") else CHARCOAL,
                6,
            )
        self.poly(
            [(*a, level(*a)) for a in ring[:-1]],
            GLINT if self.style in ("rust", "roller") else FELT,
            "paint",
        )

    def generate(self):
        s = self.style
        y = {"cedar": 2.211, "small": 1.642}.get(s, 0)
        self.sides(y)
        w = self.width
        garage = s in GABLES or s in ("roller", "neighbour")
        span = (
            w - 0.264
            if garage
            else min(w * 0.73, 1.731 if s in ("long", "wood", "deckhut") else 0.856)
        )
        x = {
            "cedar": 0.717,
            "long": -0.522,
            "deckhut": 0.367,
            "wood": 0.501,
            "render": -0.318,
        }.get(s, 0)
        if s == "cedar":
            span = 0.669
            for z in np.arange(0.194, 2.274, 0.129):
                self.box(0.001, y - 0.015, z, w, 0.037, 0.021, (116, 78, 52), "paint")
            opening(self, -0.342, -y + 0.095, 1.163, 1.166, 0.523, 3, 1, (111, 75, 48))
        left, right = x - span / 2, x + span / 2
        base = self.surface(x, y) + (0.117 if y else 0.047)
        head = min(self.surface_level(t, y) for t in (left, right)) - 0.115
        head = min(head, base + (2.342 if garage else 2.009))
        colour = DOOR.get(s, (110, 83, 58))
        jamb = IVORY if s in ("coal", "roller", "ash", "wide") else (81, 65, 55)
        # Let the plinth run below terrain on the falling side of the drive.
        self.box(
            x,
            y - 0.079,
            base - 0.617,
            span + 0.18,
            0.348,
            0.62,
            (147, 142, 133),
            "stone",
        )
        for i in (left - 0.035, right + 0.035):
            self.box(
                i,
                y - 0.053,
                base - 0.246,
                0.077,
                0.109,
                head - base + 0.319,
                jamb,
                "paint",
            )
        self.box(x, y - 0.056, head, span + 0.146, 0.107, 0.079, jamb, "paint")
        self.box(x, y - 0.051, base, span, 0.113, head - base, colour, "paint")
        if s == "roller":
            for z in np.arange(base + 0.106, head, 0.083):
                self.box(x, y - 0.113, z, span, 0.022, 0.016, GLINT, "paint")
            self.box(
                0, y - 0.106, head + 0.043, span + 0.193, 0.217, 0.135, WHITE, "paint"
            )
            self.box(x, y - 0.115, base, span, 0.03, 0.052, CHARCOAL, "paint")
            self.run(0)
            opening(self, 0, 0.062, 1.29, 1.082, 0.866, 2, 1, WHITE)
            self.angles.pop()
            return
        if s != "coal":
            shade = tuple(max(0, c - 19) for c in colour)
            for i in np.arange(left + 0.103, right - 0.039, 0.119):
                self.box(i, y - 0.109, base, 0.014, 0.021, head - base, shade, "paint")
        centre = span > 1.49
        if centre:
            self.box(x, y - 0.114, base, 0.035, 0.034, head - base, FRAME, "paint")
        for i in [left, right] if centre else [right]:
            for h in (0.194, 0.847):
                self.box(
                    i + (0.115 if i == left else -0.115),
                    y - 0.134,
                    base + (head - base) * h,
                    0.225,
                    0.029,
                    0.033,
                    FRAME,
                    "paint",
                )
        self.box(
            x + 0.071 if centre else left + 0.089,
            y - 0.143,
            base + 0.918,
            0.093,
            0.058,
            0.037,
            DARK,
            "paint",
        )


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
