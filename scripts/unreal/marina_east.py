"""Ocean Village v2 additive details, in ENU metres ODN. See marina-east.json.

All bay locations and stepping come from the individual release meshes.
Dimensions of trim, privacy screens and shop canopies are design inferences.
"""

import itertools
import json
import math
from pathlib import Path

import numpy as np
import trimesh
from frontages import rectangles
from union_castle import Geometry

SOURCE = Path("runs/v2/glb/CityForge")
INDEX = Path("studies/ocean-village/marina-east.json")
LIGHT = (220, 220, 210)
STEEL = (156, 165, 167)
DARK = (51, 61, 67)
NAVY = (40, 65, 86)


def plane(m, x, z, w, h, depth, rgb, material="paint"):
    m.poly(
        [
            (x, -depth, z),
            (x + w, -depth, z),
            (x + w, -depth, z + h),
            (x, -depth, z + h),
        ],
        rgb,
        material,
    )


def sill(m, x, z, w, h, depth, rgb):
    plane(m, x, z, w, h, depth, rgb)
    m.poly(
        [(x, -depth, z + h), (x + w, -depth, z + h), (x + w, 0, z + h), (x, 0, z + h)],
        rgb,
        "paint",
    )


def screens(m, z, w, h):
    # Low contrast roller shades and bottom tracks. Keep the existing
    # joinery in front and allow uninterrupted reflection on most bays.
    if m.rng.random() < 0.34:
        drop = h * m.rng.uniform(0.18, 0.72)
        colour = [(107, 121, 122), (83, 98, 111), (130, 131, 118)][
            int(m.rng.integers(3))
        ]
        plane(m, 0.025, z + h - drop, w - 0.05, drop - 0.015, 0.006, colour, "plain")
        plane(m, 0.025, z + h - drop, w - 0.05, 0.025, 0.009, DARK)


def wings(m, b, z, w, h):
    # Bare panel strips in roofs.wings. Treat the high continuous lights
    # differently from the low pitched street blocks and the halls.
    if h < 0.55:
        plane(m, 0, z, w, h, 0.016, DARK)
        return
    canute = b["street"] == "Canute Road" or b["id"] in {
        "way/185004145",
        "way/184354994",
    }
    halls = b["id"] == "way/184342425"
    ribbon = h > 2.35
    frame = DARK if ribbon else LIGHT if halls or canute else NAVY
    for x in (0, w - 0.06):
        plane(m, x, z, 0.06, h, 0.042, frame)
    plane(m, 0, z + h - 0.065, w, 0.065, 0.045, frame)
    plane(m, w * (0.32 if halls else 0.5) - 0.023, z, 0.046, h, 0.054, frame)
    plane(m, 0.06, z + h * (0.62 if ribbon else 0.73), w - 0.12, 0.043, 0.05, frame)
    if ribbon:
        plane(m, 0.06, z, w - 0.12, h * 0.2, 0.014, (73, 99, 113), "glass")
        plane(m, 0.06, z + h * 0.2, w - 0.12, 0.049, 0.04, STEEL)
        sill(m, -0.035, z - 0.085, w + 0.07, 0.11, 0.135, STEEL)
    else:
        sill(m, -0.075, z - 0.075, w + 0.15, 0.092, 0.17, (198, 186, 163))
        if canute or halls:
            plane(
                m,
                -0.085,
                z + h,
                w + 0.17,
                0.145,
                0.048,
                (149, 88, 62) if halls else (220, 208, 185),
                "brick" if halls else "stone",
            )
    screens(m, z, w, h)


def shops(m, b, a, u, w, h):
    z = a[2]
    trim = (118, 66, 54) if b["name"] == "Maritimo Lounge" else NAVY
    plane(m, 0.02, z + 0.1, w - 0.04, 0.32, 0.07, trim)
    plane(m, 0, z + 2.28, w, 0.085, 0.08, STEEL)
    # Orient short weather hoods toward the basin, not into the towers.
    if u[0] > 0.45 and z < b["ground"] + 1:
        high = z + min(h - 0.14, 3.1)
        m.poly(
            [
                (0, -0.02, high),
                (0, -1, high - 0.31),
                (w, -1, high - 0.31),
                (w, -0.02, high),
            ],
            trim,
            "plain",
        )
        plane(m, 0, high - 0.5, w, 0.19, 1, trim)
        m.box(0.035, -0.49, high - 0.37, 0.048, 0.98, 0.056, DARK, "paint")


def decks(m, b):
    # Six levels, 2.76 m centres and 1.09 m parapets in v2. Follow the
    # faceted circular ends as well as the straight bays. No ramps inferred.
    ring = np.array(b["outline"][0])
    for a, c in itertools.pairwise(ring):
        dx, dy = c - a
        w = math.hypot(dx, dy)
        if w < 0.2:
            continue
        m.angles = [0, (math.atan2(dy, dx), *a)]
        for i in range(6):
            z = b["ground"] + i * 2.76
            plane(m, 0, z + 0.02, w, 0.94, 0.035, LIGHT, "plain")
            sill(m, 0, z + 0.95, w, 0.112, 0.085, STEEL)
            plane(m, 0, z + 0.12, w, 0.073, 0.05, NAVY)
            if w > 6:
                for x in np.arange(0.15, w, 6):
                    plane(m, x - 0.06, z, 0.12, 1.09, 0.062, DARK)


def hotel(m):
    # Solar-control fins to the rooftop lounge above the existing
    # Quay03 fascia, indexed to harbour_detail's real bay divisions.
    from harbour_detail import LEVELS, ORIGIN, YAW

    a, end, w, z, top = LEVELS[-1]
    count = math.ceil((end - a - 2) / 3.9)
    m.angles = [0, (YAW, *ORIGIN[:2])]
    for side in (-1, 1):
        for x in np.linspace(a + 1, end - 1, count + 1):
            m.box(
                x,
                side * (w + 0.19),
                ORIGIN[2] + z + 0.03,
                0.068,
                0.4,
                top - z - 0.06,
                LIGHT,
                "paint",
            )
        for rise in (0.19, 0.4, 0.61):
            m.box(
                (end + a) / 2,
                side * (w + 0.32),
                ORIGIN[2] + top - rise,
                end - a - 2,
                0.21,
                0.047,
                STEEL,
                "paint",
            )


def arcadia(m, b):
    """Arcadia House's bow, around the two mapped south-facing facets."""
    z = b["ground"]
    # Keep the bow beyond the shallow V of the source and return to
    # the wall at its ends. Four occupied floors beneath the roof box.
    angles = np.linspace(-0.68, 0.68, 9)
    points = np.array(
        [(-214.32 + 5.78 * math.sin(t), -64.99 - 5.78 * math.cos(t)) for t in angles]
    )
    for a, c in itertools.pairwise(points):
        dx, dy = c - a
        w = math.hypot(dx, dy)
        m.angles = [0, (math.atan2(dy, dx), *a)]
        for i in range(4):
            plane(
                m, 0, z + i * 3.04, w, 3.04, 0, (54, 89 + i * 4, 117 + i * 5), "glass"
            )
            plane(m, 0, z + i * 3.04, w, 0.29, 0.026, NAVY)
            plane(m, 0, z + i * 3.04 + 0.3, w, 0.07, 0.039, STEEL)
        m.box(0, -0.046, z, 0.062, 0.12, 12.2, DARK, "paint")
        # Metal roof brow and fascia.
        m.box(w / 2, -0.18, z + 12.14, w + 0.13, 1.34, 0.21, STEEL, "paint")
        plane(m, -0.063, z + 12.16, w + 0.126, 0.063, 0.87, LIGHT)


def deck(m, z, w):
    # Light glass-front balcony on a cantilevered slab.
    m.box(w / 2, -0.46, z - 0.19, w + 0.1, 1.04, 0.16, LIGHT, "plain")
    plane(m, 0, z, w, 0.84, 0.94, (76, 112, 131), "glass")
    m.box(w / 2, -0.947, z + 0.85, w + 0.06, 0.059, 0.062, NAVY, "paint")
    for x in (0, w):
        m.box(x, -0.949, z - 0.08, 0.056, 0.064, 0.99, NAVY, "paint")
        m.box(x, -0.476, z + 0.85, 0.056, 0.96, 0.062, NAVY, "paint")
        m.poly(
            [(x, 0, z), (x, -0.94, z), (x, -0.94, z + 0.84), (x, 0, z + 0.84)],
            (82, 111, 122),
            "glass",
        )


STONE = (211, 201, 180)
LIME = (232, 228, 217)
RED = (156, 78, 56)
BRONZE = (78, 66, 49)
CALSHOT = {
    "way/" + str(i)
    for i in (
        184894169,
        184894173,
        184894178,
        184894183,
        184894201,
        184894220,
        184894222,
        184894230,
        184894241,
        217755436,
    )
}
TASMAN = {"way/188728639", "way/188728646"}
MISTRAL = {"way/217749937", "way/217749398"}


def trim(m, x, z, w, h, d, c=STONE):
    m.box(x, -d / 2, z, w, d, h, c, "stone")


def sash(m, x, z, w, h, colour=LIME, lights=2):
    plane(m, x - w / 2 - 0.074, z - 0.068, w + 0.148, h + 0.136, 0.113, colour)
    plane(m, x - w / 2, z, w, h, 0.127, (53, 73, 85), "glass")
    for i in range(1, lights):
        plane(m, x - w / 2 + i * w / lights - 0.021, z, 0.042, h, 0.148, colour)
    plane(m, x - w / 2, z + h * 0.55, w, 0.052, 0.157, colour)
    trim(m, x, z - 0.12, w + 0.33, 0.12, 0.247)


def provincial(m, w, z):
    """Canute Road frontage keyed to Historic England entry 1387843."""
    cx = w * 0.5
    plane(m, 0, z, w, 12.25, 0.075, (183, 130, 89), "buff")
    for x in (0.38, w - 0.38):
        for i in range(23):
            trim(m, x, z + i * 0.525, 0.67 if i % 2 else 0.86, 0.495, 0.175)
    for level, height, depth in (
        (0, 0.4, 0.19),
        (2.76, 0.14, 0.157),
        (4.29, 0.34, 0.32),
        (11.54, 0.28, 0.3),
        (11.82, 0.11, 0.42),
        (12.06, 0.17, 0.31),
    ):
        trim(m, cx, z + level, w + 0.05, height, depth)
    for x in (cx - 3.8, cx, cx + 3.8):
        central = x == cx
        for level, h in ((5.23, 2.61 if central else 2.11), (8.95, 1.85)):
            width = 2.03 if central else 1.42
            edged = central and level == 5.23
            plane(
                m,
                x - width / 2 - 0.26,
                z + level - 0.19,
                width + 0.52,
                h + 0.47,
                0.089,
                STONE if edged else (131, 63, 48),
                "stone" if edged else "brick",
            )
            sash(m, x, z + level, width, h, BRONZE, 3 if central else 2)
            trim(m, x, z + level + h + 0.035, 0.31, 0.34, 0.19)
            if edged:
                trim(m, x, z + level + h + 0.19, width + 1, 0.22, 0.31)
                for side in (-1, 1):
                    trim(m, x + side * 1.18, z + level + h - 0.19, 0.195, 0.38, 0.27)
        if not central:
            sash(m, x, z + 0.7, 1.55, 2.69, BRONZE, 3)
            for side in (-1, 1):
                for i in range(7):
                    trim(m, x + side * 1.037, z + 0.48 + 0.43 * i, 0.4, 0.405, 0.237)
            trim(m, x, z + 3.49, 2.66, 0.37, 0.293)
            continue
        plane(m, cx - 1, z, 2, 2.76, 0.128, BRONZE)
        for side in (-1, 1):
            plane(
                m,
                cx + side * 0.47 - 0.37,
                z + 0.67,
                0.74,
                1.79,
                0.151,
                (48, 62, 64),
                "glass",
            )
            for i in range(6):
                trim(m, cx + side * 1.24, z + 0.455 * i, 0.46, 0.429, 0.266)
        crown = z + 2.76
        for i in range(15):
            a = i * math.pi / 15
            b = a + math.pi / 15

            def point(r, t, d, crown=crown):
                return (cx + r * math.cos(t), -d, crown + r * math.sin(t))

            m.poly(
                [(cx, -0.13, crown), point(1, a, 0.13), point(1, b, 0.13)],
                DARK,
                "glass",
            )
            m.poly(
                [
                    point(r, t, 0.258)
                    for r, t in (
                        (1, a + 0.007),
                        (1.47, a + 0.007),
                        (1.47, b - 0.007),
                        (1, b - 0.007),
                    )
                ],
                STONE,
                "stone",
            )
    # The stepped v2 roof still contains the attic. Keep the cap below it.
    for x in np.linspace(0.55, w - 0.55, 22):
        trim(m, x, z + 11.92, 0.22, 0.14, 0.19)


def three_canute(m, w, z):
    """Rendered front, first-floor ironwork and pediment of number 3."""
    cx = w * 0.5
    plane(m, 0, z, w, 12.77, 0.077, LIME, "plain")
    for level, d in (
        (0.03, 0.21),
        (2.99, 0.38),
        (6.13, 0.234),
        (9.62, 0.32),
        (12.55, 0.19),
    ):
        trim(m, cx, z + level, w, 0.167, d, LIME)
    for x in (w / 6, cx, w * 5 / 6):
        centre = x == cx
        sash(m, x, z + 10.41, 1.19, 1.21)
        sash(m, x, z + 7.42, 1.47, 1.75)
        sash(m, x, z + 3.52, 1.36 if centre else 2.38, 2.12, LIME, 2 if centre else 3)
        trim(m, x, z + 5.81, 2.22 if centre else 2.86, 0.15, 0.31, LIME)
        if centre:
            for side in (-1, 1):
                trim(m, x + side * 0.894, z + 3.29, 0.24, 2.52, 0.265, LIME)
            m.poly(
                [
                    (x - 1.22, -0.33, z + 5.94),
                    (x + 1.22, -0.33, z + 5.94),
                    (x, -0.33, z + 6.59),
                ],
                LIME,
                "stone",
            )
            plane(m, x - 0.69, z, 1.38, 2.7, 0.14, (75, 67, 61))
        else:
            sash(m, x, z + 0.39, 2.83, 2.23, BRONZE, 2)
    for x in np.linspace(0.46, w - 0.46, 47):
        m.box(x, -0.406, z + 3.14, 0.028, 0.03, 0.784, DARK, "paint")
    m.box(cx, -0.406, z + 3.904, w - 0.85, 0.055, 0.052, DARK, "paint")


def skins(m, b, quads):
    key = b["id"]
    for a, u, w, h in quads:
        m.angles = [0, (math.atan2(u[1], u[0]), *a[:2])]
        z = a[2]
        if key == "way/184354993" and u[0] > 0.94 and w > 9 and z < b["ground"] + 0.1:
            three_canute(m, w, z)
        elif (
            key == "way/184356099" and u[0] < -0.95 and w > 12 and z < b["ground"] + 0.1
        ):
            provincial(m, w, z)
        elif (
            key == "way/184354994" and u[0] > 0.93 and w > 3.5 and z < b["ground"] + 0.1
        ):
            # Ground floor shop windows and recessed entrance colour.
            plane(m, 0.14, z + 0.09, w - 0.28, 2.28, 0.09, NAVY)
            plane(m, 0.25, z + 0.41, w - 0.5, 1.84, 0.109, (56, 82, 93), "glass")
            for f in (0.29, 0.7):
                plane(m, f * w, z + 0.19, 0.084, 2.1, 0.124, LIGHT)
            trim(m, w / 2, z + 2.38, w, 0.43, 0.17, NAVY)
        elif key in CALSHOT | TASMAN and w > 0.45:
            plane(m, 0.008, z, w - 0.016, h, 0.012, (162, 81, 54), "brick")
            sill(m, 0, z + h - 0.253, w, 0.073, 0.141, STONE)
            if w > 4:
                plane(m, 0.07, z, 0.084, h - 0.18, 0.087, DARK)
            if key in TASMAN:
                plane(m, 0, z + 0.36, w, 0.124, 0.024, STONE, "stone")
        elif (
            key in {"way/509291790", "way/184342424", "relation/3522567"}
            and w > 0.55
            and h > 0.4
        ):
            if key == "way/509291790":
                if u[1] > 0.5:
                    plane(m, 0, z, w, h, 0.012, (161, 121, 85), "plain")
                    for x in np.arange(0.09, w, 0.35):
                        plane(m, x, z, 0.021, h, 0.021, (116, 88, 63), "paint")
                else:
                    plane(m, 0, z, w, h, 0.015, (148, 87, 66), "brick")
            else:
                plane(m, 0, z, w, h, 0.012, (176, 106, 72), "brick")
            sill(m, 0, z + h - 0.19, w, 0.128, 0.132, DARK)
            if key == "relation/3522567":
                plane(m, 0, z + h - 0.62, w, 0.39, 0.025, (73, 77, 77), "plain")
        elif key == "way/218461147" and w > 4 and h > 7:
            # Rainscreen joints stay behind the blue and white bays.
            for level in np.arange(z + 3.21, z + h - 0.21, 3.23):
                plane(m, 0, level, w, 0.027, 0.008, (147, 172, 181))


def bow(m, z, w, h):
    """Wrap the existing slab edge with a segmented glazed balcony bow."""

    def rim(f):
        return (w * f, -0.074 - 0.282 * math.sin(math.pi * f))

    for lo, hi in itertools.pairwise(np.linspace(0, 1, 6)):
        a, c = rim(lo), rim(hi)
        for base, top, colour, role in (
            (z - 0.156, z, LIGHT, "plain"),
            (z, z + h, (91, 131, 147), "glass"),
            (z + h, z + h + 0.069, NAVY, "paint"),
        ):
            m.poly([(*a, base), (*c, base), (*c, top), (*a, top)], colour, role)
        for height in (z - 0.156, z):
            m.poly(
                [
                    (*a, height),
                    (*c, height),
                    (c[0], -0.04, height),
                    (a[0], -0.04, height),
                ],
                LIGHT,
                "plain",
            )
        if lo:
            m.poly(
                [
                    (a[0] - 0.016, a[1] - 0.014, z),
                    (a[0] + 0.016, a[1] - 0.014, z),
                    (a[0] + 0.016, a[1] - 0.014, z + h),
                    (a[0] - 0.016, a[1] - 0.014, z + h),
                ],
                STEEL,
                "paint",
            )


def detail(m, b, panes):
    model = b["model"]
    for i, (a, u, w, h) in enumerate(panes):
        z = a[2]
        m.angles = [0, (math.atan2(u[1], u[0]), *a[:2])]
        if model == "Stepped wings":
            # The two heritage street fronts replace the generic visible
            # panel pattern with their own bay spacing. Leave the side
            # windows and attic panels under the general trim pass.
            if b["id"] == "way/184354993" and u[0] > 0.94 and a[1] < 181:
                continue
            if b["id"] == "way/184356099" and u[0] < -0.95 and z < b["ground"] + 12.25:
                continue
            if b["id"] == "way/184354994" and u[0] > 0.93 and z < b["ground"] + 1:
                continue
            wings(m, b, z, w, h)
            # Retain the opening rhythm on the Charter House podium,
            # grouping projecting balconies in aligned vertical stacks.
            if (
                b["id"]
                in {
                    "way/184356105",
                    "way/184359516",
                    "relation/3522567",
                    "way/509291790",
                }
                and z > b["ground"] + 2
                and h > 2.3
                and (u[0] > 0.55 or u[1] > 0.55)
                # Rows of facade() use w = .91 bay. Quantise the offset
                # on the tangent, independent of the level index.
                and round(a @ u * 0.91 / w) % 3 == 0
            ):
                deck(m, z, w)
        elif model == "Quayside retail":
            shops(m, b, a, u, w, h)
        elif model == "Tower study":
            # Quay03 already has cover sections and some open vents.
            if z > 9 and h > 1.5 and i % 29 != 3:
                screens(m, z, w, h)
        elif model == "Channel study":
            sill(m, 0, z - 0.046, w, 0.059, 0.108, STEEL)
            plane(m, w * 0.68, z, 0.038, h, 0.035, DARK)
            if h > 2:
                plane(m, 0, z + h * 0.81, w, 0.049, 0.041, STEEL)
                if b["id"] in MISTRAL and z > b["ground"] + 2:
                    # Glass infills and warm rail caps between existing
                    # metal uprights. The panel origin is 56 mm off-wall.
                    plane(
                        m,
                        -0.025,
                        z + 0.121,
                        w + 0.05,
                        0.892,
                        0.249,
                        (82, 111, 119),
                        "glass",
                    )
                    sill(m, -0.026, z + 1.039, w + 0.052, 0.065, 0.316, BRONZE)
        elif model == "Office study":
            for f in (1 / 3, 2 / 3):
                plane(m, w * f, z, 0.043, h, 0.07, DARK)
            plane(m, 0, z + h * 0.77, w, 0.053, 0.078, DARK)
            sill(m, 0, z - 0.065, w, 0.09, 0.152, LIGHT)
            screens(m, z, w, h)
        else:
            blue = model == "Sapphire and Cobalt"
            if b["id"] == "way/218436321" and 1.55 < w < 1.8 and z > b["ground"] + 2:
                m.box(w * 0.5, -0.176, z + 0.62, w + 0.13, 0.049, 0.052, DARK, "paint")
                for x in np.linspace(-0.044, w + 0.044, 10):
                    plane(m, x - 0.014, z - 0.05, 0.028, 0.67, 0.182, DARK)
            if blue and w > 3:
                for f in (0.25, 0.5, 0.75):
                    plane(m, w * f, z, 0.061, h, 0.065, NAVY)
                plane(m, 0, z + h * 0.72, w, 0.057, 0.072, STEEL)
            else:
                sill(
                    m,
                    -0.052,
                    z + h + 0.012,
                    w + 0.104,
                    0.072,
                    0.087,
                    NAVY if blue else LIGHT,
                )
                if h > 1 and w > 1.5:
                    plane(m, 0.24 * w, z, 0.035, h, 0.034, DARK if blue else LIGHT)
            screens(m, z, w, h)


def build():
    ids = json.loads(INDEX.read_bytes())
    scene = trimesh.load_scene(SOURCE / "model.glb", process=False)
    result = {}
    for b in json.loads((SOURCE / "report.json").read_bytes())["buildings"]:
        key = b["id"]
        if key not in ids:
            continue
        m = Geometry()
        m.rng = np.random.default_rng(int(key.split("/")[1]))
        if b["model"] == "Hotel study":
            hotel(m)
        elif b["model"] == "Parking decks":
            decks(m, b)
        else:
            if key == "way/53669908":
                arcadia(m, b)
            for group in ("Glass", "Balustrades", "Walls", "Masonry", "Cladding"):
                if group not in b["faces"]:
                    continue
                mesh = scene.geometry[group]
                lo, hi = b["faces"][group]
                panes = rectangles(mesh.vertices[mesh.faces[lo:hi]])
                if group == "Glass":
                    detail(m, b, panes)
                elif group in ("Walls", "Masonry", "Cladding"):
                    skins(m, b, panes)
                elif b["model"] in ("Quay apartments", "Sapphire and Cobalt"):
                    for a, u, w, h in panes:
                        m.angles = [0, (math.atan2(u[1], u[0]), *a[:2])]
                        if key in {
                            "way/218461147",
                            "way/218462038",
                            "way/218462039",
                            "way/218462091",
                        } and (u[0] > 0.45 or u[1] < -0.45):
                            bow(m, a[2], w, h)
                        for x in np.arange(1, math.ceil(w), 1):
                            if x < w - 0.18:
                                plane(m, x - 0.018, a[2], 0.036, h, 0.054, STEEL)
                        plane(m, 0.04, a[2], w - 0.08, 0.054, 0.048, DARK)
                        # streets.balcony leaves both sides open below
                        # the side rails. Its front pane is 955 mm from
                        # the wall. Keep a clearance to the corner post.
                        for x in (0.03, w - 0.03):
                            z = a[2]
                            m.poly(
                                [
                                    (x, 0.025, z),
                                    (x, 0.949, z),
                                    (x, 0.949, z + h),
                                    (x, 0.025, z + h),
                                ],
                                (82, 114, 127),
                                "glass",
                            )
        if not m.parts:
            raise ValueError(key)
        m.angles = [0]
        result[key] = m
    if result.keys() != ids.keys():
        raise ValueError("Unexpected release or evidence index")
    return result
