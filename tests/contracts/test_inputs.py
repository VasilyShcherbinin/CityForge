import json
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from cityforge.contracts import (
    DOCUMENTS,
    BuildingSpec,
    CameraSet,
    CompileReport,
    FixtureFacts,
    RenderReport,
    VerifyReport,
)
from cityforge.contracts.__main__ import snapshot
from cityforge.contracts.inputs import Polygon

ROOT = Path("fixtures/reference_building")
SPEC = BuildingSpec.read(ROOT / "spec.json")
FACTS = FixtureFacts.read(ROOT / "facts.json")
CAMERAS = CameraSet.read(ROOT / "cameras.json")


def parse(cls, data):
    return cls.parse(json.dumps(data).encode())


def test_snapshots():
    assert set(Path("schemas").glob("*.schema.json")) == {
        Path("schemas", t.__name__ + ".schema.json") for t in DOCUMENTS
    }
    for t in DOCUMENTS:
        assert Path("schemas", t.__name__ + ".schema.json").read_text() == snapshot(t)


def test_schedule():
    FACTS.bind(SPEC)
    CAMERAS.bind(SPEC, "cycles_cpu_v1")
    assert (
        SPEC.digest()
        == "fd47f5dccd5e10737ae35d17cfe60f8495611316a0870b986b1d83a090e479dc"
    )
    assert {(o.storey_id, o.u_m) for o in FACTS.openings} == {
        (f"s{i}", x) for i in range(3) for x in (2, 6, 10)
    }
    assert {f.metric: f.expected for f in FACTS.facts} == {
        "width": 12,
        "depth": 8,
        "height": 9,
        "storeys": 3,
        "windows": 8,
        "doors": 1,
        "volume": 101.49,
    }
    assert {c.id for c in CAMERAS.cameras} == {
        "overhead",
        "south",
        "southwest",
        "southeast",
    }
    for o in FACTS.openings:
        assert o.edge_id == "zone0_0_0" and o.width_m == 1.2
        assert tuple(row[3] for row in o.transform(SPEC)) == (
            o.u_m,
            0,
            int(o.storey_id[1]) * 3 + o.z_m,
            1,
        )
        assert (o.height_m, o.z_m, o.kind) == (
            (2.1, 0, "door") if o.id == "s0_door_6" else (1.2, 0.9, "window")
        )
    for record in [SPEC, FACTS, CAMERAS]:
        assert type(record).parse(record.canonical()) == record
    with pytest.raises(ValueError):
        SPEC.site.id = "change"


@given(st.integers(0, 3), st.permutations(range(9)))
def test_normalization(i, order):
    data = SPEC.model_dump(mode="json")
    ring = data["site"]["polygon"]["exterior"]
    data["site"]["polygon"]["exterior"] = ring[i:] + ring[:i]
    data["site"]["frame"]["origin"][1] = -0.0
    assert parse(BuildingSpec, dict(reversed(data.items()))).digest() == SPEC.digest()
    facts = FACTS.model_dump(mode="json")
    facts["openings"] = [facts["openings"][j] for j in order]
    assert parse(FixtureFacts, facts).digest() == FACTS.digest()


@pytest.mark.parametrize(
    "path,value",
    [
        (["unexpected"], 1),
        (["schema_version"], "2"),
        (["revision"], True),
        (["revision"], "1"),
        (["roof_thickness_m"], float("nan")),
        (["wall_thickness_m"], 4),
        (["storeys", 1, "id"], "s0"),
        (["storeys", 2, "base_z"], 6.1),
        (["zones", 0, "id"], "wrong"),
        (["site", "id"], "../x"),
    ],
)
def test_bad_spec(path, value):
    data = SPEC.model_dump(mode="json")
    obj = data
    for k in path[:-1]:
        obj = obj[k]
    obj[path[-1]] = value
    with pytest.raises(ValueError):
        parse(BuildingSpec, data)


@pytest.mark.parametrize(
    "points",
    [
        [[0, 0], [2, 2], [0, 2], [2, 0]],
        [[0, 0], [1, 0], [0, 1], [0, 0]],
        [[0, 0], [1, 0], [2, 0]],
        [[0, 0], [0, 1], [1, 0]],
    ],
)
def test_invalid_ring(points):
    with pytest.raises(ValueError):
        Polygon.model_validate_json(json.dumps({"exterior": points, "holes": []}))


def test_holes_and_duplicate_keys():
    p = {
        "exterior": [[0, 0], [4, 0], [4, 4], [0, 4]],
        "holes": [[[1, 1], [1, 2], [2, 1]]],
    }
    Polygon.model_validate_json(json.dumps(p))
    p["holes"][0][0] = [0, 1]
    with pytest.raises(ValueError):
        Polygon.model_validate_json(json.dumps(p))
    with pytest.raises(ValueError, match="duplicate JSON"):
        BuildingSpec.parse(
            SPEC.canonical().replace(b'"id":"site"', b'"id":"site","id":"site"')
        )
    with pytest.raises(ValueError, match="oversized"):
        BuildingSpec.parse(b" " * 4194305)


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", "s0_window_2"),
        ("storey_id", "other"),
        ("edge_id", "zone0_0_4"),
        ("u_m", 2),
        ("u_m", 0.85),
        ("z_m", 0.1),
        ("height_m", 3),
    ],
)
def test_bad_opening(field, value):
    data = FACTS.model_dump(mode="json")
    data["openings"][0][field] = value
    with pytest.raises(ValueError):
        parse(FixtureFacts, data).bind(SPEC)


def test_units_camera_and_binding():
    data = FACTS.model_dump(mode="json")
    data["facts"][0]["unit"] = "m3"
    with pytest.raises(ValueError):
        parse(FixtureFacts, data)
    revised = BuildingSpec.model_validate(SPEC.model_copy(update={"revision": 2}))
    with pytest.raises(ValueError):
        FACTS.bind(revised)
    with pytest.raises(ValueError):
        CAMERAS.bind(revised, "cycles_cpu_v1")
    with pytest.raises(ValueError):
        CAMERAS.bind(SPEC, "wrong")
    data = CAMERAS.model_dump(mode="json")
    data["cameras"][0]["up"] = [0, 0, 1]
    with pytest.raises(ValueError):
        parse(CameraSet, data)


@pytest.mark.parametrize("cls", [CompileReport, VerifyReport, RenderReport])
def test_stage_examples(cls):
    for status, code in [("pass", 0), ("fail", 1)]:
        report = cls.read(Path("fixtures/contracts", f"{cls.__name__}.{status}.json"))
        assert cls.parse(report.canonical()) == report and report.exit_code() == code
        data = report.model_dump(mode="json")
        data["status"] = "pass" if code else "fail"
        with pytest.raises(ValueError):
            parse(cls, data)
    timeout = report.model_dump(mode="json")
    timeout.update(status="timeout", error={"code": "timeout", "message": "deadline"})
    assert parse(cls, timeout).exit_code() == 124


def test_attempt_binding():
    from cityforge.contracts import BuildRecord, Release

    root = Path("fixtures/contracts")
    record = BuildRecord.read(root / "BuildRecord.json")
    release = Release.read(root / "Release.json")
    c, v, r = [
        cls.read(root / (cls.__name__ + ".pass.json"))
        for cls in (CompileReport, VerifyReport, RenderReport)
    ]
    release.bind(record, c, v, r)
    assert {h.id: h.digest for h in record.inputs}["facts"] == FACTS.digest()
    for t in (record, release):
        assert type(t).parse(t.canonical()) == t
    for key, value in [("attempt_id", "other"), ("verification_hash", "0" * 64)]:
        with pytest.raises(ValueError):
            release.bind(record, c, v, r.model_copy(update={key: value}))
    with pytest.raises(ValueError):
        release.bind(record, c, v.model_copy(update={"duration_ms": 2.0}), r)
    for path in ("../south.png", "/south.png", "south.png"):
        data = r.model_dump(mode="json")
        data["views"][0]["path"] = path
        with pytest.raises(ValueError):
            parse(RenderReport, data)


def test_early_failure_and_timeout():
    data = CompileReport.read(
        Path("fixtures/contracts/CompileReport.fail.json")
    ).model_dump(mode="json")
    data.update(
        stage="input",
        source_hash=None,
        spec_hash=None,
        metrics=[],
        checks=[],
        inputs=[],
        outputs=[],
    )
    data["error"]["code"] = "invalid_input"
    assert parse(CompileReport, data).exit_code() == 2
    data["error"]["code"] = "timeout"
    with pytest.raises(ValueError):
        parse(CompileReport, data)


def test_external_schema_validation():
    from jsonschema import Draft202012Validator

    for cls in DOCUMENTS:
        schema = json.loads(Path("schemas", cls.__name__ + ".schema.json").read_bytes())
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        for p in Path("fixtures/contracts").glob(cls.__name__ + ".*.json"):
            validator.validate(json.loads(p.read_bytes()))
        for p in Path("fixtures/contracts").glob(cls.__name__ + ".json"):
            validator.validate(json.loads(p.read_bytes()))
        for doc in [SPEC, FACTS, CAMERAS]:
            if isinstance(doc, cls):
                validator.validate(json.loads(doc.canonical()))
    spec = SPEC.model_dump(mode="json")
    spec["wall_thickness_m"] = -1
    assert not Draft202012Validator(BuildingSpec.model_json_schema()).is_valid(spec)
    facts = FACTS.model_dump(mode="json")
    facts["openings"][0]["z_m"] = -1
    assert not Draft202012Validator(FixtureFacts.model_json_schema()).is_valid(facts)
