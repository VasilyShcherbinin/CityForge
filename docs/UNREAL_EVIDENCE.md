# Southampton v2 landmark comparison guide

Use the full `L_Southampton` map for cross-city checks. The pilot has a deliberate land cut and continuous water. These are comparison targets and known source limitations. Record Unreal observations separately, including the build, camera, crop and image path.

## Match camera and elevation first

The [district](../studies/ocean-village/README.md#coordinate-frame) uses British National Grid E442960 N110840 as horizontal origin, with heights above Ordnance Datum Newlyn. Convert local survey `(east, north, up)` metres to UE `(100 east, −100 north, 100 up)` cm. For viewer `(x, y, z)`, use UE `(100 x, 100 z, 100 y)`. Water is fixed at 0 m. The earlier flat 2.6 m plane belongs to archived comparisons. Avoid moving the city to align those images.

The [browser presets](../demo/ocean-village/view.js) adjust lens and vertical framing for the viewport and caption. The `go()` function also adds [terrain height](../demo/ocean-village/terrain.js) at the target minus 2.6 m to **both** eye and target. In the released viewer the offsets from the raw presets are approximately +1.634 m for Hotel, +2.458 m for St Mary’s Church, +1.580 m for Stadium and +1.060 m for Centre. Marina and Basin have zero offset. Account for these shifts when checking silhouettes. Compare fixed points such as pier ends and tower corners before judging reflections or colour.

### Additional camera poses

The integration adds these four views to the original v2 camera list. Coordinates below already use UE axes in metres. Multiply by 100 once for direct placement. For a matched crop, the table gives reference FOV and image height divided by width. FOV values assume a 36 mm sensor width for the [museum](../studies/ocean-village/photos/cameras.json) and [street survey](../demo/ocean-village/repairs/poses.json).

| View | Eye | Target | Horizontal FOV | H/W |
|---|---|---|---|---|
| SolentSky | −214, −300, 4.4 | −198, −277, 9 | 57.2° | 0.741 |
| Wyndham | −1573, −1378, 11 | −1533, −1410, 16 | 78.6° | 0.60 |
| StadiumEast | 84, −1157, 6 | 45, −1157, 12 | 96.7° | 0.56 |
| Stadium | 134, −993, 231 | −38, −1150, 8 | Browser `#stadium` | Responsive |

The Stadium row precedes the browser terrain offset. SolentSky reuses the original photo pose, now about 0.98 m above the 8 m terrain mesh. For a separate 1.65 m eye-height test use Z ≈ 5.07 m. Preserve the original shot for comparison.

## What to inspect

Open the hash routes on the extracted viewer’s `index.html`. Linked comparison stills are prior renders. Some show earlier revisions or flat ground. The [photo register](../studies/ocean-village/photos/facade-review.md) distinguishes modelling evidence from independent checks.

| View and reference | Check in the render | Source limitations |
|---|---|---|
| Marina, Basin · `#marina`, `#waterline` | River to east, Moresby Tower on western quay, hulls and pontoons meeting water. Compare [district context](../studies/ocean-village/README.md#evidence-and-interpretation). | Boat positions and finger berths are inferred. Waves and reflections are viewer effects. |
| Hotel · `#hotel` · [architect’s views](../studies/ocean-village/hotel.md) | Follow the uninterrupted white S-shaped fascia to the rooftop canopy. Check five terrace edges and dark mullions. | [Envelope](../studies/ocean-village/hotel-update.md) 109.3 × 19.8 × 23 m. Deck spacing is estimated and the existing median roof discrepancy is 1.83 m. |
| Portcullis · [road](../demo/ocean-village/portcullis/after/road.jpg) | Three glazed rows, screened base and left doorway on Platform Road. | [40 bays inferred](../studies/ocean-village/portcullis.md). Side and rear lack independent evidence. |
| Terminus · [north](../demo/ocean-village/terminus/after/north.jpg) | Eight large glazed arches opposite brick fronts, dark railings and arched openings. | [Bay count, door locations and details around the bend](../studies/ocean-village/terminus.md) are estimates. |
| SouthWestern · [corner](../demo/ocean-village/terminus/after/hotel.jpg) | Curved South Western House façade, pale arches, dormers and mansard. Check café junction for overlapping faces. | [Café footprint removed from main mass](../studies/ocean-village/terminus.md). Rear and tower details remain uncertain. |
| SolentSky · [Saltmarsh Road photograph](../studies/ocean-village/photos/south/solent-sky.jpg) and [prior render](../demo/ocean-village/benchmark/solent_sky.jpg) | Compare the central barrel vault, radial green bars, rounded shoulders and silver horizontal siding. | The prior render already has opaque upper panes and lacks the smooth panel beside the right wing. [Albert Road South signage is illustrative](../studies/ocean-village/museum.md). |
| StMarys · `#marys` · [south-east](../studies/st-marys/south.png) | South-west tower beside nave, paired bell openings, buttresses and spire. | [Authored finial 61 m versus highest sampled cell 53.28 m](architecture/11-southampton-evidence.md). Narrow tips can escape sampling. Preserve the authored model. |
| Stadium, StadiumEast · `#stadium` and [east](../demo/ocean-village/repairs/after/east.jpg) | Open roof over pitch, ribbed cladding, white braces, lettering and entrances. | [Seating, truss depth, entrance canopy and forecourt](../studies/ocean-village/repairs.md) need more evidence. |
| Tudor · [front](../demo/ocean-village/repairs/after/front.jpg) | Timber frame, gables and diamond panes. | [Median roof difference](../studies/ocean-village/repairs.md) rose from 0.94 to 1.25 m. |
| Wyndham · [exterior](../demo/ocean-village/repairs/after/wyndham.jpg) and [court](../demo/ocean-village/repairs/after/court.jpg) | Alternate projecting galleries, open supports, stair cores and ramp. | [Core locations and courtyard elevations](../studies/ocean-village/photos/commercial-check.json) remain approximate. |
| Victoria · [Woolston frontage](../demo/ocean-village/repairs/after/site815054449.jpg) | Follow shop thresholds along sloping pavement, particularly Southern Aquatics and Flame Grill. | [78 façades adjusted](../studies/ocean-village/repairs.md) while site elevations stayed fixed. Signage reflects reference dates. |
| PearTree · [church](../demo/ocean-village/repairs/after/pear.jpg) | Check bellcote and roof silhouette for way 66084295. | The [taller western gable](../studies/ocean-village/repairs.md) belongs to a separate United Reformed Church, way 760026636. |

Roof differences use the same observations that guided modelling. They cannot confirm façade accuracy. For a suspected Unreal defect, repeat the view unlit, check the corresponding source mesh and verify the saved map after reopening.

Map © OpenStreetMap contributors (ODbL). Elevation © Environment Agency 2022 (OGL v3). [Solent Sky photograph by Stanley Howe](https://commons.wikimedia.org/wiki/File:Solent_Sky_Aviation_Museum_-_geograph.org.uk_-_1723503.jpg), CC BY-SA 2.0. Retain the [study credits](../studies/ocean-village/README.md#credits-for-the-model-and-rendered-views) with distributed views.
