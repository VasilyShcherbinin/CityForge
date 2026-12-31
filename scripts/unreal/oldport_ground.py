"""Block new freestanding fixtures only where the road grid is clear."""

import json
import sys
from pathlib import Path

from oldtown_ground import update

if __name__ == "__main__":
    p = Path("unreal/CityForge")
    west = "--oldwest" in sys.argv or "--west" in sys.argv
    match_study = "--oldmatch" in sys.argv
    core = "--oldcore" in sys.argv
    base = (
        "SurveyOldCore03"
        if match_study
        else "SurveyOldWest03"
        if core
        else "SurveyOldPort03"
        if west
        else "SurveyOldTown05"
    )
    src = p / "Content/CityForge" / base / "ground.bin"
    out = (
        p
        / "Saved"
        / (
            "OldMatch"
            if match_study
            else "OldCore"
            if core
            else "OldWest"
            if west
            else "OldPort"
        )
    )
    if "--citypass" in sys.argv:
        src = p / "Content/CityForge/SurveyOldMatch06/ground.bin"
        out = p / "Saved/CityPass"
    (out / "ground.bin").write_bytes(
        update(
            src.read_bytes(), json.loads((out / "site.json").read_bytes())["obstacles"]
        )
    )
