# St Mary’s Church, Southampton

[Open the offline model](index.html) · [Download the GLB](st-marys.glb) · [South-east](south.png) · [West](west.png) · [Belfry](belfry.png) · [Chancel](east.png)

This is a first exterior study of the civic church at St Mary Street and Chapel Road, Southampton, SO14 1AQ. The **Plan** view overlays the mapped outline in orange. Use **Belfry** to inspect the paired bell openings, or **Turntable** to see how the south-west tower sits beside the nave.

## Evidence and decisions

| Evidence | What it contributes |
|---|---|
| [Historic England, list entry 1302110](https://historicengland.org.uk/listing/the-list/list-entry/1302110) | Identifies the post-war nave, buttresses, clerestory, slate roof and three-stage tower with broach spire and lucarnes. |
| [Church of England heritage record](https://heritage.churchofengland.org/buildings/14336) | Records a 1,117 m² footprint, south-west tower and eastern vestry. |
| [OpenStreetMap way 185281223, v8](https://www.openstreetmap.org/way/185281223/history/8) | The [saved outline](footprint.geojson) gives about 1,104 m² in a local approximation. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), distributed under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). |
| [Church description](https://en.wikipedia.org/wiki/St_Mary%27s_Church,_Southampton) | The reported 200 ft height is rounded to 61 m at the finial. The seven main bays, west baptistery and stair turret inform the massing. The height is a modelling constraint, without independent survey verification here. |
| [South-east photograph](https://commons.wikimedia.org/wiki/File:St_Mary%27s_Southampton.jpg), [west front](https://commons.wikimedia.org/wiki/File:St_Mary%27s_Church_west_front.jpg), [tower](https://commons.wikimedia.org/wiki/File:St_Mary_Southampton.jpg), [south door](https://commons.wikimedia.org/wiki/File:St_Mary%27s_Southampton_tower_door.jpg), [side](https://commons.wikimedia.org/wiki/File:Church_of_St_Mary_-_geograph.org.uk_-_7640552.jpg) | Visual references for the large west window, rose and triplet, paired louvres, mouldings and doorway. The surface colours and masonry courses were made procedurally. No reference photos are packaged. |

The local plan uses the south-west corner of the west front as (0,−6). The long wall defines the east axis. The projected [measurements](measurements.json) give an overall length of 55.56 m and a tower approximately 8.76 × 8.77 m. Coordinates in the authored solids are rounded from this plan. The map overlay moves independently of the model parameters if the source outline is replaced. GLB axes are local east, up, south. There is no absolute elevation datum.

The mapped outline and the Church of England area differ by about 1.1%. Neither measures the accuracy of the finished mesh. The plan simplifies the baptistery, stepped vestries and buttresses. The 34 m tower shoulder, 20 m nave ridge, parapet heights, roof pitches, stone colours and window spacing are estimates. The north elevation relies heavily on analogy with the south. The exterior uses overlapping masses, thin masonry faces and raised door and window assemblies. There is no interior, functional glazing or structural volume claim.

## Rebuild

This separate study uses the CityForge extrusion kernel for window tracery and shaped mouldings. It leaves the digest-pinned rectangular reference compiler intact. Run from the repository root with the [project dependencies](../../README.md) provisioned.

```sh
.venv/bin/python studies/st-marys/model.py
node trial/validate.cjs studies/st-marys/st-marys.glb > studies/st-marys/validation.json
blender --background --factory-startup --offline-mode --python-exit-code 1 --python studies/st-marys/render.py -- south west belfry east
node studies/st-marys/bundle.mjs
```

The export contains eight named groups and 174,170 triangles. On reload, each group's triangle coordinates were checked against the source within 0.00001 m. Two builds produced identical GLB bytes. [Khronos validation](validation.json) returned zero errors or warnings and 24 optional buffer target hints. Blender and Three.js loaded the same file. These checks cover interchange and consistency. They do not establish survey accuracy.
