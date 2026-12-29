"""Front windows should cut actual openings without touching the fitted roof."""

import numpy as np
import shapely as sh

from cityforge.ocean import homes
from cityforge.scene.details import Assembly


def house(shared):
    p = sh.Polygon([(0, 0), (3, 0), (3, 1), (5, 1), (5, 8), (0, 8)])
    m = Assembly(37)
    homes.build(
        m,
        p,
        8,
        {"building": "house", "survey_street": "Golden Grove"},
        np.array([1.5, -6.0]),
        {"eave": 6},
        shared,
    )
    return m


def triangles(m, group):
    return np.vstack([v[f] for v, f, _ in m.parts[group]])


def test_front_reveals_and_threshold():
    m = house(lambda *_: False)
    glass = triangles(m, "Glass")
    assert np.any(np.isclose(glass[:, :, 1], 1.115).all(axis=1))
    assert np.any(np.isclose(glass[:, :, 1], 0.115).all(axis=1))
    # The inset secondary windows have a sightline through the base wall.
    for name in ("Masonry", "Cladding"):
        if name not in m.parts:
            continue
        for tri in triangles(m, name):
            if np.allclose(tri[:, 1], 1):
                assert not sh.Polygon(tri[:, [0, 2]]).covers(
                    sh.Point(4, homes.BASE + 1.5)
                )
    sill = triangles(m, "Stonework")
    tops = sill[np.isclose(sill[:, :, 2], homes.BASE + 0.095).all(axis=1)]
    assert len(tops) == 2
    assert np.isclose(tops[:, :, 1].min(), -0.29)
    assert np.all(np.cross(tops[:, 1] - tops[:, 0], tops[:, 2] - tops[:, 0])[:, 2] > 0)
    all_faces = np.vstack([triangles(m, name) for name in m.parts])
    assert np.isfinite(all_faces).all() and len(all_faces) < 240
    assert np.all(
        np.linalg.norm(
            np.cross(
                all_faces[:, 1] - all_faces[:, 0], all_faces[:, 2] - all_faces[:, 0]
            ),
            axis=1,
        )
        > 1e-9
    )
    assert np.isclose(all_faces[:, :, 2].max(), homes.BASE + 6)


def test_shared_front_keeps_seed_and_blank_wall():
    m = house(lambda a, u, w: a[0] == 3 and a[1] == 1)
    assert not np.any(np.isclose(triangles(m, "Glass")[:, :, 1], 1.115))
    assert m.rng.getstate() == house(lambda *_: False).rng.getstate()
    assert "Glass" not in house(lambda *_: True).parts
