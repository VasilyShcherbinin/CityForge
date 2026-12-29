"""Only run the exact reviewed program, in an isolated Python import environment."""

import sys
from hashlib import sha256
from pathlib import Path

from cityforge.contracts import BuildingSpec
from cityforge.contracts.base import require

from . import APPROVED
from .artifacts import write_bundle


def main():
    folder = Path(sys.argv[1])
    source = sys.stdin.buffer.read()
    spec = (folder / "inputs/spec.json").read_bytes()
    require(
        sha256(source).hexdigest() == APPROVED["building.py"]
        and sha256(spec).hexdigest() == APPROVED["spec.json"],
        "unapproved input",
    )
    scope = {"__name__": "reference_building"}
    exec(compile(source, "<approved fixture>", "exec"), scope)  # noqa: S102 - pinned bytes only
    write_bundle(folder, scope["build_building"](BuildingSpec.parse(spec)))


if __name__ == "__main__":
    main()
