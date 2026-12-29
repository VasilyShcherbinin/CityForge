"""Pin the two 1 m EA ground tiles as centimetres above ODN, north row first."""

from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image

tiles = []
for name, east, width, expected in [
    (
        "centre-dtm.tif",
        440720,
        1520,
        "4e37b448b9cf776ba72e30802ef53ee19161efa4c3e6e0388b7ea2fc80c2d3b8",
    ),
    (
        "dtm.tif",
        442240,
        1920,
        "c18086f54fdeea9e8a9615316160b5056386b4fce5ec552c5129da03702e5a0d",
    ),
]:
    path = Path("runs") / name
    assert sha256(path.read_bytes()).hexdigest() == expected
    with Image.open(path) as image:
        assert image.size == (width, 2060)
        assert image.tag_v2[34735][-4:] == (3072, 0, 1, 27700)
        assert image.tag_v2[34264][:8] == (1, 0, 0, east, 0, -1, 0, 112440)
        z = np.asarray(image, dtype=float)
        assert np.isfinite(z).all() and z.min() > -100 and z.max() < 100
        tiles.append(np.rint(z * 100).astype("<i2"))

np.savez_compressed(Path(__file__).with_name("terrain.npz"), cm=np.hstack(tiles))
