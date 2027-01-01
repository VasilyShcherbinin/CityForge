"""The retail park has two outward-facing rows around a service court."""

import json
from pathlib import Path

import numpy as np
import pytest

STUDY = Path("studies/city-pass/retailwest.json")
UNITS = {r["design"]["number"]: r for r in json.loads(STUDY.read_bytes()).values()}


@pytest.mark.parametrize("camera", sorted(UNITS))
def test_shopfront_faces_the_customer_car_park(camera):
    row = UNITS[camera]
    spec = row["design"]
    # Local +Y is the interior. Entrance masts, bollards and camera
    # must all be outside. Never derive the expected side from the camera.
    east = camera in {"C3326", "C3340", "C3361", "C3371", "C3385"}
    approach = np.array([1.0, 0.25] if east else [-0.64, 0.77])
    a, b = np.array([spec["a"], spec["b"]])
    axis = (b - a) / np.linalg.norm(b - a)
    outward = np.array([axis[1], -axis[0]])
    assert outward @ approach > 0.95
    center = (a + b) / 2
    rear = np.mean([spec["shell_axis"]["a"], spec["shell_axis"]["b"]], axis=0)
    assert (center - rear) @ outward > 39
    assert (row["eye"][:2] - center) @ outward > 12
    assert abs((row["target"][:2] - center) @ outward) < 0.5
    assert all(abs(x) < np.linalg.norm(b - a) / 2 for x, _ in spec["paving"])


def test_shared_portal_above_the_party_line():
    left = UNITS["C3371"]["design"]
    right = UNITS["C3385"]["design"]
    assert left["b"] == right["a"]
    assert abs(left["sill"] - right["sill"]) < 0.08
