# Southampton · roofless sites on the southern waterfront

The [waterfront generator](../../scripts/unreal/watergate.py) replaces three six-metre blocks. The two heritage sites are ruins and the third is a steel dock gate. All three lack a conventional roof. Treat their original roof-fit alarms as evidence of an inappropriate model type. Leave roof accuracy ungraded after replacement and inspect the silhouettes, apertures and materials separately.

## Survey check

The 1 m [Environment Agency grid](elevation/README.md) records sparse vertical returns near the perimeter of the two ruins. For each [original polygon](osm/itchen.geojson) compare all valid pixel centres with the 1.5 m inset used by [roof_compare.py](../../scripts/audit/roof_compare.py). All heights below are above the local terrain. No inset samples exceed 3 m.

| OSM way | Full cells | Full cells above 3 m | Maximum | Inset cells | Inset median | Inset maximum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 262730631 · Canute's Palace | 260 | 13 | 10.10 m | 144 | 0 m | 1.71 m |
| 262730624 · Water Gate | 143 | 36 | 10.13 m | 69 | 0 m | 2.74 m |
| 345043303 · Trafalgar Dry Dock | 213 | 0 | 1.79 m | 98 | 0 m | 0.79 m |

The coordinates use local east and north in metres from BNG E442960 N110840, with absolute heights in metres ODN. The generated geometry fits the mapped alignment. Wall thickness, small offsets, materials, occluded surfaces and details are interpretations. Do not infer exact masonry heights or access rights from this study.

## Model decisions

* **Canute's Palace** follows [Historic England 1340013](https://historicengland.org.uk/listing/the-list/list-entry/1340013) and photographs P1–P5. The open merchant's house has a rebuilt western gable with a divided round-headed light, a south doorway and upper opening, broken north and south walls and a low internal cross-wall. The footprint measures approximately 33.8 × 7.8 m, with a 3.63 m datum. The mortar cores have through-openings and raised, irregular blocks on both faces. The rough courses, arch profiles and steps are approximate. The released terrain remains in place, which limits the accuracy of the sunken interior and stair depths.
* **Water Gate Tower** follows [Historic England 1091977](https://historicengland.org.uk/listing/the-list/list-entry/1091977) and W1–W2. The remaining drum uses the mapped polygon vertices. Its broken crown peaks near 10.2 m above a 3.31 m datum. The narrow lights, buttressed wall, corbels and lower northern return represent the surviving fragment. The east-facing section is guided by W1. The interior arrangement, rear openings and wall fragments are less certain.
* **Trafalgar Dry Dock** beside the Ocean Cruise Terminal follows D1. A low rust-toned caisson with a steel deck, seams, guardrails and end closures spans the 35.45 × 6.04 m mapped gate. Its deck lies approximately 3.24 m ODN, below the surrounding guardrails. The photograph supports the broad form and colour only. The deck fittings, gate depth and rail spacing are estimates. The existing harbour water, surrounding quay surfaces and driving mask remain unchanged.

## Photographs consulted on 30 December 2026

Dates and credits follow the individual Wikimedia Commons records. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) apply as marked. These references informed the geometry and are unsuitable as held-out validation. No images are included in the meshes or source changes. The SHA-256 values identify the original files inspected locally.

| Ref | Photograph | Credit and date | Licence | SHA-256 |
| --- | --- | --- | --- | --- |
| P1 | [West gable](https://commons.wikimedia.org/wiki/File:Southampton_Norman_House_%28known_as_Canute%27s_Palace%29.jpg) | Michael Coppins, 6 April 2013 | CC BY-SA 4.0 | `b3f04de38ab99b5c61ad880a9ff6deb179091768430460ffb416ae281dec0c9e` |
| P2 | [Interior looking west](https://commons.wikimedia.org/wiki/File:West_Facing_View_inside_Canute%27s_Palace%2C_Southampton.jpg) | Ethan Doyle White, 5 May 2019 | CC BY-SA 4.0 | `cc3b579dec82541056c743b1988b8ce72d308000b26f748ec45737fc112fece2` |
| P3 | [Northern wall](https://commons.wikimedia.org/wiki/File:Northern_Wall_of_Canute%27s_Palace%2C_Southampton.jpg) | Ethan Doyle White, 5 May 2019 | CC BY-SA 4.0 | `512d093039b4ec0e30bf2fa2150e77377bb5d493459c00d7443c2745bb8fc962` |
| P4 | [Southern wall](https://commons.wikimedia.org/wiki/File:Interior_of_the_Southern_Wall_of_Canute%27s_Palace.jpg) | Ethan Doyle White, 5 May 2019 | CC BY-SA 4.0 | `2e97c193891a78a1ba2430d5252725f739581d75a0c09c52bc2c54cb7340f95f` |
| P5 | [Doorway](https://commons.wikimedia.org/wiki/File:Doorway_on_the_Southern_Side_of_Canute%27s_Palace_in_Southampton.jpg) | Ethan Doyle White, 5 May 2019 | CC BY-SA 4.0 | `1db659eb6cf4284c7786f279a7ad4ff5cbf7724680cc9376ef173a8d7b0db941` |
| W1 | [Drum from High Street](https://commons.wikimedia.org/wiki/File:Southampton_Town_Walls%2C_tower_standing_by_the_former_Water_Gate.jpg) | Rob Woodward, 4 March 2009 | Public domain | `93094fcc67500071f0265a49904183419d112ad9c976ab764c03ee61ccac1937` |
| W2 | [Porter's Lane](https://commons.wikimedia.org/wiki/File:Porter%27s_Lane_-_geograph.org.uk_-_1428569.jpg) | Graham Horn, 28 July 2009 | CC BY-SA 2.0 | `f3956c2de3c24524643c64dee2804764036a6023b2a3c5467cacf493ca78bed3` |
| D1 | [Gate seen from the cruise terminal](https://commons.wikimedia.org/wiki/File:Southampton_from_the_Cruise_Terminal_-_geograph.org.uk_-_5457498.jpg) | Tim Marshall, 14 October 2016 | CC BY-SA 2.0 | `94e975f457d752423c8ab537fca7a6bde73adb7c5ab64aee809dc50d22d9cc49` |

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL 1.0. Contains Environment Agency data © Environment Agency copyright and/or database right 2022, all rights reserved, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
