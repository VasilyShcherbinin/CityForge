"""Marina elevations. See studies/ocean-village/frontage.md for the visual evidence."""

from math import atan2, ceil, degrees

from cityforge.scene.details import Face

DARK = (32, 43, 48)
STEEL = (76, 88, 93)
PALE = (226, 222, 209)
TEAL = [(42, 69, 77), (58, 91, 98), (80, 106, 108), (37, 60, 68)]
PODIUM = {"way/519433062", "way/509291787", "way/410661848"}


def panel(f, group, x, z, w, h, d, color):
    """Single outward-facing panel at depth d from the wall."""
    m = f.assembly
    m.group = group
    m.put(
        [
            f.pos(x, z, d),
            f.pos(x + w, z, d),
            f.pos(x + w, z + h, d),
            f.pos(x, z + h, d),
        ],
        [[0, 1, 2], [0, 2, 3]],
        color,
    )


def glass(f, x, z, w, h, count, palette):
    """Individual panes with slim joints, small opening lights and transoms."""
    m = f.assembly
    pitch = w / count
    for j in range(count):
        a = x + j * pitch
        tint = m.rng.choice(palette)
        panel(f, "Glass", a + 0.028, z, pitch - 0.056, h, 0.056, tint)
        if j % 3 == 1:
            panel(f, "Frames", a, z + 0.69 * h, pitch, 0.055, 0.074, DARK)
            if m.rng.random() < 0.18:
                panel(
                    f,
                    "Blinds",
                    a + 0.035,
                    z + 0.69 * h + 0.065,
                    pitch - 0.07,
                    0.31 * h - 0.08,
                    0.08,
                    (143, 148, 141),
                )


def deck(f, x, z, w, depth):
    """Dark balcony nosing, segmented glass balustrade and return rails."""
    m = f.assembly
    m.group = "Balconies"
    f.rect(x + w / 2, z, w, 0.18, 0, depth, DARK)
    f.rect(x + w / 2, z + 1.21, w, 0.045, depth - 0.07, 0.07, STEEL)
    count = ceil(w / 1.45)
    for j in range(count):
        a = x + j * w / count
        panel(
            f,
            "Balustrades",
            a + 0.013,
            z + 0.19,
            w / count - 0.026,
            1.015,
            depth - 0.04,
            (80, 135, 143),
        )
    m.group = "Balconies"
    for a in [x + 0.035, x + w - 0.035]:
        f.rect(a, z + 0.18, 0.047, 1.07, depth - 0.07, 0.055, DARK)
        f.rect(a, z + 1.21, 0.055, 0.045, 0, depth, STEEL)


def shops(f, w, z, h, awning):
    m = f.assembly
    bays = max(1, round(w / 4.6))
    for j in range(bays):
        width = w / bays
        x = width * j
        glass(f, x, z + 0.21, width, h - 0.61, max(2, round(width / 1.3)), TEAL)
        m.group = "Shopfronts"
        f.rect(x + 0.09, z, 0.18, h, 0, 0.26, PALE)
        f.rect(x + width / 2, z + h * 0.66, width, 0.1, 0.08, 0.12, DARK)
        f.rect(x + width / 2, z + h - 0.46, width, 0.46, 0, 0.32, STEEL)
        if awning and width > 3:
            f.rect(
                x + width / 2,
                z + h * 0.66,
                width - 0.16,
                0.09,
                0.15,
                1.34,
                (95, 114, 116),
            )
            f.rect(
                x + width / 2,
                z + h * 0.66 - 0.15,
                width - 0.16,
                0.19,
                1.46,
                0.06,
                (50, 76, 78),
            )
            for s in [-1, 1]:
                f.rect(
                    x + width / 2 + s * 0.11, z + 0.91, 0.042, 0.61, 0.085, 0.09, PALE
                )


def _podium(m, p, base, h, levels):
    """Retail frontage on the three low podiums beside the towers."""
    from .district import edges

    step = h / levels
    for a, u, w in edges(p.exterior):
        f = Face(m, *a, degrees(atan2(u[1], u[0])))
        panel(f, "Walls", 0, base, w, h, 0, DARK)
        if w < 1.3:
            continue
        shops(f, w, base, step, u[1] > 0.4 or u[0] > 0.5)
        for i in range(1, levels):
            z = base + i * step
            glass(f, 0, z + 0.2, w, step - 0.44, max(1, round(w / 1.55)), TEAL)
            m.group = "Shopfronts"
            f.rect(w / 2, z, w, 0.24, 0, 0.32, PALE)
        m.group = "Frames"
        modules = max(1, round(w / 4.6))
        for k in range(modules + 1):
            f.rect(k * w / modules, base, 0.28, h, 0, 0.34, PALE)
        m.group = "Roofline"
        f.rect(w / 2, base + h - 0.13, w, 0.13, 0, 0.15, DARK)


def retail(m, p, h):
    from .district import BASE, sheet

    _podium(m, p, BASE, h, 3 if h > 8 else 1)
    m.group = "Roofs"
    sheet(m, p, BASE + h, (110, 115, 107))
    if h > 8:
        # Low planting inside the roof perimeter, below the original roof plant.
        m.group = "Planters"
        for inset in (1.0, 1.5):
            core = p.buffer(-inset)
            for j in range(int(core.length / 1.2)):
                point = core.exterior.interpolate(j * 1.2)
                m.box(
                    (point.x, point.y, BASE + h + 0.24),
                    (0.85, 0.85, 0.48),
                    m.rng.choice([(64, 90, 54), (87, 106, 60)]),
                )


def promenade(m, land, blocks):
    """Limit the paved frontage to dry land outside actual footprints."""
    import shapely as sh

    from .district import BASE, sheet

    edge = sh.Polygon(
        [(-155, -18), (-130, -18), (-110, 55), (-91, 101), (-106, 108), (-156, 73)]
    )
    plaza = edge.intersection(land).difference(sh.union_all(blocks))
    m.group = "Promenade"
    sheet(m, plaza, BASE + 0.018, (191, 180, 159))
    z = BASE + 0.05
    for x, y, angle, count in [(-145, 1, 90, 5), (-129, 81, 41, 5), (-150, 72, 0, 4)]:
        f = Face(m, x, y, angle)
        for j in range(count):
            pos = j * 3.2
            c = f.pos(pos, 0)
            if not plaza.contains(sh.Point(c[:2]).buffer(1.48)):
                continue
            m.group = "Terraces"
            f.rect(pos, z, 0.09, 0.74, -0.045, 0.09, STEEL)
            f.rect(pos, z + 0.73, 0.87, 0.065, -0.42, 0.84, (154, 112, 76))
            for side in (-1, 1):
                xseat = pos + side * 0.79
                f.rect(xseat, z + 0.43, 0.45, 0.068, -0.23, 0.46, DARK)
                f.rect(xseat + 0.21 * side, z + 0.46, 0.06, 0.42, -0.23, 0.46, DARK)
                for d in [-0.20, 0.16]:
                    f.rect(xseat, z, 0.36, 0.43, d, 0.04, STEEL)
            if j % 2 == 0:
                f.rect(pos, z + 0.8, 0.055, 1.96, -0.027, 0.055, STEEL)
                m.drum(*c[:2], 1.39, z + 2.37, 0.08, z + 2.8, (228, 213, 179))
    return plaza
