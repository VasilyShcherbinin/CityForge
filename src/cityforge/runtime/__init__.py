"""Single-writer attempts. Each directory and pointer is committed by rename."""

import os
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

from cityforge.compiler import (
    FIXTURE,
    compile_building,
    digest,
    inputs,
    regular_tree,
    save,
    verify_run,
)
from cityforge.contracts import (
    AssetManifest,
    Attempt,
    BuildRecord,
    CompileReport,
    CompileRequest,
    Release,
    RenderReport,
    VerifyReport,
)
from cityforge.contracts.base import require
from cityforge.renderer import SCRIPT, render, views


def atomic(path, doc):
    tmp = path.with_name("." + uuid4().hex)
    save(tmp, doc)
    tmp.replace(path)


@contextmanager
def exclusive(run):
    require(not any(p.is_symlink() for p in (run, *run.parents)), "symlink run")
    run.mkdir(parents=True, exist_ok=True)
    require(not (run / ".lock").is_symlink(), "unsafe lock")
    with (run / ".lock").open("a") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        regular_tree(run)
        yield


def accept(run, report):
    if report.status != "pass":
        atomic(run / ("failure_" + uuid4().hex + ".json"), report)
        raise StageFailure(report)


class StageFailure(Exception):
    def __init__(self, report):
        self.code = report.exit_code()
        super().__init__(report.error.message)


def execute(command, root, fixture=None):
    run = Path(root).absolute()
    with exclusive(run):
        current = run / "current.json"
        if command == "build":
            require(fixture == FIXTURE, "unknown fixture")
            if current.exists():
                old = run / "attempts" / Attempt.read(current).attempt_id
                require(
                    (old / "render").exists()
                    and BuildRecord.read(old / "build/record.json").fixture_id
                    == fixture,
                    "unfinished or incompatible run",
                )
            attempt = Attempt(schema_version="1.0", attempt_id=uuid4().hex)
            report = compile_building(
                CompileRequest(
                    run_root=run, attempt_id=attempt.attempt_id, fixture_id=fixture
                )
            )
            accept(run, report)
            atomic(current, attempt)
            return report
        attempt = Attempt.read(current)
        aid = attempt.attempt_id
        root = run / "attempts" / aid
        build = root / "build"
        verified = verify_run(run, aid)
        accept(run, verified)
        dest = root / "verify"
        if not dest.exists():
            require(command == "verify", "verify before rendering")
            tmp = root / ".verify"
            tmp.mkdir()
            save(tmp / "verify.json", verified)
            tmp.rename(dest)
        prior = VerifyReport.read(dest / "verify.json")
        require(
            prior == verified.model_copy(update={"duration_ms": prior.duration_ms}),
            "stale verification",
        )
        if command == "verify":
            return prior
        require(command == "render", "unknown command")
        cameras = inputs(build / "inputs")[2]
        manifest = AssetManifest.read(build / "manifest.json")
        dest = root / "render"
        if not dest.exists():
            tmp = root / (".render_" + uuid4().hex)
            result = render(build, manifest, cameras, prior, tmp)
            accept(run, result)
            result.bind(prior, manifest, cameras, digest(SCRIPT))
            save(tmp / "render.json", result)
            tmp.rename(dest)
        result = RenderReport.read(dest / "render.json")
        result.bind(prior, manifest, cameras, digest(SCRIPT))
        require(views(dest, cameras) == (result.checks, result.views), "stale images")
        record = BuildRecord.read(build / "record.json")
        release = Release(
            schema_version="1.0",
            attempt_id=aid,
            record_hash=record.digest(),
            verification_hash=prior.digest(),
            render_hash=result.digest(),
        )
        release.bind(record, CompileReport.read(build / "compile.json"), prior, result)
        latest = verify_run(run, aid)
        accept(run, latest)
        require(latest.record_hash == release.record_hash, "changed during render")
        atomic(run / "last_valid.json", release)
        return result
