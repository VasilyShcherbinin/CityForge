import json
from pathlib import Path

import numpy as np
import pytest

from cityforge.contracts import BuildingSpec
from cityforge.sdk import add_opening, assemble, finalize, wall_slot

SPEC = BuildingSpec.read(Path("fixtures/reference_building/spec.json"))


def place(b, u=4, z=0.9):
    return wall_slot(b, "s1", "zone0_0_0", u_m=u, z_m=z, width_m=1.2, height_m=1.2)


def test_rotated_plan():
    spec = SPEC.model_dump(mode="json")
    ring = [[0, 0], [8, 6], [6, 12], [0, 8]]
    spec["site"]["polygon"]["exterior"] = ring
    spec["zones"][0]["polygon"]["exterior"] = ring
    b = assemble(BuildingSpec.parse(json.dumps(spec).encode()))
    slot = place(b)
    assert np.allclose(
        slot.local_to_building,
        [[0.8, -0.6, 0, 3.2], [0.6, 0.8, 0, 2.4], [0, 0, 1, 3.9], [0, 0, 0, 1]],
    )
    add_opening(b, slot, opening_id="rotated", kind="window")
    assert len(finalize(b).arrays) == 13


def test_reject_bad_slots():
    b = assemble(SPEC)
    before = SPEC.digest()
    with pytest.raises(ValueError):
        place(b, 0.85)
    with pytest.raises(ValueError):
        place(b, z=2)
    with pytest.raises(ValueError):
        add_opening(b, place(assemble(SPEC)), opening_id="other", kind="window")
    add_opening(b, place(b), opening_id="test", kind="window")
    for u, key in [(5.2, "touch"), (4.1, "overlap"), (8, "test")]:
        with pytest.raises(ValueError):
            add_opening(b, place(b, u), opening_id=key, kind="window")
    finalize(b)
    with pytest.raises(ValueError):
        place(b)
    with pytest.raises(ValueError):
        finalize(b)
    assert before == SPEC.digest()
