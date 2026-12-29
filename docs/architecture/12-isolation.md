# Candidate isolation experiment

**Decision — keep candidate execution disabled.** On this macOS host the Docker CLI and `/var/run/docker.sock` are absent. No Linux image was built, no Linux controls were demonstrated and no candidate ran. The reference worker accepts only its pinned fixture. The scene compiler adds two trusted built-in studies. Local tests cover host transport and denial behavior. They cannot establish containment.

## Reproduce the checks

From the repository root, run `.venv/bin/pytest -q tests/isolation` and `.venv/bin/python -m cityforge.isolation`. The diagnostic exits nonzero without an explicit image. The empty image allowlist is intentional. Passing the diagnostic never adds an image to it.

For a future trial on a dedicated Linux VM with cgroup v2 and a local Docker Engine, choose reviewed, digest-pinned base images for CPython 3.12 slim and uv 0.11.29. Inspect the Dockerfile-specific context exclusions and base image environment, volumes and entrypoint first. Use a clean checkout without credentials. Build-time dependency downloads require network access. Runtime pulls are disabled.

```sh
docker build -f src/cityforge/isolation/Dockerfile \
  --build-arg PYTHON_IMAGE="${PYTHON_IMAGE:?set reviewed Python digest}" \
  --build-arg UV_IMAGE="${UV_IMAGE:?set reviewed uv digest}" \
  --iidfile /tmp/cityforge-reviewed.iid .
.venv/bin/python -m cityforge.isolation --image "$(cat /tmp/cityforge-reviewed.iid)"
```

Only an operator may select the local image and runtime. A full image ID pins content, it does not establish provenance. The diagnostic runs image code with an empty input. It checks for the reviewed guest's response and never sends source. No Docker daemon, socket, config or host path is mounted inside the guest.

## Proposed boundary

The experimental `cityforge.isolation.run_candidate(source, spec, image=...)` requires a separately approved image. No CLI route feeds it source. A fresh container receives a 4-byte big-endian length, canonical spec JSON and at most 256 KiB of Python on stdin. Before reading any source the guest checks PID 1, UID/GID, read-only root, loopback-only interfaces, dropped capabilities, seccomp filter mode, no-new-privileges, cgroup limits and hard resource limits. Missing controls abort execution. No writable project folder, agent workspace, verification facts or credentials are supplied.

The starting budget is one CPU, 10 CPU seconds per process, 512 MiB RAM, zero swap, 32 tasks, 64 open files and 20 seconds for attached execution. Creation and removal have separate 10-second limits. The parent bounds stdout while writing stdin, discards stderr and requests forced removal after attachment even on failure. A runtime error names the container for operator inspection. Daemon failure, interruption during creation and host termination can leave resources behind. An independent cleanup policy is required before rollout.

The output is a 4-byte JSON length, at most 4 MiB of model JSON and at most 64 MiB of NPZ. Treat every byte as hostile. The guest can forge the entire response. Nothing is unpacked, trusted, rendered, cached or published by this transport.

## Evidence required before enabling any image

1. Record the VM, kernel, daemon, seccomp policy, image digests and build inputs. Inspect actual container mounts, capabilities, user and namespaces from outside. Confirm missing controllers, relaxed settings and unexpected mounts fail closed. Verify filesystem and network denial with independent probes including a host sentinel and outbound connections.
2. Demonstrate memory, CPU, process, wall-clock and output limits with reviewed test programs in a disposable VM. Confirm no running descendants, containers, files or logs remain after failure, cancellation or daemon restart. Test per-host concurrency limits and the cleanup policy.
3. Round-trip the reviewed fixture, compare with independently verified geometry and measure peak resources. Add host source checks, strict archive and semantic validation, corrupted-response tests and immutable policy/runtime binding before integrating with the compiler. Keep candidate tests outside the trust boundary.
4. Require a separate review of the recorded evidence and image approval change. Revalidate after runtime, image or policy changes.

Docker references cover [runtime flags](https://docs.docker.com/reference/cli/docker/container/run/), [resource limits](https://docs.docker.com/engine/containers/resource_constraints/), [network isolation](https://docs.docker.com/engine/network/drivers/none/) and [seccomp](https://docs.docker.com/engine/security/seccomp/).
