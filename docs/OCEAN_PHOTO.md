# Ocean Village photographic review

The driving shortcut now selects [Pass 4B](OCEAN_FRONTS.md). For the earlier Pass 4 comparison, open `/Game/CityForge/SurveyPhoto05/L_SurveyPhoto05` in SouthamptonMap using Unreal Editor 5.9. The [Tide03 parent](OCEAN_TIDE.md) remains available.

[Compare a building](../runs/photo/index.html) · [Before and after](../runs/photo/before-after.png) · [Quality map](../runs/quality/SurveyPhoto05/index.html) · [Package and image hashes](../runs/photo/SurveyPhoto05/verified.json)

## Scope and decisions

SurveyPhoto05 has 23 matched public elevations and 301 open reviews. Of the open reviews, 93 have local pictures with discrepancies, partial coverage or uncertain address identification. The other 208 need local photographs. Use the comparison browser filters to separate them.

The register contains 324 standing buildings including the approaches. Two historic plots stay outside the grading pass. The city audit retains all 4,978 IDs. A local image is available for 116 buildings. Some photographs show several buildings or an older condition. The other 208 have source links or study notes, often an aerial or a street sample. Those cannot establish an address match.

P means **Photographically Matched** for the recorded public elevation. The reviewer must identify the building and compare the visible massing, levels, opening groups, material palette and distinctive features in Unreal. The image and review must cover the specific building. Notes record residual differences and unobserved sides. P says nothing about an unobserved rear, an interior, current occupancy or absolute photorealism. Photos used in modelling do not provide independent validation.

The [decisions](../studies/ocean-village/photo-review.json) name the photographed elevation, source digest, reasons and limits for every pass. The [input digests](../studies/ocean-village/photo-inputs.json) bind these judgements to the added geometry, address ranges and camera set. A changed input returns the register to review. Reassess the relevant images before refreshing these digests. The review site also shows earlier [terrace](../studies/ocean-village/photo-terrace-review.json) and [Terminus](../studies/ocean-village/photo-terminus.json) observations where the latest review has no replacement note.

## Changes to inspect

- [Andes Close](../runs/photo/index.html#way/184996724) has a mirrored entrance and stair at number 12. Two gables move from 12 and 9 to 11 and 8. The front edits preserve the back, footprint and foundations. See the [house study](../studies/ocean-village/photo-homes.md).
- Captains Place now distinguishes projecting pale porches, tiled canopies, arched infills and different garage positions. Some short or split frontages still need complete replacements. Atlantic Close needs the missing dormers and balcony projections. Pacific Close still needs roof and bay corrections. Alcantara Crescent needs paired stair and gable checks.
- [Canute Chambers](../runs/photo/index.html#way/184356108) has railings, piers, sash details and arch segments. Three unverified tree placements from the street pass obscured photographed frontages. The revision removes their matching bark and foliage instances after verifying their coordinates. See the [Canute study](../studies/ocean-village/photo-canute.md).
- [Solent Sky](../runs/photo/index.html#way/31861783) has smooth metal transitions at the curved shoulders, service fittings and a simplified enamel badge. The vault remains too opaque.
- [Terminus Terrace](../runs/photo/index.html#way/368688591) has twelve revised porch, room and balcony fronts and a separate entrance study at College Keep. At the bend, a single repeated module is still an estimate.
- The [waterfront study](../studies/ocean-village/photo-waterfront.md) covers the upper decks, glazing and terrace details. The towers need closer photographs. Harbour Lights still needs the roof louvres and entrance glazing corrected.

## Verification

The geometry index covers 161 footprints with 110,902 triangles in nine new meshes. Eight existing mesh actors take revised copies. The exporter retires exactly 184 gable faces and reflects 1,162 existing front triangles at number 12, in addition to reflecting the affected new details. It verifies retained face attributes and checks all four glazing UV channels. Source assets remain unchanged.

The two large legacy marina meshes included invalid corner normals on 20 stone faces and two glass faces. The export now replaces only missing directions with the flat face direction. The fifth import clears the zero-normal and degenerate-basis warnings. Unreal still reports near-zero tangents and binormals on those two meshes. Inspect grazing reflections before treating their shading as final.

The reviewer compares 357 camera pairs, including 324 address inspections, ten study angles, four fitted photographs and 19 contextual views. Street cameras use footprint edges, entrance geometry and sightline checks. Some are oblique or elevated. Cars, foliage and adjoining buildings can obscure features. Capture counts are coverage checks. Acceptance requires a visual comparison. The same daylight, driving ground file and parent materials remain in use. This is a façade review with no new frame-time benchmark.

## Reproduction

Start at the repository root with the prepared v2 model, [SurveyVillage03](OCEAN_VILLAGE.md) audit and geometry, Finish03, Realm03 and Tide03 inputs. Keep their saved FBX manifests, the realm layout, street Python environment and the local Playwright setup. The photo cache is for local inspection only. See [house sources](../studies/ocean-village/photo-homes.json) and [supplementary sources](../studies/ocean-village/photo-extras.json). External sites can change or withdraw images. The fetch scripts check recorded hashes. The optional Consulate, Marsh, College Keep and remaining historic photos use the local caches referenced in the studies. The browser falls back to the source link when those optional files are absent.

```powershell
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/run_photo.ps1 -Level SurveyPhoto06
```

Choose a fresh name for each build. The runner starts separate offscreen Unreal processes to save and reopen the level. Use `-Recapture` only with the corresponding existing export. To rerun the review alone with the current saved export, run the following commands.

```powershell
.venv/Scripts/python.exe scripts/audit/photo_review.py SurveyPhoto05
node scripts/audit/test_photo.mjs
.venv/Scripts/python.exe -m pytest tests/ocean -q
```

After visual review install the selected revision. The installer validates parent packages, all new files, the driving plugin and 16 in-game checks. It backs up the existing driving shortcut under the revision's local review directory.

```powershell
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject" -Level SurveyPhoto05 -UpdateShortcut
```

To switch an existing CityForge quality shortcut after the browser test, use `powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/photo_shortcut.ps1 -Level SurveyPhoto05`. The old shortcut is backed up beside the drive shortcut. Local browser reviews are stored per study revision. Open the previous report to access its saved notes.

No photographs, generated packages or Unreal caches belong in the commit.
