# Apartment blocks and residences

See the [subsequent façade review](photos/facade-review.md) for the current model, photo evidence and replay commands. The figures and model descriptions below refer to the earlier study.

The extension uses OpenStreetMap outlines and Environment Agency surface heights above local terrain. Heights below are approximate metres above ground. For stepped sites, sample the height raster across each wing. A single 90th percentile across a U-shaped block can turn all three wings into a tower. The partitions in `blocks.py` approximate the resulting changes in roof level, in the local grid relative to OSGB (442960, 110840). They need rechecking if the map origin or footprints change.

## Evidence by site

| Site | Evidence and model decision |
| --- | --- |
| Vantage Tower | The [council panel report, block J1](https://www.southampton.gov.uk/moderngov/documents/s29983/16.148%20-%20CQ4b%20-%20Panel%20Report%20-%2012.07.16%20ed.pdf#page=5) gives 27 storeys and a 90 m roof datum. Subtracting roughly 5 m terrain gives 85 m. The 21.14 m surface sample misses the completed tower. [Operator](https://www.compassrock.com/properties/vantage-tower) confirms private balconies on selected units. Continuous decks simplify their distribution. |
| Austen Heights and Centenary Quay | Steps at 17, 30 and 38.6 m follow the raster from east to west. The [phase three contractor](https://www.lawtechgroup.co.uk/portfolio/centenary-quay-phase-three-principal-contractor-lawtech-group-ltd/) documents rainscreen, insulation and balconies. The wider quay shares a brick and glazed balcony treatment by analogy. |
| Mercury Point | The [2025 report on redevelopment](https://www.southampton.gov.uk/moderngov/documents/s78277/Mercury%20Point%20Panel%20report%20rev%201.pdf#page=3) describes the existing 16-storey east tower with butterfly roof. This study represents that earlier form. A 17.3 m west wing steps through 23, 26 and 35 m toward a 50 m slab and folded cap. The map lists 17 levels. |
| Duke’s Keep | [Office particulars](https://www.keygrove.com/southampton-agents-get-together-at-dukes-keep-marketing-reception/) and the neighbouring Mercury application identify the office tower. The 10 m base and 50 m upper slab follow the raster. Horizontal glass bands approximate the facade. |
| Richmond House | [Vita](https://www.vitastudent.com/en/cities/southampton/richmond-house/) identifies the student building. The roof rises from 25 m west to 40 m east. |
| Capital House | [Conversion contractor](https://www.apaconcreterepairs.co.uk/case-study/capital-house-southampton/) supports the former commercial slab and conversion. Use 13 floors at the main 39.5 m roof. The higher 44.5 m plant area is omitted. |
| Kimber Halls | [Solent](https://www.solent.ac.uk/accommodation/find-a-home/kimber) confirms identity and location. The four rows of regular student windows and flat 14.3 m roof are estimates. Hamwic, Chantry, Deanery and David Moxon share this window family. |
| Albion Towers | The [council report §2](https://www.southampton.gov.uk/moderngov/documents/s28853/Report.pdf#page=2) records a white render and red end stripe proposal. The colours are provisional. The 45 m slab follows the scan. |
| Bell Street, way/677232918 | Surface heights put the 45 m tower at the southeast only. Most of the building reaches 16 m. Identity and use remain uncertain. |
| Mayflower A, B and C | [Halls guide cover](https://cdnc.heyzine.com/files/uploaded/v3/8525264c3e9ab9a37637691e742169e13d697f7b.pdf#page=1) informs the grey and blue palette. Separate heights near 33, 44 and 27 m follow the scan. Window counts are estimated. |
| Castle House | [Council housing report](https://www.southampton.gov.uk/modernGov/Data/Cabinet/20060918/Agenda/ShowDocumentaspPKID1893.pdf#page=5) identifies a 12-storey concrete block with private balconies and public walkways. Use 12 rows despite 13 mapped levels. Decks approximate both treatments. |
| Oceana Boulevard | [Oxford Street conservation appraisal](https://www.southampton.gov.uk/media/xngbo1og/oxford_street_conservation_area_appraisal_af.pdf#page=33) documents painted render, brick and balconies. The model simplifies to pale render. Heights step from 18 m in the west to a 40 m corner. |

Other apartment, dormitory, substantial residential and campus footprints receive inferred openings from their mapped use, levels and height. Entry placement follows the supplied survey viewpoint. Rear elevations, balcony spacing, roof pitches, shops, materials and window details still need photographic checks. These references establish particular attributes, not a complete street-level verification.

## Suggested checks

In local scene coordinates, look from (307, −215, 8) toward (475, −85, 43) for Vantage Tower. From (−324, 430, 7) look toward (−422, 520, 25) to compare the stepped student blocks with Duke’s Keep. Check the long Albion elevation from (−180, 1080, 4) toward (−296, 1114, 24).
