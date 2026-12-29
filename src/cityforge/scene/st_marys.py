"""Authored exterior study in local metres. Origins and ornament are estimates."""

import math

import numpy as np

from .details import (
    Assembly,
    Face,
    ashlar,
    glass,
    lead,
    ridge,
    shadow,
    slate,
    stone,
)


class Church(Assembly):
    def roof(self, x1, x2, half, eave, peak):
        a = [
            (x, y, z)
            for x in (x1, x2)
            for y, z in [(-half, eave), (half, eave), (0, peak)]
        ]
        self.loft(a[:3], a[3:], slate)
        self.box(((x1 + x2) / 2, 0, peak), (x2 - x1, 0.23, 0.21), ridge)
        for sign in (-1, 1):
            self.box(((x1 + x2) / 2, sign * half, eave), (x2 - x1, 0.18, 0.23), lead)
            for f in np.arange(0.04, 1, 0.044):
                self.box(
                    ((x1 + x2) / 2, sign * half * f, peak - (peak - eave) * f),
                    (x2 - x1, 0.045, 0.048),
                    lead,
                )

    def cross(self, x, z):
        self.box((x, 0, z + 0.67), (0.14, 0.14, 1.5), ashlar)
        self.box((x, 0, z + 0.92), (0.14, 0.88, 0.14), ashlar)

    def east_windows(self, face):
        for i in (-1, 0, 1):
            face.lancet(2.05 * i, 5.9, 1.35, 10.4 - 1.45 * abs(i))

    def nave(self):
        self.group = "Nave"
        self.block(0, 48.9, -5.85, 5.85, 0, 14.2, shadow)
        self.roof(0.04, 48.86, 6, 14.2, 20)
        for x, angle in [(0, -90), (48.9, 90)]:
            f = Face(self, x, 0, angle)
            f.blocks(11.7, 0, 14.2)
            f.shape([(-5.85, 14.15), (0, 20), (5.85, 14.15)], -0.15, 0.15, shadow)
            for row in range(27):
                f.blocks(
                    11.7 * (1 - (row + 1) / 28),
                    14.2 + 0.207 * row,
                    14.2 + 0.207 * (row + 1),
                )
            for sign in (-1, 1):
                f.line((0, 20.15), (sign * 6, 14.15), 0.1, 0.28, ashlar)
                f.pier(sign * 5.45, 14, 0.92, 0.55)
            self.cross(x, 20)
            if x == 0:
                f.portal(0, 0.12, 2.75, 4.2)
                f.rect(0, 4.32, 11.8, 0.18, 0, 0.32, ashlar)
                f.arch(0, 5.7, 7.45, 12.25, 0.32)
                for i in range(-3, 4):
                    u = i * 1.035
                    f.arch(u, 5.75, 0.94, 7.6 - 0.17 * abs(i), 0.055, 0.09)
                for i in range(-2, 3):
                    f.arch(
                        i * 1.03,
                        13.24 - 0.1 * abs(i),
                        0.91,
                        3.79 - 0.69 * abs(i),
                        0.059,
                        0.105,
                    )
                for i in range(-3, 4):
                    for level in range(1, 8):
                        f.rect(
                            i * 1.035,
                            5.77 + level * 0.84,
                            0.91,
                            0.036,
                            0.14,
                            0.04,
                            lead,
                        )
                for i in (-1, 1):
                    f.circle(2.78 * i, 13.57, 0.22, 0.137, 0.066)
            else:
                self.east_windows(f)
        for sign in (-1, 1):
            f = Face(self, 0, 5.85 * sign, 180 if sign == 1 else 0)
            k = -sign
            f.blocks(48.9, 8.25, 14.2, k * 24.45)
            f.rect(k * 24.45, 12.83, 48.9, 0.12, 0, 0.16, ashlar)
            for i in range(7):
                u = k * (3.5 + 7 * i)
                if i == 4:
                    continue
                f.rect(u, 9.9, 3.45, 2.74, 0.025, 0.09, ashlar)
                for j in range(4):
                    v = u + (j - 1.5) * 0.8
                    f.rect(v, 10.08, 0.61, 2.36, 0.12, 0.05, glass)
                    for h in range(1, 5):
                        f.rect(v, 10.08 + h * 0.47, 0.61, 0.026, 0.175, 0.025, lead)
                f.rect(u, 9.84, 3.65, 0.16, 0, 0.28, ashlar)
                f.pier(k * (7 * i + 0.25), 13.15, 0.4, 0.34)
                f.rect(k * (7 * i + 0.62), 8.1, 0.1, 6, 0.12, 0.11, lead)

    def aisles(
        self,
    ):
        self.group = "Aisles"
        for sign, x0, x1, width in [
            (-1, 9.6, 30.9, 9.6),
            (1, 3.3, 30.7, 9.6),
            (-1, 37.9, 47.6, 11),
            (1, 37.9, 48.9, 10.1),
        ]:
            k = -sign
            self.block(x0, x1, *sorted((sign * 5.82, sign * width)), 0, 8.4, shadow)
            f = Face(self, 0, sign * width, 0 if sign < 0 else 180)
            mid = k * (x0 + x1) / 2
            f.blocks(x1 - x0, 0, 8.4, mid)
            for z in (0.5, 2.18, 7.45, 8.37):
                f.rect(mid, z, x1 - x0, 0.13, 0, 0.18, ashlar)
            self.block(x0, x1, *sorted((sign * 5.85, sign * width)), 8.4, 8.54, lead)
            count = 2 if x0 > 35 else 4
            pitch = (x1 - x0) / count
            for i in range(count):
                u = k * (x0 + (i + 0.5) * pitch)
                if x0 > 35:
                    for j in (-1, 1):
                        f.lancet(u + j * 0.81, 2.35, 0.98, 3.6)
                else:
                    f.tracery(u, 2.35, 2.05, 4.28)
                f.pier(k * (x0 + i * pitch + 0.26), 7.28)
            f.pier(k * (x1 - 0.28), 7.28)
            for x, theta in [(x0, -90), (x1, 90)]:
                end = Face(self, x, sign * (width + 5.85) / 2, theta)
                end.blocks(width - 5.85, 0, 8.4)
                end.tracery(0, 2.35, 1.86, 4)
        self.group = "Transepts"
        for sign, end in [(-1, 11.8), (1, 10.1)]:
            self.block(30.9, 37.9, *sorted((sign * 5.8, sign * end)), 0, 12.8, shadow)
            a, b = sorted((sign * 5.85, sign * end))
            for x, theta in [(30.9, -90), (37.9, 90)]:
                side = Face(self, x, (a + b) / 2, theta)
                side.blocks(b - a, 8.54, 12.8)
                side.rect(0, 12.58, b - a, 0.16, 0, 0.19, ashlar)
            self.loft(
                [(30.85, a, 12.8), (37.95, a, 12.8), (34.4, a, 15.55)],
                [(30.85, b, 12.8), (37.95, b, 12.8), (34.4, b, 15.55)],
                slate,
            )
            f = Face(self, 34.4, sign * end, 0 if sign < 0 else 180)
            f.blocks(7, 0, 12.8)
            f.shape([(-3.5, 12.8), (0, 15.55), (3.5, 12.8)], -0.1, 0.2, stone)
            for i in (-1, 1):
                f.pier(i * 3.14, 12.5, 0.7, 0.95)
                f.line((0, 15.6), (i * 3.6, 12.8), 0.15, 0.23, ashlar)
            f.rect(0, 8.36, 7, 0.19, 0, 0.3, ashlar)
            for i in [-1, 0, 1]:
                f.lancet(i * 1.57, 2.36, 1.24, 5.15)
            f.circle(0, 11.45, 2.16, 0.04, 0.24)
            f.circle(0, 11.45, 0.62, 0.135, 0.11)
            for j in range(8):
                t = j * math.pi / 4
                f.circle(
                    1.39 * math.cos(t), 11.45 + 1.39 * math.sin(t), 0.47, 0.14, 0.086
                )

    def annexes(
        self,
    ):
        self.group = "Baptistery"
        x, y = 6.13, 9.5
        self.drum(x, y, 2.67, 0.02, 2.67, 5.44, stone)
        self.drum(x, y, 2.8, 5.44, 0.09, 9.2, slate)
        for z in [0.24, 1.59, 5.31]:
            self.drum(x, y, 2.74, z, 2.74, z + 0.16, ashlar)
        for j in range(5):
            a = j * math.pi / 4
            f = Face(self, x + 2.47 * math.cos(a), y + 2.47 * math.sin(a), 90 + j * 45)
            f.lancet(0, 1.8, 0.81, 2.62)
        self.group = "Vestries"
        self.block(48.8, 55.6, -5.6, 8.3, 0, 4.85, shadow)
        self.block(48.75, 53.2, 8.3, 10.1, 0, 4.85, stone)
        self.block(48.8, 55.62, -5.68, 8.35, 4.85, 5.05, lead)
        for f, w in [
            (Face(self, 55.6, 1.35, 90), 13.9),
            (Face(self, 52.2, -5.6, 0), 6.8),
            (Face(self, 54.4, 8.3, 180), 2.4),
        ]:
            f.blocks(w, 0, 4.84)
            for z in [0.6, 2.01, 4.26, 4.84]:
                f.rect(0, z, w + 0.16, 0.14, 0, 0.23, ashlar)
            for u in np.arange(-w / 2 + 0.26, w / 2, 3.4):
                f.pier(u, 3.43, 0.47, 0.35)
                if u + 2.7 < w / 2:
                    for i in range(3):
                        f.lancet(u + 1.05 + 0.56 * i, 2.28, 0.394, 1.41)


def build():
    church = Church(seed=1302110)
    church.nave()
    church.aisles()
    church.annexes()
    church.bell_tower(5.25, -10.4)
    return church.scene()
