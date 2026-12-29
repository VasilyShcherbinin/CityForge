"""Allowlisted synthetic fixture host. No arbitrary source paths."""

import json
import subprocess
import sys
import time
from hashlib import sha256
from importlib.metadata import version

from cityforge.contracts import (
    BuildingSpec,
    BuildRecord,
    CameraSet,
    CompileReport,
    FixtureFacts,
    VerifyReport,
)
from cityforge.contracts.base import require
from cityforge.contracts.reports import Error, HashEntry, Version

from .artifacts import ROOT, certify, digest, export_glb, read_bundle, reload_glb, save
from .oracle import verify

__all__ = ["compile_building", "export_glb", "verify", "verify_run"]
FIXTURE = "reference_building"
APPROVED = {
    "building.py": "084db54c9fc18c8a7703f44d947e1bef06bb775b341adc4c61ee165053175c1c",
    "cameras.json": "bdfe1df0e9937ea830899e831a5302bd1793a48d157fccd2d3c59a18aa047e85",
    "facts.json": "aee8535acd887db836fa4364e2ddad7ae29108645fca88beeb7293b809944c05",
    "spec.json": "e35862eed11bda8f1a9b9077adf07ca5368b29db62f8e9eded5005353af4eebc",
}
POLICY = sha256(
    json.dumps([APPROVED, "reference-v1", "cycles_cpu_v1"], sort_keys=True).encode()
).hexdigest()
TOOLS = tuple(
    Version(id=k, version=version(k))
    for k in ("cityforge", "numpy", "shapely", "trimesh", "manifold3d", "scipy")
)


def hashes(**kw):
    return tuple(HashEntry(id=k, digest=v) for k, v in sorted(kw.items()))


def regular_tree(folder):
    require(folder.is_dir() and not folder.is_symlink(), "unsafe folder")
    for path in folder.rglob("*"):
        require(
            not path.is_symlink() and (path.is_file() or path.is_dir()),
            "unsafe artifact",
        )


def inputs(folder):
    regular_tree(folder)
    require(
        all(digest(folder / k) == h for k, h in APPROVED.items()),
        "unapproved fixture bytes",
    )
    spec = BuildingSpec.read(folder / "spec.json")
    facts = FixtureFacts.read(folder / "facts.json")
    cams = CameraSet.read(folder / "cameras.json")
    facts.bind(spec)
    cams.bind(spec, "cycles_cpu_v1")
    return (
        spec,
        facts,
        cams,
        hashes(
            spec=spec.digest(),
            facts=facts.digest(),
            cameras=cams.digest(),
            source=APPROVED["building.py"],
        ),
    )


def outputs(folder, bundle, manifest):
    return hashes(
        model=bundle.model.digest(),
        meshes=digest(folder / "meshes.npz"),
        asset=manifest.glb_hash,
        manifest=manifest.digest(),
        validator=digest(folder / "validator.json"),
    )


def outcome(attempt, stage, start, error=None):
    timeout = isinstance(error, subprocess.TimeoutExpired)
    code = {
        "input": "invalid_input",
        "geometry": "geometry",
        "execute": "execution",
        "verify": "check_failed",
        "export": "export",
        "reload": "reload",
        "render": "render",
        "publish": "io",
    }[stage]
    if timeout:
        code = "timeout"
    elif stage == "render" and isinstance(error, FileNotFoundError):
        code = "renderer_missing"
    return {
        "schema_version": "1.0",
        "attempt_id": attempt,
        "stage": stage,
        "status": "pass" if error is None else "timeout" if timeout else "fail",
        "duration_ms": (time.monotonic() - start) * 1000,
        "tools": TOOLS,
        "inputs": (),
        "outputs": (),
        "checks": (),
        "error": None
        if error is None
        else Error(code=code, message=str(error) or type(error).__name__),
    }


def run_reference(work, target):
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-m",
            "cityforge.compiler.worker",
            str(work.absolute()),
        ],
        cwd=work,
        input=(target / "building.py").read_bytes(),
        check=True,
        timeout=30,
    )


def compile_building(request):
    start = time.monotonic()
    stage = "input"
    attempt = request.attempt_id
    root = request.run_root / "attempts" / attempt
    work = root / ".build"
    try:
        require(request.fixture_id == FIXTURE, "unknown fixture")
        source = ROOT / "fixtures" / FIXTURE
        spec, facts, _, bindings = inputs(source)
        target = work / "inputs"
        target.mkdir(parents=True)
        for name in APPROVED:
            (target / name).write_bytes((source / name).read_bytes())
        inputs(target)
        stage = "execute"
        run_reference(work, target)
        stage = "geometry"
        bundle = read_bundle(work)
        stage = "verify"
        checked = certify(bundle, spec, facts)
        stage = "export"
        export_glb(checked, spec, work)
        stage = "reload"
        manifest, validator = reload_glb(work, bundle, spec)
        (work / "validator.json").write_text(json.dumps(validator, indent=2))
        out = outputs(work, bundle, manifest)
        data = outcome(attempt, stage, start)
        data.update(inputs=bindings, outputs=out, checks=checked.checks)
        report = CompileReport(
            **data,
            source_hash=APPROVED["building.py"],
            spec_hash=spec.digest(),
            metrics=checked.metrics,
        )
        save(work / "compile.json", report)
        record = BuildRecord(
            schema_version="1.0",
            attempt_id=attempt,
            fixture_id=FIXTURE,
            policy_hash=POLICY,
            tools=TOOLS,
            inputs=bindings,
            outputs=out + hashes(compile=report.digest()),
        )
        save(work / "record.json", record)
        stage = "publish"
        work.rename(root / "build")
        return report
    except Exception as e:  # noqa: BLE001 - translate stage errors into reports
        return CompileReport(
            **outcome(attempt, stage, start, e),
            source_hash=None,
            spec_hash=None,
            metrics=(),
        )


def verify_run(run_root, attempt_id):
    start = time.monotonic()
    stage = "verify"
    try:
        folder = run_root / "attempts" / attempt_id / "build"
        regular_tree(folder)
        spec, facts, _, bindings = inputs(folder / "inputs")
        record = BuildRecord.read(folder / "record.json")
        compiled = CompileReport.read(folder / "compile.json")
        require(
            record.attempt_id == compiled.attempt_id == attempt_id
            and record.policy_hash == POLICY
            and record.fixture_id == FIXTURE
            and record.inputs == compiled.inputs == bindings
            and compiled.status == "pass"
            and compiled.spec_hash == spec.digest()
            and compiled.source_hash == APPROVED["building.py"],
            "record mismatch",
        )
        bundle = read_bundle(folder)
        verified = certify(bundle, spec, facts)
        stage = "reload"
        manifest, _ = reload_glb(folder, bundle, spec)
        out = outputs(folder, bundle, manifest)
        require(
            out == compiled.outputs
            and record.outputs
            == tuple(
                sorted(out + hashes(compile=compiled.digest()), key=lambda h: h.id)
            )
            and compiled.metrics == verified.metrics
            and compiled.checks == verified.checks,
            "stale build",
        )
        data = outcome(attempt_id, "verify", start)
        data.update(inputs=hashes(record=record.digest()), checks=verified.checks)
        return VerifyReport(
            **data, record_hash=record.digest(), metrics=verified.metrics
        )
    except Exception as e:  # noqa: BLE001 - translate stage errors into reports
        return VerifyReport(
            **outcome(attempt_id, stage, start, e), record_hash=None, metrics=()
        )
