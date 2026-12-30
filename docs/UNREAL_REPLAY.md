# Reproduce the Southampton UE 5.9 review

Use this branch with the generated data in the [v2 release](https://github.com/VasilyShcherbinin/CityForge/releases/tag/southampton-ue-v2). Run PowerShell from a clean checkout of the integration commit. The installer refuses to overwrite existing destinations. Keep the CityForge editor closed during batch jobs. The separate SouthamptonMap editor can stay open. Batch jobs disable their own MCP listener.

On this branch, [build the CityForgeDrive module](UNREAL_DRIVE.md#rebuild) before the first editor launch. The optional driving map comes after CityDetail.

## Stage and verify

```powershell
$base = 'https://github.com/VasilyShcherbinin/CityForge/releases/download/southampton-ue-v2'
New-Item -ItemType Directory -Path runs/v2 -Force | Out-Null
foreach ($file in 'SHA256SUMS.txt','Southampton-UE.zip','Southampton-Viewer.zip') {
    curl.exe -fsSL --retry 2 -o "runs/v2/$file" "$base/$file"
    if ($LASTEXITCODE) { throw $file }
}
foreach ($file in 'Southampton-UE.zip','Southampton-Viewer.zip') {
    $expected = (Get-Content runs/v2/SHA256SUMS.txt | Where-Object { $_.EndsWith("  $file") }) -split '\s+'
    if ((Get-FileHash "runs/v2/$file").Hash -ne $expected[0]) { throw $file }
}
if (Test-Path unreal/CityForge/Data) { throw 'Use a clean data destination' }
tar -xf runs/v2/Southampton-UE.zip -C unreal CityForge/Data
if ($LASTEXITCODE) { throw 'Data extraction failed' }
tar -xf runs/v2/Southampton-Viewer.zip -C runs/v2
if ($LASTEXITCODE) { throw 'Viewer extraction failed' }
python unreal/CityForge/Content/Python/cityforge_import.py --check --full
if ($LASTEXITCODE) { throw 'Manifest mismatch' }
```

Verified UE ZIP SHA-256 was `2c0915f839a8c5c7fa654fe97a4ce3917e7453f8907e161dbd1d1d211b5d102d`. Viewer was `1ff88adb3705a1a3dacc56ea40a5095c698d58a8473c875268568661eef92602`. Only Data comes from the UE ZIP. Use the tracked project and scripts for integration. For the procedural regeneration path see [the handover](UNREAL_HANDOVER.md).

## Build once and capture separately

The launcher defaults to D:\UE_5.9. Pass -Editor with the full executable path on another installation. Use an interpreter with NumPy and Pillow for normals. The original machine used the local Anaconda interpreter. The repository's uv environment can also supply these dependencies.

```powershell
function Invoke-CityForgeReview([string]$Map, [switch]$Build) {
    $options = @('-Map', $Map)
    if ($Build) { $options += '-Build' }
    powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run.ps1 @options
    if ($LASTEXITCODE) { throw "Check unreal/CityForge/Saved/Logs/CityForge.log for $Map" }
}
Invoke-CityForgeReview Marina -Build
Invoke-CityForgeReview Marina
Invoke-CityForgeReview Southampton -Build
Invoke-CityForgeReview Southampton
& "$HOME\anaconda3\python.exe" scripts/unreal/normals.py
if ($LASTEXITCODE) { throw 'Normal generation failed' }
Invoke-CityForgeReview ClearDay -Build
Invoke-CityForgeReview ClearDay
Invoke-CityForgeReview Flight
```

On this workstation the first two builds used the release DefaultEngine.ini. For the original SM5 comparison in a clean checkout, use that file for the Marina and Southampton steps, then restore the integration version before ClearDay. The following optional commands preserve the integration file outside the project. Skip them to compare all levels on SM6.

```powershell
$config = 'unreal/CityForge/Config/DefaultEngine.ini'
Copy-Item $config runs/v2/IntegrationEngine.ini
git show southampton-ue-v2:unreal/CityForge/Config/DefaultEngine.ini | Set-Content $config -Encoding ascii
# Run the Marina and Southampton steps here, then restore before ClearDay.
Copy-Item runs/v2/IntegrationEngine.ini $config
```

The outputs live in unreal/CityForge/Saved/Review by level, with audit.json, timings.json and PNGs. Each capture run replaces its own named stills. To summarize a single full capture, run the next commands immediately after Southampton or ClearDay. The CSV files are ordered by capture time.

```powershell
$csv = (Get-ChildItem unreal/CityForge/Saved/Profiling/CSV/*.csv | Sort-Object LastWriteTime | Select-Object -Last 4).FullName
python scripts/unreal/profile_summary.py @csv
$ffmpeg = 'C:\Program Files\SteelSeries\GG\apps\moments\ffmpeg.exe'
& $ffmpeg -framerate 24 -i 'unreal/CityForge/Saved/Review/Flight/%04d.png' -frames:v 192 -c:v h264_nvenc -b:v 20M -pix_fmt yuv420p -movflags +faststart runs/v2/OceanVillage.mp4
npm.cmd install --prefix runs/v2 --ignore-scripts --no-audit --no-fund playwright-core@1.55.0
node scripts/unreal/viewer_reference.mjs
```

The browser pass uses locally installed Chrome. Open [the slider](unreal-review.html) from disk. Do not distribute source photographs without checking [the study credits](../studies/ocean-village/README.md).

## Install in SouthamptonMap

Use a 5.9 target configured for DX12 SM6, Lumen, extended exposure and virtual shadows. The following command creates Content/CityForge in the target. It copies only the generated packages for Marina, Southampton and ClearDay. ClearDay references Southampton. Keep their package paths intact.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/install_levels.ps1 -Project "$HOME\Documents\Unreal Projects\SouthamptonMap\SouthamptonMap.uproject"
```

Open /Game/CityForge/ClearDay/L_ClearDay and pilot View_Hotel. The same operation through Unreal MCP uses EditorToolset.LevelToolset.LoadLevel with unsavedChangesPolicy set to Fail. Check the projectName in the initialize response before sending commands. If the editor was open during the copy, rescan /Game/CityForge first. Wait for material compilation and viewport refresh before switching cameras. The installer does not change project defaults, copy caches or enable new plugins in SouthamptonMap. The source CityForge project owns the regeneration scripts.
