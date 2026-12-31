# Old Town in Unreal

SurveyOldTown05 is a separate map based on SurveyParade01. It uses UE 5.9 and the pinned southampton-ue-v2 geometries in the authoring project. SurveyOldTown01 to 04 were local checks. None is an input to the next revision.

## Scope and evidence

The area selector assigns 283 OSM IDs by centroid. Some are ancillary structures, ruins or parts of larger sites. O001 to O283 follow the sequence in the parent audit. The seven street and landmark files are keyed by OSM ID. The 71 individually studied records include four standalone landmark studies. Another 134 rely on streets or groups, 73 have contextual evidence and five retain prior studies. The URLs are research pointers. Local reference images, proprietary assets and editor caches are excluded. Capture dates differ and a current tenant is not guaranteed.

1. Freeze the parent list, capture before views and investigate the two suspect IDs. The Canal Walk records O269 and O270 share an edge with zero area overlap. The [application for 79-82](https://planindex.co.uk/planning-applications/southampton/26-00804-ful) does not confirm a completed building. O269 remains suspect.
2. Select observed public faces using v2 wall triangles or the endpoints of divided domestic elevations. Build 176 procedural fronts and 22 individually scripted models. Preserve 85 inherited records where a new face is unsupported, retained intentionally or cannot be safely attached. In particular O094, O127 and O169 lack a verified attachment in this pass. A proposed change in the evidence files does not imply built geometry. Use the geometry column in the review CSV.
3. Compare landmark faces to independent views. The P decisions apply only to the named elevation and period in [review.json](review.json). See [Merchant's House from French Street](https://commons.wikimedia.org/wiki/File:Medieval_Merchant%27s_House_Front_View.jpg), [Tudor House from the square](https://commons.wikimedia.org/wiki/File:Tudor_House,_Southampton.jpg) and [St Michael's parish photographs](https://www.stmichaels1070.org.uk/photos.htm). The rear wings, the fine joinery, the masonry finish and the wider streetscape are not certified. Compare the barrel and hoist, the four gables and projecting floors, and the west tracery and blue door.
4. Model the memorial garden, Holyrood gates, stone arches, clock details, signage, glazing, awnings, lamp, tree, railings and kiosk. The Holyrood gate replaces two continuous barrier runs. The scoped mesh subtraction checks 840 obsolete boundary triangles separately. The Gothic doorway opens to the chancel court. Recessed storefronts and the castle wall arcade remain visual details, not traversable interiors.
5. Save a fresh map, reopen it in another UE process and check 313 before and after pairs. These cover 283 ID cameras, 26 detail views, two Holyrood angles, the district and a control outside Old Town. The automatic views sometimes show rear walls, neighbouring roofs or occlusion. Prefer a detail camera where available. Visual checks targeted the landmarks, suspect roofs, selected streets and changed camera views. The automated file checks do not certify every individual facade.

## Decisions

| Grade | Parent | Revised |
| --- | ---: | ---: |
| Photographically Matched | 0 | 3 |
| Recognisable | 6 | 38 |
| Approximate | 275 | 241 |
| Suspect | 2 | 1 |

An edit alone never promotes an ID. All new decisions are explicit. Old fit metrics, flags, parent references and the preceding grades can be inspected alongside the new measurements. The 198 edited IDs include seven body replacements with foundations retained. The other 191 are additive. Geometry is in local east, north and ODN metres. The exporter verifies the archived GLB and FBX inputs, exact removed triangle multisets and retained corner attributes. The drive grid gains 22 blocked cells on previously open ground without changing roads or parking.

| Camera | Site | Median v2 error (m) | Median revised error (m) |
| --- | --- | ---: | ---: |
| O018 | Gate range next to God's House Tower | 0.80 | 0.44 |
| O038 | Royal Pier | 2.63 | 0.40 |
| O058 | Bugle Street by Register Office | 3.06 | 0.59 |
| O089 | Medieval Merchant's House | 0.71 | 1.07 |
| O163 | Tudor House | 1.28 | 0.87 |
| O164 | St Michael's Church | 0.68 | 0.52 |
| O204 | The Quays | 2.74 | 0.70 |

These are per-ID vertical ray tests against valid Environment Agency one-metre cells on the inset polygon. The comparator uses the original indexed v2 body plus new geometry, or just the replacement body. It excludes other IDs, trees, foundations and independent parent study layers. In particular the O167 result cannot assess the inherited custom clock tower. The baseline is the archived v2 mesh for this measurement and SurveyParade01 for screenshots. The LiDAR informed the fits, so these are residuals against that survey, not independent validation. Roof checks require at least eight hits, 90 percent coverage, median absolute error at most 2 m and at most 25 percent over 3 m. Exceptions to promotion are explained individually. The merchant house has a worse median but fewer errors over 3 m and a much better match to the photographed hoist and gable. Bugle Street has 27 of 170 samples outside 3 m. Its number and rear use remain unconfirmed.

The study does not establish photorealism, frame rate or GPU memory performance. The first follow-up should cover the remaining uncertain shopfronts, the eastern blocks and Town Quay deck heights. Inspect bright flat side walls, over-dark railings and overly uniform glazing in daylight. Do not infer side openings or future commercial tenants from adjacent properties.

## Reproduce on a prepared workstation

Start at the repository root with the complete local SurveyParade01 authoring and target content, its audit and inventory, the original v2 report and GLB, generated FBX files and manifests from earlier studies, the project Python environment and Blender Python in runs/street-venv. The GitHub release alone does not include the preceding Unreal study maps. Keep the pinned parent available. Choose a fresh level name for every build. Generate the pin once, or reuse the original pin when the parent audit hash is unchanged.

```powershell
$py = '.venv/Scripts/python.exe'
$scope = '.agents/skills/cityforge-improve-area/scripts/scope.py'
$level = 'SurveyOldTown06'
if (!(Test-Path runs/oldtown/baseline.json)) {
    & $py $scope --level SurveyParade01 --area OldTown --out runs/oldtown/baseline.json
}
& scripts/unreal/run_oldtown.ps1 -Level $level -Baseline
& scripts/unreal/run_oldtown.ps1 -Level $level
& $py scripts/audit/oldtown_review.py $level
& $py $scope --level $level --verify runs/oldtown/baseline.json
& $py -m pytest tests/ocean -q
```

Stop on any failed check. Inspect the gallery, including the Holyrood opening, the Titanic return sign and the upper Forest View terrace. The automatic capture checks verify image size and luminance. Rerender a subset with `-Recapture -Cameras Detail163_Detail164`. Changes to cameras require matching baseline captures. Verify a new review before moving to the next export because the FBX work directory is shared.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
& scripts/unreal/install_finish.ps1 -Level $level -Project $project -CheckDrive -UpdateShortcut
& scripts/unreal/photo_shortcut.ps1 -Level $level
```

The installer checks inherited hashes, the map, ground and 17 mesh packages. It verifies 16 drive tests before switching the existing drive shortcut. See runs/oldtown/index.html for the interactive comparison, runs/oldtown/LEVEL/old-town.csv for the district register and runs/quality/LEVEL/all-buildings.html for the full city. Replace LEVEL with the selected map name. The Old Town gallery points at the most recently published review. All images and generated review files remain local.
