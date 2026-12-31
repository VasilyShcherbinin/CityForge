"""East Street and Queensway. Camera-specific replacements in metres above OD."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from match_queens import BLUE, BUFF, INK, RED_B, WHITE, light
from old_west import lights
from port_canal import trim
from precinct_north import frame, logo, panel
from west_bugle import zone

AUTO = "way/345727075"
DECK = "way/184267135"
EAST = "way/184266765"
CASH = "way/153484336"
ARCADE = "way/1270600439"
EXAM = "way/374166448"
TRAIN = "way/374166447"
WAREHOUSE = "way/184266756"
KEYS = REPLACE = {AUTO, DECK, EAST, CASH, ARCADE, EXAM, TRAIN, WAREHOUSE}

BRICK = (119, 81, 59)
YELLOW = (230, 158, 34)
ALU = (157, 159, 153)
NAVY = (37, 51, 58)


@lru_cache
def plans():
    return {
        v["id"]: np.array(v["outline"][0])
        for v in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if v["id"] in KEYS
    }


def garage(m, p, poly):
    # Low northern reception under the flat-roofed two-storey repair shop.
    zone(m, poly, (-10, -2, -4.7, 10), 3.2, 5.06, 5.06, BRICK)
    zone(m, poly, (-4.7, -2, 0.68, 10), 3.2, 8.71, 8.71, BRICK)
    zone(m, poly, (0.68, -2, 16, 10), 3.2, 11.86, 11.86, BRICK)
    trim(m, 8.04, 0.16, 11.78, 14.47, 0.11, INK, 0.186)
    trim(m, 8.04, 0.165, 8.02, 14.47, 1.165, INK, 0.19)
    logo(m, "halfords", 3.09, 0.216, 8.64, 4.61, 1.082, INK, YELLOW)
    logo(m, "autocentre", 7.064, 0.222, 8.707, 3.234, 0.657, WHITE, INK)
    logo(m, "MOT", 9.352, 0.227, 8.61, 1.03, 0.71, WHITE, BLUE)
    logo(m, "brakes   tyres", 12.544, 0.226, 8.623, 4.61, 0.672, WHITE, INK)
    for x, w, n in [
        (2.31, 1.27, 2),
        (5.56, 3.364, 5),
        (8.47, 1.117, 2),
        (10.946, 1.16, 2),
        (13.529, 1.111, 2),
    ]:
        lights(m, x, 0.064, 9.623, w, 1.322, n, 1, ALU)
        trim(m, x, 0.205, 9.522, w + 0.143, 0.087, ALU, 0.227)
    for x, w in [(3.1, 4.29), (8.103, 4.85), (13.56, 3.19)]:
        trim(m, x, 0.089, 4.54, w, 3.6, (25, 25, 25), 0.121)
        trim(m, x, 0.193, 7.61, w, 0.349, ALU, 0.24)
        for off in (-1, 1):
            trim(m, x + off * (w / 2 - 0.09), 0.194, 4.54, 0.159, 3.49, ALU, 0.214)
        for h in (7.67, 7.76, 7.85):
            panel(m, x, 0.201, h, w, 0.024, INK)
    for x in [1.115, 5.46]:
        logo(m, "MOT", x, 0.259, 7.133, 0.684, 1.375, INK, YELLOW)
        trim(m, x, 0.239, 5.54, 0.584, 0.784, BLUE, 0.16)
    # Recessed southern diagnostic sign and reception return.
    logo(m, "diagnostics", 13.448, 0.319, 8.646, 3.63, 0.946, WHITE, INK)
    frame(m, p[2], p[3])
    light(m, 0, 5.024, 1.745, 2.465, 0.118)
    logo(m, "reception", 0, 0.22, 7.959, 2.728, 0.578, WHITE, INK)
    m.angles.pop()
    frame(m, p[5], p[6])
    for x in [-2.9, 0, 2.9]:
        light(m, x, 9.74, 1.16, 1.322, 0.117, ALU)
    m.angles.pop()


def cash(m, p, poly):
    # Service wing and main block meet below the yellow south-facing board.
    for l, r, top in [(-1, 7.8, 9.09), (7.8, 32, 11.96)]:
        zone(m, poly, (l, -1, r, 10), 4.8, top, top, (99, 70, 54))
    trim(m, 14.87, 0.193, 8.44, 29.73, 0.57, WHITE, 0.244)
    trim(m, 18.71, 0.143, 11.46, 22.15, 0.482, ALU, 0.199)
    for x, w in [(6.57, 1.17), (24.695, 3.19), (28.016, 3.147)]:
        trim(m, x, 0.123, 5.62, w, 2.743, ALU, 0.157)
        for z in np.arange(5.728, 8.31, 0.109):
            panel(m, x, 0.142, z, w, 0.018, (78, 80, 82))
    for x in (8.25, 15.83, 23.107):
        lights(m, x + 2.77, 0.163, 11.132, 5.517, 0.489, 5, 1, INK)
    trim(m, 26.404, 0.22, 8.162, 6.545, 0.552, (229, 198, 44), 0.263)
    trim(m, 15.257, 0.173, 5.51, 0.11, 6.239, INK, 0.209)
    frame(m, (7.8, 8.1), (7.8, 0))
    logo(
        m,
        "CASH GENERATOR",
        0,
        0.163,
        11.425,
        7.861,
        0.89,
        (26, 35, 106),
        (229, 198, 44),
    )
    m.angles.pop()
    frame(m, p[1], p[2])
    light(m, 0, 5.802, 6.62, 2.611, 0.161, BLUE)
    logo(m, "CASH GENERATOR", 0, 0.212, 8.723, 6.688, 0.803, BLUE, (229, 198, 44))
    lights(m, 0, 0.089, 9.673, 5.76, 1.563, 5, 2, WHITE)
    m.angles.pop()
    frame(m, p[4], p[5])
    trim(m, 0, 0.118, 8.441, 8.91, 0.523, WHITE, 0.138)
    m.angles.pop()


def eighteen(m, p, poly):
    zone(m, poly, (-1, -1, 41, 16), 4.11, 12.85, 12.85, (137, 114, 94))
    # Set back the upper west edge where LiDAR reads the podium.
    for l, r, d in [(-1, 8.93, 15), (8.93, 27.74, 10.471), (27.74, 41, 12.146)]:
        zone(m, poly, (l, -1, r, d), 12.848, 22.17, 22.17, WHITE, "paint")
    for i, j in [(5, 6), (6, 7), (7, 8), (8, 9), (4, 5)]:
        w = frame(m, p[i], p[j])
        n = round(w / 3.166)
        trim(m, 0, 0.207, 12.682, w, 0.16, NAVY, 0.262)
        trim(m, 0, 0.611, 22.113, w, 0.191, NAVY, 0.692)
        trim(m, 0, 0.194, 20.517, w, 1.551, NAVY, 0.239)
        for num in range(n):
            x = (num - (n - 1) * 0.5) * w / n
            light(m, x, 20.63, w / n - 0.116, 1.231, 0.218, NAVY, False)
            for z in (13.497, 16.779):
                if (i == 7 and num == 3) or (i == 6 and num == 1):
                    light(m, x, z - 0.442, 0.768, 2.871, 0.119, NAVY, False)
                else:
                    rail = (num + i) % 3 != 0
                    light(m, x, z - 0.292, w / n * 0.599, 2.234, 0.124, NAVY, False)
                    if rail:
                        trim(m, x, 0.389, z + 0.702, w / n * 0.635, 0.062, NAVY, 0.08)
                        panel(
                            m,
                            x,
                            0.33,
                            z - 0.284,
                            w / n * 0.598,
                            0.983,
                            (117, 148, 150),
                            "glass",
                        )
                        for s in [-1, 1]:
                            trim(
                                m,
                                x + s * w / n * 0.304,
                                0.389,
                                z - 0.322,
                                0.069,
                                1.081,
                                NAVY,
                                0.36,
                            )
            door = i == 7 and num == 0
            trim(
                m,
                x,
                0.159,
                5.024,
                w / n - 0.124,
                6.63,
                (113, 49, 47) if door else NAVY,
                0.217,
            )
            lights(
                m, x, 0.194, 5.551, w / n * (0.61 if door else 0.907), 3.434, 2, 1, NAVY
            )
            lights(m, x, 0.207, 9.403, w / n * 0.921, 1.816, 2, 1, NAVY)
            if door:
                logo(
                    m,
                    "EIGHTEEN EAST",
                    x,
                    0.289,
                    9.238,
                    w / n - 0.12,
                    0.456,
                    WHITE,
                    NAVY,
                )
        m.angles.pop()


def deck(m, p, poly):
    for start, end in [(-14, 0), (20.4, 34.45), (54.92, 69.04), (89.24, 103)]:
        zone(m, poly, (start, -4, end, 13), 3.31, 19.24, 19.24, BUFF)
    for start, end in [(0, 20.4), (34.45, 54.92), (69.04, 89.24)]:
        zone(m, poly, (start, -4, end, 13), 3.31, 11.23, 11.23, BUFF)
    for i in (1, 5, 9, 15, 19, 23):
        w = frame(m, p[i], p[i + 1])
        front = i < 10
        for j in range(4):
            x = w * ((j + 0.5) / 4 - 0.5)
            if front:
                light(m, x, 4.915, w / 4 - 0.195, 3.166, 0.157, BLUE)
                trim(m, x - w / 8, 0.291, 4.76, 0.164, 3.711, BLUE, 0.307)
                if i == 5 and j == 1:
                    logo(m, "HIGH MIGHTY", x, 0.279, 7.939, 4.9, 0.62, WHITE, INK)
                else:
                    trim(m, x, 0.253, 7.908, w / 4, 0.501, WHITE, 0.286)
            else:
                if j == 1:
                    trim(m, x, 0.166, 4.811, 1.271, 2.471, WHITE, 0.183)
                else:
                    light(m, x, 6.783, 1.181, 0.483, 0.111, WHITE)
            light(m, x, 9.238, 2.259, 1.421, 0.116, WHITE)
        trim(m, 0, 2.051, 8.373, w, 0.463, WHITE, 2.063)
        trim(m, 0, 2.047, 8.833, w, 0.958, (149, 163, 161), 0.118)
        trim(m, 0, 2.107, 9.788, w, 0.089, RED_B, 0.213)
        for x in np.linspace(-w / 2, w / 2, 17):
            trim(m, x, 2.095, 8.776, 0.058, 1.018, WHITE, 0.193)
        m.angles.pop()
    for i in [27, 3, 7, 11, 13, 17, 21, 25]:
        w = frame(m, p[i], p[i + 1])
        trim(m, 0, 0.215, 18.797, w, 0.421, WHITE, 0.238)
        trim(m, 0, 0.193, 8.026, w, 0.386, WHITE, 0.221)
        if i >= 13:
            light(m, 0, 5.212, w * 0.526, 2.116, 0.159, INK)
        for j in range(4):
            z = 8.415 + j * 2.595
            for s in (-1, 1):
                light(m, w * s * 0.155, z + 0.893, 0.953, 1.092, 0.162, WHITE)
                x = w * s * 0.352
                d = 0.288 if j == 3 else 0.769
                trim(m, x, d, z, 2.371, 0.978, WHITE, d + 0.021)
                light(m, x, z + 0.981, 2.301, 1.312, d + 0.016, WHITE, False)
                trim(m, x, d + 0.107, z - 0.094, 2.469, 0.146, ALU, d + 0.11)
            light(m, 0, z + 0.094, 1.987, 2.459, 0.141, WHITE)
        m.angles.pop()


def arcade(m, p, poly):
    # Low yard on the south side. Aligned to the arcade pavement, not Queensway.
    zone(m, poly, (-1, -1, 17, 29.653), 4.6, 12.223, 12.223, BRICK)
    zone(m, poly, (-1, 29.653, 17, 40), 4.6, 5.682, 5.682, ALU)
    w = p[-1, 0]
    mid = w / 2
    ivory = (218, 211, 192)
    cyan = (38, 112, 153)
    trim(m, mid, 0.102, 9.014, w, 3.207, ivory, 0.132)
    for t in np.arange(0.22, w, 0.161):
        panel(m, t, 0.109, 9.04, 0.011, 3.17, ALU)
    for z in np.arange(9.18, 12.16, 0.364):
        panel(m, mid, 0.114, z, w, 0.018, ALU)
    for x in (w * 0.251, w * 0.749):
        lights(m, x, 0.158, 10.943, w * 0.44, 0.682, 4, 1, INK)
    trim(m, mid, 0.173, 5.277, w, 3.811, NAVY, 0.2)
    trim(m, mid, 0.931, 8.422, w, 1.023, INK, 0.999)
    for z in (8.877, 9.003):
        panel(m, mid, 0.948, z, w, 0.046, cyan)
    for s in (-1, 1):
        logo(m, "FREE PLAY FUN", mid + 4.79 * s, 0.967, 8.996, 2.995, 0.441, WHITE, INK)
    logo(m, "HIGH SCORE", mid, 0.977, 8.927, 3.344, 0.856, WHITE, NAVY)
    for j in range(6):
        x = (j + 0.5) * w / 6
        door = j in [1, 4]
        lights(m, x, 0.21, 5.681, w / 6 - 0.22, 2.361, 2 if door else 1, 1, cyan)
        if door:
            logo(
                m,
                "EXIT ONLY" if j == 1 else "ENTRANCE",
                x,
                0.312,
                8.146,
                2.365,
                0.362,
                WHITE,
                INK,
            )
            trim(m, x + 0.114, 0.346, 6.455, 0.04, 0.672, ALU, 0.154)
        else:
            trim(m, x, 0.273, 5.704, w / 6 - 0.237, 1.035, BLUE, 0.089)
            trim(m, x, 0.284, 6.765, w / 6 - 0.241, 0.106, (123, 61, 126), 0.091)


def warehouse(m, p, poly):
    # OldMatch had transposed the Cash Generator fascia by one block.
    # Match measured east ridge without inventing a replacement brand.
    zone(m, poly, (-1, -1, 24.17, 21), 4.63, 13.108, 13.108, BRICK)
    zone(m, poly, (24.17, -1, 34, 21), 4.63, 14.23, 17.164, BRICK)
    w = frame(m, p[2], p[3])
    trim(m, 0, 0.172, 13.965, w, 0.196, ALU, 0.192)
    for x in (-5.8, 1.361, 5.382):
        span = 1.46 if x < 0 else 3.397
        trim(m, x, 0.147, 5.947, span, 3.274, ALU, 0.171)
        for z in np.arange(6.136, 9.178, 0.157):
            panel(m, x, 0.165, z, span, 0.021, NAVY)
    for x in (-7.918, -0.734, 7.937):
        trim(m, x, 0.216, 5.73, 0.11, 8.3, NAVY, 0.249)
    m.angles.pop()


def gallery(m, p, poly):
    # Both IDs share the same surveyed east-west ridge and south eaves.
    wing = len(p) > 5
    zone(m, poly, (-1, 0, 10, 9.461), 5.017, 14.256, 17.119, BRICK, "brick", 1)
    if wing:
        zone(m, poly, (-1, 9.461, 10, 13), 5.017, 14.254, 12.649, BRICK, "brick", 1)
    w = p[3, 0]
    mid = w / 2
    trim(m, mid, 0.286, 14.172, w, 0.187, NAVY, 0.298)
    trim(m, w - 0.142, 0.194, 5.683, 0.098, 8.611, NAVY, 0.217)
    n = 2 if wing else 4
    for i in range(n):
        x = (i + 0.5) * w / n
        lights(m, x, 0.121, 10.765, w / n - 0.303, 2.323, 2, 2, WHITE)
        trim(m, x, 0.24, 10.678, w / n - 0.198, 0.128, ALU, 0.256)
        lights(m, x, 0.149, 6.135, w / n - 0.16, 2.456, 2, 1, NAVY)
        if i == n - 1:
            trim(m, x + 0.136, 0.279, 6.832, 0.056, 0.636, ALU, 0.166)
    trim(m, mid, 0.227, 8.768, w, 0.671, WHITE, 0.251)
    logo(
        m,
        "PITMAN TRAINING" if wing else "SOUTHAMPTON EXAM ROOMS",
        mid,
        0.254,
        9.113,
        w - 0.381,
        0.578,
        NAVY,
        WHITE,
    )
    if wing:
        logo(m, "31", w - 0.273, 0.216, 7.738, 0.46, 0.37, WHITE, NAVY)


def build(m, key):
    first, last, fn = {
        AUTO: (4, 5, garage),
        EAST: (5, 8, eighteen),
        DECK: (1, 2, deck),
        CASH: (0, 1, cash),
        ARCADE: (10, 11, arcade),
        WAREHOUSE: (1, 2, warehouse),
        EXAM: (2, 3, gallery),
        TRAIN: (2, 3, gallery),
    }[key]
    ring = plans()[key]
    a, b = ring[first], ring[last]
    u = (b - a) / np.linalg.norm(b - a)
    p = (ring - a) @ np.stack([u, [-u[1], u[0]]]).T
    m.angles.append((math.atan2(u[1], u[0]), *a))
    fn(m, p, sh.Polygon(p))
    m.angles.pop()
