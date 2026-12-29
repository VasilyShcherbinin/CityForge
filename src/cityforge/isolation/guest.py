"""Entrypoint inside the reviewed Linux image only."""

import io
import os
import resource
import socket
import sys
from pathlib import Path

from cityforge.contracts import BuildingSpec
from cityforge.contracts.base import JSON_LIMIT, require

from . import SOURCE_LIMIT


def preflight():
    require(sys.platform == "linux" and os.getpid() == 1, "Linux PID namespace")
    require(os.getuid() == os.getgid() == 65532, "user")
    require(os.statvfs("/").f_flag & os.ST_RDONLY, "rootfs")
    require({name for _, name in socket.if_nameindex()} == {"lo"}, "network")
    status = dict(
        row.split(":", 1) for row in Path("/proc/self/status").read_text().splitlines()
    )
    require(
        int(status["NoNewPrivs"]) == 1 and int(status["Seccomp"]) == 2,
        "security profile",
    )
    for field in ("CapEff", "CapPrm", "CapBnd", "CapAmb"):
        require(int(status[field], 16) == 0, "capabilities")
    cg = Path("/sys/fs/cgroup")
    for file, maximum in (
        ("memory.max", 512 << 20),
        ("memory.swap.max", 0),
        ("pids.max", 32),
    ):
        require(0 <= int((cg / file).read_text()) <= maximum, file)
    quota, period = map(int, (cg / "cpu.max").read_text().split())
    require(0 < quota <= period, "cpu quota")
    for key, maximum in (
        (resource.RLIMIT_CPU, 10),
        (resource.RLIMIT_NOFILE, 64),
        (resource.RLIMIT_CORE, 0),
    ):
        require(0 <= resource.getrlimit(key)[1] <= maximum, "rlimit")


def main():
    preflight()
    os.environ.clear()
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    stream = sys.stdin.buffer
    header = stream.read(4)
    if not header:
        sys.stdout.buffer.write(b"cityforge-preflight-v1")
        return
    import numpy as np

    size = int.from_bytes(header)
    require(len(header) == 4 and 0 < size <= JSON_LIMIT, "header")
    spec = BuildingSpec.parse(stream.read(size))
    source = stream.read(SOURCE_LIMIT + 1)
    require(0 < len(source) <= SOURCE_LIMIT, "source")
    scope = {"__name__": "candidate"}
    exec(compile(source, "<candidate>", "exec"), scope)  # noqa: S102
    bundle = scope["build_building"](spec)
    model = bundle.model.canonical()
    archive = io.BytesIO()
    np.savez(
        archive,
        **{
            k + "_" + key: getattr(a, key)
            for k, a in bundle.arrays
            for key in ("vertices", "faces")
        },
    )
    sys.stdout.buffer.write(len(model).to_bytes(4) + model + archive.getvalue())


if __name__ == "__main__":
    main()
