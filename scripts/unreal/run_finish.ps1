# Run from a prepared SurveyVillage03 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyFinish[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$Recapture
)
$ErrorActionPreference='Stop'
$base='SurveyVillage03'
function Invoke-FinishPass($Map,$Script,$Mode,$Success,[switch]$Detail) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Finish-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=finish -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
    if ($Detail){$options+=' -CFShadowDetail'}
    Write-Output "Running $Map $Mode"
    $run=Start-Process -FilePath $Editor -ArgumentList $options -WindowStyle Hidden -PassThru -Wait
    $path="unreal/CityForge/Saved/Logs/$log"
    if ($run.ExitCode -ne 0 -or !(Select-String -Quiet -SimpleMatch $Success $path) -or
        (Select-String -Quiet 'Failed to compile Material|: Error:|Fatal error' $path)){throw "Review $path"}
    if ($Script -eq 'finish_profile'){
        Copy-Item "runs/finish/$Map/performance.json" "runs/finish/$Map/perf-$Mode.json"
    }
}
Push-Location "$PSScriptRoot/../.."
try {
    $project=(Resolve-Path 'unreal/CityForge/CityForge.uproject').Path
    $py=(Resolve-Path '.venv/Scripts/python.exe').Path
    $exists=Test-Path "unreal/CityForge/Content/CityForge/$Level"
    if ($exists -ne $Recapture.IsPresent){throw 'Use a fresh name to build or -Recapture for an existing map'}
    & $py scripts/audit/finish_views.py
    if ($LASTEXITCODE){throw 'Missing Village views'}
    if (!$Recapture){
        & $py scripts/unreal/finish_maps.py
        if ($LASTEXITCODE){throw 'Material bake failed'}
        & runs/street-venv/Scripts/python.exe scripts/unreal/finish_windows.py
        if ($LASTEXITCODE){throw 'Window geometry check failed'}
        Invoke-FinishPass $Level finish_level build "Finish saved $Level 30 components"
    }
    Invoke-FinishPass $base compare_building before 'Building capture complete'
    Invoke-FinishPass $Level compare_building after 'Building capture complete'
    Invoke-FinishPass $Level compare_building shadows 'Building capture complete' -Detail
    Invoke-FinishPass $base finish_profile repeat "Finish profile complete $base"
    Invoke-FinishPass $Level finish_profile street "Finish profile complete $Level"
    Invoke-FinishPass $Level finish_profile detail "Finish profile complete $Level" -Detail
    & $py scripts/audit/finish_review.py $Level
    if ($LASTEXITCODE){throw 'Capture verification failed'}
    & node scripts/audit/test_finish.mjs
    if ($LASTEXITCODE){throw 'Browser verification failed'}
} finally { Pop-Location }
