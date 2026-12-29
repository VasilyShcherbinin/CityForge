"""Three apartment elevations, interpreted in studies/ocean-village/tower-update.md."""

from math import atan2, cos, degrees, sin, tau

from cityforge.scene.details import Face

from .frontage import DARK, PALE, STEEL, deck, glass, panel, shops

GREY = (188, 190, 191)
RUST = (154, 69, 46)
BROWN = (110, 69, 59)
GLASS = [(77, 99, 115), (76, 97, 110), (85, 110, 123), (88, 103, 117)]
DUSK = [(57, 66, 79), (54, 64, 74), (63, 77, 90)]
SEA = [(89, 129, 147), (79, 108, 126), (71, 107, 120)]


def _sheets(f, x, z, w, h, color):
    group = "Terracotta" if color in (RUST, BROWN) else "Cladding"
    n = max(1, round(w / 1.18))
    # Narrow expressed joints between rainscreen panels.
    for j in range(n):
        panel(f, group, x + w * j / n, z, w / n - 0.017, h - 0.018, 0.012, color)


def _curtain(f, x, z, w, h):
    glass(f, x, z + 0.045, w, h - 0.085, max(1, round(w / 1.45)), GLASS)
    panel(f, "Spandrels", x, z + 0.055, w, 0.43, 0.071, (59, 79, 99))
    panel(f, "Frames", x, z + 0.48, w, 0.05, 0.088, DARK)


def _stack(f, x, z, w, h, d=1.35):
    glass(f, x, z + 0.14, w, h - 0.22, max(2, round(w / 1.32)), DUSK)
    deck(f, x, z, w, d)
    f.assembly.group = "Balconies"
    for k in range(1, round(w / 1.25)):
        f.rect(
            x + k * w / round(w / 1.25), z + 0.18, 0.043, 1.04, d - 0.09, 0.09, STEEL
        )


def _return(f, x, z, w, h, color):
    _sheets(f, x, z, w, h, color)
    glass(f, x + w * 0.33, z + 0.29 * h, w * 0.34, h * 0.45, 1, DUSK)


def _moresby(f, u, z, w, h, floor):
    east, south = u[1], u[0]
    x, y = f.origin[:2]
    if east < -0.98 and w > 7:
        if y > 100:  # Shallow northern wing ends at the 13th floor plate.
            _sheets(f, 0, z, w, h, RUST)
            glass(f, 0, z + 0.26 * h, w * 0.46, 0.47 * h, 2, DUSK)
        else:
            # The grey west face continues to the base behind the low wing.
            stop = w - 2.47
            _sheets(f, 0, z, stop, h, GREY)
            glass(f, 0.93, z + 0.26 * h, stop - 2.24, 0.46 * h, 4, DUSK)
            glass(f, stop - 0.9, z + 0.26 * h, 0.81, 0.46 * h, 1, DUSK)
            _stack(f, stop, z, w - stop, h, 1.48)
    elif south < -0.98 and y > 93:
        if floor < 13:
            _sheets(f, 0, z, w, h, RUST)
            glass(f, w * 0.07, z + 0.26 * h, w * 0.24, h * 0.47, 1, DUSK)
            glass(f, w * 0.78, z + 0.26 * h, w * 0.22, h * 0.47, 1, DUSK)
        else:
            _sheets(f, 0, z, w, h, GREY)
            glass(f, 0.06 * w, z + 0.26 * h, 0.31 * w, 0.46 * h, 5, DUSK)
            glass(f, 0.43 * w, z, 0.15 * w, h - 0.08, 3, GLASS)
            for j in range(3):
                glass(
                    f, (0.62 + j * 0.13) * w, z + 0.26 * h, w * 0.076, 0.46 * h, 1, DUSK
                )
    elif south > 0.98 and 3.5 < w < 5 and 2 <= floor < 23:
        _return(f, 0, z, w, h, BROWN)
    elif south > 0.98 and 9 < w < 12 and x > -144 and 2 <= floor < 23:
        _stack(f, 0, z, 2.9, h)
        _curtain(f, 2.9, z, w - 2.9, h)
    elif east > 0.97 and w > 8:
        _stack(f, 0, z, w, h)
    else:
        _curtain(f, 0, z, w, h)


def _hawkins(f, u, z, w, h, floor):
    east, south = u[1], u[0]
    x, y = f.origin[:2]
    if east < -0.7 and south > 0.58 and y < 117 and w > 8 and 2 <= floor < 13:
        # Brown projected core on the long glazed southwest face.
        _stack(f, 0, z, 2.45, h)
        _return(f, 2.45, z, 3.1, h, BROWN)
        _curtain(f, 5.55, z, w - 5.55, h)
    elif east > 0.58 and south > 0.68 and w > 7 and x > -110:
        if floor < 10:
            _stack(f, 0, z, w - 4, h)
            _return(f, w - 4, z, 4, h, RUST)
        else:
            _stack(f, 0, z, w, h)
    elif east > 0.65 and south < -0.45 and w > 6:
        _sheets(f, 0, z, w, h, RUST if floor < 10 else GREY)
        glass(f, w * 0.12, z + h * 0.26, w * 0.7, h * 0.48, max(2, round(w / 2)), DUSK)
    elif east < -0.64 and south > 0.48 and y > 120:
        _sheets(f, 0, z, w, h, GREY)
        glass(f, 0.07 * w, z + 0.3 * h, 0.55 * w, h * 0.43, 3, DUSK)
        _stack(f, 0.68 * w, z, 0.32 * w, h)
    elif east > 0.62 and south > 0.68 and w > 4 and y > 115:
        _stack(f, 0, z, w, h)
    else:
        _curtain(f, 0, z, w, h)


def _grocery(f, w, z, h):
    """Dark glazed storefront, pale return, doors and four turquoise sign loops."""
    panel(f, "Shopfronts", 0, z, w, h, 0.015, PALE)
    glass(f, 0.31, z + 0.1, w - 0.62, h - 1.03, 10, DUSK)
    panel(f, "Shopfronts", 0.3, z + h - 1.05, w * 0.73, 0.91, 0.125, DARK)
    for j in range(3):
        panel(f, "Frames", w * 0.27 + j * 0.91, z + 0.1, 0.071, h - 1.15, 0.111, STEEL)
    for col in range(2):
        for row in range(2):
            x = w * 0.816 + col * 0.36
            center = z + h - 0.77 + row * 0.39
            path = [
                (x + 0.177 * cos(i * tau / 12), center + 0.177 * sin(i * tau / 12))
                for i in range(12)
            ]
            f.assembly.group = "Shopfronts"
            for a, b in zip(path, path[1:] + path[:1]):
                f.line(a, b, 0.14, 0.084, (10, 160, 191))
    f.assembly.group = "Shopfronts"
    f.rect(w / 2, z + h - 0.15, w, 0.18, 0, 1.45, PALE)


def _quay(f, u, z, w, h, floor):
    waterfront = u[1] > 0.4 or u[0] > 0.5
    corner = 34 < f.origin[1] < 37 and u[0] > 0.7
    if floor == 0:
        if corner:
            _grocery(f, w, z, h)
        else:
            shops(f, w, z, h, waterfront)
        return
    modules = max(1, round(w / 5.5))
    if corner:
        modules = 4
    pitch = w / modules
    for j in range(modules):
        x = pitch * j
        balcony = (
            waterfront
            and pitch > 3
            and (j % 2 == 0 if corner else (modules <= 2 or 0 < j < modules - 1))
        )
        if balcony:
            _stack(f, x, z, pitch, h)
            panel(f, "Frames", x + pitch * 0.29, z + 0.1, 0.17, h - 0.17, 0.119, STEEL)
        else:
            panel(f, "Cladding", x, z, pitch, h, 0.015, PALE)
            glass(f, x + pitch * 0.19, z + 0.44, pitch * 0.62, h - 0.82, 2, SEA)
            panel(
                f,
                "Frames",
                x + pitch * 0.19,
                z + h * 0.38,
                pitch * 0.62,
                0.09,
                0.099,
                DARK,
            )
        if waterfront:
            f.assembly.group = "Frames"
            f.rect(x, z, 0.32, h, 0, 1.41, PALE)
    if waterfront:
        f.assembly.group = "Frames"
        f.rect(w, z, 0.32, h, 0, 1.41, PALE)


def elevation(m, p, base, h, first, levels, name):
    from .district import edges

    quay = name == "Alexandra Quay"
    fill = _moresby if name == "Moresby Tower" else _hawkins
    step = h / levels
    for a, u, w in edges(p.exterior):
        f = Face(m, *a, degrees(atan2(u[1], u[0])))
        panel(f, "Walls", 0, base, w, h, 0, DARK)
        if w < 1.3:
            continue
        for i in range(levels):
            z = base + i * step
            if quay:
                _quay(f, u, z, w, step, first + i)
            elif first + i == 0:
                shops(f, w, z, step, False)
            else:
                fill(f, u, z, w, step, first + i)
        m.group = "Roofline"
        f.rect(w / 2, base + h - 0.13, w, 0.13, 0, 0.15, PALE if quay else DARK)
