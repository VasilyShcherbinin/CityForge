"""Build CityForge benchmark PBR textures with the project Python, outside UE."""

import argparse
import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen
from zipfile import ZipFile

from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "runs/benchmark/pbr"
OUTPUT = ROOT / "unreal/CityForge/Saved/Benchmark/Textures"
HAVEN = "https://dl.polyhaven.org/file/ph-assets/Textures/png/2k"
AGENT = "CityForge architectural study (https://github.com/VasilyShcherbinin/CityForge)"

# SHA-256 of the original downloads. See studies/city-centre/benchmark-textures.md.
BRICK = {
    "diff": "54e62f9829d3fb2645541bb88ed8de4a73682e7ef6cfa75ef6a07504142ff43f",
    "nor_dx": "ca7a60bafa8878ff8adee0649cd38dd9872ff203752cc33e66df49195080c72b",
    "rough": "361f20b1a7037cac1964c80d1b08869d9f977fdab883811b34e205bc4dad0f57",
}
PAVING = {
    "diff": "5f3b4da237d02b74c72176eb1f86591a752e8ab4ef24cc430fe93ee85c8cee65",
    "nor_dx": "a63766e8e3c1872bca4c815a22707c6dab3f2545819e4ff9d97ad266a827cab5",
    "rough": "84a5ac02feb2e4356e2fe7a4ffe888b514b8437e97e6001c789aa7a3ea8f9566",
}
STONE = "a70ac95db354e82cb4fc26f2bfc9403fdcc323b30115d7db7369cdbd150fbf40"


def source(url: str, digest: str, offline: bool) -> Path:
    """Never use unverified files, even on a cache hit."""
    path = CACHE / url.split("/")[-1].removeprefix("get?file=")
    if path.is_file():
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() == digest:
                return path
    if offline:
        raise RuntimeError(f"Missing or invalid {path}. Run again without --offline.")
    print(f"Fetching {path.name}", flush=True)
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=90) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(
            f"Unexpected SHA-256 for {url}. Check the source before replacing pins."
        )
    with NamedTemporaryFile(dir=CACHE, delete=False) as handle:
        handle.write(data)
    Path(handle.name).replace(path)
    return path


def rgb(path: Path | BytesIO) -> Image.Image:
    with Image.open(path, formats=["PNG"]) as image:
        if image.size != (2048, 2048) or image.mode not in {"RGB", "RGBA", "L"}:
            raise ValueError(f"Unexpected PNG {image.mode} {image.size}")
        # Pillow reads the high byte of RGB16. The only greyscale input is 8-bit.
        return image.convert("RGB")


def polyhaven(asset: str, pins: dict[str, str], offline: bool):
    maps = {
        key: rgb(source(f"{HAVEN}/{asset}/{asset}_{key}_2k.png", pin, offline))
        for key, pin in pins.items()
    }
    return maps["diff"], maps["nor_dx"], maps["rough"]


def limestone(offline: bool):
    name = "Tiles143_2K-PNG"
    path = source(f"https://ambientcg.com/get?file={name}.zip", STONE, offline)
    with ZipFile(path) as archive:
        return tuple(
            rgb(BytesIO(archive.read(f"{name}_{channel}.png")))
            for channel in ("Color", "NormalDX", "Roughness")
        )


def write_pair(name: str, color: Image.Image, normal: Image.Image, rough: Image.Image):
    packed = Image.merge(
        "RGB", (normal.getchannel("R"), normal.getchannel("G"), rough.getchannel("R"))
    )
    for role, image in (("Color", color), ("Packed", packed)):
        path = OUTPUT / f"T_B_{name}_{role}.png"
        image.info.clear()
        image.save(path, compress_level=4)
        means = [round(n, 2) for n in ImageStat.Stat(image).mean]
        print(f"{path.name}  {path.stat().st_size} bytes  mean RGB {means}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline", action="store_true", help="Use only verified cached files."
    )
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_pair("Brick", *polyhaven("brick_wall_006", BRICK, args.offline))
    write_pair("Stone", *limestone(args.offline))
    write_pair("Paving", *polyhaven("concrete_pavement", PAVING, args.offline))


if __name__ == "__main__":
    main()
