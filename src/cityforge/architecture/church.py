"""St Mary's component template. Dimensions are fitted separately from the detailing."""

import numpy as np

from cityforge.scene.details import ashlar, brass, dark
from cityforge.scene.st_marys import Church


class FittedChurch(Church):
    def __init__(self, parameters):
        super().__init__(seed=1302110)
        self.params = parameters

    def roof(self, *args):
        self.group = "NaveRoof"
        super().roof(*args)
        self.group = "Nave"

    def east_windows(self, face):
        self.group = "EastLancets"
        for i in (-1, 0, 1):
            u = i * 11.7 * self.params["lancet_pitch_fraction"]
            h = (
                8.3
                * self.params["outer_rise_fraction" if i else "central_rise_fraction"]
            )
            face.lancet(u, 5.9, 1.12, h)
            face.rect(u, 5.73, 1.64, 0.13, 0, 0.33, ashlar)
            for side in (-1, 1):
                face.rect(u + side * 0.74, 5.86, 0.105, h - 1.08, 0.025, 0.19, ashlar)
            for j in range(int((h - 1.2) / 0.65)):
                for col in (-1, 0, 1):
                    face.rect(
                        u + col * 0.26,
                        6.02 + j * 0.65,
                        0.19,
                        0.42,
                        0.066,
                        0.002,
                        [(52, 76, 85), (79, 65, 54), (46, 62, 71)][(j + col) % 3],
                    )
        self.group = "Nave"

    def tower_portal(self, face):
        """Twin leaves, central pier, ironwork and oculi inferred from door photograph."""
        self.group = "SouthDoor"
        face.arch(0, 0.12, 3.26, 4.75, 0.42, 0.04, dark)
        face.arch(0, 0.12, 2.88, 4.35, 0.12, 0.13, (68, 43, 32))
        face.rect(0, 0.04, 4.36, 0.15, 0, 0.8, (126, 115, 100))
        face.shape(
            [(-0.16, 3.6), (0.16, 3.6), (0.105, 4.04), (-0.105, 4.04)],
            0.39,
            0.15,
            ashlar,
        )
        self.drum(5.25, -15.27, 0.074, 4.04, 0.087, 4.21, ashlar, 12)
        face.rect(0, 0.14, 0.36, 3.52, 0.36, 0.2, ashlar)
        face.rect(0, 3.5, 0.68, 0.11, 0.35, 0.31, ashlar)
        for sign in (-1, 1):
            u = sign * 0.81
            face.arch(u, 0.16, 1.20, 2.61, 0.085, 0.35, (65, 46, 37))
            for j in range(-2, 3):
                face.rect(u + 0.21 * j, 0.17, 0.012, 2.0, 0.397, 0.014, dark)
            for z in (0.59, 1.8):
                face.rect(u, z, 1.13, 0.044, 0.405, 0.028, dark)
                for j in (-1, 1):
                    face.rect(u + j * 0.43, z - 0.03, 0.064, 0.099, 0.439, 0.026, brass)
            face.circle(sign * 0.71, 3.76, 0.209, 0.39, 0.061)
            face.rect(sign * 1.56, 0.14, 0.17, 2.23, 0.34, 0.18, ashlar)
            face.rect(sign * 1.56, 2.37, 0.33, 0.09, 0.32, 0.32, ashlar)

        self.group = "Tower"


def linear(a, x, y):
    """Interpolate anchor positions, preserving relative overhang beyond the last."""
    return np.interp(a, x, y) + np.maximum(a - x[-1], 0) + np.minimum(a - x[0], 0)


def build(params):
    church = FittedChurch(params)
    church.nave()
    church.aisles()
    church.annexes()
    church._prototype()
    scene = church.scene()
    # Shared anchors keep walls and roof junctions together as the plan changes.
    w = params["width"] / 2
    tw = params["tower_width"]
    for name, mesh in scene.geometry.items():
        x, z, s = mesh.vertices.copy().T
        x = linear(x, [0, 0.9, 9.6, 48.9], [0, 0.9, 0.9 + tw, params["length"]])
        if name in {"Tower", "Spire", "Stair", "SouthDoor"}:
            s = w + (s - 6) * tw / 8.8
            z = linear(z, [0, 34.2, 61], [0, params["tower_height"], params["peak"]])
        else:
            s = np.sign(s) * linear(abs(s), [0, 5.85, 9.6], [0, w, 9.6])
            z = linear(
                z,
                [0, 8.54, 14.2, 20],
                [0, params["aisle_height"], params["eaves"], params["ridge"]],
            )
        mesh.vertices = np.column_stack([x, z, s])
    return scene
