"""Real offline worker, GLB validator, Blender and CLI."""

import json
import subprocess
from pathlib import Path
from shutil import copytree

import numpy as np
import pytest
from PIL import Image

from cityforge import renderer, runtime
from cityforge.cli import main
from cityforge.compiler import FIXTURE
from cityforge.contracts import AssetManifest, CameraSet, Release, VerifyReport


def attempt(run):
    return (
        run / "attempts" / json.loads((run / "current.json").read_bytes())["attempt_id"]
    )


@pytest.fixture(scope="module")
def complete(tmp_path_factory):
    runs = []
    for name in ("first", "second"):
        run = tmp_path_factory.mktemp(name)
        for args in [
            ["build", "--fixture", FIXTURE, "--out"],
            ["verify", "--run"],
            ["render", "--run"],
        ]:
            assert main([*args, str(run)]) == 0
        runs.append(run)
    return runs


def test_repeat(complete):
    first, second = complete
    a, b = map(attempt, complete)
    for name in ["model.json", "manifest.json", "asset.glb", "meshes.npz"]:
        assert (a / "build" / name).read_bytes() == (b / "build" / name).read_bytes()
    for name in ("south", "southwest", "southeast", "overhead"):
        x, y = (
            np.asarray(Image.open(p / "render" / (name + ".png")), dtype=float)
            for p in (a, b)
        )
        assert np.abs(x - y).mean() <= 1
    for root in (first, second):
        pointer = Release.read(root / "last_valid.json")
        assert pointer.attempt_id == attempt(root).name
        assert main(["render", "--run", str(root)]) == 0
        assert Release.read(root / "last_valid.json") == pointer
        metrics = {
            m.id: m.value
            for m in VerifyReport.read(attempt(root) / "verify/verify.json").metrics
        }
        assert metrics["volume"] == pytest.approx(101.49)
        assert metrics["footprint_iou"] == 1 and metrics["solids"] == 13


@pytest.mark.parametrize(
    "file",
    [
        "build/inputs/building.py",
        "build/inputs/spec.json",
        "build/inputs/facts.json",
        "build/inputs/cameras.json",
        "build/meshes.npz",
        "build/asset.glb",
        "build/manifest.json",
        "build/compile.json",
        "verify/verify.json",
        "render/southwest.png",
        "render/render.json",
    ],
)
def test_tamper(complete, tmp_path, file):
    root = copytree(complete[0], tmp_path / "run")
    pointer = (root / "last_valid.json").read_bytes()
    (attempt(root) / file).write_bytes(b"bad")
    assert main(["render", "--run", str(root)]) != 0
    assert (root / "last_valid.json").read_bytes() == pointer


def test_no_worker_on_verify(complete, monkeypatch):
    original = subprocess.run

    def observe(argv, **kwargs):
        assert argv[0] == "node"
        return original(argv, **kwargs)

    monkeypatch.setattr(subprocess, "run", observe)
    assert main(["verify", "--run", str(complete[0])]) == 0


def test_failures_preserve_release(complete, tmp_path, monkeypatch):
    run = copytree(complete[0], tmp_path / "run")
    pointer = (run / "last_valid.json").read_bytes()
    with runtime.exclusive(run):
        assert main(["verify", "--run", str(run)]) == 2
    assert main(["build", "--fixture", "other", "--out", str(run)]) == 2
    assert main(["build", "--fixture", FIXTURE, "--out", str(run)]) == 0
    assert main(["verify", "--run", str(run)]) == 0
    root = attempt(run)
    build = root / "build"
    prior = VerifyReport.read(root / "verify/verify.json")
    manifest = AssetManifest.read(build / "manifest.json")
    cams = CameraSet.read(build / "inputs/cameras.json")

    def missing_view(argv, **kwargs):
        for c in cams.cameras[:3]:
            filename = c.id + ".png"
            (Path(argv[-1]) / filename).write_bytes(
                (attempt(complete[0]) / "render" / filename).read_bytes()
            )

    def missing(*args, **kwargs):
        raise FileNotFoundError("blender")

    def deadline(*args, **kwargs):
        raise subprocess.TimeoutExpired("blender", 120)

    for i, (fn, code) in enumerate(
        [(missing, "renderer_missing"), (deadline, "timeout"), (missing_view, "render")]
    ):
        with monkeypatch.context() as scope:
            scope.setattr(subprocess, "run", fn)
            r = renderer.render(build, manifest, cams, prior, tmp_path / f"fail{i}")
        assert r.error.code == code
        assert r.exit_code() == (124 if code == "timeout" else 1)
        with monkeypatch.context() as scope:
            scope.setattr(runtime, "render", lambda *a, report=r: report)
            assert main(["render", "--run", str(run)]) == r.exit_code()
        assert (run / "last_valid.json").read_bytes() == pointer
        assert not (root / "render").exists()
    orig = Path.replace

    def crash(path, target):
        if target.name == "last_valid.json":
            raise OSError("interrupted")
        return orig(path, target)

    monkeypatch.setattr(Path, "replace", crash)
    assert main(["render", "--run", str(run)]) == 1
    assert (run / "last_valid.json").read_bytes() == pointer


def test_symlink(complete, tmp_path):
    run = copytree(complete[0], tmp_path / "run")
    (run / "external").symlink_to(complete[0])
    assert main(["verify", "--run", str(run)]) == 2


@pytest.mark.parametrize("damage", ["flip", "blank", "clip"])
def test_bad_images(complete, damage, tmp_path):
    from PIL import Image, ImageOps

    folder = attempt(complete[0])
    cameras = CameraSet.read(folder / "build/inputs/cameras.json")
    for cam in cameras.cameras:
        image = Image.open(folder / "render" / (cam.id + ".png"))
        if damage == "flip":
            image = ImageOps.mirror(image)
        if damage == "blank":
            image = Image.new("RGB", image.size)
        if damage == "clip":
            image = image.crop((180, 180, 844, 588)).resize(image.size)
        image.save(tmp_path / "test.png")
        with pytest.raises(ValueError):
            renderer.inspect_image(tmp_path / "test.png", cam)
