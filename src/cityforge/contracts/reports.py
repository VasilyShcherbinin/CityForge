"""Host requests, immutable stage results and release pointers."""

from pathlib import Path
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, model_validator

from .base import (
    Count,
    Digest,
    Document,
    Id,
    Nonnegative,
    Real,
    Record,
    Records,
    Severity,
    require,
    unique,
)


class CompileRequest(Record):
    fixture_id: Id
    run_root: Path
    attempt_id: Id


class Error(Record):
    code: Literal[
        "invalid_input",
        "trust",
        "execution",
        "geometry",
        "check_failed",
        "export",
        "reload",
        "renderer_missing",
        "render",
        "timeout",
        "conflict",
        "io",
    ]
    message: Annotated[str, Field(min_length=1)]


class CheckResult(Record):
    id: Id
    severity: Severity
    passed: bool
    measured: Real | int | bool | str | None
    expected: Real | int | bool | str | None
    message: str
    node_ids: Annotated[tuple[Id, ...], AfterValidator(unique)]

    @model_validator(mode="after")
    def measured_if_passed(self):
        require(
            not self.passed
            or (self.measured is not None and self.expected is not None),
            "missing measurement",
        )
        return self


class HashEntry(Record):
    id: Id
    digest: Digest


class Version(Record):
    id: Id
    version: Annotated[str, Field(min_length=1)]


class Metric(Record):
    id: Id
    value: int | Real


class Attempt(Document):
    attempt_id: Id


class BuildRecord(Attempt):
    fixture_id: Id
    policy_hash: Digest
    tools: Records[Version]
    inputs: Records[HashEntry]
    outputs: Records[HashEntry]

    @model_validator(mode="after")
    def complete(self):
        require(
            self.tools
            and {"spec", "facts", "cameras", "source"} <= {h.id for h in self.inputs}
            and {"compile", "model", "meshes", "asset", "manifest"}
            <= {h.id for h in self.outputs},
            "incomplete build",
        )
        return self


class Release(Attempt):
    record_hash: Digest
    verification_hash: Digest
    render_hash: Digest

    def bind(self, record, compile_report, verification, render):
        """Check the host record and stage links after validating individual artifacts."""
        inputs = {h.id: h.digest for h in record.inputs}
        outputs = {h.id: h.digest for h in record.outputs}
        require(
            self.attempt_id
            == record.attempt_id
            == compile_report.attempt_id
            == verification.attempt_id
            == render.attempt_id
            and compile_report.status == verification.status == render.status == "pass"
            and inputs["spec"] == compile_report.spec_hash
            and inputs["source"] == compile_report.source_hash
            and inputs["cameras"] == render.cameras_hash
            and outputs["asset"] == render.glb_hash
            and outputs["compile"] == compile_report.digest()
            and all(outputs.get(h.id) == h.digest for h in compile_report.outputs)
            and self.record_hash == verification.record_hash == record.digest()
            and self.verification_hash
            == render.verification_hash
            == verification.digest()
            and self.render_hash == render.digest(),
            "broken release chain",
        )


class Report(Attempt):
    stage: Literal[
        "input",
        "execute",
        "geometry",
        "verify",
        "export",
        "reload",
        "render",
        "publish",
    ]
    status: Literal["pass", "fail", "timeout"]
    checks: Records[CheckResult]
    inputs: Records[HashEntry]
    outputs: Records[HashEntry]
    tools: Records[Version]
    duration_ms: Nonnegative
    error: Error | None

    @model_validator(mode="after")
    def outcome(self):
        if self.status == "pass":
            require(
                self.error is None
                and self.inputs
                and self.tools
                and self.checks
                and all(c.passed or c.severity == "warning" for c in self.checks),
                "invalid success",
            )
        else:
            require(
                self.error
                and (self.status == "timeout") == (self.error.code == "timeout"),
                "invalid failure",
            )
        return self

    def exit_code(self):
        if self.error is None:
            return 0
        if self.error.code == "timeout":
            return 124
        return 2 if self.error.code in ("invalid_input", "conflict") else 1


class CompileReport(Report):
    source_hash: Digest | None
    spec_hash: Digest | None
    metrics: Records[Metric]

    @model_validator(mode="after")
    def complete(self):
        require(
            self.status != "pass"
            or (
                self.stage == "reload"
                and self.source_hash
                and self.spec_hash
                and self.metrics
                and self.outputs
            ),
            "incomplete compile",
        )
        return self


class VerifyReport(Report):
    record_hash: Digest | None
    metrics: Records[Metric]

    @model_validator(mode="after")
    def complete(self):
        require(
            self.status != "pass"
            or (self.stage == "verify" and self.record_hash and self.metrics),
            "incomplete verification",
        )
        return self


class View(Record):
    id: Id
    path: str
    digest: Digest
    resolution: tuple[Count, Count]

    @model_validator(mode="after")
    def relative(self):
        require(self.path == self.id + ".png", "invalid render path")
        return self


class RenderReport(Report):
    verification_hash: Digest | None
    glb_hash: Digest | None
    cameras_hash: Digest | None
    settings_hash: Digest | None
    views: Records[View]

    @model_validator(mode="after")
    def complete(self):
        if self.status == "pass":
            require(
                self.stage == "render"
                and self.verification_hash
                and self.glb_hash
                and self.cameras_hash
                and self.settings_hash
                and len(self.views) == 4
                and {v.id: v.digest for v in self.views}
                == {h.id: h.digest for h in self.outputs},
                "incomplete render",
            )
        return self

    def bind(self, verification, manifest, cameras, settings_hash):
        require(
            self.status == verification.status == "pass"
            and self.attempt_id == verification.attempt_id
            and self.verification_hash == verification.digest()
            and self.glb_hash == manifest.glb_hash
            and self.cameras_hash == cameras.digest()
            and cameras.spec_hash == manifest.spec_hash
            and self.settings_hash == settings_hash
            and [(v.id, v.resolution) for v in self.views]
            == [(c.id, c.resolution) for c in cameras.cameras],
            "render binding",
        )
