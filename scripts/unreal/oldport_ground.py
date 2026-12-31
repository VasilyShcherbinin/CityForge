"""Block new freestanding fixtures only where the road grid is clear."""

import json
import sys
from pathlib import Path

from oldtown_ground import update

if __name__ == "__main__":
    p = Path("unreal/CityForge")
    west = "--west" in sys.argv
    base = "SurveyOldPort03" if west else "SurveyOldTown05"
    src = p / "Content/CityForge" / base / "ground.bin"
    out = p / "Saved" / ("OldWest" if west else "OldPort")
    (out / "ground.bin").write_bytes(
        update(
            src.read_bytes(), json.loads((out / "site.json").read_bytes())["obstacles"]
        )
    )
