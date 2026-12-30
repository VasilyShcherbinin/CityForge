# Phase 2 | Above Bar Street and Guildhall Square

[Ten comparisons](../../runs/portrait/index.html) | [Contact sheet](../../runs/portrait/before-after.jpg) | [Roof](../../runs/portrait/angles/SurveyPortrait02/Tower.png) | [Square](../../runs/portrait/angles/SurveyPortrait02/Square.png) | [Verification](../../runs/portrait/SurveyPortrait02/verified.json)

SurveyPortrait02 derives from [SurveyBenchmark04](benchmark.md). It adds 58,662 triangles across eight meshes. Three replacement meshes remove 46 backing and window triangles to open the two shops. The exporter checks every retained corner against the earlier FBX, including the four glazing UV sets. Original files remain unchanged. The map keeps the Phase 1 lighting, exposure, weather, instance groups, terrain and driving grid. Only the front layer of translucent reflections gets a higher quality setting.

## Photographic evidence and visual review

The source registers document the viewpoints, credits, dates, local hashes and inferred details. Reference photos informed the geometry and remain outside source control. Render cameras approximate street viewpoints. They are suitable for comparing model revisions but do not reproduce exact photographic poses. No quality grade or current tenant record has changed.

| Site | Frames | Findings |
| --- | --- | --- |
| [Guildhall and Civic Centre](portrait-guildhall.md) | B03, B06 | Seven photos informed the stone courses, window bars, side wings, arches, entrance doors and roof. The portico stone joints were too dark on the first trial. A second pass softened them. The shallow copper roof sits behind the ledge at street level. Both elevated renders confirm its position. The flanking archways remain shallow and the rear roofs and belfry still look simplified from above. |
| [Prudential Buildings](portrait-prudential.md) | B01, B07, B09 | Four photos informed the gables, paired windows, entrance ornament and projecting bays. The two shops have modelled rooms with counters, shelving, display lighting and translucent panes. Reflections remain subtle in the frontal view. The interior plans, products, sign graphics and ambient light are illustrative. There is no gameplay access. |
| [Park House](portrait-park.md) | B02, B05, B10 | Four views support the changed upper windows, tiled projection, blind panels and corner signage. The street tree hides part of the frontage at B10. B02 shows the window divisions more clearly. |
| Former White House, way/168802132 | B04, B08 | The [earlier white frontage](https://www.pubsgalore.co.uk/pubpictures/54772/) and [dark Cafe Parfait frontage](https://camra.org.uk/pubs/cafe-parfait-southampton-188587) show red brick lintels, a strong cornice, blinds, column capitals and a framed menu case. The new layer adds sills, individual lintel bricks, pipes, mouldings, blinds, alarm boxes and a menu case. The later colour scheme follows Phase 1. A lamp partly obscures the middle bay from B08. |
| Slug & Lettuce, way/251422065 | B01, B09 | Three burgundy canvas awnings follow [Pete Horn's 2012 photograph](https://camra.org.uk/pubs/slug-lettuce-southampton-188780). The later Phase 1 fascia is retained. This mixes periods. |

### Additional photo records

Reviewed 30 December 2026. Dates below distinguish site publication from capture. No reuse licence is assumed for these references. They were viewed locally and no photographic textures are distributed.

| Local evidence | Credit | SHA-256 |
| --- | --- | --- |
| runs/centre/top/cafe.jpg | john mcgraw, Pubs Galore 9101, submitted 28 March 2007. Capture date unknown. Reused Centre evidence. | 3718dad43382dfb42fa6161f52e62820ccc1f0c81f93bdf070e3f9b58b74d9a1 |
| runs/portrait/camra.jpg | CAMRA Southern Hampshire, published 30 October 2012. Photographer and capture date unconfirmed. Same close view as the earlier Centre study. | 8ea1bfe09db54b59f419e5938770888bdf5554d0f1938408d9d2b98c4961c60d |
| runs/portrait/slug.jpg | Pete Horn, CAMRA, dated 30 October 2012. | 05a989849d2cc41b35a313e91ddf7dea109fc8dd48cc83b1495aaffb25159d1f |

## Cost

Matched offscreen Unreal 5.9 editor sessions on an RTX 4090 and i7-14700K. The first five cameras each use 180 frames at 1270 x 830, 100% resolution, a gentle yaw sweep and a 72 fps cap. The 3200 x 2400 stills are separate. Peak local GPU memory was 4,242 MB before and 4,266 MB after. These small timing differences come from one run per map and may include run-to-run variation. They cannot predict full-screen driving performance.

| Median GPU ms | B01 | B02 | B03 | B04 | B05 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Phase 1 | 9.53 | 7.97 | 10.15 | 5.15 | 7.04 |
| Phase 2 | 9.78 | 7.96 | 10.22 | 5.16 | 7.34 |

## Replay

Use the prepared Windows workspace, including the [Phase 1 inputs](benchmark.md#reproduction), SurveyBenchmark04 and the matching Saved/Centre files. Use a new suffix for a fresh map. From the repository root run the following commands.

~~~powershell
$level = 'SurveyPortrait03'
$runner = 'scripts/unreal/run_portrait.ps1'
powershell -NoProfile -ExecutionPolicy Bypass -File $runner -Level $level -Baseline -Profile
powershell -NoProfile -ExecutionPolicy Bypass -File $runner -Level $level -Profile
powershell -NoProfile -ExecutionPolicy Bypass -File $runner -Level $level -RoofOnly
.venv/Scripts/python.exe scripts/audit/portrait_review.py $level
node scripts/audit/test_benchmark.mjs --portrait
.venv/Scripts/python.exe -m pytest tests/ocean -q
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
~~~

Use -Recapture with the same staged exports and existing map for stills, or -ProfileOnly to repeat timings. Each editor pass runs independently. The installer checks dependencies, transfers the 16 verified files and runs the existing 16 drive checks before replacing Drive Southampton. The previous shortcut is backed up in the run directory. The Citywide Quality shortcut continues to display the existing building register.
