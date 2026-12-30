"""Draped kerb units, grilles, chamber covers, side road markings and paved footways."""

import json
from collections import defaultdict

import numpy as np
import shapely as sh
from drive_ground import SAVED
from exclude_union import array, attributes


def detail(roads, selected, tree, ground, out, layout):
    rng = np.random.default_rng(9163)
    mesh = defaultdict(list)
    counts = defaultdict(int)

    def quad(p, dx, dy, h, color, kind="cast"):
        q = p + np.array([-dx - dy, dx - dy, dx + dy, -dx + dy])
        points = np.column_stack((q, ground(q) + h))
        mesh[kind].append((points[[0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3), color))

    def kerb(a, b, side, start, end):
        # Slight bevels catch the daylight on each precast unit.
        path = np.array([a, b])
        xy = (
            path[:, None, :]
            + np.array([3.53, 3.53, 3.556, 3.737, 3.737])[:, None] * side
        )
        xyz = np.concatenate(
            [xy, (ground(xy) + [0.012, 0.101, 0.13, 0.13, 0.012])[..., None]], axis=-1
        )
        # Taper at crossings and road mouths, with a dropped end stone.
        for i, dropped in enumerate((start, end)):
            if dropped:
                xyz[i, :, 2] = ground(xy[i]) + [0.008, 0.037, 0.053, 0.053, 0.008]
        pts = xyz.reshape(-1, 3)
        ix = np.arange(4)[:, None] + np.array([0, 5, 6, 0, 6, 1])
        tri = pts[ix].reshape(-1, 3, 3)
        cap = pts[[0, 1, 2, 0, 2, 3, 0, 3, 4, 5, 7, 6, 5, 8, 7, 5, 9, 8]].reshape(
            -1, 3, 3
        )
        mesh["cast"].append(
            (np.vstack([tri, cap]), np.array([147, 143, 134]) + rng.uniform(-15, 12))
        )
        counts["kerbs"] += 1

    def grate(p, f, s):
        quad(p, 0.275 * f, 0.153 * s, 0.069, [48, 46, 44])
        for t in np.linspace(-0.25, 0.25, 10):
            quad(p + t * f, 0.013 * f, 0.145 * s, 0.076, [88, 84, 78])
        for t in [-0.14, 0.14]:
            quad(p + t * s, 0.274 * f, 0.011 * s, 0.077, [91, 87, 84])
        counts["grates"] += 1

    def chamber(p, f, s):
        quad(p, 0.36 * f, 0.36 * s, 0.061, [59, 58, 55])
        quad(p, 0.324 * f, 0.324 * s, 0.066, [94, 87, 79])
        for t in np.arange(-0.28, 0.29, 0.064):
            for sign in [-1, 1]:
                quad(
                    p + t * s + f * sign * 0.15,
                    0.139 * f,
                    0.009 * s,
                    0.071,
                    [71, 67, 63],
                )
        counts["covers"] += 1

    for key, rows in layout.items():
        if not key.startswith("Tree"):
            continue
        for x, y, _, yaw, *_ in rows:
            f = np.array([np.cos(np.radians(yaw)), np.sin(np.radians(yaw))])
            s = f[::-1] * [-1, 1]
            p = np.array([x, y])
            quad(p, 0.59 * f, 0.59 * s, 0.047, [45, 42, 37])
            for sign in [-1, 1]:
                quad(p + sign * f * 0.57, 0.021 * f, 0.586 * s, 0.054, [86, 84, 76])
                quad(p + sign * s * 0.57, 0.553 * f, 0.021 * s, 0.054, [86, 84, 76])
                for t in np.linspace(-0.525, 0.525, 19):
                    span = 0.151 if abs(t) < 0.24 else 0.267
                    quad(
                        p + t * s + f * sign * (0.54 - span),
                        f * span,
                        0.013 * s,
                        0.055,
                        [73, 72, 66],
                    )
            counts["tree_grilles"] += 1

    for j in selected:
        line, t, _key = roads[j]
        n = int(line.length / 0.93)
        if n < 3:
            continue
        d = (np.arange(n) + 0.5) * (line.length / n)
        p = sh.get_coordinates(sh.line_interpolate_point(line, d))
        f = sh.get_coordinates(
            sh.line_interpolate_point(line, d + 0.45)
        ) - sh.get_coordinates(sh.line_interpolate_point(line, d - 0.45))
        f /= np.linalg.norm(f, axis=1)[:, None]
        left = f[:, ::-1] * [-1, 1]
        for sign in (-1, 1):
            side = sign * left
            edge = p + side * 3.63
            other, idx = tree.query(sh.points(edge), predicate="dwithin", distance=4.55)
            free = np.ones(n, bool)
            free[other[idx != j]] = False
            for k in np.flatnonzero(free):
                if not (-475 < p[k, 0] < 194 and -265 < p[k, 1] < 302):
                    continue
                half = f[k] * (line.length / n - 0.014) * 0.5
                kerb(
                    p[k] - half,
                    p[k] + half,
                    side[k],
                    k == 0 or not free[k - 1],
                    k == n - 1 or not free[k + 1],
                )
                if k % 23 == (6 if sign == 1 else 16):
                    grate(p[k] + side[k] * 3.36, f[k], side[k])
                if sign == 1 and k % 41 == 22:
                    chamber(p[k] + side[k] * 0.64, f[k], side[k])
        # UK give-way bars on the outbound half of minor approaches only.
        if t.get("name") not in (
            "Atlantic Close",
            "Pacific Close",
            "Ocean Way",
            "Channel Way",
        ):
            continue
        for end, sign in [(0, 1), (-1, -1)]:
            q = sh.get_coordinates(line)[end]
            others = [
                roads[k][1].get("name")
                for k in tree.query(sh.Point(q), predicate="dwithin", distance=0.4)
                if k != j
            ]
            if not any(
                o in ("Ocean Way", "Canute Road", "Channel Way") and o != t["name"]
                for o in others
            ):
                continue
            fwd = f[end] * sign
            lateral = left[end] * sign
            for advance in [4.12, 4.47]:
                for off in np.arange(0.38, 3.49, 0.78):
                    quad(
                        q + fwd * advance - lateral * off,
                        0.094 * fwd,
                        0.287 * lateral,
                        0.073,
                        [211, 208, 191],
                    )
            v = q + fwd * 7.6 - lateral * 1.71
            vertices = np.array(
                [
                    v + fwd * 1.5,
                    v - fwd * 1.5 + lateral * 0.89,
                    v - fwd * 1.5 - lateral * 0.89,
                ]
            )
            for a, b in zip(vertices, np.roll(vertices, 1, axis=0)):
                dx = (b - a) * 0.51
                quad(
                    (a + b) * 0.5,
                    dx,
                    dx[::-1] * [-1, 1] * 0.074 / np.linalg.norm(dx),
                    0.073,
                    [211, 209, 192],
                )
            counts["give_way"] += 1
    # Copy only the existing Paths and Promenade top faces, without touching
    # foundations or stone facades packed into the same v2 mesh. Stay below roads.
    for path in sorted(
        (SAVED / "SurveyVillageBase").glob(
            "SM_CF_SurveyVillageBase_CF_Marina_stone_*.fbx"
        )
    ):
        raw = path.read_bytes()
        tri = array(raw, "Vertices").reshape(-1, 3, 3) / 100
        xy = tri[:, :, :2]
        dz = tri[:, :, 2] - ground(xy)
        _, rgba = attributes(raw)
        ok = np.zeros(len(tri), bool)
        for lift, rgb in [(0.025, [202, 193, 172]), (0.018, [191, 180, 159])]:
            linear = ((np.array(rgb) / 255 + 0.055) / 1.055) ** 2.4
            ok |= (np.max(abs(dz - lift), axis=1) < 0.001) & (
                np.max(abs(rgba[:, 0, :3] - linear), axis=1) < 0.019
            )
        if ok.any():
            top = tri[ok].copy()
            top[:, :, 2] = ground(top[:, :, :2]) + np.where(
                dz[ok, 0:1] > 0.021, 0.039, 0.032
            )
            mesh["paving"].append((top, [255, 255, 255]))
            counts["path_triangles"] += len(top)
    if counts["path_triangles"] != 9907:
        raise ValueError(counts)
    parts = {}
    for role, chunks in mesh.items():
        tri = np.vstack([xyz for xyz, _ in chunks])
        color = np.vstack([np.broadcast_to(c, (len(xyz), 3)) for xyz, c in chunks])
        good = (
            np.linalg.norm(
                np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1
            )
            > 1e-6
        )
        if role == "paving":
            # The underlying sheet stays in place under very narrow cut slivers.
            longest = np.linalg.norm(tri - np.roll(tri, 1, axis=1), axis=2).max(axis=1)
            good &= np.linalg.norm(
                np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1
            ) > np.maximum(0.003, longest * 0.005)
            counts["paved_faces"] = int(good.sum())
        parts[role] = tri[good].astype("f")
        parts[role + "_rgb"] = color[good].astype("u1")
    np.savez(out / "street.npz", **parts)
    print(dict(counts))

    (out / "road_counts.json").write_text(json.dumps(counts))
