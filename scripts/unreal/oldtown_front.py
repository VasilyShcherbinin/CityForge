"""Measured wall overlays. Local X right, -Y to street. Never stretch a bay across a return."""

import itertools
import math

import numpy as np
from centre_export import candidates
from precinct_north import logo, panel
from precinct_walk import paving

IVORY = (219, 214, 197)
SAND = (182, 167, 143)
SLATE = (65, 62, 59)
INK = (37, 42, 43)
GOLD = (201, 157, 88)


def choose(scene, r, e):
    mid = np.array(r["target"])
    street = np.array(e.get("face") or r["eye"])
    walls = candidates(scene, r, {"front": ""}, {"eye": street, "target": mid})

    def rank(wall):
        _score, c, t, w, _h, _z = wall
        d = street - c
        front = d @ (t[::-1] * [1, -1])
        return (
            7 * front / max(1, np.linalg.norm(d))
            + min(24, w) * 0.19
            - 0.16 * min(60, np.linalg.norm(d))
            - (20 if front < 0 else 0)
        )

    if e.get("title", "").startswith("Forest View"):
        # Short divided gables can have no single quad spanning the party walls.
        a, b = np.array(r["outline"][0][:2])
        w = np.linalg.norm(b - a)
        if w < 7 and b[1] < a[1]:
            return (0, (a + b) / 2, (b - a) / w, w, r["height"] - 0.44, r["ground"])
    if r["model"] in ("Flat-top home", "Pitched home") and (
        not walls or rank(max(walls, key=rank)) < -3 or max(walls, key=rank)[3] < 2.25
    ):
        # Domestic windows can split every wall into lintels and narrow piers.
        # Rejoin only straight footprint edges supported at both ends by the wall mesh.
        import shapely as sh

        ring = np.array(sh.orient_polygons(sh.Polygon(r["outline"][0])).exterior.coords)
        mesh = []
        for name, (i, j) in r["faces"].items():
            if name not in (
                "District_Masonry",
                "District_Cladding",
                "District_Stonework",
            ):
                continue
            part = scene.geometry[name]
            mesh.extend(
                part.vertices[part.faces[i:j]].reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]
            )
        if mesh:
            points = np.array(mesh)
            for a, b in itertools.pairwise(ring):
                w = np.linalg.norm(b - a)
                if w < 2.4:
                    continue
                t = (b - a) / w
                h = (
                    min(
                        points[np.linalg.norm(points[:, :2] - p, axis=1) < 0.05, 2].max(
                            initial=r["ground"]
                        )
                        for p in [a, b]
                    )
                    - r["ground"]
                )
                if h > 3.8 and abs((street - a) @ t - w / 2) < w * 0.6:
                    walls.append((0, (a + b) / 2, t, w, h - 0.07, r["ground"]))
    if not walls:
        return None
    best = max(walls, key=rank)
    _, _c, _t, w, _h, _z = best
    if rank(best) < -3 or w < 2.25:
        return None
    return best


def arch(m, x, d, z, w, rise, c, band=0.12):
    # Curved heads and keystones in the plane of the front.
    for a, b in zip(np.linspace(0, math.pi, 13)[:-1], np.linspace(0, math.pi, 13)[1:]):

        def point(t, o):
            return (x + (w / 2 + o) * math.cos(t), -d, z + (rise + o) * math.sin(t))

        m.poly([point(a, 0), point(a, band), point(b, band), point(b, 0)], c, "paint")
        m.poly([(x, -d + 0.008, z), point(a, 0), point(b, 0)], INK, "plain")


def elevation(m, e, wall):
    _, c, t, w, h, z = wall
    n = t[::-1] * [1, -1]
    m.angles.append((math.atan2(t[1], t[0]), *c))
    terrace = e.get("title", "").startswith("Forest View")
    features = set(e.get("features") or [])
    role = e.get("material") or "brick"
    if role not in ("brick", "paint", "stone", "ashlar", "plain"):
        role = "plain"
    colour = e.get("colour") or (159, 91, 67)
    sash = "sash" in features
    shop = "shop" in features or e.get("sign")
    sign = e.get("sign") or ""
    joinery = e.get("sign_colour") or (44, 63, 63)
    trim = IVORY if sum(colour) < 580 else (193, 188, 175)
    ground = max(-0.64, min(0.65, paving(*(c + 0.3 * n)) - z))
    levels = max(1, min(int(e.get("floors") or round(h / 3.15)), int(h / 2.32)))
    bays = min(max(1, int(e.get("bays") or round(w / 3.15))), max(1, int(w / 1.42)))
    pitch = w / bays
    dz = (h - ground - 0.17) / levels
    base = ground + dz
    if shop and levels > 1:
        base = max(base, min(3.18 + ground, h - 2.2 * (levels - 1)))
    step = (h - base - 0.17) / max(1, levels - 1)

    def block(x, d, b, width, depth, height, col=trim, material="paint"):
        if min(width, depth, height) > 0.001:
            m.box(x, -d, z + b, width, depth, height, col, material)

    def face(x, d, b, width, height, col, material="paint"):
        panel(m, x, d, z + b, width, height, col, material)

    # Connect the new face to the existing wall, including the visible ends.
    block(
        0,
        0.061,
        min(ground, -0.03),
        w - 0.026,
        0.165,
        h - min(ground, -0.03) - 0.027,
        colour,
        role,
    )
    block(0, 0.16, ground - 0.08, w - 0.02, 0.085, 0.37, SAND if sash else SLATE)
    block(0, 0.151, h - 0.15, w, 0.14, 0.133, trim if sash else SLATE)
    if "cornice" in features:
        block(0, 0.2, h - 0.32, w, 0.16, 0.13)
        block(0, 0.243, h - 0.19, w, 0.25, 0.071)
        if levels > 1:
            block(0, 0.177, base - 0.09, w, 0.11, 0.13)
    if "quoin" in features:
        for side in (-1, 1):
            for j in range(int(h / 0.40)):
                wid = min(w * 0.14, 0.33 + 0.15 * (j % 2))
                block(side * (w - wid) / 2, 0.17, j * 0.40, wid, 0.088, 0.375)
    if "pilaster" in features:
        for j in range(bays + 1):
            x = (w - 0.31) * (j / bays - 0.5)
            block(x, 0.205, ground, 0.25, 0.144, h - ground - 0.3)
            block(x, 0.21, h - 0.52, 0.33, 0.19, 0.18)
    for j in range(bays):
        x = (j + 0.5) * pitch - w / 2
        for k in range(levels):
            bot = base + (k - 1) * step if k else ground
            ht = step if k else base - ground
            u = min(pitch * (0.49 if sash else 0.63), 1.54 if sash else 2.55)
            d = 0.19
            if k == 0 and shop:
                top = ht - min(0.79, ht * 0.248)
                door = j == bays // 2
                a = min(1.58, pitch * 0.82) if door else pitch - 0.27
                block(x, 0.178, bot, pitch - 0.014, 0.048, ht - 0.01, joinery)
                b = bot + (0.06 if door else 0.35)
                face(x, 0.21, b, a, top - (b - bot), (81, 105, 103), "glass")
                for side in (-1, 1):
                    block(
                        x + side * (pitch - 0.159) / 2,
                        0.247,
                        bot,
                        0.14,
                        0.135,
                        ht - 0.09,
                        joinery,
                    )
                    block(
                        x + side * (pitch - 0.159) / 2,
                        0.28,
                        bot + top - 0.12,
                        0.16,
                        0.16,
                        0.10,
                        trim,
                    )
                for l in range(1, max(1, math.ceil(a / 1.21))):
                    face(
                        x + a * (l / math.ceil(a / 1.21) - 0.5),
                        0.232,
                        b,
                        0.054,
                        top - (b - bot),
                        joinery,
                    )
                face(x, 0.238, bot + top - 0.42, a, 0.065, joinery)
                if door:
                    block(x + a * 0.34, 0.245, bot + 0.84, 0.042, 0.07, 0.41, GOLD)
                if "awning" in features:
                    for q in range(9):
                        l = x - pitch / 2 + 0.04 + (pitch - 0.08) * q / 9
                        r = l + (pitch - 0.08) / 9
                        za = z + bot + top
                        col = joinery if q % 2 == 0 else IVORY
                        m.poly(
                            [
                                (l, -1, za - 0.28),
                                (r, -1, za - 0.28),
                                (r, -0.26, za),
                                (l, -0.26, za),
                            ],
                            col,
                            "paint",
                        )
                        face((l + r) / 2, 1, bot + top - 0.42, r - l, 0.14, col)
                continue
            door = (
                k == 0
                and "door" in features
                and j == (bays - 1 if "end" in features else 0)
            )
            if door:
                u = min(1.26, pitch * 0.65)
                block(x, 0.18, bot, u + 0.22, 0.12, min(2.31, ht - 0.09), trim)
                a = min(2.17, ht - 0.19)
                face(x, 0.245, bot, u, a, joinery)
                face(x, 0.258, bot + a - 0.37, u - 0.11, 0.32, (87, 96, 91), "glass")
                for side in (-1, 1):
                    for low in (0.22, 0.92):
                        face(
                            x + side * u * 0.226, 0.254, bot + low, 0.36 * u, 0.59, INK
                        )
                block(x + 0.31 * u, 0.278, bot + 0.94, 0.07, 0.048, 0.07, GOLD)
                if "arch" in features and ht > 2.73:
                    arch(m, x, 0.262, z + bot + a, u, 0.37, trim)
                continue
            b = bot + min(0.86, ht * 0.27)
            a = min(2.31, ht * (0.52 if "arch" in features else 0.60))
            if (
                "bay" in features
                and j != (bays - 1 if "end" in features else 0)
                and k == 0
            ):
                block(x, 0.399, b - 0.21, u + 0.28, 0.55, a + 0.41, trim)
                block(x, 0.384, bot - 0.04, u + 0.29, 0.56, b - bot + 0.02, trim)
                for edge in (-1, 1):
                    block(x + edge * (u / 2 + 0.08), 0.407, b, 0.068, 0.57, a, trim)
                d = 0.70
                block(x, d - 0.22, b + a + 0.09, u + 0.41, 0.64, 0.13, SLATE)
            face(x, d - 0.025, b - 0.09, u + 0.22, a + 0.21, SLATE)
            face(x, d - 0.013, b - 0.058, u + 0.124, a + 0.123, trim)
            face(x, d, b, u, a, (98, 113, 113), "glass")
            face(x, d + 0.019, b + a * 0.48, u, 0.058, trim)
            if sash or u > 1.34:
                face(x, d + 0.021, b, 0.044, a, trim)
            if sash:
                for k2 in (0.24, 0.75):
                    face(x, d + 0.014, b + a * k2, u, 0.026, trim)
            block(x, d + 0.006, b - 0.112, u + 0.28, 0.198, 0.113, trim)
            if "arch" in features and not terrace:
                arch(m, x, d + 0.04, b + a + z, u, min(ht * 0.126, u * 0.42), trim)
            elif sash:
                block(x, d, b + a + 0.042, u + 0.27, 0.132, 0.129, trim)
            if "shutter" in features:
                for side in (-1, 1):
                    face(
                        x + side * (u * 0.5 + pitch * 0.096),
                        d + 0.023,
                        b,
                        pitch * 0.15,
                        a,
                        joinery,
                    )
            if "balcony" in features and k and pitch > 1.9:
                width = min(pitch - 0.21, u + 0.7)
                block(x, 0.53, bot, width, 0.85, 0.105, SLATE)
                block(x, 0.928, bot + 1.075, width, 0.048, 0.049, INK)
                for px in np.linspace(x - width * 0.49, x + width * 0.49, 10):
                    face(px, 0.927, bot + 0.095, 0.037, 1, INK)
                for side in (-1, 1):
                    block(
                        x + side * width * 0.49,
                        0.55,
                        bot + 1.075,
                        0.04,
                        0.79,
                        0.05,
                        INK,
                    )
    if shop:
        band = min(0.79, (base - ground) * 0.248)
        block(0, 0.232, base - band, w - 0.06, 0.184, band - 0.046, joinery)
        block(0, 0.292, base - 0.101, w, 0.212, 0.085, trim)
        if sign:
            logo(
                m,
                sign.upper(),
                0,
                0.343,
                z + base - band * 0.55,
                w - 0.41,
                band * 0.75,
                IVORY,
                None,
            )
    m.angles.pop()
    return {
        "mid": c.tolist(),
        "right": t.tolist(),
        "width": w,
        "height": h,
        "z": z,
        "bays": bays,
        "levels": levels,
    }
