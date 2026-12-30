# Run from a prepared SurveyFronts01 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyAutumn[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$Recapture
)
$ErrorActionPreference='Stop'
$base='SurveyFronts01'
function Invoke-AutumnPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Study-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=autumn -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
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
    & $py scripts/unreal/autumn_views.py
    if ($LASTEXITCODE){throw 'Missing Tide views'}
    if (!$Recapture){
        & $py scripts/unreal/autumn_avenue.py
        if ($LASTEXITCODE){throw 'Planting layout failed'}
        & runs/street-venv/Scripts/python.exe scripts/unreal/autumn_litter.py
        if ($LASTEXITCODE){throw 'Plant geometry check failed'}
        Invoke-AutumnPass $Level autumn_level build "Autumn saved $Level"
    }
    Invoke-AutumnPass $base compare_building before 'Building capture complete'
    Invoke-AutumnPass $Level compare_building after 'Building capture complete'
    Invoke-AutumnPass $base finish_profile repeat "Finish profile complete $base"
    Invoke-AutumnPass $Level finish_profile street "Finish profile complete $Level"
    & $py scripts/audit/autumn_review.py $Level
    if ($LASTEXITCODE){throw 'Capture verification failed'}
    & node scripts/audit/test_finish.mjs --autumn
    if ($LASTEXITCODE){throw 'Browser verification failed'}
} finally { Pop-Location }
