"""Export separate authored low planting meshes with unchanged FBX axes."""

from pathlib import Path

from realm_export import export_assets
from tide_plants import assets

if __name__ == "__main__":
    export_assets(assets(), Path("unreal/CityForge/Saved/Tide").resolve(), wind=True)
