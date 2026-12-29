import sys
from pathlib import Path

import pytest

from cityforge import isolation as iso
from cityforge.isolation import IsolationError, guest

IMAGE = "sha256:" + "a" * 64


def test_no_approved_images(monkeypatch):
    monkeypatch.setattr(iso, "_docker", lambda *_: pytest.fail("launched"))
    assert not iso.APPROVED_IMAGES
    with pytest.raises(IsolationError, match="disabled"):
        iso.run_candidate(b"", None, image=IMAGE)


def test_no_fallback(monkeypatch):
    monkeypatch.setattr(iso.shutil, "which", lambda _: None)
    with pytest.raises(IsolationError, match="local Docker"):
        iso.probe(IMAGE)
    with pytest.raises(IsolationError, match="full local"):
        iso.probe("latest")
    with pytest.raises(ValueError, match="namespace"):
        guest.preflight()


def test_probe_checks_response(monkeypatch):
    monkeypatch.setattr(iso, "_docker", lambda *_: b"")
    with pytest.raises(IsolationError, match="preflight"):
        iso.probe(IMAGE)


def test_cleanup_after_timeout(monkeypatch):
    calls = []
    monkeypatch.setattr(iso.shutil, "which", lambda _: "/bin/docker")
    monkeypatch.setattr(Path, "is_socket", lambda _: True)

    def record(cmd, **kwargs):
        assert kwargs["env"] == {} and kwargs["check"]
        calls.append(cmd)

    def timeout(cmd, request, limit):
        assert request == b"" and limit == 32
        calls.append(cmd)
        raise IsolationError("deadline exceeded")

    monkeypatch.setattr(iso.subprocess, "run", record)
    monkeypatch.setattr(iso, "_exchange", timeout)
    with pytest.raises(IsolationError, match="deadline"):
        iso.probe(IMAGE)
    create, start, remove = calls
    name = create[create.index("--name") + 1]
    assert start[-3:] == ["start", "-ai", name]
    assert remove[-3:] == ["rm", "-f", name]
    assert {
        "--network=none",
        "--read-only",
        "--pull=never",
        "--cap-drop=ALL",
        "--pids-limit=32",
        "--memory=512m",
    } <= set(create)


def test_bounded_transport():
    python = [sys.executable, "-I", "-c"]
    payload = b"a" * 200000
    echo = [*python, "import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())"]
    assert iso._exchange(echo, payload, len(payload)) == payload
    with pytest.raises(IsolationError, match="output limit"):
        iso._exchange(echo, payload, len(payload) - 1)
    with pytest.raises(IsolationError, match="deadline"):
        iso._exchange([*python, "import time; time.sleep(5)"], payload, 10, seconds=0.1)
    with pytest.raises(IsolationError, match="failed"):
        iso._exchange([*python, "raise SystemExit(9)"], b"", 10)


def test_untrusted_frame(monkeypatch):
    spec = iso.BuildingSpec.read(
        Path(__file__).resolve().parents[2] / "fixtures/reference_building/spec.json"
    )
    monkeypatch.setattr(iso, "APPROVED_IMAGES", {IMAGE})

    def frame(image, request, limit):
        assert request[4:] == spec.canonical() + b"source"
        return (2).to_bytes(4) + b"{}opaque"

    monkeypatch.setattr(iso, "_docker", frame)
    assert iso.run_candidate(b"source", spec, image=IMAGE) == (b"{}", b"opaque")
    monkeypatch.setattr(iso, "_docker", lambda *_: b"\0\0\0\x05{}")
    with pytest.raises(IsolationError, match="invalid worker frame"):
        iso.run_candidate(b"source", spec, image=IMAGE)
