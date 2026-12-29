"""Experimental transport only. No approved images or compiler integration yet."""

import os
import re
import selectors
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

from cityforge.contracts import BuildingSpec
from cityforge.contracts.base import BINARY_LIMIT, JSON_LIMIT

APPROVED_IMAGES: frozenset[str] = frozenset()
SOURCE_LIMIT = 256 * 1024
SOCKET = Path("/var/run/docker.sock")
CONTROLS = (
    "--pull=never",
    "--network=none",
    "--read-only",
    "--ipc=none",
    "--user=65532:65532",
    "--cap-drop=ALL",
    "--security-opt=no-new-privileges",
    "--memory=512m",
    "--memory-swap=512m",
    "--cpus=1",
    "--pids-limit=32",
    "--ulimit=cpu=10:10",
    "--ulimit=nofile=64:64",
    "--ulimit=core=0:0",
    "--log-driver=none",
    "--env=OPENBLAS_NUM_THREADS=1",
    "--entrypoint=/opt/app/.venv/bin/python",
)


class IsolationError(RuntimeError):
    pass


def _exchange(cmd, request, limit, seconds=20):
    """Bound both directions, including a guest that never drains stdin."""
    deadline = time.monotonic() + seconds
    result = bytearray()
    with (
        subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={},
        ) as proc,
        selectors.DefaultSelector() as sel,
    ):
        try:
            data = memoryview(request)
            sel.register(proc.stdout, selectors.EVENT_READ)
            if data:
                os.set_blocking(proc.stdin.fileno(), False)
                sel.register(proc.stdin, selectors.EVENT_WRITE)
            else:
                proc.stdin.close()
            while sel.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise IsolationError("worker deadline exceeded")
                for key, _ in sel.select(remaining):
                    if key.fileobj is proc.stdin:
                        try:
                            data = data[os.write(key.fd, data[:65536]) :]
                        except BlockingIOError:
                            continue
                        if not data:
                            sel.unregister(key.fd)
                            proc.stdin.close()
                    else:
                        chunk = os.read(key.fd, 65536)
                        if not chunk:
                            sel.unregister(key.fd)
                        result.extend(chunk)
                        if len(result) > limit:
                            raise IsolationError("worker output limit exceeded")
            if proc.wait(timeout=max(0, deadline - time.monotonic())):
                raise IsolationError("worker rejected or failed")
            return bytes(result)
        finally:
            if proc.poll() is None:
                proc.kill()


def _docker(image, request, limit):
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", image):
        raise IsolationError("expected full local image ID")
    docker = shutil.which("docker")
    if not docker or not SOCKET.is_socket():
        raise IsolationError("local Docker CLI and Unix socket required")
    name = "cityforge-" + uuid.uuid4().hex
    with tempfile.TemporaryDirectory() as config:
        # No user proxy settings, registry credentials, context or remote daemon.
        cli = [docker, "--config", config, "--host", "unix://" + str(SOCKET)]
        create = [
            *cli,
            "create",
            "-i",
            "--name",
            name,
            *CONTROLS,
            image,
            "-I",
            "-B",
            "-m",
            "cityforge.isolation.guest",
        ]
        opts = {
            "env": {},
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "timeout": 10,
        }
        try:
            subprocess.run(create, check=True, **opts)
            try:
                return _exchange([*cli, "start", "-ai", name], request, limit)
            finally:
                subprocess.run([*cli, "rm", "-f", name], check=True, **opts)
        except (OSError, subprocess.SubprocessError) as exc:
            raise IsolationError(f"runtime failure, check cleanup of {name}") from exc


def probe(image: str):
    """Operator diagnostic for a reviewed local image. Never sends source."""
    if _docker(image, b"", 32) != b"cityforge-preflight-v1":
        raise IsolationError("guest preflight failed")


def run_candidate(
    source: bytes, spec: BuildingSpec, *, image: str
) -> tuple[bytes, bytes]:
    """Return untrusted JSON and NPZ bytes. Both still need independent validation."""
    if image not in APPROVED_IMAGES:
        raise IsolationError("candidate execution disabled for this image")
    if not isinstance(source, bytes) or not 0 < len(source) <= SOURCE_LIMIT:
        raise IsolationError("source size or type")
    doc = spec.canonical()
    if not 0 < len(doc) <= JSON_LIMIT:
        raise IsolationError("spec size")
    frame = _docker(
        image, len(doc).to_bytes(4) + doc + source, 4 + JSON_LIMIT + BINARY_LIMIT
    )
    size = int.from_bytes(frame[:4])
    if not 0 < size <= JSON_LIMIT or not 0 < len(frame) - 4 - size <= BINARY_LIMIT:
        raise IsolationError("invalid worker frame")
    return frame[4 : 4 + size], frame[4 + size :]
