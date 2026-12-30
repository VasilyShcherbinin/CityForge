"""Populate the local photo cache. Keep third-party photos outside the repository."""

import hashlib
import json
from pathlib import Path

from photo_pose import photograph, verify

STUDY = Path("studies/ocean-village")


def main():
    quay = Path("runs/quay")
    quay.mkdir(exist_ok=True, parents=True)
    for group in ["harbour", "pilgrim"]:
        for ref in json.loads((STUDY / f"{group}-poses.json").read_bytes())[
            "references"
        ]:
            verify(ref, quay, True)
    sources = json.loads((STUDY / "photo-extras.json").read_bytes())
    for rec in sources.values():
        p = Path(rec["path"])
        if not p.resolve().is_relative_to(Path("runs").resolve()) or not rec[
            "image"
        ].startswith("https://"):
            raise ValueError(p)
        body = p.read_bytes() if p.is_file() else photograph(rec["image"])
        if hashlib.sha256(body).hexdigest() != rec["sha256"]:
            raise ValueError(f"Changed reference {p}")
        if not p.exists():
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(body)
    print(len(sources), "supplementary references verified")


if __name__ == "__main__":
    main()
