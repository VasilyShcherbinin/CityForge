"""Prepare the CC0 plane bark scan for Unreal using the project Python."""

import argparse
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "runs/grove/pbr"
OUTPUT = ROOT / "unreal/CityForge/Saved/Grove/Textures"
BASE = "https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/bark_platanus"
AGENT = "CityForge architectural study (https://github.com/VasilyShcherbinin/CityForge)"
# Original PNG hashes. See studies/city-centre/grove-textures.md.
PINS = {
    "diff": "c7abec9eafa6d9a0c2b99438346db9aff92310542e9b78ab5faf34028bbe98ae",
    "nor_dx": "dff50225d0d14aba0d8b976099d39a5c56e65f5f9d220acce75f0c64d81d923e",
    "rough": "dee106d8bf22c9af8a5473d3ec3b36f8846a3db12371520ccf7971a836464ddc",
}


def source(key: str, offline: bool) -> Path:
    path = CACHE / f"bark_platanus_{key}_2k.png"
    if path.is_file():
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() == PINS[key]:
                return path
    if offline:
        raise RuntimeError(f"Missing or corrupt {path}. Retry without --offline.")
    print(f"Fetching {path.name}", flush=True)
    req = Request(f"{BASE}/{path.name}", headers={"User-Agent": AGENT})
    with urlopen(req, timeout=90) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != PINS[key]:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")
    with NamedTemporaryFile(dir=CACHE, delete=False) as f:
        f.write(data)
    Path(f.name).replace(path)
    return path


def channel_map(key: str, offline: bool) -> Image.Image:
    with Image.open(source(key, offline), formats=["PNG"]) as img:
        if img.size != (2048, 2048):
            raise ValueError(f"Unexpected dimensions for {key}")
        if key == "rough":
            # Converting I;16 directly to RGB clips roughness to constant white.
            values = np.asarray(img)
            if values.dtype != np.uint16:
                raise ValueError(f"Unexpected roughness format {img.mode}")
            return Image.fromarray((values >> 8).astype(np.uint8))
        if img.mode != "RGB":
            raise ValueError(f"Unexpected {key} format {img.mode}")
        # Pillow's RGB loader already selects the high byte from each channel.
        return img.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline", action="store_true", help="Only use verified cache."
    )
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    color = channel_map("diff", args.offline)
    normal = channel_map("nor_dx", args.offline)
    rough = channel_map("rough", args.offline)
    packed = Image.merge("RGB", (normal.getchannel("R"), normal.getchannel("G"), rough))
    for role, image in (("Color", color), ("Packed", packed)):
        path = OUTPUT / f"T_G_Bark_{role}.png"
        image.info.clear()
        image.save(path, compress_level=4)
        means = [round(n, 2) for n in ImageStat.Stat(image).mean]
        print(f"{path.name}  {path.stat().st_size} bytes  mean RGB {means}")


if __name__ == "__main__":
    main()
