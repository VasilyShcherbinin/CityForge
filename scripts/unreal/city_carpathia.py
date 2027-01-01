"""Chapel terraces and tower groups. Positions are ENU and heights are ODN.
Use the survey's southern terrace ends for *shape*, not a new coordinate origin.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/carpathia.json").read_bytes())
KEYS = REPLACE = set(STUDY)
BUFF = (180, 139, 88)
CLAY = (142, 63, 46)
BAND = (173, 73, 41)
IVORY = (225, 222, 208)
RIM = (169, 162, 142)
DARK = (42, 44, 43)
IRON = (62, 63, 59)
LEAD = (110, 109, 100)
OCHRE = (200, 150, 61)
LIME = (194, 190, 168)
GLASS = (72, 87, 91)
SILVER = (151, 157, 150)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        k["id"]: np.array(k["outline"][0])
        for k in v["extension"] + v["buildings"]
        if k["id"] in KEYS
    }


def local(m, q, a, b):
    w = frame(m, a, b)
    ux = (b - a) / w
    uy = np.array([-ux[1], ux[0]])
    return w, sh.Polygon((q - (a + b) * 0.5) @ np.column_stack([ux, uy]))


def balcony(m, x, z, w, d=0.272):
    trim(m, x, d, z - 0.093, w + 0.121, 0.089, IRON, d + 0.068)
    trim(m, x, d, z + 0.846, w + 0.078, 0.051, IRON, 0.048)
    for u in np.linspace(x - w / 2, x + w / 2, max(7, int(w / 0.131))):
        panel(m, u, d - 0.016, z - 0.024, 0.029, 0.888, DARK)
    for u in [x - w / 2, x + w / 2]:
        trim(m, u, d + 0.016, z - 0.054, 0.059, 0.979, IRON, 0.067)
        trim(m, u, d, z + 0.827, 0.049, 0.049, IRON, d + 0.048)


def downpipe(m, x, z, h):
    trim(m, x, 0.161, z, 0.087, h, DARK, 0.086)
    for y in [z + 0.349, z + 2.331, z + h - 0.212]:
        trim(m, x, 0.178, y, 0.111, 0.061, IRON, 0.149)


def door(m, x, z, w=0.93):
    trim(m, x, 0.071, z - 0.057, w + 0.192, 2.321, (70, 41, 32), 0.135)
    trim(m, x, 0.094, z + 0.037, w, 2.096, IVORY, 0.051)
    for u in (-0.151, 0.151):
        panel(m, x + u, 0.11, z + 1.276, 0.192, 0.681, GLASS, "glass")
    trim(m, x, 0.145, z + 0.832, 0.274, 0.057, DARK)
    trim(m, x + 0.331, 0.162, z + 1.012, 0.041, 0.19, SILVER)
    trim(m, x, 0.337, z - 0.153, w + 0.147, 0.172, LEAD, 0.381)


def garage(m, x, z, w):
    trim(m, x, 0.068, z - 0.074, w + 0.154, 2.347, DARK, 0.143)
    trim(m, x, 0.093, z + 0.019, w, 2.151, IVORY, 0.091)
    for u in np.linspace(x - w * 0.479, x + w * 0.479, 24):
        panel(m, u, 0.105, z + 0.048, 0.017, 2.09, RIM)
    panel(m, x, 0.118, z + 0.945, 0.119, 0.082, IRON)


def carpathia_end(m, w, z):
    """No. 27. The return meets the public footway west of the survey edge."""
    door_x, garage_x = -w * 0.271, w * 0.168
    # Recess the white door and garage behind jambs. The opposite
    # downpipe belongs to No. 28 and marks the shared centreline.
    door(m, door_x, z, 0.801)
    garage(m, garage_x, z, 1.706)
    for a, b in (
        (-w / 2, door_x - 0.476),
        (door_x + 0.476, garage_x - 0.896),
        (garage_x + 0.896, w / 2 - 0.01),
    ):
        trim(m, (a + b) / 2, 0.293, z - 0.509, b - a, 2.829, CLAY, 0.363, "brick")
    trim(m, 0, 0.294, z + 2.304, w - 0.01, 0.386, CLAY, 0.378, "brick")
    trim(m, 0, 0.295, z + 2.679, w - 0.01, 0.231, BAND, 0.371, "brick")
    trim(m, 0, 0.289, z + 2.897, w - 0.003, 4.989, BUFF, 0.336, "brick")
    trim(m, 0, 0.403, z + 7.793, w, 0.116, IRON, 0.429)
    for x in (door_x, garage_x):
        win(m, x, z + 6.342, 0.815, 1.076, 1, 1, IVORY, 0.448)
        panel(m, x, 0.46, z + 7.211, 0.812, 0.048, IVORY)
    win(m, door_x, z + 4.363, 0.558, 0.643, 1, 2, IVORY, 0.447)
    win(m, garage_x, z + 3.034, 1.337, 1.944, 2, 1, IVORY, 0.456)
    trim(m, door_x + 0.704, 0.503, z + 4.813, 0.187, 0.211, (72, 70, 92), 0.241)
    for side in (-1, 1):
        u = garage_x + 0.364 * side
        trim(m, u, 0.583, z + 3.017, 0.644, 0.994, (95, 98, 93), 0.057, "glass")
        for x in (u - 0.338, u + 0.338):
            trim(m, x, 0.638, z + 2.992, 0.042, 1.053, IRON, 0.047)
    for z1 in (3.003, 4.021):
        trim(m, garage_x, 0.661, z + z1, 1.514, 0.049, IRON, 0.061)
    trim(m, -w * 0.448, 0.317, z + 0.118, 0.288, 0.531, RIM, 0.109)
    panel(m, -w * 0.448, 0.323, z + 0.151, 0.242, 0.474, IVORY)


def dwelling(m, w, z, style, key):
    if key == "way/241096361":
        carpathia_end(m, w, z)
        return
    side = (
        -1
        if key
        in {
            "way/241095882",
            "way/241095445",
            "way/241095443",
            "way/241096647",
            "way/185278411",
        }
        else 1
    )
    side = STUDY[key]["design"].get("side", side)
    trim(m, 0, 0.073, z - 0.551, w - 0.012, 3.217, CLAY, 0.148, "brick")
    trim(m, 0, 0.093, z + 2.561, w - 0.007, 0.372, BAND, 0.152, "brick")
    if style != "gable":
        trim(m, 0, 0.195, z + 7.908, w, 0.119, IRON, 0.254)
    downpipe(m, -w / 2 + 0.093, z + 0.173, 7.69)
    if w < 3.12:
        # Half front at the surveyed termination of rows 26 and 27.
        door(m, 0, z)
        win(m, 0, z + 3.261, min(w - 0.55, 1.48), 1.969, 2, 1, IVORY, 0.159)
        balcony(m, 0, z + 3.242, min(w - 0.426, 1.62))
        win(m, 0, z + 6.295, min(w - 0.516, 1.131), 1.038, 2, 1, IVORY, 0.151)
        return
    big = -w * 0.159 * side
    small = w * 0.283 * side
    door(m, small, z)
    if style == "porch":
        trim(m, side * w * 0.294, 0.753, z + 2.315, w * 0.414, 0.123, IRON, 0.82)
    if key in (
        "way/241094014",
        "way/241094015",
        "way/241094013",
        "way/241094019",
        "way/241094018",
    ):
        for i in range(9):
            trim(m, small, 0.124, z + 5.06 + i * 0.123, 0.84, 0.114, RIM, 0.114)

    if style in ("garage", "gable"):
        garage(m, big, z, min(w * 0.446, 2.407))
    else:
        win(m, big, z + 0.94, 1.123, 1.038, 2, 1, IVORY, 0.189)
        trim(m, small + side * 0.707, 0.203, z + 1.872, 0.199, 0.228, RIM, 0.166)
    for u in (big, small):
        win(m, u, z + 6.254, 1.039, 1.102, 1, 1, IVORY, 0.111)
        panel(m, u, 0.127, z + 7.107, 1.024, 0.036, IVORY)
    win(m, small, z + 4.369, 0.544, 0.583, 1, 1, IVORY, 0.117)
    if style in ("oriel", "gable"):
        trim(m, big, 0.411, z + 2.943, 2.108, 2.466, BUFF, 0.458, "brick")
        win(m, big, z + 3.193, 1.773, 1.988, 2, 2, IVORY, 0.506)
        trim(m, big, 0.598, z + 5.321, 2.293, 0.16, RIM, 0.649)
        trim(m, big, 0.649, z + 5.445, 2.383, 0.063, LEAD, 0.718)
        if STUDY[key]["design"]["group"] == "green":
            # Railings running along the lawn, leave the entrance clear.
            trim(m, big, 1.167, z + 0.816, 2.327, 0.046, DARK, 0.046)
            for x in np.linspace(big - 1.145, big + 1.145, 15):
                trim(m, x, 1.166, z - 0.302, 0.027, 1.163, DARK, 0.037)
    else:
        win(m, big, z + 3.191, 1.67, 1.863, 2, 1, IVORY, 0.133)
        balcony(m, big, z + 3.184, 1.848)
    trim(m, side * w * 0.446, 0.162, z + 0.634, 0.368, 0.541, RIM, 0.124)
    panel(m, side * w * 0.446, 0.178, z + 0.672, 0.322, 0.473, IVORY)


def house(m, key, q, s):
    a, b = q[s["edge"] : s["edge"] + 2]
    if key == "way/241094017":
        b = q[2]
    w, site = local(m, q, a, b)
    x, y, right, back = site.bounds
    z = s["datum"]
    ridge = s["ridge"]
    style = s["style"]
    # In both end sites LiDAR falls sharply to street level inside the
    # northern boundary. Include a paved strip, then clip the wall on that side.
    cutoff = s.get("cutoff", -0.034 if key == "way/185278391" else None)
    delta = 0
    if cutoff is not None:
        zone(
            m,
            site,
            (x - 0.1, y - 0.1, right + 0.1, back + 0.1),
            z - 0.29,
            z - 0.114,
            z - 0.114,
            LEAD,
            "plain",
        )
        site = site.intersection(sh.box(cutoff, y - 0.1, right + 0.1, back + 0.1))
        delta = (cutoff + w / 2) / 2
        w = w / 2 - cutoff
    gable = style == "gable"
    low = style == "low"
    if low:
        zone(m, site, site.bounds, z - 0.615, 9.151, ridge, BUFF)
        trim(m, 0, 0.119, z - 0.591, w, 3.462, CLAY, 0.169, "brick")
        trim(m, 0, 0.155, z + 2.389, w, 0.463, BAND, 0.22, "brick")
        for side in [-1, 1]:
            u = side * w * 0.237
            m.angles.append((0,0,-.132))
            garage(m, u, z, w * .396)
            m.angles.pop()
            if key == "way/241095888" and side == 1:
                trim(m, u, 0.381, z + 2.839, 2.283, 2.337, BUFF, 0.431, "brick")
                win(m, u, z + 2.932, 1.917, 2.103, 2, 2, IVORY, 0.452)
                trim(m, u, 0.534, z + 5.116, 2.337, 0.137, RIM, 0.639)
            else:
                win(m, u, z + 3.888, 1.014, 1.031, 1, 1, IVORY, 0.145)
        downpipe(m, w / 2 - 0.171, z + 0.176, 5.176)
        m.angles.pop()
        return
    eave = z + (8.766 if gable else 8.042)
    if key == "way/241096361":
        eave = 11.216
    if STUDY[key]["title"].endswith("Rudd Way"):
        # Both banks show a ridge about 2 m south of their OSM centres.
        # Split the slopes at the measured line while keeping both wall bases.
        mid = (y + back) / 2 + (1.86 if s["edge"] == 3 else -1.86)
        zone(
            m,
            site.intersection(sh.box(x - 0.1, y - 0.1, right + 0.1, mid)),
            (x, y, right, 2 * mid - y),
            z - 0.621,
            eave,
            ridge,
            BUFF,
            axis=1,
        )
        zone(
            m,
            site.intersection(sh.box(x - 0.1, mid, right + 0.1, back + 0.1)),
            (x, 2 * mid - back, right, back),
            z - 0.621,
            eave,
            ridge,
            BUFF,
            axis=1,
        )
    else:
        zone(m, site, site.bounds, z - 0.621, eave, ridge, BUFF, axis=0 if gable else 1)
    # Keep the common two-colour horizontal bond visible from the alley.
    zone(
        m,
        site.buffer(0.027, join_style="mitre"),
        (x - 0.1, y - 0.1, right + 0.1, back + 0.1),
        z - 0.614,
        z + 2.89,
        z + 2.89,
        CLAY,
    )
    if gable:
        m.box(0, 2.611, ridge - 0.832, 1.012, 0.909, 1.891, BUFF, "brick")
        m.box(0, 2.611, ridge + 0.927, 1.173, 1.016, 0.149, RIM, "plain")
    # A single pair of openings spans each terrace end, centred on the
    # measured width. Retain separate registration and roof data per ID.
    shift = {
        "way/241096361": 1.091,
        "way/241096272": -1.091,
        "way/185278391": 1.281,
        "way/185278420": -1.281,
    }.get(key, 0)
    delta += abs(shift) / 2
    w += shift
    m.angles.append((0, delta, 0))
    if key=="way/241094017":
        # The two mapped front edges meet proud of their chord. Move
        # cladding and openings together to the outer tangent.
        extent=-y+.027
        trim(m,0,extent,z-.33,w-.04,8.31,BUFF,extent+.064,"brick")
        m.angles.append((0,0,-extent))
    dwelling(m, w, z, style, key)
    if key=="way/241094017":
        m.angles.pop()
    m.angles.pop()
    m.angles.pop()
    # Rear openings follow the opposite external edge even where the street
    # curves. Leave party walls plain.
    reverse = b - a
    edges = np.diff(q, axis=0)
    j = np.argmin(edges @ reverse)
    start, end = q[j], q[j + 1]
    if cutoff is not None:
        end = (end + start) / 2
    width = frame(m, start, end)
    if width > 2.01:
        for y in [z + 0.986, z + 3.919, z + 6.305]:
            for u in (-0.223, 0.223) if width > 3.4 else (0,):
                win(m, u * width, y, 1.007, 1.095, 2, 1, IVORY, 0.148)
    m.angles.pop()


def block(m, key, q, s):
    z = s["datum"]
    poly = sh.Polygon(q)
    # Measured secondary steps on the tall end of Clench Street and at the turn.
    if key == "way/185278384":
        for a, b, h in [
            (-260, -248.32, 19.718),
            (-248.32, -238.05, 15.854),
            (-238.05, -211, 13.432),
        ]:
            zone(m, poly, (a, 620, b, 640), z - 0.723, h, h, LIME, "paint")
    elif key == "way/241094452":
        for a, b, h in [(566, 578.2, 19.831), (578.2, 591, 16.751)]:
            zone(m, poly, (-290, a, -272, b), z - 0.709, h, h, LIME, "paint")
    else:
        buff = s["group"] == "park"
        height = {
            "way/936748171": 23.393,
            "way/936748170": 18.972,
            "way/936748172": 19.758,
        }[key]
        zone(
            m,
            poly,
            poly.bounds,
            z - 0.722,
            height,
            height,
            BUFF if buff else LIME,
            "brick" if buff else "paint",
        )
    edges = {
        "way/185278384": [(0, 5), (1, 5), (3, 4), (5, 3), (7, 3)],
        "way/241094452": [(0, 5), (1, 5), (3, 4), (4, 4), (5, 4)],
        "way/936748171": [(4, 5), (7, 7), (9, 7), (10, 7)],
        "way/936748170": [(0, 5), (4, 5), (5, 5)],
        "way/936748172": [(1, 6), (2, 6), (3, 6)],
    }[key]
    for idx, floors in edges:
        w = frame(m, q[idx], q[idx + 1])
        top = {
            "way/185278384": {3: 13.239, 4: 15.754, 5: 19.626},
            "way/241094452": {4: 16.65, 5: 19.747},
        }.get(key, {}).get(floors)
        if top is None:
            top = height - 0.053
        pitch = (top - z) / floors
        trim(m, 0, 0.113, z - 0.657, w - 0.012, pitch + 0.954, CLAY, 0.149, "brick")
        trim(m, 0, 0.216, top - 0.112, w, 0.119, IVORY, 0.278)
        count = max(2, round(w / 3.42))
        bay = w / count
        for j in range(count):
            x = (j - (count - 1) / 2) * bay
            narrow = j % 2 == 1
            if key == "way/936748171" and idx == 7:
                narrow = j not in (0, count - 1)
                trim(
                    m,
                    x,
                    0.129,
                    top - pitch,
                    w / count - 0.013,
                    pitch - 0.021,
                    OCHRE,
                    0.157,
                )
            elif key == "way/936748170" and idx == 0 or key == "way/185278384" and idx == 0:
                narrow = j != count - 1
            if s["group"] == "park" and idx == 2:
                if j != count // 2:
                    continue
                narrow = True
            if not narrow:
                c = BUFF if s["group"] == "park" or key == "way/241094452" else OCHRE
                if key == "way/936748170" or (key == "way/185278384" and idx > 1):
                    c = LIME
                trim(
                    m,
                    x,
                    0.171,
                    z + pitch + 0.31,
                    bay - 0.451,
                    top - z - pitch - 0.537,
                    c,
                    0.192,
                    "paint",
                )
            for i in range(1, floors):
                floor = z + i * pitch
                if narrow:
                    win(m, x, floor + pitch * 0.403, 0.716, 0.729, 1, 1, IVORY, 0.129)
                else:
                    win(m, x, floor + 0.498, 1.678, pitch * 0.641, 2, 1, IVORY, 0.279)
                    balcony(m, x, floor + 0.479, 1.824, 0.456)
            # The render and brick plinth project 113 mm ahead of the
            # surveyed wall. Ground openings must clear that second skin.
            m.angles.append((0,0,-.118))
            if key == "way/185278384" and idx == 0:
                garage(m, x, z, bay * 0.764)
            elif idx == s["edge"] and j == 0:
                door(m, x, z)
            elif key in ("way/185278384", "way/936748172") and idx in (0, 3):
                garage(m, x, z, bay * 0.778)
            else:
                win(m, x, z + 1.062, 0.688, 0.706, 1, 1, IVORY, 0.168)
            m.angles.pop()
        downpipe(m, w / 2 - 0.121, z + 0.34, top - z - 0.665)
        m.angles.pop()


def build(m, key):
    if key == "way/241092573":
        from city_maryfield import build as paired_house

        paired_house(m, key, STUDY[key])
        return
    spec = STUDY[key]["design"]
    ring = outlines()[key]
    (block if spec["style"] == "block" else house)(m, key, ring, spec)
