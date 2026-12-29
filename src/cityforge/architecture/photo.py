"""Measure the three east lancets from a pinned, manually selected oblique photo."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label

from cityforge.compiler import digest
from cityforge.contracts.base import require

PHOTO = "40f6ac9d330b3e5a501c5873f0a1c9c8df89054693daf0bac3a5edd829d77ea4"


def bands(dark, minimum):
    labels, n = label(dark)
    return [
        (s.start, s.stop)
        for (s,) in find_objects(labels, n)
        if s.stop - s.start >= minimum
    ]


def measure(path):
    require(digest(path) == PHOTO, "unexpected photograph")
    with Image.open(path) as image:
        image.draft("L", image.size)
        a = np.asarray(image.convert("L"))
    sy, sx = np.array(a.shape) / [837, 980]
    # Coordinates refer to the 980 x 837 review view. Read original pixels.
    x0 = round(716 * sx)
    strip = a[round(510 * sy) : round(625 * sy), x0 : round(855 * sx)]
    spans = bands(np.median(strip, axis=0) < 132, 3 * sx)
    require(len(spans) == 3, "ambiguous lancet count")
    boxes = []
    for start, end in spans:
        center = x0 + (start + end) // 2
        top = round(400 * sy)
        line = a[
            top : round(690 * sy), center - round(1.6 * sx) : center + round(1.6 * sx)
        ]
        ((begin, finish),) = bands(np.median(line, axis=1) < 145, 130 * sy)
        boxes.append(
            [
                round((start + x0) / sx, 2),
                round((begin + top) / sy, 2),
                round((end + x0) / sx, 2),
                round((finish + top) / sy, 2),
            ]
        )
    return {
        "photo_sha256": PHOTO,
        "frame": [980, 837],
        "bounds": boxes,
        "url": "https://commons.wikimedia.org/wiki/File:St_Mary%27s_Southampton.jpg",
    }


def proportions(record):
    # Symmetric spacing relative to estimated projected width at the sill.
    boxes = np.array(record["bounds"])
    centers = boxes[:, [0, 2]].mean(axis=1)
    pitch = float(np.diff(centers).mean() / 172)
    # Correct approximate vertical foreshortening with local eave-to-sill references.
    fractions = (boxes[:, 3] - boxes[:, 1]) / (
        boxes[:, 3] - np.interp(centers, [706, 870], [393, 459])
    )
    return {
        "lancet_pitch_fraction": round(pitch, 4),
        "central_rise_fraction": round(float(fractions[1]), 4),
        "outer_rise_fraction": round(float(fractions[[0, 2]].mean()), 4),
    }


if __name__ == "__main__":
    print(json.dumps(measure(Path(sys.argv[1])), indent=2))
