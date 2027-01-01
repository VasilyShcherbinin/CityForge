"""St Mary Street. Source eras, face assignments and open yard limits in mary.json."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from match_queens import BLUE, INK, WHITE
from old_west import lights
from port_canal import trim
from precinct_north import frame, logo, panel
from west_bugle import zone

FRONTS = {
    185309006: (2, 3),
    185305656: (0, 1),
    185305672: (0, 1),
    185305678: (1, 2),
    190393840: (5, 6),
    190393756: (2, 3),
    190393829: (0, 1),
    190393749: (0, 1),
    190393770: (5, 6),
    190393731: (5, 6),
    190393807: (15, 0),
    190393817: (5, 7),
    190393848: (5, 6),
    190393838: (4, 5),
}
KEYS = REPLACE = {"way/" + str(k) for k in FRONTS}
RED = (136, 74, 53)
CREAM = (215, 199, 167)
BROWN = (114, 81, 58)
GREY = (150, 149, 141)
GREEN = (18, 96, 76)
ORANGE = (181, 62, 37)
YELLOW = (221, 176, 61)


@lru_cache
def plans():
    return {
        v["id"]: np.array(v["outline"][0])
        for v in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if v["id"] in KEYS
    }


def area(m, poly, rect, top, col=RED, ridge=None, axis=1):
    zone(
        m,
        poly,
        rect,
        4.137,
        top,
        top if ridge is None else ridge,
        col,
        "paint" if col in [CREAM, WHITE, GREY] else "brick",
        axis,
    )


def sash(m, x, z, w=1.22, h=1.69, c=WHITE):
    trim(m, x, 0.091, z - 0.044, w + 0.137, h + 0.12, INK, 0.117)
    lights(m, x, 0.129, z, w, h, 1 if w < 1.42 else 2, 2, c)
    trim(m, x, 0.221, z - 0.128, w + 0.264, 0.139, c, 0.25)


def shop(m, x, w, title, colour, base=5.17, head=8.43):
    trim(m, x, 0.157, base - 0.47, w, head - base + 0.471, colour, 0.189)
    n = max(3, round(w / 1.66))
    for i in range(n):
        s = x + w * ((i + 0.5) / n - 0.5)
        gap = 0 if i == 1 else 0.331
        lights(
            m,
            s,
            0.177,
            base + gap,
            w / n - 0.119,
            head - base - 0.871 - gap,
            1,
            1,
            WHITE,
        )
        if i == 1:
            trim(m, s - 0.178, 0.241, base + 0.724, 0.042, 0.57, WHITE, 0.084)
    trim(m, x, 0.362, head - 0.748, w, 0.759, colour, 0.433)
    if title:
        logo(m, title, x, 0.391, head - 0.37, w - 0.092, 0.67, WHITE, colour)
    trim(m, x, 0.426, head + 0.006, w, 0.095, WHITE, 0.464)


def barbers(m, p, w):
    area(m, p, (-1, -0.05, 38, 12.24), 13.96, RED, 16.7)
    step = w / 10
    for i in range(10):
        x = (i + 0.5) * step
        if i in (3, 4):
            trim(m, x, 0.377, 8.15, step - 0.065, 5.972, RED, 0.412, "brick")
            m.poly(
                [
                    (x - step * 0.495, -0.378, 14.098),
                    (x + step * 0.495, -0.378, 14.098),
                    (x, -0.378, 15.752),
                ],
                RED,
                "brick",
            )
            trim(m, x, 0.531, 8.494, 2.309, 4.791, GREY, 0.172)
            for z in [8.919, 11.597]:
                lights(m, x, 0.591, z, 2.101, 1.533, 3, 2, WHITE)
            shop(m, x, step, "", WHITE if i == 3 else INK, 4.981, 8.226)
            if i == 3:
                logo(
                    m, "BARBER SHOP", x, 0.439, 7.849, step - 0.201, 0.612, BLUE, WHITE
                )
        else:
            for z in [8.913, 11.632]:
                sash(m, x, z, 1.166, 1.393)
            if i in (2, 5, 8):
                lights(m, x, 0.091, 5.162, 1.38, 2.315, 2, 2, WHITE)
                trim(m, x, 0.29, 7.588, 1.927, 0.156, GREY, 0.343)
            else:
                shop(m, x, step, "", RED if i >= 6 else INK, 5.056, 8.164)


def lucky(m, k, p, w):
    if k == 656:
        area(m, p, (-0.12, -0.09, 11, 13), 14.32, BROWN)
        trim(m, w * 0.5, 0.156, 14.182, w, 0.139, INK, 0.192)
        for x in [w * 0.212, w * 0.718]:
            for z in (9.188, 12.04):
                sash(m, x, z, 1.617, 1.523)
                trim(m, x, 0.159, z + 1.55, 1.862, 0.212, WHITE, 0.192)
        shop(m, w * 0.253, w * 0.506, "LUCKY 13", GREEN, 4.798, 8.602)
        shop(m, w * 0.753, w * 0.492, "", ORANGE, 4.798, 8.602)
        for x in [w * 0.514, w * 0.989]:
            trim(m, x, 0.259, 4.792, 0.074, 9.484, INK, 0.293)
    elif k == 672:
        area(m, p, (-0.1, -0.2, 9, 18.94), 12.664, BROWN, 15.044)
        trim(m, w * 0.5, 0.137, 4.604, w, 3.782, CREAM, 0.16)
        for x in (1.754, 4.151, 6.556):
            m.angles.append((0, 0, -0.147))
            sash(m, x, 5.494, 1.612, 1.887)
            m.angles.pop()
            sash(m, x, 9.419, 1.748, 1.895)
        for x in (1.89, 5.51):
            m.box(x, 1.048, 12.613, 1.823, 2.328, 1.827, BROWN, "brick")
            m.angles.append((0, 0, -0.141))
            sash(m, x, 12.81, 1.296, 1.351)
            m.angles.pop()
            trim(m, x, 0.276, 14.391, 2.092, 0.147, INK, 2.45)
    else:
        area(m, p, (-1, -1, 3.8, 19), 10.328, WHITE)
        area(m, p, (3.8, -0.361, 11.98, 19), 12.354, RED, 17.313, 0)
        for x in (1.92, 5.187, 8.613):
            sash(m, x, 5.592, 1.821, 2.052)
            if x > 3:
                sash(m, x, 9.423, 1.533, 1.795)
        trim(m, 7.573, 0.557, 10.581, 3.746, 4.267, CREAM, 0.596)
        for z in (10.831, 13.016):
            lights(m, 7.573, 0.589, z, 3.326, 1.605, 3, 2, WHITE)
        trim(m, 4.361, 0.354, 8.491, 0.846, 8.169, BROWN, 1.239, "brick")
        trim(m, 4.361, 0.433, 16.623, 1.012, 0.134, CREAM, 1.369)


def tavern(m, p, w):
    area(m, p, (-2, -2, 15, 18), 8.76, CREAM)
    area(m, p, (-0.1, -0.1, 10.47, 10.94), 11.77, WHITE, 15.14)
    # Roof peaks at the centre. Ball finial and pale dormer.
    m.box(5.034, 5.368, 15.103, 0.312, 0.312, 0.69, YELLOW, "paint")
    m.box(5.034, 5.368, 15.771, 0.478, 0.478, 0.429, YELLOW, "paint")
    trim(m, w * 0.5, 0.385, 11.522, w, 0.379, WHITE, 0.433)
    trim(m, w * 0.5, 0.359, 11.204, w, 0.248, INK, 0.412)
    trim(m, w * 0.5, 0.195, 8.577, w, 0.096, INK, 0.241)
    logo(m, "THE KINGSLAND TAVERN", w * 0.5, 0.254, 8.035, 8.38, 0.831, INK, WHITE)
    for x in (2.208, 6.81):
        lights(m, x, 0.163, 9.139, 0.991, 1.264, 3, 4, INK)
    trim(m, w * 0.5, 0.216, 9.523, 2.201, 1.111, INK, 0.252)
    for x in np.linspace(0.951, w - 0.951, 5):
        panel(m, x, 0.144, 5.054, 1.227, 1.797, INK)
        pts = [
            (x + 0.614 * math.cos(t), -0.145, 6.847 + 0.614 * math.sin(t))
            for t in np.linspace(0, math.pi, 17)
        ]
        m.poly(pts, INK, "plain")
        lights(m, x, 0.158, 5.134, 1.021, 1.556, 2, 1, INK)
    for x in (0.26, w - 0.26):
        trim(m, x, 0.336, 7.798, 0.266, 0.511, INK, 0.404)
        panel(m, x, 0.357, 7.868, 0.204, 0.401, CREAM)


def court(m, k, p, w):
    if k == 840:
        area(m, p, (-1, -1, 7, 9.6), 10.886, WHITE, 12.743)
        area(m, p, (-1, 9.6, 7, 16.1), 9.564, WHITE)
        area(m, p, (-1, 16.1, 7, 26), 7.432, WHITE)
        shop(m, w * 0.5, w, "", WHITE, 4.943, 8.016)
        sash(m, w * 0.5, 8.768, 3.421, 1.54)
    elif k in (829, 749):
        area(m, p, (-1, -0.1, 7, 11.37), 13.837, CREAM if k == 829 else (188, 164, 113))
        if k == 829:
            # The south-facing two-storey wing shares its ridge with the adjacent unit.
            area(m, p, (-0.295, 11.37, 6.289, 19), 9.864, CREAM, 11.73, 0)
        else:
            area(m, p, (-1, 11.37, 7, 19), 8.546, CREAM)
        for z in (9.115, 11.88):
            sash(m, w * 0.457, z, 1.672 if k == 829 else 1.334, 1.472)
        shop(
            m,
            w * 0.5,
            w,
            "MY SUPERSTORE" if k == 829 else "KINGSLAND CAFE",
            BLUE if k == 829 else GREEN,
        )
        if k == 829:
            start = np.array([w, 0])
            opposite = max(p.exterior.coords, key=lambda pt: pt[0] + pt[1])
            edge = frame(m, start, opposite)
            m.angles.append((0, -edge / 2, 0))
            for z in (8.981, 11.741):
                sash(m, 9.58, z, 1.346, 1.464)
            trim(m, 5.456, 0.114, 5.098, 10.89, 2.668, RED, 0.183, "brick")
            logo(m, "MY SUPERSTORE", 5.4, 0.37, 8.046, 10.91, 0.813, INK, WHITE)
            lights(m, 1.499, 0.151, 5.637, 2.446, 1.841, 3, 1, WHITE)
            m.angles.pop()
            m.angles.pop()
    else:
        area(m, p, (-1, -1, 11, 11.44), 12.427, WHITE)
        area(m, p, (-1, 11.44, 11, 20), 9.032, WHITE)
        shop(m, w * 0.5, w, "ATLANTIC" if k == 731 else "", BLUE if k == 731 else INK)
        lights(m, w * 0.5, 0.13, 8.778, w - 0.354, 2.339, round(w / 1.04), 2, WHITE)
        trim(m, w * 0.5, 0.204, 11.216, w, 1.261, BLUE if k == 731 else WHITE, 0.232)


def northern(m, k, p, w):
    if k == 807:
        for rect, z in [
            ((-1, -1, 15, 10.48), 13.928),
            ((-1, 10.48, 15, 54), 9.668),
            ((15, -1, 24.63, 19), 13.938),
            ((15, 19, 24.63, 54), 9.885),
            ((24.63, -1, 42, 54), 13.989),
        ]:
            area(m, p, rect, z, BROWN)
        trim(m, w * 0.5, 0.194, 12.849, w, 1.031, WHITE, 0.236)
        trim(m, w * 0.5, 0.16, 12.171, w, 0.691, INK, 0.219)
        trim(m, w * 0.5, 2.052, 9.456, w, 0.606, GREY, 2.308)
        for i in range(6):
            x = w * ((i + 0.5) / 6)
            lights(m, x, 0.204, 9.873, 1.079, 2.273, 1, 2, GREY)
            shop(m, x, w / 6, "", INK, 5.398, 9.049)
        logo(m, "ST MARYS CARPETS", 6.421, 0.441, 8.632, 12.582, 1.021, RED, CREAM)
        logo(m, "CORAL", 16.348, 0.436, 8.632, 6.251, 1.021, WHITE, (31, 48, 82))
    else:
        area(
            m,
            p,
            (-1, -0.1, 12, 9.339),
            14.664 if k == 817 else 15.432,
            RED,
            15.272 if k == 817 else 17.841,
        )
        area(
            m,
            p,
            (-1, 9.339, 12, 28),
            11.043 if k == 817 else 12.937 if k == 838 else 8.991,
            RED,
        )
        n = 3 if k == 817 else 2
        for j in range(n):
            x = w * ((j + 0.5) / n)
            for z in (9.987, 12.973):
                sash(m, x, z, 1.23, 1.769)
        shop(
            m,
            w * 0.5,
            w,
            "STAR FASHION" if k == 848 else "",
            BLUE if k == 848 else INK if k == 817 else ORANGE,
            5.463,
            9.045,
        )
        if k == 848:
            trim(m, 0.181, 1.112, 8.87, 1.512, 0.182, BLUE, 1.252)


def market_return(m, ring):
    """Only the part of the market-side frontage on 128's mapped plan."""
    w = frame(m, ring[1], ring[2])
    rear = w / 2
    # Use the actual south edge. Keep the street-end sign and display clear.
    for x in (rear - 4.811, rear - 1.753):
        lights(m, x, 0.111, 8.568, 1.564, 1.217, 2, 1, WHITE)
        trim(m, x, 0.153, 8.477, 1.626, 0.115, WHITE, 0.177)
    trim(m, rear - 2.891, 0.172, 10.035, 5.784, 0.074, INK, 0.179)
    trim(m, rear - 4.989, 0.072, 4.951, 1.633, 2.829, RED, 0.137, "brick")
    trim(m, rear - 4.722, 0.122, 6.794, 0.481, 0.632, WHITE, 0.14)
    trim(m, rear - 4.722, 0.163, 6.822, 0.357, 0.453, ORANGE, 0.087)
    trim(m, rear - 3.276, 0.079, 4.832, 1.783, 2.937, (89, 83, 75), 0.128)
    for x in (rear - 4.139, rear - 2.435):
        trim(m, x, 0.382, 4.864, 0.161, 2.942, WHITE, 0.415)
    trim(m, rear - 1.167, 0.164, 4.872, 2.322, 2.997, BROWN, 0.217, "brick")
    lights(m, rear - 0.988, 0.228, 5.817, 1.961, 1.756, 1, 1, BROWN)
    trim(m, rear - 0.976, 0.308, 5.704, 1.936, 0.123, CREAM, 0.319)
    for i in range(5):
        trim(
            m,
            rear - 2.947,
            0.241 + i * 0.218,
            8.301 - i * 0.123,
            5.859,
            0.137,
            (76, 66, 60),
            0.291 + i * 0.218,
            "tile",
        )
    trim(m, rear - 2.947, 1.166, 7.688, 5.884, 0.146, INK, 1.185)
    trim(m, rear - 4.426, 0.186, 5.006, 0.111, 2.731, INK, 0.192)
    # Vent on the main return below the secondary upper opening.
    for z in np.arange(8.864, 9.582, 0.112):
        trim(m, 7.08, 0.164, z, 0.825, 0.073, GREY, 0.169)
    m.angles.pop()


def build(m, key):
    number = int(key[4:])
    k = number % 1000
    a, b = FRONTS[number]
    ring = plans()[key]
    u = ring[b] - ring[a]
    w = np.linalg.norm(u)
    u /= w
    p = (ring - ring[a]) @ np.stack([u, [-u[1], u[0]]]).T
    poly = sh.Polygon(p)
    m.angles.append((math.atan2(u[1], u[0]), *ring[a]))
    if k == 6:
        barbers(m, poly, w)
    elif k in (656, 672, 678):
        lucky(m, k, poly, w)
    elif k == 756:
        tavern(m, poly, w)
    elif k in (829, 749, 731, 770, 840):
        court(m, k, poly, w)
    else:
        northern(m, k, poly, w)
    m.angles.pop()
    if k == 829:
        market_return(m, ring)
