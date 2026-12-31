"""Block new freestanding fixtures only where the road grid is clear."""

import json
from pathlib import Path

from oldtown_ground import update

if __name__ == "__main__":
    p = Path("unreal/CityForge")
    src = p / "Content/CityForge/SurveyOldTown05/ground.bin"
    out = p / "Saved/OldPort"
    (out / "ground.bin").write_bytes(
        update(
            src.read_bytes(), json.loads((out / "site.json").read_bytes())["obstacles"]
        )
    )
