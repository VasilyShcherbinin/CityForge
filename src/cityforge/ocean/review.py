"""Inspect rendered triangles against the input height field, independently of fitting."""

import numpy as np
import shapely as sh


def cells(p, raster):
    inner = p.buffer(-1.5)
    if inner.area < 8:
        inner = p
    x, y, X, Y = inner.bounds
    r, c = np.mgrid[
        max(0, int(409 - Y)) : min(800, int(411 - y)),
        max(0, int(409 + x)) : min(850, int(411 + X)),
    ]
    mask = sh.contains_xy(inner, c - 409.5, 409.5 - r)
    return c[mask] - 409.5, 409.5 - r[mask], raster[r[mask], c[mask]]


def face_ranges(m, offsets):
    """Map Assembly append order to half-open triangle intervals before cleanup."""
    ranges = {}
    for name, parts in m.parts.items():
        start, first = offsets.get(name, (0, 0))
        end = first + sum(len(f) for _, f, _ in parts[start:])
        if end > first:
            ranges[name] = [first, end]
        offsets[name] = (len(parts), end)
    return ranges


def roof_check(scene, ranges, samples, base):
    """Vertical rays at cell centres. Use the highest intersection on this building only."""
    x, y, observed = samples
    top = np.full(len(x), -np.inf)
    for name, (lo, hi) in ranges.items():
        mesh = scene.geometry[name]
        tri = mesh.vertices[mesh.faces[lo:hi]][:, :, [0, 2, 1]] * [1, -1, 1]
        a, b, c = tri.transpose(1, 0, 2)
        u, v = b - a, c - a
        det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        # Ignore walls and edges too small to influence the roof profile.
        for i in np.flatnonzero(abs(det) > 1e-5):
            left, bottom = tri[i, :, :2].min(axis=0)
            right, north = tri[i, :, :2].max(axis=0)
            ids = np.flatnonzero(
                (x >= left) & (x <= right) & (y >= bottom) & (y <= north)
            )
            if not len(ids):
                continue
            dx = x[ids] - a[i, 0]
            dy = y[ids] - a[i, 1]
            s = (dx * v[i, 1] - dy * v[i, 0]) / det[i]
            t = (dy * u[i, 0] - dx * u[i, 1]) / det[i]
            hit = (s >= -1e-7) & (t >= -1e-7) & (s + t <= 1.0000001)
            z = a[i, 2] + s[hit] * u[i, 2] + t[hit] * v[i, 2] - base
            top[ids[hit]] = np.maximum(top[ids[hit]], z)
    mask = np.isfinite(top)
    diff = abs(top[mask] - observed[mask])
    return {
        "cells": len(x),
        "hits": len(diff),
        "median": round(float(np.median(diff)), 2) if len(diff) else None,
        "large": int((diff > 3).sum()),
    }


def inspect(scene, row, t, p, raster, base):
    fit = roof_check(scene, row["faces"], cells(p, raster), base)
    reason = []
    if row["model"] == "Museum study":
        reason.append("Entrance sign and window layout need a current photo")
    use = t.get("tourism") or t.get("amenity") or t["building"]
    if row["model"] == "Generic" and (
        use in ("cinema", "museum", "parking", "church", "school", "theatre")
        or t.get("historic")
    ):
        reason.append("Special use with a generic exterior")
    if row["source"] in ("assumed", "estimated podium"):
        reason.append("Height estimated manually")
    if fit["hits"] < 8 or fit["hits"] < 0.9 * fit["cells"]:
        reason.append("Limited roof coverage")
    if fit["large"] > 0.25 * fit["hits"]:
        reason.append("Over 25% of roof samples differ by more than 3 m")
    if (
        t.get("height", "").replace(".", "", 1).isdigit()
        and abs(float(t["height"]) - row["height"]) > 3
    ):
        reason.append("Mapped height differs from model by over 3 m")
    if t.get("roof:shape") == "gabled" and row["model"] == "Generic":
        reason.append("Mapped gable absent from generic roof")
    if t.get("building:levels", "").isdigit() and row["model"] in (
        "Generic",
        "Stepped wings",
        "Gabled",
        "Channel study",
        "Quay apartments",
        "Street study",
        "Mapped block",
        "Office study",
        "Service study",
    ):
        levels = int(t["building:levels"])
        if levels and row["height"] / levels > 5:
            reason.append("Height exceeds 5 m per mapped level")
    if not sh.box(-410, -390, 440, 410).covers(p):
        reason.append("Footprint extends outside elevation data")
    if not row["clear"]:
        reason.append("Street sightline uncertain")
    row.update(
        use=use if use != "yes" else "unspecified",
        fit=fit,
        flags=reason,
        address=" ".join(t[k] for k in ("addr:housenumber", "addr:street") if k in t),
        outline=[
            [[round(x, 2), round(y, 2)] for x, y in g.exterior.coords]
            for g in sh.get_parts(p)
        ],
    )
