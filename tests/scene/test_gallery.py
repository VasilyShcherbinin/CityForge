from pathlib import Path

import numpy as np
import pytest
import trimesh

from cityforge.compiler import digest
from cityforge.scene import check_meshes, compile_scene, guildhall, inspect_scene
from cityforge.scene.details import Assembly

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    ("fixture", "original", "groups"),
    [
        ("st_marys", "studies/st-marys/st-marys.glb", 8),
        ("reference_building", "demo/asset.glb", 13),
        ("guildhall", None, 7),
    ],
)
def test_round_trip(tmp_path, fixture, original, groups):
    result = compile_scene(tmp_path, fixture)
    assert inspect_scene(tmp_path) == result
    assert result["errors"] == result["warnings"] == 0
    assert len(result["triangles"]) == groups
    if original:
        assert result["glb_sha256"] == digest(ROOT / original)
    with pytest.raises(ValueError, match="fresh"):
        compile_scene(tmp_path, fixture)
    record = tmp_path / "scene/scene.json"
    record.write_text(record.read_text().replace('"errors": 0', '"errors": 10'))
    with pytest.raises(ValueError, match="stale"):
        inspect_scene(tmp_path)


def test_bad_fixture_does_not_publish(tmp_path):
    with pytest.raises(ValueError, match="unknown"):
        compile_scene(tmp_path, "../other")
    assert not (tmp_path / "scene").exists()


def test_geometry_and_colour_checks(tmp_path):
    scene = guildhall()
    path = tmp_path / "asset.glb"
    scene.export(path)
    changed = trimesh.load_scene(path, process=False)
    changed.geometry["hall_body"].vertices[0, 0] += 0.01
    with pytest.raises(ValueError, match="geometry"):
        check_meshes(changed, scene)
    changed = trimesh.load_scene(path, process=False)
    changed.geometry["masonry"].visual.vertex_colors[0, 0] = 0
    with pytest.raises(ValueError, match="colours"):
        check_meshes(changed, scene)


def test_tower_placement():
    model = Assembly()
    model.bell_tower(10, 20, scale=0.5, prefix="north_")
    scene = model.scene()
    assert set(scene.geometry) == {"north_Tower", "north_Stair", "north_Spire"}
    assert np.allclose(
        scene.geometry["north_Spire"].bounds.mean(axis=0)[[0, 2]], [10, -20], atol=0.1
    )
    assert scene.bounds[1, 1] == 30.5
