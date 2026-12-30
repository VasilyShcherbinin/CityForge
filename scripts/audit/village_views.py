"""Street and oblique cameras for the full Ocean Village study, coordinates in survey ENU."""

import json
from pathlib import Path

OUT = Path("runs/village")
STREET = [
    ("Bank", [-432, 177, 5.3], [-430, 160, 6], 54),
    ("Terminus", [-426.5, 347, 4.2], [-412, 339, 6.9], 74),
    ("CanuteShops", [-269, 166.8, 5.05], [-260, 183, 9.2], 94),
    ("CanuteWest", [-286, 165.2, 5.3], [-298, 184, 10.3], 88),
    ("CanuteCorner", [-194, 180, 5.14], [-187, 158, 7], 76),
    ("CanuteEast", [-165, 186, 5], [-167, 208, 8], 76),
    ("CanutePlot", [-94, 232, 5.3], [-109, 252, 7], 90),
    ("CanuteCourt", [-81, 263, 5.25], [-47, 233, 11], 76),
    ("CanuteSquare", [-22, 274, 5], [-41, 304, 10], 75),
    ("BridgeTerrace", [-32, 365, 15], [-31, 338, 8], 88),
    ("Albert", [-108, 300, 6], [-77, 288, 7], 72),
    ("AlbertRise", [-156, 269, 6.35], [-137, 242, 15], 91),
    ("AlbertSouth", [-153, 253, 30], [-124, 259, 11], 78),
    ("RoyalCrescent", [-211, 174, 5.2], [-184, 197, 12], 82),
    ("CentralBridge", [-187, 370, 19], [-149, 407, 8], 83),
    ("Saltmarsh", [-216, 325, 21], [-152, 332, 7], 82),
    ("Orchard", [-352, 255, 17], [-345, 279, 8], 95),
    ("Neptune", [-350, 163, 26], [-317, 127, 12], 67),
    ("CaptainsFlats", [-323, 364, 5], [-316, 384, 8], 76),
    ("Alcantara", [-6, 264, 5.6], [22, 279, 9.6], 74),
    ("Andes", [255, 214, 6.3], [216, 240, 11], 71),
    ("BridgeTrade", [77, 364, 6], [70, 342, 6.4], 84),
    ("AlbertYard", [-95, 271, 18], [-125, 260, 7], 76),
    ("MarinaMarket", [-189, 111, 5.8], [-165, 135, 9.2], 69),
    ("TasmanFlats", [-163, -137, 6.2], [-136, -149, 9], 71),
    ("QuaySheds", [-238, -366, 58], [-198, -352, 6], 80),
    ("AlcantaraRow", [62, 317, 5.65], [79, 304, 9.1], 75),
    ("AndesRow", [139, 222, 6.2], [160, 233, 9.6], 76),
    ("Captains", [-317, 319, 4.7], [-300, 334, 7.1], 74),
    ("AtlanticRow", [-38, -189, 5.9], [-29, -194, 8], 82),
    ("PacificRow", [83, -140, 6.1], [73, -130, 8.6], 78),
    ("Quayside", [80, -170, 6.05], [90, -185, 8.7], 73),
    ("Atlantic", [-25, -232, 55], [-24, -202, 9], 76),
    ("Pacific", [138, -290, 31], [60, -201, 9], 69),
    ("ChannelEast", [79, 9, 10], [153, 42, 10], 80),
    ("ChannelWest", [-35, 78, 10], [2, 182, 15], 82),
    ("Sapphire", [-275, -237, 27], [-203, -158, 15], 68),
    ("OfficePark", [-360, 66, 29], [-286, -23, 11], 76),
    ("CanuteNorth", [-294, 154, 28], [-255, 223, 13], 92),
    ("Admirals", [-74, 40, 7], [-142, 97, 20], 76),
    ("Waterfront", [80, -20, 48], [-135, 94, 28], 66),
    ("FloatingBridge", [188, 353, 18], [138, 323, 8], 78),
    ("EuropeanWay", [-329, -200, 13], [-285, -221, 7], 77),
    ("OceanWay", [-365, 28, 44], [-326, 89, 8], 72),
    ("NorthQuay", [-125, 40, 7], [-137, 85, 7], 71),
    ("AtlanticMansions", [-139, 286, 6], [-126, 271, 10], 80),
    ("CanuteTrade", [-139, 194, 13], [-130, 222, 7], 90),
    ("GoodsShed", [-245, 224, 24], [-255, 271, 10], 74),
    ("QuayFlats", [58, 173, 5.9], [70.5, 187, 11.2], 92),
    ("Consulate", [-10, 274, 15], [-36, 306, 9], 79),
    ("Castle", [-219, 160, 5.1], [-229, 181, 10], 68),
    ("Marsh", [4, 303, 7.7], [-10, 325, 10.3], 57),
    ("Ship", [-272, 163, 5.2], [-275, 181, 8.6], 62),
    ("TradeRoofs", [128, 326, 55], [164, 339, 7], 75),
    ("Garages", [31, -204, 39], [85, -158, 6], 64),
    ("Endeavour", [-9, 288, 9], [-35, 251, 12], 68),
    ("CaptainsGarage", [-346, 374, 12], [-338, 363, 5], 52),
    ("Ollies", [-208, 200, 43], [-233, 219, 7], 63),
    ("OceanVillage", [314, -385, 316], [-65, 30, 10], 69),
]
TILES = [
    (f"Sector{i}{j}", [x + 32, y - 67, 196], [x, y, 7], 81)
    for i, x in enumerate([-306, -79, 155])
    for j, y in enumerate([-310, -140, 30, 200, 370])
]


def make():
    OUT.mkdir(exist_ok=True, parents=True)
    cams = [
        {
            "name": name,
            "eye": eye,
            "target": target,
            "fov": fov,
            "size": [1440, 960] if name.startswith("Sector") else [1280, 840],
        }
        for name, eye, target, fov in STREET + TILES
    ]
    for cam in json.loads(Path("runs/quay/poses.json").read_bytes()):
        if cam["name"] in {"HotelDetail", "HotelAbove", "TowersWest", "TowerCrowns"}:
            cams.append(cam)
    (OUT / "poses.json").write_text(json.dumps(cams, indent=2))
    print(len(cams), "cameras")


if __name__ == "__main__":
    make()
