"""Small Southampton homes. Street examples constrain types, not individual details."""

import itertools
import math
from collections import defaultdict

import numpy as np

from .district import BASE, edges

BAY_STREETS = {
    "Bryanston Road",
    "Oak Road",
    "Inkerman Road",
    "Northumberland Road",
    "Swift Road",
    "Derby Road",
    "Church Road",
    "Florence Road",
    "Obelisk Road",
}
QUAY = {
    "White Star Place",
    "Carpathia Drive",
    "Vosper Road",
    "John Thornycroft Road",
    "Thornycroft Avenue",
    "Joiners Mews",
    "Defender Road",
    "Oswald Road",
}
CLASSICAL = {
    "Oxford Street",
    "Latimer Street",
    "Queen's Terrace",
    "Terminus Terrace",
    "Bernard Street",
}
MODERN = {
    "Vineyard Close",
    "Swanage Close",
    "Norton Close",
    "St Matthews Close",
    "Golden Grove",
    "Howell Close",
    "Cossack Green",
    "Carolyn Close",
    "Rudd Way",
}
CREAM = (230, 219, 196)
WHITE = (246, 243, 232)
LEAD = (62, 66, 71)
RED = (156, 74, 52)
BRICK = (174, 93, 64)
BUFF = (188, 147, 108)
BLUE = (133, 156, 171)
GLASS = [(45, 66, 77), (61, 86, 96), (58, 71, 83), (80, 95, 102)]


class Panels:
    """Batch quads per material, avoiding thousands of separate tiny mesh allocations."""

    def __init__(self):
        self.layers = defaultdict(list)
        self.openings = defaultdict(dict)

    def wall(self, a, u):
        self.a, self.b = a
        self.dx, self.dy = u
        self.key = (self.a, self.b, self.dx, self.dy)

    def point(self, x, z, d):
        return (
            self.a + self.dx * x + self.dy * d,
            self.b + self.dy * x - self.dx * d,
            z + BASE,
        )

    def strip(self, left, right, bottom, top, d0, d1, c, group="Joinery"):
        self.layers[group, c].extend(
            (
                self.point(left, bottom, d0),
                self.point(right, bottom, d1),
                self.point(right, top, d1),
                self.point(left, top, d0),
            )
        )

    def rect(self, x, z, w, h, d, c, group="Joinery"):
        self.strip(x - w / 2, x + w / 2, z, z + h, d, d, c, group)

    def surface(self, width, eave, colour, group):
        """Fill horizontal wall courses around disjoint rows of openings."""
        bottom = 0
        for (z, top), spans in sorted(self.openings[self.key].items()):
            if z > bottom:
                self.strip(0, width, bottom, z, 0, 0, colour, group)
            left = 0
            for a, b in sorted(spans):
                if a > left:
                    self.strip(left, a, z, top, 0, 0, colour, group)
                left = b
            if left < width:
                self.strip(left, width, z, top, 0, 0, colour, group)
            bottom = top
        if bottom < eave:
            self.strip(0, width, bottom, eave, 0, 0, colour, group)

    def recess(self, x, z, w, h, frame):
        """Cut a front opening and return the glazing depth inside its reveals."""
        depth = -0.115
        left, right = x - w / 2, x + w / 2
        top = z + h
        self.openings[self.key].setdefault((z, top), []).append((left, right))
        # The inset tapers to a smaller opening at the back of the reveal.
        self.strip(left, left + 0.055, z, top, 0, depth, frame)
        self.strip(right - 0.055, right, z, top, depth, 0, frame)
        self.layers["Joinery", LEAD].extend(
            (
                self.point(left + 0.055, top, depth),
                self.point(right - 0.055, top, depth),
                self.point(right, top, 0),
                self.point(left, top, 0),
            )
        )
        self.layers["Stonework", CREAM].extend(
            (
                self.point(left, z, 0),
                self.point(right, z, 0),
                self.point(right - 0.055, z, depth),
                self.point(left + 0.055, z, depth),
            )
        )
        return depth

    def ledge(self, x, z, w, h, depth):
        a, b = x - w / 2, x + w / 2
        self.strip(a, b, z, z + h, depth, depth, CREAM, "Stonework")
        self.strip(a, a, z, z + h, 0, depth, CREAM, "Stonework")
        self.strip(b, b, z, z + h, depth, 0, CREAM, "Stonework")
        self.layers["Stonework", CREAM].extend(
            (
                self.point(a, z + h, depth),
                self.point(b, z + h, depth),
                self.point(b, z + h, 0),
                self.point(a, z + h, 0),
            )
        )

    def flush(self, m):
        for (name, colour), vertices in self.layers.items():
            m.group = name
            faces = np.arange(0, len(vertices), 4)[:, None] + np.array(
                [0, 1, 2, 0, 2, 3]
            )
            m.put(vertices, faces.reshape(-1, 3), colour)


def _light(f, x, z, w, h, glass, front=True, modern=False):
    frame = LEAD if modern else WHITE
    if not front:
        f.rect(x, z, w + 0.11, h + 0.11, 0.032, frame)
        f.rect(x, z + 0.055, w, h, 0.055, glass, "Glass")
        return
    d = f.recess(x, z, w + 0.11, h, frame)
    f.rect(x, z, w, h, d, glass, "Glass")
    f.rect(x, z + h * 0.59, w, 0.055, d + 0.024, frame)
    if w > 1.3:
        f.rect(x, z, 0.055, h, d + 0.027, frame)
    f.ledge(x, z - 0.095, w + 0.24, 0.095, 0.135)
    f.rect(x, z + h, w + 0.23, 0.105, 0.025, frame)


def _bay(f, x, width, step, glass, square):
    """Splayed or box bay below a shallow projecting cap."""
    half = width / 2
    s = half * (0.91 if square else 0.61)
    depth = min(0.54, half * 0.48)
    height = step * 0.81
    points = [(x - half, 0.01), (x - s, depth), (x + s, depth), (x + half, 0.01)]
    for (a, d), (b, e) in itertools.pairwise(points):
        f.strip(a, b, 0, height, d, e, CREAM, "Stonework")
        gap = 0.09
        f.strip(
            a + (b - a) * gap,
            b - (b - a) * gap,
            height * 0.32,
            height * 0.91,
            d + (e - d) * gap + 0.025,
            e - (e - d) * gap + 0.025,
            glass,
            "Glass",
        )
        f.strip(a, b, height * 0.72, height * 0.74, d + 0.03, e + 0.03, WHITE)
        f.strip(a, b, height, height + 0.102, d, e, LEAD)
    f.rect(x, height * 0.32, 0.055, height * 0.59, depth + 0.05, WHITE)
    f.layers["Roof_tiles", LEAD].extend(
        f.point(a, height + 0.102, d) for a, d in points
    )


def _entry(f, x, step, door, arched):
    h = min(step * 0.78, 2.25, step - (0.52 if arched else 0.25))
    f.ledge(x, 0, 1.23, 0.095, 0.29)
    f.rect(x, 0, 1.04, h + 0.094, 0.03, CREAM, "Stonework")
    f.rect(x, 0.036, 0.884, h - 0.036, 0.057, door)
    f.rect(x, h * 0.65, 0.65, h * 0.27, 0.067, GLASS[1], "Glass")
    f.rect(x, h * 0.41, 0.34, 0.069, 0.078, BUFF)
    if arched:
        for i in range(6):
            a, b = math.pi * i / 6, math.pi * (i + 1) / 6
            f.layers["Stonework", CREAM].extend(
                f.point(x + r * math.cos(t), h + 0.08 + r * 0.68 * math.sin(t), 0.09)
                for r, t in ((0.57, a), (0.57, b), (0.42, b), (0.42, a))
            )
    else:
        f.rect(x, h + 0.088, 1.27, 0.127, 0.101, LEAD)


def build(m, p, h, tags, eye, roof, shared):
    """Emit the envelope up to the eaves. The roof is added by the district builder."""
    eave = roof["eave"] if roof else h
    road = tags.get("addr:street") or tags.get("survey_street", "")
    number = str(tags.get("addr:housenumber", ""))
    oxford = road == "Oxford Street" and number.isdigit() and 10 <= int(number) <= 16
    classical = oxford or (road in CLASSICAL and h >= 9)
    modern = road in MODERN or road in QUAY
    if classical:
        colour = CREAM
    elif road in QUAY:
        colour = m.rng.choice([CREAM, BLUE, BUFF, BRICK])
    elif road in BAY_STREETS:
        colour = m.rng.choice([RED, RED, BRICK, BRICK, CREAM])
    else:
        colour = m.rng.choice([RED, BRICK, BRICK, BUFF, CREAM])
    group = "Masonry" if colour in (RED, BRICK, BUFF) else "Cladding"
    count = str(tags.get("building:levels", ""))
    levels = 1 if tags["building"] == "bungalow" else min(4, max(1, round(eave / 2.91)))
    if count.isdigit() and 2.13 * int(count) <= eave <= 4.6 * int(count):
        levels = int(count)
    if oxford:
        levels = 3
    step = eave / levels
    f = Panels()
    visible = []
    walls = list(edges(p.exterior))
    for a, u, w in walls:
        if w < 1.46 or shared(a, u, w):
            continue
        n = np.array([u[1], -u[0]])
        delta = eye - a - u * (w / 2)
        distance = np.linalg.norm(delta)
        score = (delta @ n) / max(0.1, distance) - distance * 0.035 + min(w, 4) * 0.09
        visible.append((score, a, u, w, n))
    for ring in p.interiors:
        for a, u, w in edges(ring):
            f.wall(a, u)
            f.rect(w / 2, 0, w, eave, 0, colour, group)
    if visible and step > 1.75:
        _, a, u, w, n = max(visible, key=lambda wall: wall[0])
        f.wall(a, u)
        f.rect(w / 2, eave - 0.144, w, 0.144, 0.073, WHITE if modern else LEAD)
        f.rect(w / 2, 0, w, 0.24, 0.015, RED if road in QUAY else LEAD)
        if classical:
            f.rect(w / 2, step - 0.08, w, 0.15, 0.092, WHITE, "Stonework")
            f.rect(w / 2, eave - 0.36, w, 0.18, 0.11, WHITE, "Stonework")
        # Alternate entrances on paired plots without assigning a door to a party wall.
        right = number.isdigit() and (int(number) // 2) % 2
        x = w - 0.82 if right else 0.82
        _entry(
            f,
            x,
            step,
            m.rng.choice([LEAD, (41, 65, 83), (41, 79, 67), (112, 45, 33)]),
            classical,
        )
        if w > 2.94:
            cx = w / 2 + (-0.77 if right else 0.77)
            if (
                not modern
                and not classical
                and w > 3.55
                and (road in BAY_STREETS or m.rng.random() < 0.32)
            ):
                _bay(
                    f,
                    cx,
                    min(w - 1.97, 2.66),
                    step,
                    m.rng.choice(GLASS),
                    road == "Inkerman Road",
                )
            elif road in QUAY and w > 4.25:
                f.rect(
                    cx, 0.01, min(2.72, w - 1.93), min(step * 0.8, 2.35), 0.056, LEAD
                )
                for i in range(1, 5):
                    f.rect(
                        cx,
                        i * min(step * 0.16, 0.47),
                        min(2.6, w - 2.0),
                        0.04,
                        0.07,
                        BUFF,
                    )
            else:
                _light(
                    f,
                    cx,
                    step * 0.235,
                    min(1.67, w - 2.05),
                    step * 0.52,
                    m.rng.choice(GLASS),
                    modern=modern,
                )
        bays = 1 if oxford else max(1, min(4, round(w / 2.55)))
        for i in range(1, levels):
            for j in range(bays):
                centre = (j + 0.5) * w / bays
                span = min(1.71, w / bays * 0.58)
                _light(
                    f,
                    centre,
                    step * (i + 0.21),
                    span,
                    step * 0.54,
                    m.rng.choice(GLASS),
                    modern=modern,
                )
                if i == 1 and ((oxford and right) or road in QUAY):
                    f.rect(centre, step + 0.92, span + 0.24, 0.055, 0.21, LEAD)
                    for k in np.linspace(-0.5, 0.5, 6):
                        f.rect(
                            centre + k * (span + 0.17),
                            step + 0.49,
                            0.032,
                            0.45,
                            0.21,
                            LEAD,
                        )
        # A terrace frontage can be split by a setback or redundant map vertex.
        # Never give the additional segments another entrance or random draws.
        midpoint = a + u * w / 2
        secondary = []
        for score, b, v, width, normal in visible:
            centre = b + v * width / 2
            if (
                b is not a
                and normal @ n > 0.8
                and abs((centre - midpoint) @ n) < 2.6
                and (eye - centre) @ normal > 0
            ):
                secondary.append((score, b, v, width))
        for _, b, v, width in sorted(secondary, key=lambda item: item[0], reverse=True)[
            :2
        ]:
            f.wall(b, v)
            f.rect(
                width / 2, eave - 0.144, width, 0.144, 0.073, WHITE if modern else LEAD
            )
            f.rect(width / 2, 0, width, 0.24, 0.015, RED if road in QUAY else LEAD)
            columns = 2 if width > 4.25 else 1
            for i in range(levels):
                for j in range(columns):
                    _light(
                        f,
                        (j + 0.5) * width / columns,
                        step * (i + 0.21),
                        min(1.71, width / columns * 0.58),
                        step * 0.54,
                        GLASS[(i + j) % len(GLASS)],
                        modern=modern,
                    )
        rear = [wall for wall in visible if wall[-1] @ n < -0.7]
        if rear:
            _, a, u, w, _ = max(rear, key=lambda wall: wall[3])
            f.wall(a, u)
            f.rect(w / 2, eave - 0.14, w, 0.14, 0.064, LEAD)
            bays = 2 if w > 4.1 else 1
            for i in range(levels):
                for j in range(bays):
                    _light(
                        f,
                        (j + 0.5) * w / bays,
                        step * (i + 0.24),
                        min(1.32, w / bays * 0.57),
                        step * 0.5,
                        m.rng.choice(GLASS),
                        False,
                        modern,
                    )
    for a, u, w in walls:
        f.wall(a, u)
        f.surface(w, eave, colour, group)
    f.flush(m)
    return colour
