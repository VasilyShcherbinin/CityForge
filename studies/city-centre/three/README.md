# Above Bar Street in Three.js

[Compare the frontages](../../../runs/three/Centre01/compare.html) · [Open Centre01 in 3D](../../../runs/three/Centre01/index.html) · [Building audit](../../../runs/quality/ThreeCentre01/index.html) · [Verification](../../../runs/three/Centre01/verified.json)

The reference scene is the [SurveyTower02 conversion](../../../docs/THREE.md#surveytower02). This study pins the 246 CityCentre records from that version. The original register has eight P and 238 B records. Centre01 is a separate Three.js scene. Changes to the station in subsequent driving builds and manual browser overrides are outside its scope.

## Street survey

The verified register now has **27 of 246 records Photographically Matched**. This pass added 19 matches across 20 reviewed street elevations. [Mikes News](news.md) retains B because the right end of the sign and its boundary with the next shop remain uncertain. The 219 B records include that shop and 218 other records outside this review. None of the 4,732 records outside CityCentre changed.

The verification run captured 44 paired views, checked the 49 inherited camera presets and exercised the gallery and building audit links. The packer replaced 23,978 original detail triangles. [Open the comparison of Tudor Buildings](../../../runs/three/Centre01/compare.html#Tudor) to inspect the gables, street sign and terrace. [The bank row](../../../runs/three/Centre01/compare.html#Bank) shows the tiled spandrels, seating and cash machines across the shared plots.

Each row groups five assignments. Each link leads to the observations, photographs and credits for one public frontage. The evidence mixes trading periods. Use the dates in the notes when comparing signs or shop names.

| Batch | Public elevations |
| --- | --- |
| 1 | [Beatnik Emporium](beatnik.md) · [Dersim](dersim.md) · [Blue Island](blue.md) · [Crew](crew.md) · [Belgium & Blues](belgium.md) |
| 2 | [Mango](mango.md) · [The Art House](yun.md) · [The Scholars Arms](scholars.md) · [Parkhouse](bangerz.md) · [Coffee#1](coffee.md) |
| 3 | [176 Above Bar](colours.md) · [The Nail Shop](nails.md) · [Lloyds Bank](lloyds.md) · [O’Neill’s](oneills.md) · [TONI&GUY](toni.md) |
| 4 | [Sharkey’s](sharkeys.md) · [Burger King](burger.md) · [Newsagent](news.md) · [Slug & Lettuce](slug.md) · [107 Above Bar](dao.md) |

The [decisions](review.json) describe each visual check. P means Photographically Matched for the named public elevation in the recorded period. It requires a reference identifying that frontage and agreement in visible massing, storeys, opening groups, colours and distinctive details. B means Recognisable. Photography used for modelling also informed the review. A grade makes no claim for concealed roofs, current occupancy, absolute photorealism or the condition of other elevations. The original terrain, roof metrics and warnings remain in the audit for comparison.

One review can span more than one mapped footprint. The bank joins C158 and C157, the Tudor Buildings staircase C231 adjoins Mango, and the footprint pairs at Coffee#1 and Parkhouse have a common public face. The grade is recorded once on the primary ID. The Burger King comparison covers the southern shop bay at 98. The original survey IDs remain searchable under their earlier tenant names.

## Street and materials

[Paired views](../../../runs/three/Centre01/compare.html#Parade) use the same poses and light for each comparison. Afternoon lighting reveals the west-facing shop details. Opposite faces use the original sun direction. The [park view](https://img05.restaurantguru.com/rfae-Blue-Island-exterior-2022-10.jpg) informs the iron railings, cabinet, lamp and existing crossing context. The [Mango photograph](https://camra.org.uk/pubs/mango-southampton-189142) resolves the pedestrian zone end plate. The [Scholars Arms photograph](https://www.geograph.org.uk/photo/7330324) places a grey light column and parking plate where a generated tree stood. Centre01 omits that single tree. Positions and dimensions of street fittings are estimated. Unreadable regulatory text is left unresolved.

The [site list](../../../demo/grove/centre/sites.mjs) checks the camera IDs and anchors each new elevation to the survey. The [replacement code](../../../demo/grove/centre/replace.js) removes the previous frontage triangles in wall coordinates. O’Neill’s has a recessed roof edge. Short roof sections close visible height differences at the bank and the newsagent end of the street. The [shared facade tools](../../../demo/grove/centre/facade.js) batch geometry by material, use scanned brick and stone, render lettering locally and sample street reflections for glazing. Fonts depend on the host computer. No third-party photograph is embedded. The 44 new cameras use the geometry directly. The older calibrated Gaussian presets remain available and skip samples over rebuilt fronts to avoid ghosted signs.

## Replay

Work from the project root in the prepared workspace. Use the [SurveyTower02 build](../../../docs/THREE.md#surveytower02) and its Playwright prerequisites. The first two commands use the locally installed CityForge area skill. The pin is exclusive. Reuse the existing pin when reproducing the same revision.

```powershell
$scope = "$HOME/.codex/skills/cityforge-improve-area/scripts/scope.py"
.venv/Scripts/python.exe $scope --level SurveyTower02 --list
.venv/Scripts/python.exe $scope --level SurveyTower02 --area CityCentre --out runs/three/Centre01/baseline.json
node demo/grove/bundle.mjs --centre --before
node scripts/three/check_centre.mjs --before
node demo/grove/bundle.mjs --centre
node scripts/three/check_centre.mjs --all
.venv/Scripts/python.exe scripts/three/review.py
.venv/Scripts/python.exe $scope --level ThreeCentre01 --verify runs/three/Centre01/baseline.json
node scripts/three/check_review.mjs
```

The scripts read the pinned audit and the original `runs/centre/poses.json` as well as the Three.js pack. Check both angles against the linked photos before changing decisions. The publisher verifies render hashes, checks that the study names the source link and checks the reviewed module hash against UTF-8 text with LF endings. Both comparison frames are local JPEGs. Open the gallery for quick review, or the standalone HTML for the full scene. Keep local builds and reference images outside Git.

## Remaining evidence

The [verification record](../../../runs/three/Centre01/verified.json) lists remaining B records outside this pass under `unreviewed`. The next useful views are a square-on photograph of 192 and the adjoining units at ways 168802137 and 168802129. The foreground beacon hides the entrance from some positions. At the southern end, check the division between the reviewed Burger King bay and the remainder of way 146617578. A view across the street could also resolve the shop boundaries at ways 361877320, 361877321 and 361877322.

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Elevation © Environment Agency 2022, [OGL v3](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). CC0 materials from [Poly Haven and ambientCG](../benchmark-textures.md).
