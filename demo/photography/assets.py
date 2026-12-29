"""Check the local Poly Haven cache. Downloads require an explicit --fetch."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent


def verify(fetch=False):
    assets = json.loads((HERE / "assets.json").read_text())
    count = 0
    for asset in assets.values():
        for name, info in asset["maps"].items():
            if Path(name).name != name or not info["url"].startswith(
                "https://dl.polyhaven.org/file/ph-assets/"
            ):
                raise ValueError("unexpected asset")
            dest = (
                HERE.parents[1]
                / "runs"
                / ("skies" if name.endswith(".hdr") else "pbr")
                / name
            )
            if not dest.exists() and fetch:
                with urlopen(info["url"], timeout=60) as response:
                    data = response.read(16 * 1024**2)
                if hashlib.sha256(data).hexdigest() != info["sha256"]:
                    raise ValueError("download mismatch: " + name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as output:
                    output.write(data)
            if hashlib.sha256(dest.read_bytes()).hexdigest() != info["sha256"]:
                raise ValueError("local mismatch: " + name)
            count += 1
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    print(verify(parser.parse_args().fetch), "assets verified")
