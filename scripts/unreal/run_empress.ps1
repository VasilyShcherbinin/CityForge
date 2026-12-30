# Compare an Empress revision against Drive or a Quay revision against Empress03.
param(
    [ValidatePattern('^(Empress|Quay|Survey)[A-Za-z0-9]*$')][string]$Level='Empress03',
    [string]$Editor='D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe',
    [switch]$Fetch,
    [switch]$Recapture
)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\..\.."
$repo=(Get-Location).Path
$project="$repo\unreal\CityForge"
$env:PYTHONUTF8='1'
$py='.venv/Scripts/python.exe'
$bpy='runs/street-venv/Scripts/python.exe'
$spec='studies/ocean-village/empress.json'
$geo='unreal/CityForge/Saved/Empress/geometry.npz'
$out='runs/empress'
$study='empress'
$family='Empress'
$parent='Drive'
$id='way/31119372'
if ($Level.StartsWith('Quay')) {
    $family='Quay'
    $study='quay'
    $parent='Empress03'
    $out='runs/quay'
    $geo='unreal/CityForge/Saved/Quay/pilgrim.npz'
    $id='way/96921758'
}
if ($Level.StartsWith('Survey')) {
    $study='suspects'
    $family='Survey'
    $parent='Quay03'
    $out='runs/suspects'
}
function Invoke-EmpressEditor($Script,$Name,$Marker) {
    $log="$project\Saved\Logs\$family$Name.log"
    $start=Get-Date
    $arguments=@(
        ('"{0}\CityForge.uproject"' -f $project),
        ('-ExecutePythonScript="{0}\{1}.py"' -f $PSScriptRoot,$Script),
        "-CFLevel=$Name -CFStudy=$study -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log=$family$Name.log"
    )
    $proc=Start-Process -FilePath $Editor -ArgumentList $arguments -Wait -PassThru -WindowStyle Hidden
    if ($proc.ExitCode -ne 0 -or (Get-Item $log).LastWriteTime -lt $start -or
        !(Select-String -Path $log -SimpleMatch $Marker -Quiet)) { throw "Review $log" }
    if ($Script -eq 'compare_building') {
        foreach ($pose in (Get-Content "$out/poses.json" -Raw | ConvertFrom-Json)) {
            $file=Get-Item "$out/$Name/$($pose.name).png"
            if ($file.LastWriteTime -lt $start -or !$file.Length) {throw "Stale capture $file"}
        }
    }
}
if ($Level.StartsWith('SurveyVillage')) {
    $study='village'
    $family='SurveyVillage'
    $parent='Survey03'
    $out='runs/village'
    & $py scripts/audit/village_views.py
    if ($LASTEXITCODE) {throw 'Check village cameras'}
    if (!$Recapture) {
        if (Test-Path "$project/Content/CityForge/$Level") {throw 'Use a fresh revision'}
        & $bpy scripts/unreal/village_export.py
        if ($LASTEXITCODE) {throw 'Village export failed'}
        Invoke-EmpressEditor empress_level $Level "SurveyVillage level saved $Level"
    }
    & $py scripts/audit/village_roofs.py
    if ($LASTEXITCODE) {throw 'Check village geometry'}
    Invoke-EmpressEditor compare_building $parent 'Building capture complete'
    Invoke-EmpressEditor compare_building $Level 'Building capture complete'
    & $py scripts/audit/village_review.py $Level
    if ($LASTEXITCODE) {throw 'Check review inputs'}
    return
}
if ($study -eq 'suspects') {
    & $py scripts/audit/suspects.py
    if ($LASTEXITCODE) {throw 'Check Quay03 and v2 inputs'}
    & $py scripts/audit/survey_views.py
    if ($LASTEXITCODE) {throw 'Check camera selection'}
    if (!$Recapture) {
        if (Test-Path "$project/Content/CityForge/$Level") {throw 'Use a fresh revision'}
        & $bpy scripts/unreal/survey_export.py
        if ($LASTEXITCODE) {throw 'Survey export failed'}
        Invoke-EmpressEditor empress_level $Level "Survey level saved $Level"
    }
    & $py scripts/unreal/survey_ground.py $Level
    if ($LASTEXITCODE) {throw 'Ground revision failed'}
    & $py scripts/audit/suspects.py --revised
    if ($LASTEXITCODE) {throw 'Roof test failed'}
    Invoke-EmpressEditor compare_building $parent 'Building capture complete'
    Invoke-EmpressEditor compare_building $Level 'Building capture complete'
    & $py scripts/audit/survey_review.py $Level
    if ($LASTEXITCODE) {throw 'Review generation failed'}
    return
}
$extra=@()
if ($Fetch) { $extra+='--fetch' }
if ($study -eq 'quay') { & $py scripts/audit/quay.py @extra }
else { & $py scripts/audit/photo_pose.py $spec $out @extra }
if ($LASTEXITCODE) {throw 'Check source images and camera controls'}
if (!$Recapture) {
    if (Test-Path "$project/Content/CityForge/$Level") {throw 'Build into a fresh revision'}
    if ($study -eq 'quay') { & $bpy scripts/unreal/exclude_quay.py }
    else { & $bpy scripts/unreal/exclude_empress.py runs/v2/glb/CityForge }
    if ($LASTEXITCODE) {throw 'Envelope subtraction failed'}
    if ($study -eq 'quay') { & $bpy scripts/unreal/quay_export.py }
    else { & $bpy scripts/unreal/empress.py }
    if ($LASTEXITCODE) {throw 'New mesh export failed'}
    Invoke-EmpressEditor empress_level $Level "$family level saved $Level"
}
& $py scripts/audit/roof_compare.py $id $geo "$out/roof.json"
if ($LASTEXITCODE) {throw 'Roof test failed'}
Invoke-EmpressEditor compare_building $parent 'Building capture complete'
Invoke-EmpressEditor compare_building $Level 'Building capture complete'
if ($study -eq 'quay') {
    & $py scripts/audit/quay.py --compare $Level
    if ($LASTEXITCODE) {throw 'Review Quay views before regrading'}
    Write-Output "$repo\runs\quay\index.html"
    return
}
& $py scripts/audit/facade_compare.py $spec $out $geo $Level
if ($LASTEXITCODE) {throw 'Profile comparison failed'}
& $py scripts/audit/quality.py --drive --revision $out
if ($LASTEXITCODE) {throw 'Review results before regrading'}
Write-Output "$repo\runs\empress\index.html"
