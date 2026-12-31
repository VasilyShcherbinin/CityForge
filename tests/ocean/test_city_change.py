from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import box


@pytest.fixture
def audit(monkeypatch):
    for folder in ("audit", "unreal"):
        monkeypatch.syspath_prepend(str(Path("scripts") / folder))
    import city_change
    import oldport_review

    return city_change, oldport_review


def test_dated_extract(audit, tmp_path, monkeypatch):
    cc, _ = audit
    data = cc.samples()
    assert len(data) == 5
    assert sum(len(v["cloud"]) for v in data.values()) == 7475
    assert (
        sum(len(rows) for v in data.values() for rows in v["flights"].values()) == 2560
    )
    for key, v in data.items():
        assert set(v["flights"]) == {cc.FIRST, *cc.SITES[key]}
        positions = np.asarray(v["flights"][cc.FIRST])[:, :2]
        for rows in v["flights"].values():
            np.testing.assert_array_equal(np.asarray(rows)[:, :2], positions)
    bad = tmp_path / "bad.csv"
    bad.write_bytes(cc.GRID.read_bytes()[:-2])
    monkeypatch.setattr(cc, "GRID", bad)
    with pytest.raises(ValueError, match="DSM hash"):
        cc.samples()


@pytest.mark.parametrize(
    "key,cam,z,builder",
    [
        ("way/185305613", "C3411", 19.54, "city_bawar"),
        ("way/1482370313", "C2885", 20.19, "city_canalwalk"),
    ],
)
def test_dated_pair_requires_proof(audit, key, cam, z, builder):
    cc, op = audit
    sample = cc.samples()[key]
    grid = np.asarray(sample["flights"][cc.FIRST])
    xy, original = grid[:, :2], grid[:, 2]
    x, y = sample["cloud"][:, :2].T
    site = box(x.min(), y.min(), x.max(), y.max())
    corners = np.array([[i, j, z] for i in (-2000, 2000) for j in (-2000, 2000)])
    roof = corners[[[0, 1, 3], [0, 2, 3]]]
    primary = cc.rc.metrics(cc.rc.roof_hits(roof, xy), original)
    history = cc.compare(site, xy, original, roof, sample)
    assert not op.ot.sound(primary)
    with pytest.raises(ValueError, match="positions"):
        cc.compare(site, xy + 1, original, roof, sample)
    url = "https://example.org/proof"
    entry = dict.fromkeys(
        (
            "url",
            "face",
            "observed",
            "change",
            "unknown",
            "era",
            "image_url",
            "plan",
            "verification",
            "status",
            "survey_history",
        ),
        url,
    )
    entry.update(
        scope="direct",
        sha256=cc.CASITA_PHOTOS.get(key),
        photo_sha256="66aee07a7d85bd1ecf3bf656382989226a9c22a9733ebb3bf869797cb8e4dcb9",
        planning=[
            {
                "doc_sha256": "b3010d12a749aa2e68f2b8053bc70170d90f678f3cee6f74f4425fc801c535dd"
            }
        ],
    )
    decision = {"camera": cam, "grade": "B", "survey": "dated", "reason": "test view"}
    model = {"replaced": True, "builder": builder}
    args = [key, cam, decision, entry, primary, model, None, history]
    op.validate_city(*args)
    for index, value in [
        (0, "way/1351664650"),
        (1, "C0001"),
        (2, dict(decision, survey="original")),
        (3, dict(entry, scope="area")),
        (3, dict(entry, sha256=None, planning=[])),
        (4, dict(primary, coverage=0.9)),
        (5, dict(model, replaced=False)),
        (7, None),
        (7, dict(history, flights={})),
        (7, dict(history, original_max_delta_m=0.5)),
        (7, dict(history, ea2024=dict(history["ea2024"], building_returns=1))),
    ]:
        bad = args.copy()
        bad[index] = value
        with pytest.raises(ValueError):
            op.validate_city(*bad)
