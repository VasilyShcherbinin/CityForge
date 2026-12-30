# Southampton CityDetail · UE 5.9

Open **/Game/CityForge/CityDetail/L_CityDetail** in SouthamptonMap. Pilot **View_UnionCastle** for the front elevation, **View_CanuteRoad** for the east corner, **View_GroveStreet** for a generic block or **View_Stadium** for land use. [Compare StreetLife and CityDetail](unreal-review.html#detail) in the local checkout after rendering both. The slider uses 25 matched cameras and the same field of view per pair. Lighting and street objects also change.

## A specific misidentification at 100 Canute Road

The release classified way/184359502 as a flat three-storey apartment block with a 10.04 m median height. The actual building is Union Castle House. [Historic England 1092067](https://historicengland.org.uk/listing/the-list/list-entry/1092067) identifies the former Custom House and documents the materials and arrangement. Two street photographs from the existing study index informed the visible elevation and forecourt. [Geograph 2775012](https://commons.wikimedia.org/wiki/File:Union_Castle_House,_Southampton_-_geograph.org.uk_-_2775012.jpg) shows the front, raised parapet, terrace railing, sign and planting. [Geograph 4774849](https://commons.wikimedia.org/wiki/File:Union-Castle_House,_Platform_Road,_Southampton_-_geograph.org.uk_-_4774849.jpg) shows the approach between buildings. These were inspected on 30 December 2026. No pixels are included in the assets. [Google Street View](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=50.8970304,-1.3971094&heading=218&pitch=5&fov=75) is a comparison link only. Interactive access was unavailable during this run.

The local model origin is east −491.58, north 143.36 m relative to BNG E442960 N110840, with the release base at 3.49 m ODN. The 1 m Environment Agency surface and terrain samples give approximate wing and central roof heights of 9.6 and 11.9 m above the base. The model uses the photographed three, five and three upper bays, two floors, hipped roofs, louvred lantern, brick upper storey, lower stone projection, arched doorway, columns, railings, chimneys and lettering. The roof finial, mouldings, rear elevations, kerb furniture, signal positions and simplified signs are estimates. View_PlatformRoad uses the first photograph's published camera coordinates and an estimated lens and heading. The left turn, traffic and street layout can differ by survey date.

The release FBXs combine buildings by material. The replacement matches the specific GLB face ranges to the original FBX triangles and writes five new meshes. It removes 272 triangles, retains all 72 foundation triangles and compares all remaining 540,102 triangles in those chunks, including UVs, normals and vertex colours. The original files and maps stay untouched. CityDetail alone uses the replacements.

## Wider changes and limits

* The district generator treated leftover land as grass. An 8192² world-space mask now uses mapped land use, parks, wood, tree rows, railway corridors and inferred setbacks around streets and buildings. A half-metre raster comparison with the original lawn triangles estimates about 38% of their raster footprint changed to flags, yard surface or aggregate. Small boundaries and mip transitions are approximate. Generic buffers can overpave some residential frontages.
* The planting pass retained 3,859 original placements and used 364 mapped trees, 468 positions along rows, 2,481 woodland samples and 30 forecourt instances. Boundary lines drive draped low walls, hedge proxies and rails. The heights and fence types are illustrative. Parking uses 5,796 inferred bays on 173 mapped surface lots, with 1,620 stationary vehicles. Driveway connectivity and occupancy are unverified.
* Trim on 394 generic buildings follows 23,929 existing windows, 273 entrances and 2,574 fascia segments. The blinds, frames, entrance treatment and downpipes are inferred. This does not verify the building identities or correct their massing. LiDAR adds 124 compact raised volumes on 96 other flat-roof candidates. The detector requires a supported roof datum, at least six elevated returns and a narrow height distribution. The returns do not identify the equipment. Saved/Urban/relief.json records footprints, heights and sample counts.
* The front elevation tests revealed gaps in wide glazing on Grove Street, excessive shadow contrast, traffic in the camera and a signal overlapping a lamp in projection. The later pass fits the wider campus panes, clears a 10 m radius around the Platform Road camera of illustrative traffic, places the signal across the crossing and balances 48,500 lux direct light with a 3.35 skylight multiplier. Other known limitations include abrupt map edges, reused window layouts, opaque interiors, static people and cars, simplified roads and wet surfaces, plus a very plain end wall on the adjacent Portcullis building.

## Validation on 30 December 2026

The roof check samples the highest intersecting triangle at each valid 1 m cell centre in this footprint, including edge cells. The v2 flat roof is at 13.53 m ODN, verified against the GLB. Both models cover all 804 centres. Median absolute error fell from 1.36 to 0.26 m, mean absolute error from 2.25 to 0.80 m and errors over 3 m from 215 to 51 cells. These are fits to the modelling data. This sample includes a wider margin than the original report's inset check. The historical photographs are also reused references, with changes in layout or vegetation possible since capture.

| Reference | Photographer | Date | Licence |
| --- | --- | --- | --- |
| [Geograph 2775012](https://commons.wikimedia.org/?curid=112764492) | nick macneill | 12 November 2010 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| [Geograph 4774849](https://commons.wikimedia.org/?curid=132017041) | Robin Stott | 25 June 2014 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |

A fresh editor process reopened the saved map, checked 44 original or cleaned city mesh actors and all 25 additional or replacement assets and captured 25 images at 1920 × 1080. The five cleaned meshes count in both checks. A separate live check in SouthamptonMap returned 71 static mesh actors with 5,952,416 LOD0 triangles in total, excluding instances. The grouped layout has 11,780 placements. The installer verified 37 packages. The offline ocean tests passed 73 cases with one skip.

The table uses the 120-frame Unreal CSV captures from the offscreen editor, started with a 1600 × 1000 window. The 1080p stills run separately. The editor hit a roughly 120 Hz cap. These measurements do not predict packaged-game speed or uncapped gameplay. The local memory column is the UE counter for that process. See [the original performance procedure](UNREAL_REPLAY.md) for the CSV summary command.

| Camera | Median frame ms | P95 ms | Median GPU ms | Peak local GPU MB |
| --- | ---: | ---: | ---: | ---: |
| Marina | 8.33 | 8.34 | 1.21 | 3,238 |
| Centre | 8.33 | 8.34 | 1.23 | 3,299 |
| Terminus | 8.33 | 8.34 | 0.74 | 3,307 |
| Victoria | 8.33 | 8.34 | 0.56 | 3,309 |

The foreground streetlamp crosses the PlatformRoad sightline. UnionCastle separates the building from the furniture more clearly. The open spaces in StMarys and PearTree include mapped greens. The stadium apron and rail yards still lack some small structures and surface variation. The sea and land end at the original survey frame.

Local SHA-256 fingerprints for this run are `5890defa8d689ae326b842831e73c9b8c20d49ff3d261c4b1848c4ca4ce0ca78` for the map package and `4e38669a537c9cfa4a3307355deff8a362f53195e9eecf0f2c72c530e56cc372` for the UnionCastle screenshot. Replays can have different package IDs and temporal rendering noise.

## Reproduce from the repository root

Complete [StreetLife](UNREAL_STREETS.md) first. Keep the v2 Data folder, StreetInputs, generated base levels and both Python environments. Use an empty CityDetail destination. Stop on a failed step. The [supplementary OSM file](../studies/ocean-village/osm/README.md#citydetail-land-cover) is tracked, so the layout needs no network requests. Also obtain Southampton-GLB.zip from the [same release](https://github.com/VasilyShcherbinin/CityForge/releases/tag/southampton-ue-v2).

```powershell
$env:PYTHONUTF8 = '1'
$blender = 'runs/street-venv/Scripts/python.exe'
uv pip install --python $blender trimesh==5.2.6 shapely==2.1.2
$zip = 'runs/v2/Southampton-GLB.zip'
if ((Get-FileHash $zip).Hash -ne '4797dff22259d231eb20b98995a260b22232d8f9cfe8ed72e9d45cb96b579ffd') { throw 'GLB checksum mismatch' }
Expand-Archive -LiteralPath $zip -DestinationPath runs/v2/glb
$source = 'runs/v2/glb/CityForge'
.venv/Scripts/python.exe scripts/unreal/urban_layout.py
.venv/Scripts/python.exe scripts/unreal/parking.py
& $blender scripts/unreal/parking.py --export
& $blender scripts/unreal/roof_relief.py $source
& $blender scripts/unreal/urban_export.py
& $blender scripts/unreal/frontages.py $source
& $blender scripts/unreal/exclude_union.py $source
& $blender scripts/unreal/union_castle.py
.venv/Scripts/python.exe scripts/unreal/check_union.py $source
.venv/Scripts/python.exe -m pytest tests/ocean -q
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run.ps1 -Map StreetLife
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run.ps1 -Map CityDetail -Build
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run.ps1 -Map CityDetail
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/install_levels.ps1 -CityDetailOnly -Project "$HOME\Documents\Unreal Projects\SouthamptonMap\SouthamptonMap.uproject"
```

The installer requires the prior levels in the target. It refuses to replace an existing CityDetail folder and verifies package hashes. The capture-only StreetLife command spawns seven temporary comparison cameras without saving that map. CityDetail persists all 25. Source images, intermediate assets, generated packages and screenshots stay local.

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Contains Environment Agency data © Environment Agency 2022, [OGL v3](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). See [study credits](../studies/ocean-village/README.md#credits-for-the-model-and-rendered-views).
