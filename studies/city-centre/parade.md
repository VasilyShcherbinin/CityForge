# Above Bar Street in Unreal

[City Centre audit](../../runs/quality/SurveyParade01/index.html) · [Compare Unreal renders](../../runs/parade/SurveyParade01/compare.html) · [Photographs and site notes](three/README.md) · [Verification](../../runs/parade/SurveyParade01/verified.json) · [Roof checks](../../runs/parade/SurveyParade01/roof.json)

SurveyParade01 is a separate level in the CityForge authoring project. Open `/Game/CityForge/SurveyParade01/L_SurveyParade01`. The parent is SurveyStation06, which includes the police station entrance. The Three.js version remains available in [Centre01](../../runs/three/Centre01/index.html). The driving installation and desktop shortcuts still use SurveyStation06.

## What changed

The City Centre register has 27 P and 219 B grades. Of the 20 reviewed frontages, 19 moved from B to P. [Mikes News](../../runs/parade/SurveyParade01/compare.html#news) remains B because the right-hand lettering and boundary are uncertain. P covers the public elevation at the date in the evidence notes. The references span several trading periods. The audit displays the photographed premises and keeps the original register names searchable.

The [Tudor Buildings view](../../runs/parade/SurveyParade01/compare.html#Tudor) shows the paired gables and reception door. [90–96 Above Bar](../../runs/parade/SurveyParade01/compare.html#Bank) shows the bank's tiled frontage and three cash machines. [The northern parade](../../runs/parade/SurveyParade01/compare.html#Parade) shows new projecting windows, fascia lettering, shutter, awning and park railings.

- The shared Three.js cut retires 23,978 triangles across 16 inherited batches and sets back the high edge of the O’Neill’s roof. Retained vertex positions, colours, normals and UVs are checked during export. Four previously discarded degenerate triangles remain excluded by the importer.
- Six new mesh batches contain 245,074 triangles, including 229 sign panels packed into one 4096 × 4096 texture. Brick and stone use the existing scanned materials. The glazing is reflective and dark. Some interiors are simplified, and deep shadows appear at the edges of Beatnik's brickwork. Unreal reported near-zero tangents or binormals on four inherited batches and the enamel batch. Those materials do not rely on the new sign UVs.
- One procedural tree, both bark and foliage, was removed to clear the lamp and restriction plate outside the Scholars Arms. All other recorded tree positions and scales, instance counts, the sky and the drive grid were checked after reopening. The new low vertices missed road and parking cells. Small props are visual only. No standalone driving test or installation was performed.
- The 45 paired cameras cover 20 fronts, 20 obliques, three street groups, one roofline and a [police station control](../../runs/parade/SurveyParade01/after/Entrance.jpg). All 20 reviewed records passed the roof screen at full inset coverage. Across 2,556 inset samples, 326 differ by more than 3 m. This measures fit against the modelling survey. The JSON separates absolute ODN and relative heights.

## Replay in a prepared checkout

Use a fresh level name for a new build. The pin at `runs/parade/baseline.json` was made with the CityForge area skill's `scope.py --level SurveyStation06 --area CityCentre --out runs/parade/baseline.json`. The original Three.js scene, authoring assets and verified parent are required.

```powershell
$level = 'SurveyParade02'
./scripts/unreal/run_parade.ps1 -Baseline
./scripts/unreal/run_parade.ps1 -Level $level
.venv/Scripts/python.exe scripts/audit/parade_roofs.py $level
.venv/Scripts/python.exe scripts/audit/parade_review.py $level
```

Inspect the matched cameras and evidence before publishing grades. Update the decisions if the visible fit changes. Then run the following checks and verify the original pin with the area skill.

```powershell
.venv/Scripts/python.exe scripts/audit/parade_review.py $level --publish
node scripts/three/check_review.mjs $level
```
