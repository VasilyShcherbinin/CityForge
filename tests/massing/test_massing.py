import numpy as np
import pytest
import trimesh

from cityforge.contracts.inputs import Polygon
from cityforge.massing import Roof, Zone, assemble, example_zones

L_PLAN = Polygon(exterior=((0, 0), (4, 0), (4, 1), (1, 1), (1, 4), (0, 4)), holes=())
COURT = Polygon(
    exterior=((0, 0), (6, 0), (6, 6), (0, 6)), holes=(((2, 2), (2, 4), (4, 4), (4, 2)),)
)
FLAT = Roof(kind="flat")
GABLE = Roof(kind="gable", rise_m=2, ridge_deg=0)


def zone(plan=L_PLAN, roof=FLAT, name="a", base=0):
    return Zone(id=name, footprint=plan, base_z=base, eave_z=base + 4, roof=roof)


def solid(mesh):
    result = trimesh.Trimesh(mesh.vertices, mesh.faces, process=False)
    assert result.is_volume and result.area_faces.min() > 1e-10
    return result


@pytest.mark.parametrize(
    "plan,roof,area,volume",
    [
        (L_PLAN, FLAT, 7, 1.4),
        # The 1 m wide strip crosses both slopes, and the 3 m return crosses the first metre.
        (L_PLAN, GABLE, 7, 4 + 3 * 0.5),
        (COURT, FLAT, 32, 6.4),
        (COURT, Roof(kind="gable", rise_m=3, ridge_deg=0), 32, 54 - 10),
    ],
)
def test_footprint_clips_both_solids(plan, roof, area, volume):
    parts = assemble((zone(plan, roof),))
    body = solid(parts["a_body"])
    cap = solid(parts["a_roof"])
    assert body.volume == pytest.approx(4 * area)
    assert cap.volume == pytest.approx(volume)
    assert body.bounds[1, 2] == cap.bounds[0, 2] == 4
    assert cap.bounds[1, 2] == pytest.approx(4 + roof.height)


def test_oblique_ridge_in_world_coordinates():
    a = np.radians(30)
    rotation = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    points = np.array([(-4, -2), (4, -2), (4, 2), (-4, 2)]) @ rotation + [10, -5]
    footprint = Polygon(exterior=tuple(map(tuple, points)), holes=())
    roof = Roof(kind="gable", rise_m=2, ridge_deg=30)
    cap = solid(assemble((zone(footprint, roof),))["a_roof"])
    assert cap.volume == pytest.approx(32)
    transverse = (cap.vertices[:, :2] - [10, -5]) @ rotation[1]
    np.testing.assert_allclose(cap.vertices[:, 2], 6 - abs(transverse), atol=1e-7)


def test_example_is_connected_and_order_independent():
    zones = example_zones()
    meshes = assemble(zones)
    reverse = assemble(zones[::-1])
    assert len(meshes) == 6 and list(meshes) == list(reverse)
    for key, mesh in meshes.items():
        solid(mesh)
        np.testing.assert_array_equal(mesh.vertices, reverse[key].vertices)
        np.testing.assert_array_equal(mesh.faces, reverse[key].faces)


def test_support_and_overlap_policy():
    upper = zone(name="upper", base=4.2)
    parts = assemble((zone(), upper))
    assert solid(parts["upper_body"]).bounds[0, 2] == 4.2
    with pytest.raises(ValueError, match="overlap"):
        assemble((zone(roof=GABLE), upper))
    with pytest.raises(ValueError, match="supported"):
        assemble((zone(roof=GABLE), zone(name="upper", base=6)))
    with pytest.raises(ValueError, match="supported"):
        assemble((zone(), zone(COURT, name="upper", base=4.2)))
    with pytest.raises(ValueError, match="disconnected"):
        assemble((zone(), example_zones()[1]))
    with pytest.raises(ValueError, match="duplicate"):
        assemble((zone(), zone()))
    with pytest.raises(ValueError, match="at least one"):
        assemble(())


@pytest.mark.parametrize(
    "kwargs",
    [
        {"kind": "gable", "ridge_deg": 0},
        {"kind": "gable", "rise_m": 3},
        {"kind": "flat", "ridge_deg": 20},
        {"kind": "flat", "rise_m": 0},
        {"kind": "hip"},
    ],
)
def test_incompatible_roof(kwargs):
    with pytest.raises(ValueError):
        Roof(**kwargs)


def test_nonorthogonal_plan_and_roof():
    plan = Polygon(exterior=((0, 0), (5, 0), (7, 3), (3, 2), (1, 5)), holes=())
    angle = np.radians(23)
    axis = np.array([-np.sin(angle), np.cos(angle)])
    width = np.array(plan.exterior) @ axis
    cap = solid(
        assemble((zone(plan, Roof(kind="gable", rise_m=2, ridge_deg=23)),))["a_roof"]
    )
    expected = 2 * (
        1 - abs(2 * (cap.vertices[:, :2] @ axis - width.min()) / np.ptp(width) - 1)
    )
    rise = cap.vertices[:, 2] - 4
    np.testing.assert_allclose(rise, np.where(rise > 1e-7, expected, 0), atol=1e-7)
    assert max(rise) == pytest.approx(2)


def test_stack_ignores_arithmetic_roundoff():
    podium = Zone(id="p", footprint=L_PLAN, base_z=0, eave_z=4.1, roof=FLAT)
    assert len(assemble((podium, zone(base=4.3)))) == 4
    with pytest.raises(ValueError, match="overlap"):
        assemble((podium, zone(base=4.29999)))
