# Ocean Village terrace trim, Pass 4

[photo_homes.py](../../scripts/unreal/photo_homes.py) follows the v2 glass and
masonry triangles in ENU metres. The original model and the existing
[marina homes](../../scripts/unreal/marina_homes.py) detail layer must both
remain visible. The script uses the same ID set as [the terrace study](marina-homes.json),
which records the older group sources and their limitations for each way.

## Photographs and scope

* [12 Andes Close, brochure cover](https://media.onthemarket.com/properties/12142126/1422554366/document-0.pdf#page=1)
  identifies `way/184996724` by address. The external stair has light stone
  edges and fine dark uprights. The neighbouring gable has a round light
  and arched heads. See the four upper storey corrections below.
  The 24 Andes homes receive nosings and intermediate bars on the existing
  13 steps. The 24 Alcantara Crescent homes use the same staircase treatment
  using the street views of nos. 1, 6 and 11. The [Alcantara group study](https://www.rightmove.co.uk/properties/88949805)
  shows the garden side and supports the dark sill detail.
* [Atlantic Close listing](https://www.watersideproperties.com/property/atlantic-close-ocean-village-southampton-solet99231700/)
  and its [street photograph](https://www.watersideproperties.com/wp-content/uploads/2025/08/cA1P5IcKOk-7BTX-PWIUmw.jpg)
  show white projecting bays with fine corner frames, dark sill lines,
  rainwater goods and panelled blue garage doors. The 18 Atlantic houses
  use a panel grid fitted around the existing lock and horizontal joints.
  Counts, dimensions, paint shades and the return depths are estimates.
  Entry recesses and dormer variants remain unresolved.
* [Pacific Close brochure, page 3](https://alto3-alto-media.s3.amazonaws.com/KWRKjFSE2lL0G2zf_eHhQObAFLU/3ECxnXHrAKgK17zysx3wG0bRhqQ/Brochure/%5B0%5D/Aeuc470J5E2qFtzjMsMFGg.pdf#page=3)
  shows the waterside rail treatment. The street views for 1, 6 and 11
  show white garages below cream arches. White ribbed doors replace the
  blue treatment visually across the ten homes. Bay conversions and exact
  rib counts are unresolved.
* The 44 Captains Place houses inherit the [earlier group observation](https://www.rightmove.co.uk/properties/88273155)
  of dark rainwater pipes. The three-storey blocks now have the paired
  cream arch heads on the middle storey. Garage panels cover existing lower
  lights where the photographs support that variant. The garage colours
  are sampled visually by row. The gutter shape, door mouldings, thresholds
  and sill details are construction estimates. The 14 unnamed Quayside
  homes use the common detailing only. No individual photo attribution
  is available for those IDs.

## Address evidence collected on 30 December 2026

[photo-homes.json](photo-homes.json) records 71 reviewed exterior images
from Rightmove sold property cards. Each entry includes the listing, index
page, direct thumbnail, local path, image SHA-256 and a visual observation.
The address identifies the listing. Some photographs show several houses
and the central house may be a neighbour. Among 83 candidates, 67 show the
street, three the garden and one the waterside. Twelve were excluded due
to an interior, a distant view, or a different building. Dates when photos
were taken are unknown. Credits remain with the listing photographers.
No redistribution licence is assumed. All image files stay in ignored
`runs/photo-homes` and are for comparison only.

Run `python scripts/unreal/photo_homes_refs.py` to retrieve or check the
pinned set. For a fresh candidate set, use `--discover` in a clean checkout
with the v2 report available. The discovery command writes local
`candidates.json` for manual review. It uses cached page snapshots when
present. The entries in the checked-in JSON never change automatically.

## Andes Close gable sequence

The Walker & Waterer cover above shows the end house number 12 and
the number 11 on the next pier. The brochure PDF has SHA-256
`fa1b0b094097618195636334131364dfc80bae066f70bb0b4f7e5ac827f34a85`.
The listings at 7, 9, 10 and 11 provide overlapping views of the same row.
From the street, moving left to right across successive shared boundaries,
the upper storeys read as follows.

| Number | v2 ID | Visible upper floor |
| --- | --- | --- |
| 12 | way/184996724 | End ribbon |
| 11 | way/184996743 | Arched pair under roundel |
| 10 | way/184996732 | Ribbon |
| 9 | way/184996726 | Ribbon |
| 8 | way/184996745 | Arched pair under roundel |
| 7 | way/184996736 | End ribbon |

[photo_andes.py](../../scripts/unreal/photo_andes.py) couples `removals()`
to `build()`. Subtract the former from the stock ENU centimetre mesh before
adding the latter. At 12 and 9, the final eight Masonry and 84 Joinery
faces form a closed pediment, two bargeboards and one roundel each.
All eight parts passed a watertightness check. Their 184 triangles move
to the adjacent eaves at 11 and 8. The wall planes are offset for new
upper window surrounds. The roof slopes and garden faces remain intact.
The four groups add 908 triangles including those relocated. At 12, photo_mirror.py reflects the front staircase, door, garage and
joinery about the midpoint of the street wall. It preserves the garden face
and swaps corner attributes with winding, including the four glazing UVs.
Its side circular openings and the different garage reveals remain open
issues. The same repeating-gable problem likely affects other blocks.

## Verification

The previous Unreal views in `runs/village/SurveyVillage03` were used to
check the starting condition (Captains, AtlanticRow, PacificRow, AndesRow,
AlcantaraRow). Run `build()` from the repository root with
`scripts/unreal` on the Python import path and the verified v2 GLB and
report in `runs/v2/glb/CityForge`. The final Captains Place revision uses photo_captains.py to add projecting porches, garage fronts, paired arches and a steel balcony. The street environment generated
134 nonempty groups. All
coordinates were finite and all triangle areas positive. These checks
cover mesh construction only. The photos support recurring details and
leave individual house matches open for comparison at street level.
