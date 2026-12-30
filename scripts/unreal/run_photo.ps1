# Run from a prepared SurveyTide03 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^Survey(?:Photo|Fronts)[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$Recapture
)
$ErrorActionPreference='Stop'
$base='SurveyTide03'
$study='photo'
$flags=@()
if ($Level.StartsWith('SurveyFronts')){
    $base='SurveyPhoto05'
    $study='fronts'
    $flags=@('--fronts')
}
function Invoke-PhotoPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Study-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy='+$study+' -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
    Write-Output "Running $Map $Mode"
    $run=Start-Process -FilePath $Editor -ArgumentList $options -WindowStyle Hidden -PassThru -Wait
    $path="unreal/CityForge/Saved/Logs/$log"
    if ($run.ExitCode -ne 0 -or !(Select-String -Quiet -SimpleMatch $Success $path) -or
        (Select-String -Quiet 'Failed to compile Material|: Error:|Fatal error' $path)){throw "Review $path"}
}
Push-Location "$PSScriptRoot/../.."
try {
    $project=(Resolve-Path 'unreal/CityForge/CityForge.uproject').Path
    $py=(Resolve-Path '.venv/Scripts/python.exe').Path
    $exists=Test-Path "unreal/CityForge/Content/CityForge/$Level"
    if ($exists -ne $Recapture.IsPresent){throw 'Use a fresh name to build or -Recapture for an existing map'}
    & $py scripts/audit/photo_views.py @flags
    if ($LASTEXITCODE){throw 'Missing camera inputs'}
    & $py scripts/audit/photo_sources.py
    if ($LASTEXITCODE){throw 'Missing supplementary photos'}
    & $py scripts/unreal/photo_homes_refs.py
    if ($LASTEXITCODE){throw 'Missing photos'}
    if (!$Recapture){
        & runs/street-venv/Scripts/python.exe scripts/unreal/photo_export.py @flags
        if ($LASTEXITCODE){throw 'Geometry validation failed'}
        Invoke-PhotoPass $Level photo_level build "Photo saved $Level"
    }
    Invoke-PhotoPass $base compare_building before 'Building capture complete'
    Invoke-PhotoPass $Level compare_building after 'Building capture complete'
    & $py scripts/audit/photo_review.py $Level
    if ($LASTEXITCODE){throw 'Capture verification failed'}
    & node scripts/audit/test_photo.mjs @flags
    if ($LASTEXITCODE){throw 'Browser verification failed'}
} finally { Pop-Location }
