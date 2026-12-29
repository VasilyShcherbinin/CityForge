"""Named sites matched to street photographs. See photos/front-check.json."""

import numpy as np

from .district import BASE, edges, sheet
from .roofs import _pitch
from .streets import DARK, WHITE, drawing, panel, window

SAND = (205, 194, 172)
GLASS = (48, 76, 89)
BRICK = (129, 78, 58)
ZINC = (172, 178, 180)
BLUE = (38, 108, 159)
SEA = "way/251061517"
BBC = "way/251430776"
KUTI = "way/30914539"
STORE = "way/191972366"
GYM = "way/191973286"
WORKS = "way/183492583"
CAR = "way/345727075"
HOTEL = "way/30063400"
WOOL = "way/88272970"
CASINO = "way/78342749"
PUB = "way/98935883"
MAST = "way/704358239"
STYLES = {
    WOOL: ((148, 139, 117), 2),
    CASINO: (WHITE, 3),
    PUB: ((215, 211, 163), 2),
    MAST: (SAND, 3),
    "way/48197567": (BRICK, 4),
    SEA: (SAND, 0),
    BBC: (SAND, 2),
    KUTI: (WHITE, 2),
    STORE: (WHITE, 0),
    GYM: (ZINC, 0),
    CAR: (DARK, 0),
    WORKS: (ZINC, 0),
    HOTEL: ((140, 122, 104), 5),
    "way/27896451": (ZINC, 7),
    "way/251066995": (SAND, 4),
    "way/251744539": (BRICK, 4),
    "way/251744543": ((123, 137, 133), 4),
    "way/184267149": ((163, 128, 88), 5),
    "way/168318588": (BRICK, 1),
}
IDS = set(STYLES)


def build(m, p, h, tags, eye):
    key = tags["osm_id"]
    color, levels = STYLES[key]
    pitch = key in {WOOL, PUB, WORKS, STORE, "way/168318588"}
    rise = min(2.7, h * 0.32) if pitch else 0
    if key == PUB:
        h = max(h, 7.6)
    z = h - rise
    sides = list(edges(p.exterior))

    def score(edge):
        a, u, w = edge
        delta = eye - a - u * w / 2
        d = np.linalg.norm(delta)
        return (
            delta @ np.array([u[1], -u[0]]) / max(d, 0.1)
            + min(w, 10) * 0.08
            - d * 0.018
        )

    front = max(sides, key=score)
    if key == WOOL:
        # Two angled OSM segments form the southern gable. Give them one opening.
        points = np.array(p.exterior.coords)[:-1]
        pair = points[np.argsort(points[:, 1])[:3]]
        left, right = pair[pair[:, 0].argmin()], pair[pair[:, 0].argmax()]
        direction = (right - left) / np.linalg.norm(right - left)
        door = drawing(m, pair[np.argsort(pair[:, 0])[1]], direction)
        door.origin[2] = BASE
        radius = 1.65
        door.shape(
            [(-radius, 0), (radius, 0)]
            + [
                (radius * np.cos(a), 2.1 + radius * np.sin(a))
                for a in np.linspace(0, np.pi, 18)
            ],
            0.03,
            0.21,
            DARK,
        )
        panel(door, 0, z * 0.53, 2.75, z * 0.45, 0.27, GLASS)
        for x in (-4.45, 4.45):
            for y in (1.25, z * 0.64):
                window(door, x, y, 1.2, 1.52, d=-0.10, trim=DARK)
    for edge in sides:
        a, u, w = edge
        f = drawing(m, a + u * w / 2, u)
        f.origin[2] = BASE
        m.group = "Masonry" if color == BRICK or key == "way/184267149" else "Cladding"
        f.rect(0, 0, w, z, -0.14, 0.14, color)
        if w < 2.2:
            continue
        f.rect(0, z - 0.2, w, 0.21, 0, 0.18, DARK)
        if key == WOOL:
            if w < 18:
                continue
            for x in np.arange(-w / 2 + 2.65, w / 2 - 1, 5):
                if abs(x) < 2.6:
                    continue
                for v in (0.14, 0.65):
                    window(f, x, z * v, 1.14, 1.32, trim=DARK)
            continue
        if key == PUB:
            for v in (0.2, z * 0.5, z - 0.35):
                f.rect(0, v, w, 0.26, 0, 0.19, DARK)
            if edge is front:
                f.rect(0, 2.3, w, 0.22, 0, 1.55, DARK)
                f.rect(0, 0, 1.36, 2.3, 0, 0.15, DARK)
        if key == MAST and edge is front:
            f.rect(0, 0, w, z, 0.01, 0.09, WHITE)
            f.rect(0, 0, w * 0.7, z * 0.89, 0.1, 0.11, GLASS)
            for x in np.linspace(-0.34 * w, 0.34 * w, 7):
                f.rect(x, 0, 0.09, z * 0.89, 0.21, 0.08, DARK)
            continue
        if key == CASINO and edge is front:
            for x in np.linspace(-w * 0.4, w * 0.4, 5):
                f.arch(x, 0, min(2.1, w * 0.15), z * 0.4, 0.16)
            f.rect(0, z * 0.42, w, 0.22, 0, 0.4, WHITE)
            for v in [0.45, 0.73]:
                for x in np.linspace(-w * 0.4, w * 0.4, 6):
                    window(f, x, v * z, 1.25, z * 0.21)
            continue
        if key == SEA:
            for v in np.arange(0.6, z - 0.1, 0.6):
                panel(f, 0, v, w, 0.027, 0.02, (135, 127, 110))
            if w >= 9 and u[1] > 0.5:
                f.shape(
                    [(-w * 0.42, 0.2), (w * 0.39, 0.2), (w * 0.39, z * 0.9)],
                    0.04,
                    0.09,
                    GLASS,
                )
                for x in np.arange(0.08, 1, 0.08):
                    f.rect(
                        w * (-0.42 + x * 0.81),
                        0.2,
                        0.06,
                        x * (z * 0.9 - 0.2),
                        0.13,
                        0.04,
                        DARK,
                    )
            continue
        if not levels:
            if key == GYM:
                for v in [0.14, 0.62]:
                    panel(f, 0, v * z, w, z * 0.19, 0.035, WHITE)
            else:
                for x in np.arange(-w / 2 + 0.3, w / 2, 0.67):
                    panel(f, x, z * 0.35, 0.036, z * 0.61, 0.025, (122, 128, 134))
            if edge is front:
                if key in {CAR, WORKS}:
                    for x in [-w * 0.21, w * 0.21]:
                        f.rect(x, 0, w * 0.35, z * 0.61, 0, 0.12, (29, 31, 33))
                        for y in np.arange(0.1, z * 0.61, 0.33):
                            panel(f, x, y, w * 0.34, 0.052, 0.15, ZINC)
                else:
                    f.rect(0, 0, w * 0.62, z * 0.45, 0, 0.12, GLASS)
                    for x in np.arange(-w * 0.3, w * 0.31, 1.4):
                        f.rect(x, 0, 0.09, z * 0.45, 0.12, 0.1, DARK)
                f.rect(
                    0,
                    z * 0.66,
                    w * 0.48,
                    z * 0.19,
                    0,
                    0.16,
                    BLUE if key == STORE else (184, 124, 56) if key == CAR else DARK,
                )
            continue
        step = z / levels
        bays = max(1, round(w / 3.2))
        for i in range(levels):
            if key == HOTEL:
                f.rect(0, i * step + 0.07, w, 0.28, 0, 0.23, DARK)
            if i == 0 and key in {
                "way/27896451",
                "way/251744539",
                "way/251744543",
                "way/168318588",
            }:
                f.rect(0, 0, w, step * 0.82, 0, 0.07, GLASS)
                f.rect(
                    0,
                    step * 0.78,
                    w,
                    0.64,
                    0,
                    0.42,
                    (115, 31, 51) if key == "way/251744539" else DARK,
                )
                for x in np.arange(-w * 0.49, w * 0.5, 2):
                    f.rect(x, 0, 0.08, step * 0.78, 0.07, 0.1, WHITE)
                continue
            for j in range(bays):
                x = w * ((j + 0.5) / bays - 0.5)
                if key in {
                    "way/27896451",
                    "way/251066995",
                    "way/251744543",
                    "way/48197567",
                }:
                    panel(
                        f,
                        x,
                        i * step + step * 0.21,
                        w / bays,
                        step * 0.52,
                        0.04,
                        GLASS,
                        "Glass",
                    )
                    f.rect(
                        x, i * step + step * 0.21, 0.07, step * 0.52, 0.05, 0.07, WHITE
                    )
                else:
                    window(
                        f,
                        x,
                        i * step + 0.24 * step,
                        min(1.64, w / bays * 0.54),
                        step * 0.52,
                        trim=WHITE if key != HOTEL else DARK,
                    )
    if key == BBC:
        f = drawing(m, np.array([-1251, 1369]), np.array([-0.37, 0.929]))
        f.origin[2] = BASE
        f.shape([(-6, 0), (6, 0), (6, z), (0, z + 4), (-6, z)], -4, 4.3, GLASS)
        for x in range(-6, 7):
            f.rect(x, 0, 0.13, z + 4 - abs(x) * 2 / 3, 0.3, 0.12, DARK)
        for y in range(2, int(z) + 1, 2):
            f.rect(0, y, 12, 0.11, 0.32, 0.08, DARK)
        for sign in [-1, 1]:
            f.line((sign * 6, z), (0, z + 4), 0.42, 0.51, SAND)
        m.beam((-1251, 1369, BASE + z + 4), (-1251, 1369, BASE + z + 9), 0.09, DARK)
    m.group = "Roofs"
    if pitch:
        _, u, length = max(
            edges(p.minimum_rotated_rectangle.exterior), key=lambda e: e[2]
        )
        axis = np.array([-u[1], u[0]])
        _pitch(
            m,
            p,
            axis,
            np.asarray(p.minimum_rotated_rectangle.centroid.coords[0]) @ axis,
            p.minimum_rotated_rectangle.area / (2 * length),
            z,
            rise,
            (89, 81, 76),
            color,
        )
    else:
        sheet(m, p, BASE + h, (112, 107, 100))
    if key == KUTI:
        x, y = p.centroid.coords[0]
        m.group = "Stonework"
        m.drum(x, y, 7, BASE + h, 7, BASE + h + 1, WHITE, 16)
        for i in range(8):
            s, t = i * np.pi / 16, (i + 1) * np.pi / 16
            m.drum(
                x,
                y,
                7 * np.cos(s),
                BASE + h + 1 + 5 * np.sin(s),
                max(0.1, 7 * np.cos(t)),
                BASE + h + 1 + 5 * np.sin(t),
                WHITE,
                24,
            )
        return h + 6
    return h + 9 if key == BBC else h
