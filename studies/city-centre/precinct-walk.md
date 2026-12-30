# Westquay Esplanade | The lower walk and town walls

The study covers the public space between Westquay South and the medieval town wall, from the rain garden to the steps below the northern terrace. See [precinct_walk.py](../../scripts/unreal/precinct_walk.py). The default scene shows a dry day outside an event. It omits the temporary coloured sculptures and keeps the splash pad jets off.

## Photographs

[Grant Associates](https://grant-associates.uk.com/projects/watermark) credits the photography to Jack Hobhouse. The five images below were viewed on 30 December 2026. Capture dates and redistribution rights are unconfirmed. Each is a fitting reference. None is held out for independent validation. Local copies in runs/precinct/walk stay outside the repository. No photographic pixels are used in the meshes or materials.

| Image | Observations and use | SHA-256 |
| --- | --- | --- |
| [N10](https://grant-associates.uk.com/imager/projects/Watermark-Westquay/1949/WTM_403_N10_5ae402c9837860cd6e4f65e304b3a5fa.jpg) | Looking south, B06 direction. The steps curve round the pale, open plaza. Fine metal handrails divide the narrower flights. Slender trees and tapered planting beds appear beyond. | c388bff946939ff6aeb3023adf958cea3f28726237d5a22b1b035d7233ddbbca |
| [N12](https://grant-associates.uk.com/imager/projects/9987/WTM_403_N12_5ae402c9837860cd6e4f65e304b3a5fa.jpg) | Looking north, B07 direction. Low sinuous concrete edges carry rows of round pale seats. The steps face the wall. | f2b5707bd0c1806770a2ce2bc9090f8d0495159721766e157fe951ca537cc06e |
| [N13](https://grant-associates.uk.com/imager/projects/Watermark-Westquay/1952/WTM_403_N13_5ae402c9837860cd6e4f65e304b3a5fa.jpg) | From the retail side. Warm setts and small splash jets fill the foreground. Behind them the projecting tower has a corbel course and slit openings, with the stone stair to its south. | 405d93a40dc7dd87643fd28de8b08770b4749350bb54a7f741e9431ea232430a |
| [N14](https://grant-associates.uk.com/imager/projects/9989/WTM_403_N14_5ae402c9837860cd6e4f65e304b3a5fa.jpg) | Dusk view from the upper walk. The lower restaurant route runs between the sweeping amphitheatre and the elevated deck. | 5a8d359c7575e01345daf232e05e2e3f719c1614d39a0dcff8f776f02cc622a8 |
| [N17](https://grant-associates.uk.com/imager/projects/Watermark-Westquay/789/WTM_403_N17_5ae402c9837860cd6e4f65e304b3a5fa.jpg) | The rain garden has slender light stems, purple flower spikes, green clumps, seating discs and small grated crossings. | c23fce597e59f9d0274c2dc15c9d86ddf0631a163a3357dd20b626c718727334 |

[Careys](https://www.careys.co/projects/west-quay) describes granite cladding on concrete stairs. [ACME](https://www.archdaily.com/877000/watermark-westquay-acme) describes an event space, fountain jets and the pedestrian link along the wall. The curved steps, granite finish and rain garden use these accounts and the photographs above. Measurements below are modelling choices.

## Model and checks

The SurveyGrove04 captures show a broad paved slope without the seating tiers, splash pad or rain garden. B06 and B07 show the long wall as regular pale panels, and C049 in SurveyCentre10 shows the bare slope abutting the glazed frontage.

- The terrace seam follows east -1134.5 m, north 726 to 785 m, height 6.48 m ODN. Sixteen risers at 158 mm form two pedestrian flights among eight broader seating tiers. The south end turns through a quarter circle. The bottom courses taper into the hillside at the northern tip. A double-sided directory marks the upper landing. Its position, lettering and finish are illustrative.
- The dry fountain has eleven flush outlets among radial bands of warm setts. Two beds add grasses, flowers, seven young trees and circular seating. Their shapes and planting are estimates. The planting uses the same autumn palette as the street study. The real drainage system and hydraulic equipment are not simulated.
- The walls use the original OSM way 27341209 and the stair axis of way 27340912 near the southern curtain. The added stone faces, corbels and stair are visual details. The existing wall tops and coarse silhouette, including the inherited crenellations, remain approximations. The visible stair does not open a passage in the parent wall.
- The original terrain remains unchanged. New garden and splash pad details sample its triangular facets with a 39 mm allowance measured on the existing paving. The raised steps are static geometry. The four drive exclusion polygons cover the seating and stairs, two beds and wall stair. Offline checks against SurveyGrove04 found 6,207 formerly empty grid cells inside the polygons, zero road or parking cells and no overlap. The low neighbourhood wall facing stays within the existing obstacle margin.
- Standalone Blender FBX export preserved 63,162 plain, 15,800 paint and 47,822 stone triangles. This is a component check. See the combined level review for actual Unreal views.

## Suggested checks

Use B06 at (-1116, 789, 7.6) towards (-1113, 743, 4.8) for the seating and wall. Use B07 at (-1115, 708, 5.2) towards (-1118, 759, 6.2) for the garden and lower walk. Use B09 at (-1104, 738, 5.6) towards (-1137, 758, 13) for the terrace connection. All coordinates are local ENU metres with absolute heights in ODN. These cameras approximate the reference directions.
