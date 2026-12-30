# Run from a prepared SurveyFinish03 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyRealm[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$Recapture
)
$ErrorActionPreference='Stop'
$base='SurveyFinish03'
function Invoke-RealmPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Study-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=realm -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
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
    & $py scripts/unreal/realm_views.py
    if ($LASTEXITCODE){throw 'Missing Village views'}
    if (!$Recapture){
        & $py scripts/unreal/realm_maps.py
        if ($LASTEXITCODE){throw 'Material bake failed'}
        & $py scripts/unreal/realm_layout.py
        if ($LASTEXITCODE){throw 'Street layout failed'}
        & runs/street-venv/Scripts/python.exe scripts/unreal/realm_export.py
        if ($LASTEXITCODE){throw 'Street geometry check failed'}
        Invoke-RealmPass $Level realm_level build "Realm saved $Level"
    }
    Invoke-RealmPass $base compare_building before 'Building capture complete'
    Invoke-RealmPass $Level compare_building after 'Building capture complete'
    Invoke-RealmPass $base finish_profile repeat "Finish profile complete $base"
    Invoke-RealmPass $Level finish_profile street "Finish profile complete $Level"
    & $py scripts/audit/realm_review.py $Level
    if ($LASTEXITCODE){throw 'Capture verification failed'}
    & node scripts/audit/test_finish.mjs --realm
    if ($LASTEXITCODE){throw 'Browser verification failed'}
} finally { Pop-Location }
