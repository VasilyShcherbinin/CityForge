import pytest

from cityforge import sdk
from cityforge.compiler import inputs, verify
from cityforge.compiler.artifacts import ROOT, read_bundle, write_bundle


def build():
    spec, facts, *_ = inputs(ROOT / "fixtures/reference_building")
    b = sdk.assemble(spec)
    for o in facts.openings:
        slot = sdk.wall_slot(
            b,
            o.storey_id,
            o.edge_id,
            u_m=o.u_m,
            z_m=o.z_m,
            width_m=o.width_m,
            height_m=o.height_m,
        )
        sdk.add_opening(b, slot, opening_id=o.id, kind=o.kind)
    return sdk.finalize(b), spec, facts


@pytest.mark.parametrize(
    "defect", ["filled", "shift", "extra", "rear", "slab", "floating"]
)
def test_geometry_not_labels(monkeypatch, defect):
    original = sdk.carve

    def faulty(body, o):
        if o.id == "s0_window_2":
            if defect == "filled":
                return body
            if defect == "shift":
                import numpy as np

                matrix = np.array(o.slot.local_to_building)
                matrix[0, 3] += 0.15
                return original(
                    body,
                    o.model_copy(
                        update={
                            "slot": o.slot.model_copy(
                                update={"local_to_building": matrix}
                            )
                        }
                    ),
                )
            if defect == "extra":
                body = sdk.g.difference(body, sdk.g.box((0.8, 1, 1)))
        return original(body, o)

    monkeypatch.setattr(sdk, "carve", faulty)
    prism = sdk.prism

    def bad_prism(p, z, h):
        b = prism(p, z, h)
        if defect == "rear" and min(y for _, y in p.exterior) > 7:
            return prism(p, z, h / 2)
        if defect == "slab" and z > 8:
            return sdk.g.union([b, sdk.g.box((12, 8, 0.2))])
        if defect == "floating" and z > 8:
            return prism(p, z + 0.005, h)
        return b

    monkeypatch.setattr(sdk, "prism", bad_prism)
    result = verify(*build())
    assert not result[0].passed
    if defect == "filled":
        assert "s0_window_2" in result[0].message


def test_archive_limits(tmp_path):
    bundle, _, _ = build()
    write_bundle(tmp_path, bundle)
    assert read_bundle(tmp_path).model == bundle.model
    with (tmp_path / "meshes.npz").open("ab") as stream:
        stream.truncate(64 * 1024**2 + 1)
    with pytest.raises(ValueError, match="archive size"):
        read_bundle(tmp_path)
