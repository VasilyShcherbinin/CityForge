# Run from a prepared SurveyTower02 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyStation[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$Recapture,[switch]$Baseline
)
$ErrorActionPreference='Stop'
$base='SurveyStation04'
function Invoke-StationPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Station-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=station -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log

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

    if ($Baseline){
        & $py scripts/unreal/station_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-StationPass $base compare_building before 'Building capture complete'
        return
    }
    if (!(Test-Path 'runs/station/fit/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        & runs/street-venv/Scripts/python.exe scripts/unreal/station_export.py
        if ($LASTEXITCODE){throw 'Station export failed'}
        & $py scripts/unreal/station_ground.py
        if ($LASTEXITCODE){throw 'Station ground failed'}
        Invoke-StationPass $Level precinct_level build "Station saved $Level"
    }
    Invoke-StationPass $Level compare_building after 'Building capture complete'
} finally { Pop-Location }
