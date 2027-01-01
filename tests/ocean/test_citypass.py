"""Regression checks for the full-map register and open-cohort review."""

import json
from pathlib import Path

import pytest

STUDY = Path("studies/city-pass")


@pytest.fixture
def modules(monkeypatch):
    for folder in ("scripts/unreal", "scripts/audit"):
        monkeypatch.syspath_prepend(str(Path(folder).resolve()))
    import citypass_views
    import oldport_review

    return citypass_views, oldport_review


def test_fully_replaced_surface_disappears_only_in_child(modules):
    _, op = modules
    old = ["SM_CF_Trim_10", "TrimStone", 3336]
    parent = {"trim": old, "roof": ["slate", "Slate", 512]}
    new = {"bay": ["new", "Brick", 76]}
    reopened = {"roof": parent["roof"], **new}
    op.verify_surfaces(parent, new, {"trim": old}, reopened)
    assert parent["trim"] == old
    for retired, actual in [
        ({}, reopened),
        ({"trim": old}, parent | new),
        ({"trim": old}, new),
        ({"trim": old[:2] + [3335]}, reopened),
        ({"trim": old, "missing": old}, reopened),
    ]:
        with pytest.raises(ValueError):
            op.verify_surfaces(parent, new, retired, actual)
    with pytest.raises(ValueError):
        op.verify_surfaces(parent, {"trim": old}, {"trim": old}, parent)


def test_citypass_cohort_and_labels(modules):
    cv, _ = modules
    ids = [f"way/{i}" for i in range(4978)]
    rows = [{"id": k, "grade": "PBCDC"[i % 5]} for i, k in enumerate(ids)]
    pin = {"ids": ids, "buildings": rows, "level": cv.PARENT}
    eligible = cv.allowed(pin)
    assert eligible[ids[2]] == "C0003"
    assert eligible[ids[3]] == "C0004"
    assert not set(ids[:2]) & eligible.keys()
    with pytest.raises(ValueError):
        list(cv.poses(pin, {ids[1]: {}}))
    pin["ids"] = ids[::-1]
    with pytest.raises(ValueError):
        cv.allowed(pin)


def test_parking_only_replaces_the_assumed_paget_block(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import PAGET, city_ground

    count = int(np.prod(drive.SHAPE))
    parent = bytes([drive.SOLID]) * count + b"terrain"
    lot = {PAGET: {"builder": "city_paget", "replaced": True}}
    assert city_ground(parent, {}) is parent
    child = city_ground(parent, lot)
    assert child[count:] == parent[count:]
    assert child[:count].count(drive.PARKING) == 970
    assert child[:count].count(drive.SOLID) == count - 970
    centre = 1920 * drive.SHAPE[1] + 4297
    assert child[centre] == drive.PARKING and parent[centre] == drive.SOLID
    with pytest.raises(ValueError, match="parent grid"):
        city_ground(child, lot)
    with pytest.raises(ValueError, match="parking mesh"):
        city_ground(parent, {PAGET: {"builder": "other", "replaced": True}})


def test_numbered_study_names(modules, tmp_path):
    import oldtown_gallery

    study = tmp_path / "city-pass"
    study.mkdir()
    active = study / "active.txt"
    active.write_text("unilife119\n")
    assert oldtown_gallery.study_files(study) == [study / "unilife119.json"]
    for invalid in ["../other", "42name", "east.py", "west west", "a/b"]:
        active.write_text(invalid)
        with pytest.raises(ValueError, match="Invalid study"):
            oldtown_gallery.study_files(study)


def test_citypass_review(modules):
    _, op = modules
    evidence = op.evidence(STUDY)
    reviews = json.loads((STUDY / "review.json").read_bytes())
    assert evidence.keys() == reviews.keys()
    assert len({r["camera"] for r in reviews.values()}) == len(evidence)
    for key, r in reviews.items():
        e = evidence[key]
        assert len(e["eye"]) == len(e["target"]) == 3 and e["eye"] != e["target"]
        assert 20 <= e["fov"] <= 120
        assert r["camera"].startswith("C") and len(r["camera"]) == 5
        assert r["reason"].strip()
        if r["grade"] == "B":
            assert e["scope"] in {"direct", "plan"}


def test_citypass_exceptions_are_local(modules):
    _, op = modules
    notes = op.evidence(STUDY)
    key = "way/1354212906"
    entry = notes[key]
    decision = {
        "grade": "B",
        "camera": "C0489",
        "reason": "End of row",
        "exception": "phase6",
    }
    fit = {"hits": 10, "coverage": 1, "median_abs_m": 8, "fraction_over_3m": 1}
    model = {"replaced": True, "builder": "city_quay"}
    op.validate_city(key, "C0489", decision, entry, fit, model)
    for variants in [
        ("way/999", "C0489", decision, entry, fit, model),
        (key, "C0100", decision, entry, fit, model),
        (key, "C0489", decision, {**entry, "scope": "group"}, fit, model),
        (key, "C0489", decision, entry, {**fit, "coverage": 0.5}, model),
        (key, "C0489", decision, entry, fit, {**model, "replaced": False}),
    ]:
        with pytest.raises(ValueError):
            op.validate_city(*variants)


def test_industrial_grid_preserves_roads_and_heights(modules):
    import city_polystar
    import drive_ground as drive
    import numpy as np
    from oldport_ground import MILLBANK, city_ground

    folder = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06")
    if not (folder / "ground.bin").is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = (folder / "ground.bin").read_bytes()
    jobs = {
        k: {"builder": "city_polystar", "replaced": True} for k in city_polystar.KEYS
    }
    jobs[MILLBANK] = {"builder": "city_millbank_yard", "replaced": True}
    count = int(np.prod(drive.SHAPE))
    result = city_ground(parent, jobs)
    before = np.frombuffer(parent, "u1", count=count)
    after = np.frombuffer(result, "u1", count=count)
    assert result[count:] == parent[count:]
    assert np.array_equal(before[before > 1], after[before > 1])
    assert (before > after).sum() == 433 + 144
    assert (before < after).sum() == 61 + 4677
    with pytest.raises(ValueError, match="parent grid"):
        city_ground(result, jobs)
    del jobs[city_polystar.LEAD]
    with pytest.raises(ValueError, match="replacement"):
        city_ground(parent, jobs)


def test_open_yards_remove_only_retired_blockers(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import OPEN_YARDS, city_ground

    folder = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06")
    if not (folder / "ground.bin").is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = (folder / "ground.bin").read_bytes()
    assert (
        json.loads((STUDY / "openyards.json").read_bytes()).keys() == OPEN_YARDS.keys()
    )
    before = np.frombuffer(parent, "u1")
    for key, cells in OPEN_YARDS.items():
        jobs = {key: {"builder": "city_openyards", "replaced": True}}
        result = city_ground(parent, jobs)
        after = np.frombuffer(result, "u1")
        changed = np.flatnonzero(before != after)
        assert len(changed) == cells
        assert changed.max() < np.prod(drive.SHAPE)
        assert np.all(before[changed] == drive.SOLID)
        assert np.all(after[changed] == 0)
        jobs[key]["replaced"] = False
        with pytest.raises(ValueError, match="replacement"):
            city_ground(parent, jobs)


def test_changed_access_preserves_traffic_surfaces(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import (
        ARCH,
        CHURCH,
        HOTEL,
        SITES,
        SURREY_YARDS,
        SWIFT,
        WING,
        city_ground,
    )

    folder = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06")
    if not (folder / "ground.bin").is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = (folder / "ground.bin").read_bytes()
    jobs = {
        key: {"builder": SITES[key], "replaced": True}
        for key in (ARCH, HOTEL, WING, *SURREY_YARDS, CHURCH, *SWIFT)
    }
    result = city_ground(parent, jobs)
    count = int(np.prod(drive.SHAPE))
    before = np.frombuffer(parent, "u1", count=count)
    after = np.frombuffer(result, "u1", count=count)
    assert result[count:] == parent[count:]
    assert np.array_equal(before[before > 1], after[before > 1])
    assert (before > after).sum() == 39 + 23 + 49 + 413 + 226 + 224 + 16 + 26 + 32 + 561
    assert (before < after).sum() == 10 + 2 + 1344
    with pytest.raises(ValueError, match="parent grid"):
        city_ground(result, jobs)


def test_high_street_closes_only_the_old_loop_under_the_new_wings(modules):
    import drive_ground as drive
    import numpy as np
    import shapely as sh
    from oldport_ground import SITES, UNILIFE, city_ground

    folder = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06")
    if not (folder / "ground.bin").is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = (folder / "ground.bin").read_bytes()
    jobs = {key: {"builder": SITES[key], "replaced": True} for key in UNILIFE}
    result = city_ground(parent, jobs)
    count = int(np.prod(drive.SHAPE))
    before = np.frombuffer(parent, "u1", count=count).reshape(drive.SHAPE)
    after = np.frombuffer(result, "u1", count=count).reshape(drive.SHAPE)
    assert result[count:] == parent[count:]
    wings = json.loads((STUDY / "unilife119.json").read_bytes())
    occupied = np.zeros(drive.SHAPE, dtype=bool)
    for key in UNILIFE:
        drive.stamp(occupied, sh.Polygon(wings[key]["wing"]), True)
    assert occupied.sum() == 6390
    assert np.all(after[occupied] == drive.SOLID)
    assert ((before == drive.ROAD) & (after != before)).sum() == 847
    assert not np.any((after != before) & (before >= drive.ROAD) & ~occupied)
    assert ((after == 0) & (before == drive.SOLID)).sum() == 1670
    del jobs[min(UNILIFE)]
    with pytest.raises(ValueError, match="replacement"):
        city_ground(parent, jobs)


def test_terminal_arch_and_yards_preserves_traffic_surfaces(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import (
        ADMIRALS,
        HORIZON,
        MARKET,
        SCHOOL,
        SHAMROCK_HOUSE,
        SHAMROCK_YARD,
        SITES,
        city_ground,
    )

    folder = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06")
    if not (folder / "ground.bin").is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = (folder / "ground.bin").read_bytes()
    jobs = {
        key: {"builder": SITES[key], "replaced": True}
        for key in (ADMIRALS, SCHOOL, HORIZON, SHAMROCK_HOUSE, SHAMROCK_YARD, *MARKET)
    }
    result = city_ground(parent, jobs)
    count = int(np.prod(drive.SHAPE))
    before = np.frombuffer(parent, "u1", count=count)
    after = np.frombuffer(result, "u1", count=count)
    from horizon_apron import correct

    elevation = (
        np.frombuffer(parent, "<f4", offset=count).reshape(drive.ELEVATION).copy()
    )
    correct(elevation)
    assert result[count:] == elevation.tobytes()
    assert np.array_equal(before[before > 1], after[before > 1])
    assert (before > after).sum() == 14352 + 218 + 196 + 182 + 61 + sum(MARKET.values())
    assert (before < after).sum() == 77
    with pytest.raises(ValueError, match="parent grid"):
        city_ground(result, jobs)


def test_sightlines_avoid_intervening_walls_and_trees(modules):
    import numpy as np
    import shapely as sh
    from city_sightlines import propose

    record = {"eye": [0, -13, 2], "target": [0, 0, 3], "fov": 68}
    ring = np.array([[-6, 0], [6, 0], [6, 7], [-6, 7], [-6, 0]], float)
    trees = np.array([[0, -9, 0, 1]])
    result = propose(record, ring, trees, sh.STRtree([]), lambda x, y: 1.82)
    assert result["target"] == record["target"]
    assert result["eye"][2] >= 3.695
    assert np.linalg.norm(np.array(result["eye"][:2]) - [0, -13]) >= 1.65
    assert 45 <= result["fov"] <= 99
    wall = sh.STRtree([sh.box(-17, -4, 17, -3)])
    assert propose(record, ring, trees, wall, lambda x, y: 0) is None
    assert record["eye"] == [0, -13, 2]


def test_ground_at_northam_itchen_florence_and_mayflower(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import (
        FLORENCE_GATE,
        ITCHEN_WORKS,
        MAYFLOWER_PORTAL,
        PORTMERE,
        SITES,
        VICTORIA_YARD,
        WINKLE,
        city_ground,
    )

    folder = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06")
    if not (folder / "ground.bin").is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = (folder / "ground.bin").read_bytes()
    jobs = {
        key: {"builder": SITES[key], "replaced": True}
        for key in (
            MAYFLOWER_PORTAL,
            VICTORIA_YARD,
            PORTMERE,
            ITCHEN_WORKS,
            FLORENCE_GATE,
            *WINKLE,
        )
    }
    result = city_ground(parent, jobs)
    count = int(np.prod(drive.SHAPE))
    before = np.frombuffer(parent, "u1", count=count)
    after = np.frombuffer(result, "u1", count=count)
    assert result[count:] == parent[count:]
    assert np.array_equal(before[before > 1], after[before > 1])
    assert (before > after).sum() == 95 + 486 + 76 + 125
    assert (before < after).sum() == 532 + 4184 + 1 + 40
    with pytest.raises(ValueError, match="parent grid|yard changed"):
        city_ground(result, jobs)


def test_horizon_regrades_only_the_surveyed_mound(modules):
    import numpy as np
    from horizon_apron import SAMPLES, amend, correct, offset

    grid = np.zeros((259, 431), dtype="<f4")
    for row, col, old, _ in SAMPLES:
        grid[row, col] = old / 100
    modified = grid.copy()
    correct(modified)
    assert len(SAMPLES) == 11
    assert np.count_nonzero(modified - grid) == 11
    assert modified[104, 36] == pytest.approx(3.89)
    assert offset(-1952, 768) == pytest.approx(-2.38)
    assert offset(-1956, 772) == pytest.approx((-2.38 - 1.35) / 2)
    assert offset(-1956, 770) == pytest.approx(-2.38 * 0.5 - 1.35 * 0.25 - 2.22 * 0.25)
    assert offset(-1954, 772) == pytest.approx(-2.38 * 0.5 - 1.35 * 0.25)
    assert offset(-1952, 790) == 0
    xyz = np.array(
        [[[-195200.0, 76800.0, 628.0], [-195200.0, 79000.0, 361.0], [0.0, 0.0, 0.0]]]
    )
    old = xyz.copy()
    assert amend(xyz) == 1
    assert xyz[0, 0, 2] == 390
    assert np.array_equal(xyz[:, :, :2], old[:, :, :2])
    assert np.array_equal(xyz[:, 1:], old[:, 1:])
    with pytest.raises(ValueError, match="parent elevation"):
        correct(modified)


def test_horizon_stone_changes_only_surviving_corners(modules):
    import numpy as np
    from horizon_apron import adjust_stone

    xyz = np.tile(
        np.array(
            [[-195200.0, 76800.0, 628.0], [-195200.0, 79000.0, 361.0], [0.0, 0.0, 0.0]]
        ),
        (91, 1, 1),
    )
    original = xyz.copy()
    removed = np.zeros(91, dtype=bool)
    removed[8] = True
    assert adjust_stone("CF_Outer_stone_01", xyz, removed) is xyz
    adjusted = adjust_stone("CF_Outer_stone_00", xyz, removed)
    assert np.array_equal(original, xyz)
    assert np.array_equal(adjusted[removed], xyz[removed])
    assert np.count_nonzero(adjusted != xyz) == 90
    assert np.all(adjusted[~removed, 0, 2] == 390)
    with pytest.raises(ValueError, match="terminal path"):
        adjust_stone("CF_Outer_stone_00", xyz, ~removed)


def test_yard_replacements_preserve_traffic_and_datum(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import PARENT_OVERLAP, SITES, YARD_CHANGES, city_ground

    folder = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06")
    if not (folder / "ground.bin").is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = (folder / "ground.bin").read_bytes()
    jobs = {key: {"builder": SITES[key], "replaced": True} for key in YARD_CHANGES}
    result = city_ground(parent, jobs)
    count = int(np.prod(drive.SHAPE))
    before = np.frombuffer(parent, "u1", count=count)
    after = np.frombuffer(result, "u1", count=count)
    assert result[count:] == parent[count:]
    assert np.array_equal(before[before > drive.SOLID], after[before > drive.SOLID])
    assert (before > after).sum() == sum(r[1] for r in YARD_CHANGES.values())
    # Friary House and Bugle Street overlap existing solid cells.
    assert (before < after).sum() == sum(r[2] for r in YARD_CHANGES.values()) - sum(
        PARENT_OVERLAP.values()
    )
    with pytest.raises(ValueError, match="parent grid"):
        city_ground(result, jobs)


def test_parish_keeps_both_authored_churches(modules):
    import city_parish

    assert city_parish.KEYS == {"way/185281223", "way/66084295"}
    assert not city_parish.REPLACE


def test_briton_house_clipping_at_fbx_precision(modules):
    import numpy as np
    from citypass_precision import check_faces

    # Distinct metre coordinates, identical at float32 centimetre precision.
    tri = np.array(
        [
            [
                [-724.0099, 287.68024, 2.02],
                [-724.00995, 287.68024, 2.02],
                [-724.00995, 287.68024, 11.409],
            ]
        ],
        dtype="f",
    )
    assert tri[0, 0, 0] != tri[0, 1, 0]
    with pytest.raises(ValueError, match="way/146620419.*brick"):
        check_faces(tri, "way/146620419", "brick")
    tri[0, 1:, 0] -= 0.001
    check_faces(tri, "way/146620419", "brick")


def test_relocated_trees_pair_the_meshes_and_retain_scales(modules):
    from street_planting import MOVES, targets, verify

    keys = {r[0] for r in MOVES}
    before = {}
    after = {}
    for name, moves in targets(keys).items():
        fixed = [1.0, 2.0, 3.0, 1.0, 1.0, 1.0]
        before[name] = [fixed] + [[*xy, 4.0, 1.0, 1.0, 1.2] for xy in moves]
        after[name] = [[*xyz, 1.0, 1.0, 1.2] for xyz in moves.values()] + [fixed.copy()]
    verify(before, after, keys)
    trunk = "SM_CF_Tree3_bark_0"
    crown = "SM_CF_Tree3_foliage_0"
    with pytest.raises(ValueError):
        verify(before, after | {crown: before[crown]}, keys)
    after[trunk][0][-1] = 1.25
    with pytest.raises(ValueError):
        verify(before, after, keys)
    after[trunk][0][-1] = 1.2
    after[trunk][-1][0] += 0.00001
    with pytest.raises(ValueError):
        verify(before, after, keys)


def test_tree_pits_do_not_touch_roads_or_elevations(modules):
    import drive_ground as drive
    import numpy as np
    from street_planting import MOVES, pits

    source = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06/ground.bin")
    if not source.is_file():
        pytest.skip("Requires the parent drive grid")
    keys = {r[0] for r in MOVES}
    parent = source.read_bytes()
    child = pits(parent, keys)
    count = int(np.prod(drive.SHAPE))
    a, b = [np.frombuffer(buf, "u1", count=count) for buf in (parent, child)]
    # Original four trees exchange twelve cells each way. Portsmouth
    # Road exchanges four for three and Obelisk exchanges two for two.
    # The College Road move exchanges another two in each direction.
    assert (a > b).sum() == 20
    assert (a < b).sum() == 19
    prior_keys = keys - {"way/808509746"}
    prior = np.frombuffer(pits(parent, prior_keys), "u1", count=count)
    assert (a > prior).sum() == 18 and (a < prior).sum() == 17
    assert (prior > b).sum() == (prior < b).sum() == 2
    previous = pits(parent, prior_keys - {"way/814926737", "way/809291651"})
    old = np.frombuffer(previous, "u1", count=count)
    assert (old > a).sum() == (a > old).sum() == 12
    assert (old > prior).sum() == 6 and (old < prior).sum() == 5
    obelisk = np.frombuffer(pits(parent, {"way/809291651"}), "u1", count=count)
    assert (a > obelisk).sum() == (obelisk > a).sum() == 2
    assert parent[count:] == child[count:]
    assert np.array_equal(a[a > drive.SOLID], b[a > drive.SOLID])
    with pytest.raises(ValueError, match="pit conflict"):
        pits(child, keys)
    road = bytearray(parent)
    road[np.flatnonzero(a < b)[0]] = drive.ROAD
    with pytest.raises(ValueError, match="pit conflict"):
        pits(road, keys)


def test_east_lawns_retire_only_listed_solids(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import EAST_LAWNS, city_ground

    folder = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06")
    if not (folder / "ground.bin").is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = (folder / "ground.bin").read_bytes()
    notes = json.loads((STUDY / "eastlawns.json").read_bytes())
    assert EAST_LAWNS == {k: r["replacement_grid"]["retire"] for k, r in notes.items()}
    assert len(notes) == 22 and sum(EAST_LAWNS.values()) == 1078
    jobs = {k: {"builder": "city_eastlawns", "replaced": True} for k in notes}
    child = city_ground(parent, jobs)
    before, after = [np.frombuffer(buf, "u1") for buf in (parent, child)]
    changed = np.flatnonzero(before != after)
    assert len(changed) == sum(EAST_LAWNS.values())
    assert changed.max() < np.prod(drive.SHAPE)
    assert np.all(before[changed] == drive.SOLID)
    assert np.all(after[changed] == 0)


def test_horizon_crossing_clears_both_halves_of_the_frame(modules):
    import numpy as np
    import shapely as sh
    import horizon_frame as frame
    from oldport_ground import horizon_lanes

    axis = np.array([33.51, -17.25])
    axis /= np.linalg.norm(axis)
    normal = np.array([-axis[1], axis[0]])
    origin = np.array([-2061.56, 690.83]) + normal * frame.DEPTH
    clear = horizon_lanes(sh.box(-2200, 500, -1760, 850))

    assert len(frame.COLUMNS) == 12
    assert len(frame.BRACES) == 6
    assert sorted(x for a, _, b in frame.BRACES for x in (a, b)) == list(frame.COLUMNS)
    assert all(min(a, b) < foot < max(a, b) for a, foot, b in frame.BRACES)
    for u in (*frame.COLUMNS, *(foot for _, foot, _ in frame.BRACES)):
        assert not clear.covers(sh.Point(origin + u * axis))
    crossing = sh.LineString([origin + (frame.CENTER + dx) * axis for dx in (-5, 5)])
    assert clear.contains(crossing)


def test_obelisk_entrances_flank_the_shared_bows(modules):
    import numpy as np

    register = json.loads((STUDY / "obelisk.json").read_bytes())
    east, west = [register["way/" + n]["design"] for n in ("809291651", "809291652")]
    assert east["b"] == west["a"]
    assert east["door"] == -1 and west["door"] == 1
    for home in (east, west):
        a, b = np.array([home["a"], home["b"]])
        assert (b - a)[0] < 0
        assert np.linalg.norm(b - a) > 6.0


def test_poole_requires_both_floors_of_street_glass(modules):
    import numpy as np
    from citypass_precision import check_canted_glass

    # Rotate the frontage. Local depth is negative towards the street.
    origin = np.array([1155.0, 750.0])
    axes = np.array([[0, 1], [-1, 0]])
    ground = 23.5

    def pane(depth, z):
        corners = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
        xyz = np.column_stack(
            (
                np.full(4, origin[0] + depth),
                origin[1] - corners[:, 0],
                ground + z + corners[:, 1],
            )
        )
        return xyz[[[0, 1, 2], [0, 2, 3]]].tolist()

    def check(parts):
        check_canted_glass(parts, "way/759013496", origin, axes, ground)

    door_and_rear = pane(-0.12, 1) + pane(6, 3.2)
    bay = pane(-0.4, 0.8) + pane(-0.77, 0.8) + pane(-0.4, 0.8)
    upper = pane(-0.12, 3.8)
    check(door_and_rear + bay + upper)
    for missing in (
        [],
        door_and_rear,
        door_and_rear + bay,
        door_and_rear + upper,
        bay[2:] + upper,
    ):
        with pytest.raises(ValueError, match="Missing bay or upper glazing"):
            check(missing)


def test_saxon_service_passage_and_shirley_annexe(modules):
    import drive_ground as drive
    import numpy as np
    import shapely as sh
    from oldport_ground import YARD_CHANGES

    saxon = json.loads((STUDY / "saxon.json").read_bytes())
    key = "way/692992425"
    portal = sh.Polygon(saxon[key]["portal_ring"])
    assert YARD_CHANGES[key] == ("saxon", 109, 0)
    # OSM 692992427 follows this centre line between the party walls.
    assert portal.contains(sh.LineString([(-2214.04, 1354.86), (-2212.48, 1361.96)]))
    assert not portal.contains(sh.Point(-2215.96, 1355.44))

    fronts = json.loads((STUDY / "shirley.json").read_bytes())
    office = "way/284526643"
    wing = sh.Polygon(fronts[office]["additional_solid_rings"][0])
    assert wing.is_valid
    mask = np.zeros(drive.SHAPE, dtype=bool)
    drive.stamp(mask, wing, True)
    assert YARD_CHANGES[office] == ("shirley", 0, 183)
    assert mask.sum() == 183


def test_holland_thresholds_keep_car_lanes_open(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import city_ground

    p = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06/ground.bin")
    if not p.is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = p.read_bytes()
    jobs = {
        key: {"builder": "city_holland", "replaced": True}
        for key in ("way/810496710", "way/810506867", "way/810506868")
    }
    result = city_ground(parent, jobs)
    count = int(np.prod(drive.SHAPE))
    before = np.frombuffer(parent, "u1", count=count)
    after = np.frombuffer(result, "u1", count=count)
    changed = before != after
    assert (after[changed] == drive.SOLID).all()
    assert (before[changed] == drive.ROAD).sum() == 37
    assert (before[changed] == 0).sum() == 31
    assert result[count:] == parent[count:]
    del jobs["way/810506868"]
    with pytest.raises(ValueError, match="Holland Road replacement missing"):
        city_ground(parent, jobs)


def test_city_address_correction_preserves_spatial_pin(modules, tmp_path):
    import csv

    cv, op = modules
    pinrow = dict(
        id="way/1",
        street="Church Road",
        address="16 Swift Road",
        grade="C",
        reason="Pending",
        xy_m=[753, -399],
    )
    entry = {
        "audit_address": pinrow["address"],
        "address_correction": {
            "address": "16 Church Road",
            "source": "https://www.doogal.co.uk/UPRN?postcode=SO19%209FS",
        },
    }
    row = dict(pinrow)
    info = {}
    op.apply_address(row, entry, info)
    assert row["address"] == "16 Church Road" and row["grade"] == "C"
    assert info["prior_address"] == pinrow["address"] == "16 Swift Road"
    cv.ledger(
        {"ids": ["way/1"], "buildings": [pinrow]}, {"way/1": row}, tmp_path / "list.csv"
    )
    with (tmp_path / "list.csv").open(encoding="utf-8-sig") as f:
        (item,) = csv.DictReader(f)
    assert item["Property"] == "16 Church Road" and item["Number"] == "C0001"
    with pytest.raises(ValueError):
        op.apply_address(row, entry, {})


def test_mayflower_has_both_surveyed_ranges_and_keeps_coleman_street_open(modules):
    import numpy as np
    import drive_ground as drive
    from oldport_ground import city_ground

    parent_path = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06/ground.bin")
    if not parent_path.is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    parent = parent_path.read_bytes()
    result = city_ground(
        parent, {"way/587470495": {"builder": "city_stmary", "replaced": True}}
    )
    n = int(np.prod(drive.SHAPE))
    before, after = (
        np.frombuffer(buf, "u1", count=n).reshape(drive.SHAPE)
        for buf in (parent, result)
    )
    changed = before != after
    assert changed.sum() == 534
    assert (before[changed] == 0).all()
    assert (after[changed] == drive.SOLID).all()
    assert parent[n:] == result[n:]
    for east, north in [(-411.12, 912.57), (-406.15, 912.93)]:
        assert changed[int(2 * (drive.NORTH - north)), int(2 * (east - drive.WEST))]


def test_retail_park_portals_clear_the_right_bollards():
    units = {
        r["design"]["number"]: r["design"]
        for r in json.loads((STUDY / "retailwest.json").read_bytes()).values()
    }
    # Measure from the Argos end of unit 9. A symmetric gap here would
    # strand the real doorway behind the blue bollards.
    for name in ("C3361", "C3400", "C3440"):
        s = units[name]
        p = s["portal"]
        x = p["axis"]
        if name == "C3361":
            assert units["C3340"]["b"] == s["a"]
            assert -6.8 < x < -6.4
        else:
            assert abs(x) < 0.1
        assert 20 < p["height"] < 22
        clear = min(abs(b - x) for b, _ in s["paving"])
        # The gap between inner faces must continue through the bollard row.
        assert clear - 0.106 >= p["pitch"] / 2 - 0.109
        assert len(s["paving"]) >= 12


def test_mandela_turning_has_five_separate_garages(modules):
    import numpy as np
    import drive_ground as drive
    from oldport_ground import city_ground

    parent_path = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06/ground.bin")
    if not parent_path.is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 study and parent drive grid")
    data = json.loads((STUDY / "mandela.json").read_bytes())
    group = {
        k: {"builder": "city_mandela", "replaced": True}
        for k, s in data.items()
        if s["number"] in {"55", "56", "57", "58", "59"}
    }
    assert len(group) == 5
    parent = parent_path.read_bytes()
    result = city_ground(parent, group)
    n = int(np.prod(drive.SHAPE))
    before, after = (
        np.frombuffer(buf, "u1", count=n).reshape(drive.SHAPE)
        for buf in (parent, result)
    )
    diff = before != after
    assert diff.sum() == 334
    assert (before[diff] == 0).all() and (after[diff] == drive.SOLID).all()
    assert parent[n:] == result[n:]
    for key in group:
        (ring,) = data[key]["additional_solid_rings"]
        x, y = np.mean(ring[:-1], axis=0)
        assert diff[int(2 * (drive.NORTH - y)), int(2 * (x - drive.WEST))]


def test_corner_builders_supply_box_materials():
    # union_castle.Geometry.box defaults to a legacy Castle material
    # absent from the city templates. Test before importing Blender.
    import ast

    for s in ("obelisk", "mirabella"):
        file = Path("scripts/unreal") / ("city_" + s + ".py")
        calls = [
            call
            for call in ast.walk(ast.parse(file.read_bytes()))
            if isinstance(call, ast.Call) and ast.unparse(call.func) == "m.box"
        ]
        assert calls
        for call in calls:
            assert len(call.args) >= 8 or any(k.arg == "role" for k in call.keywords), (
                file,
                call.lineno,
            )


def test_northam_shops_count_west_from_arcade():
    import numpy as np

    by_plot = {
        r["plot"]: r for r in json.loads((STUDY / "northam.json").read_bytes()).values()
    }
    order = ["18675", "18688", "18673", "18681", "18686", "18692"]
    assert np.all(np.diff([by_plot[n]["target"][0] for n in order]) > 0)
    assert [by_plot[n]["label"] for n in reversed(order)] == [
        "THE ALFRED ARCADE",
        "THE ALFRED ARMS",
        "THE DESK CENTRE",
        "COBWEBS",
        "THE DESK",
        "CENTRE",
    ]
    assert by_plot["18673"]["style"] == "cobwebs"
    assert by_plot["18673"]["entry"] == "L"
    assert by_plot["18686"]["entry"] == "R"


def test_northam_entrances_only_block_clear_ground(modules):
    import drive_ground as drive
    import numpy as np
    from oldport_ground import city_ground

    parent = Path("unreal/CityForge/Content/CityForge/SurveyOldMatch06/ground.bin")
    if not parent.is_file() or not drive.MAP.is_file():
        pytest.skip("Requires v2 map and parent grid")
    study = json.loads((STUDY / "northam.json").read_bytes())
    models = {
        k: {"builder": "city_northam", "replaced": True}
        for k, s in study.items()
        if "additional_solid_rings" in s
    }
    source = parent.read_bytes()
    target = city_ground(source, models)
    n = int(np.prod(drive.SHAPE))
    a, b = [np.frombuffer(data, "u1", count=n) for data in (source, target)]
    delta = a != b
    assert len(models) == 12
    assert delta.sum() == 178
    assert not a[delta].any()
    assert (b[delta] == drive.SOLID).all()
    assert source[n:] == target[n:]
