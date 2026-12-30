"""Paired Ocean Village material tests. Metres ENU. Camera fields match street.camera."""

import json
from pathlib import Path

ROOT = Path("runs/finish")


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    source = {
        c["name"]: c for c in json.loads(Path("runs/village/poses.json").read_bytes())
    }
    poses = []
    for name, view in [
        ("Canute", "CanuteShops"),
        ("Masonry", ([-163.3, 195.2, 4.83], [-164.3, 199.1, 5.3], 75)),
        ("Shops", "Ship"),
        ("HotelCorner", "Castle"),
        ("Court", "Endeavour"),
        ("Terrace", "BridgeTerrace"),
        ("Sashes", "CanuteCorner"),
        ("OceanWay", "Sapphire"),
        ("Admirals", "Admirals"),
        ("Tower", "TowersWest"),
        ("Harbour", "HotelDetail"),
        ("Channel", "ChannelEast"),
        ("Atlantic", "AtlanticRow"),
        ("Pacific", "PacificRow"),
        ("Doors", ([-37, -191.4, 5.82], [-31, -195, 6.9], 76)),
        ("Aerial", "OceanVillage"),
        ("Roofs", "HotelAbove"),
        ("Quay", "NorthQuay"),
        ("CanuteClose", ([-264, 174.65, 5.1], [-259, 180, 6.14], 70)),
        ("CanuteAngle", ([-262, 174.65, 5.1], [-259, 180, 6.14], 70)),
    ]:
        eye, target, fov = (
            [source[view][p] for p in ("eye", "target", "fov")]
            if isinstance(view, str)
            else view
        )
        poses.append(
            {
                "name": name,
                "eye": eye,
                "target": target,
                "fov": fov,
                "size": [1600, 1000],
            }
        )
    (ROOT / "poses.json").write_text(json.dumps(poses, indent=2))


if __name__ == "__main__":
    main()
