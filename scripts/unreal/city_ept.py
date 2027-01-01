"""East Park Terrace. Separate teaching ranges, light industrial roofs and high walkway.
All levels in m ODN. Plan coordinates in local building frames.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import locality
from city_westplots import GREY, PALE, SILVER, frame, rod, roof, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/ept.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


BRICK = (137, 90, 69)
BROWN = (110, 79, 68)
SEA = (88, 112, 118)
GLAZE = (59, 80, 88)
DARK = (46, 51, 54)
PLATE = (131, 149, 161)
BLUEGREY = (72, 87, 102)


def bands(m, a, b, z, n, count, h=3.47, panel=SEA):
    w = frame(m, a, b)
    bay = w / count
    trim(m, 0, 0.042, z, w, n * h, panel, 0.098)
    for i in range(count):
        x = bay * (i + 0.5 - count * 0.5)
        for j in range(n):
            win(
                m,
                x,
                z + j * h + 0.765,
                bay - 0.172,
                h - 0.991,
                max(2, round(bay / 1.32)),
                2,
                SILVER,
                0.137,
                GLAZE,
            )
    for x in np.linspace(-w * 0.5, w * 0.5, count + 1):
        trim(m, x, 0.163, z - 0.046, 0.156, n * h + 0.077, PALE, 0.221)
    trim(m, 0, 0.178, z + n * h - 0.015, w + 0.146, 0.155, PALE, 0.192)
    m.angles.pop()


def plant(m, x, y, z, w, d, h):
    strip(m, x, y, z, w, d, h, BLUEGREY)
    for t in np.arange(0.142, h, 0.181):
        strip(m, x, y, z + t, w + 0.072, d + 0.073, 0.059, SILVER)
    strip(m, x, y, z + h, w + 0.083, d + 0.083, 0.093, PLATE)


def cockerell(m, p, q, g):
    # N-S plate completely recapped since the 2024 last returns.
    rim = sh.box(-20.57, -1, 26, 54.131)
    low = sh.box(-49, 60.14, 25, 76)
    roof(m, p.intersection(rim), g - 1.2, 12.982, BRICK, PLATE, "brick")
    roof(
        m, p.difference(rim).difference(low), g - 1.2, 11.716, BROWN, BLUEGREY, "brick"
    )
    roof(m, p.intersection(low), g - 1.2, 10.781, BROWN, GREY, "brick")
    for a, b in [
        ((-20.64, -0.058), (20.71, -0.058)),
        ((20.757, 0), (21.969, 54.131)),
        ((21.969, 54.131), (-20.239, 54.131)),
        ((-20.239, 54.131), (-20.674, 0)),
    ]:
        w = frame(m, a, b)
        trim(m, 0, 0.113, 11.247, w, 1.88, PLATE, 0.236)
        for x in np.arange(-w * 0.5 + 0.18, w * 0.5, 0.411):
            trim(m, x, 0.259, 11.309, 0.049, 1.759, GREY, 0.062)
        trim(m, 0, 0.257, 13.063, w + 0.162, 0.159, PALE, 0.248)
        if w < 45:
            for x in (-9.366, -6.067, 5.141, 7.722):
                trim(m, x, 0.276, 11.322, 0.948, 1.73, (172, 183, 175), 0.088)
        m.angles.pop()
    for y in (6.386, 20.415, 34.416, 47.673):
        for x in (-5.087, 5.475):
            strip(m, x, y, 12.959, 2.176, 1.926, 0.238, BLUEGREY)
            strip(m, x, y, 13.191, 2.204, 1.964, 0.121, SILVER)
            m.box(x, y, 13.296, 1.877, 1.646, 0.125, (159, 176, 184), "glass")
        for x in (-12.372, 13.097):
            for hand in (-1, 1):
                t = x + hand * 0.628
                rod(m, (t, y, 12.912), (t, y, 13.728), 0.176, SILVER, 8)
                rod(m, (t, y, 13.597), (t + hand * 0.536, y, 13.597), 0.184, PALE, 8)
                rod(
                    m,
                    (t + hand * 0.513, y, 13.597),
                    (t + hand * 0.584, y, 13.597),
                    0.135,
                    DARK,
                    8,
                )
    for x in (-15.73, -11.623, -4.642, 12.362):
        dy = 1.905 if x > -10 else 0
        strip(m, x, 59.934 + dy, 7.934, 3.49, 1.816, 3.023, BLUEGREY)
        for y in np.arange(8.14, 10.706, 0.227):
            strip(m, x, 60.858 + dy, y, 3.182, 0.077, 0.16, SILVER)
        strip(m, x, 60.784 + dy, 10.723, 3.554, 0.279, 0.267, PLATE)
    strip(m, 1.083, 62.402, 7.634, 19.642, 0.779, 0.576, GREY)
    for x in np.arange(-8.64, 11.47, 3.837):
        strip(m, x, 62.728, 7.896, 0.05, 0.059, 0.972, SILVER)
    for z in (8.565, 8.839):
        strip(m, 1.083, 62.719, z, 19.596, 0.069, 0.054, PALE)
    bands(m, q[6], q[7], 8.232, 1, 10, 2.986, BROWN)
    bands(m, q[10], q[11], 8.109, 1, 3, 2.43, BROWN)
    frame(m, q[8], q[9])
    win(m, 0, 8.018, 2.846, 2.576, 3, 2, SILVER, 0.127, GLAZE)
    trim(m, 0, 0.543, 10.737, 3.466, 0.193, PALE, 1.32)
    m.angles.pop()


def collins(m, p, q, g):
    rear = sh.box(-23, 23.472, 31, 78)
    neck = sh.box(-23, 16.483, 31, 23.472)
    end = sh.box(19.536, 5, 28, 15)
    roof(
        m,
        p.difference(rear).difference(neck).difference(end),
        g - 1.28,
        19.438,
        BROWN,
        GREY,
        "brick",
    )
    roof(m, p.intersection(end), g - 1, 13.73, BROWN, GREY, "brick")
    roof(m, p.intersection(neck), g - 1, 10.756, BROWN, GREY, "brick")
    roof(m, p.intersection(rear), g - 1, 11.181, BROWN, SILVER, "brick")
    for y in np.arange(23.841, 66.197, 6):
        # North light ribs below the teaching range.
        roof(
            m,
            p.intersection(sh.box(-15.578, y, 29.44, y + 3.175)),
            11.127,
            lambda x, t, y=y: 12.719 - (t - y) * 0.468,
            SILVER,
            PLATE,
        )
        strip(m, 7.015, y - 0.056, 11.242, 44.841, 0.121, 1.295, GLAZE)
        for x in np.arange(-15.103, 29.36, 3.663):
            strip(m, x, y - 0.076, 11.234, 0.084, 0.197, 1.42, SILVER)
    for a, b in [(q[8], q[9]), ((17.326, 16.507), (-19.496, 16.507))]:
        bands(m, a, b, 7.947, 3, 8, 3.731)
    bands(m, q[16], q[17], 7.827, 1, 11, 3.22, BROWN)
    bands(m, q[15], q[16], 7.789, 1, 12, 3.211, BROWN)
    bands(m, q[9], q[10], 7.939, 3, 2, 3.729)
    for y in (7.891, 12.029):
        plant(m, 0.634, y, 19.432, 7.826, 2.863, 2.159)
    for x in np.arange(-19, 19, 5.22):
        strip(m, x, 15.694, 19.421, 0.063, 0.071, 0.987, SILVER)
    strip(m, -0.396, 15.689, 20.402, 37.583, 0.074, 0.067, SILVER)
    frame(m, q[2], q[4])
    win(m, 0, 7.748, 5.927, 2.63, 6, 2, SILVER, 0.139, GLAZE)
    trim(m, 0, 0.628, 10.442, 6.593, 0.176, PALE, 1.512)
    m.angles.pop()


def millais(m, p, q, g):
    low = sh.box(11.827, -1, 58, 28)
    core = sh.box(11.827, 23.394, 15.741, 29)
    west = sh.box(-69, 4.219, -50.36, 26)
    face = sh.box(-50.36, -1, 11.827, 5.568).difference(
        sh.box(-25.012, 3.628, -9.938, 6)
    )
    lip = sh.box(-49.157, -1, 11.827, 2.914)
    face = face.difference(lip)
    for r, z in [
        (low.difference(core), 15.968),
        (west, 30.795),
        (face, 30.693),
        (lip, 18.246),
        (core, 34.084),
    ]:
        roof(m, p.intersection(r), g - 1.351, z, BRICK, GREY, "brick")
    roof(
        m,
        p.difference(low).difference(west).difference(face).difference(lip),
        g - 1.364,
        34.077,
        BROWN,
        PLATE,
        "brick",
    )
    # Lift overrun and north service bars, top of the seven-storey range.
    m.box(-38.097, 13.12, 34.028, 6.024, 13.549, 3.471, BROWN, "brick")
    strip(m, -38.097, 13.12, 37.472, 6.136, 13.603, 0.124, PALE)
    for x in (-30.45, -18.897, -7.294):
        plant(m, x, 17.427, 34.059, 9.783, 2.379, 1.353)
    bands(m, (-50.21, 5.558), (11.621, 5.558), 30.692, 1, 11, 3.133)
    bands(m, (6.482, 20.563), (-50.143, 20.654), 10.092, 7, 11, 3.382)
    bands(m, (11.836, 5.057), (11.836, 20.054), 16.025, 5, 3, 3.497)
    bands(m, (11.918, 0.314), (48.753, 0.014), 9.794, 2, 10, 2.937, BROWN)
    bands(m, (53.379, 26.546), (18.525, 26.581), 9.093, 2, 8, 3.212, BROWN)
    for a, b, count in [(q[3], q[4], 7), (q[4], [11.754, 0.263], 4)]:
        bands(m, a, b, 10.115, 2, count, 3.886, BROWN)
        w = frame(m, a, b)
        for x in np.linspace(-w * 0.5, w * 0.5, count + 1):
            trim(m, x, 0.234, 9.672, 0.763, 8.67, BRICK, 0.519, "brick")
        m.angles.pop()
    # Punched pairs and pale structural bands on the brick elevation below a
    # much lighter continuous glazed top. Reference is south-facing aerial.
    for z in (21.476, 24.908, 28.353):
        trim(m, -18.723, -2.848, z, 61.047, 0.243, SILVER, 0.182)
    trim(m, -18.723, -2.811, 29.644, 61.073, 0.978, PALE, 0.216)
    for x in np.linspace(-49.028, 11.474, 11):
        trim(m, x, -2.881, 18.333, 0.19, 11.125, GREY, 0.207)
    for x in np.linspace(-39.928, 8.435, 9):
        for z in (18.922, 22.38, 25.89):
            win(m, x, z, 3.387, 2.027, 3, 2, SILVER, -2.717, GLAZE)
    for x in (-47.947, -42.902):
        trim(m, x, -2.508, 18.163, 1.517, 12.584, BROWN, 0.891, "brick")
    for x in (-24.119, -19.723, -15.302, -10.892):
        win(m, x, 31.073, 4.186, 2.241, 3, 2, PALE, -3.414, GLAZE)
    strip(m, -17.486, 3.579, 33.719, 15.349, 0.357, 0.381, SILVER)
    # Pale glazed lantern seen between the upper cornice and roof duct.
    for hand in (-1, 1):
        m.poly(
            [
                (-17.124, 10.379, 34.943),
                (-8.718, 10.379, 34.943),
                (-8.718, 10.379 + hand * 1.483, 34.096),
                (-17.124, 10.379 + hand * 1.483, 34.096),
            ],
            (129, 162, 164),
            "glass",
        )
        for x in np.linspace(-17.124, -8.718, 9):
            rod(
                m,
                (x, 10.379, 34.978),
                (x, 10.379 + hand * 1.483, 34.122),
                0.045,
                SILVER,
                4,
            )
    # The west end, facing East Park Terrace.
    for i, (a, b) in enumerate([(q[0], q[1]), (q[1], q[2])]):
        w = frame(m, a, b)
        for z in (15.579, 19.229, 22.887, 26.472, 29.637):
            trim(m, 0, 0.073, z, w, 0.303 if z < 29 else 1.165, SILVER, 0.166)
        for x in (-5.172, 2.488, 5.323):
            for z in (15.982, 19.642) if i else (19.642, 23.267):
                win(m, x, z, 2.56, 2.866, 2, 2, GREY, 0.144, GLAZE)
        for x in (-3.486, 0.813, 6.989):
            trim(m, x, 0.299, 10.374, 0.514, 20.54, BROWN, 0.664, "brick")
        m.angles.pop()
    frame(m, q[0], q[1])
    trim(m, -1.197, 0.171, 9.714, 3.846, 20.825, BROWN, 0.434, "brick")
    for x in (-5.124, 2.363, 5.387):
        win(m, x, 15.952, 2.687, 3.041, 2, 2, DARK, 0.223, GLAZE)
    trim(m, 4.046, 0.329, 18.947, 4.825, 0.321, DARK, 0.204)
    # West pavement rises to 14.7 m ODN, five metres above the lower court.
    for i in range(7):
        trim(
            m,
            2.982,
            3.316 - i * 0.337,
            14.158,
            8.965,
            0.698 + 0.161 * i,
            SILVER,
            3.536 - i * 0.368,
        )
    for x in (-1.345, 1.487, 4.445, 7.212):
        for y in (3.31, 1.127):
            rod(m, (x, -y, 14.251), (x, -y, 17.291 - 0.443 * y), 0.049, PALE)
        rod(m, (x, -3.316, 15.822), (x, -1.106, 16.802), 0.052, PALE)
    m.angles.pop()


def east(m, p, q, g):
    # Two steep north-light monitor roofs sit above the south half.
    # They read as dark standing-seam from above, white end fins from the west.
    sides = sh.box(-9, 14.364, -2.024, 23.346).union(sh.box(3.442, 18.687, 9, 23.346))
    rear = sh.box(-9, 23.346, 9, 27)
    roof(
        m, p.difference(sides).difference(rear), g - 1.265, 23.301, BRICK, GREY, "brick"
    )
    roof(m, p.intersection(sides), g - 1.265, 19.728, BRICK, GREY, "brick")
    roof(m, p.intersection(rear), g - 1.265, 11.357, BROWN, GREY, "brick")
    for y0 in (0.123, 6.117):
        roof(
            m,
            sh.box(-6.898, y0, 7.158, y0 + 4.018),
            23.179,
            lambda x, y, y0=y0: 23.38 + 0.833 * (y - y0),
            PALE,
            (57, 62, 71),
        )
        for x in np.arange(-6.73, 7.03, 0.991):
            rod(m, (x, y0, 23.411), (x, y0 + 3.984, 26.746), 0.034, GREY, 4)
        strip(m, 0.125, y0 + 4.019, 26.69, 14.17, 0.157, 0.125, SILVER)
        frame(m, (7.131, y0 + 4.041), (-6.872, y0 + 4.041))
        win(m, 0, 23.528, 13.684, 2.991, 10, 2, SILVER, 0.126, GLAZE)
        m.angles.pop()
    # South entrance tucked right of the uninterrupted brick stair pier.
    m.box(-3.295, 0.129, g - 1.117, 5.044, 1.164, 15.841, BROWN, "brick")
    win(m, -6.419, 8.752, 1.095, 12.467, 1, 13, PALE, 0.147, GLAZE)
    for z in (11.864, 15.677, 19.535, 23.042):
        trim(m, 3.268, 0.127, z, 7.978, 0.279, PALE, 0.284)
    for z in (12.394, 16.197, 20.012):
        win(m, 3.874, z, 5.983, 2.476, 4, 2, GREY, 0.159, GLAZE)
        trim(m, 1.832, 0.226, z - 0.251, 0.214, 3.277, PALE, 0.227)
    win(m, 3.664, 8.471, 6.173, 2.896, 4, 2, DARK, 0.155, GLAZE)
    trim(m, 3.607, 0.898, 11.275, 6.413, 0.227, PALE, 1.976)
    trim(m, -4.017, 0.551, 9.519, 1.229, 0.527, SILVER, 0.125)
    # Four pale slab bands with individual punched classroom lights between.
    for a, b in [((-7.269, 14.372), (-7.278, 0)), ((7.285, 0.086), (7.29, 18.681))]:
        w = frame(m, a, b)
        for z in (11.864, 15.677, 19.535, 23.042):
            trim(m, 0, 0.083, z, w, 0.243, PALE, 0.221)
        for z in (9.159, 12.872, 16.728):
            for x in np.linspace(-w * 0.5 + 1.687, w * 0.5 - 1.867, round(w / 3.572)):
                win(m, x, z, 1.753, 2.014, 2, 2, SILVER, 0.153, GLAZE)
        m.angles.pop()
    bands(m, (-7.275, 23.342), (-7.275, 14.622), 16.022, 1, 2, 3.455, BROWN)
    bands(m, (7.298, 18.698), (7.298, 23.333), 12.299, 2, 1, 3.521, BROWN)


def link(m, p, q, g):
    roof(m, p, 10.928, 13.432, BLUEGREY, GREY)
    strip(m, 0, 1.616, 10.886, 2.933, 3.313, 0.167, SILVER)
    for a, b in [(q[0], q[1]), (q[2], q[3])]:
        bands(m, a, b, 10.973, 1, 1, 2.553, BLUEGREY)


def blockers():
    s = next(v["design"] for v in STUDY.values() if v["design"]["style"] == "millais")
    _, mid, ax = locality(s)
    return [
        (*(mid + ax @ np.array([x, y])), 0.321)
        for y in np.arange(5.047, 14.171, 0.492)
        for x in np.arange(-69.62, -66.432, 0.463)
    ]


BUILDERS = {
    "millais": millais,
    "east": east,
    "link": link,
    "cockerell": cockerell,
    "collins": collins,
}


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
