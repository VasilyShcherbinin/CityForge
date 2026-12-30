# Run from a prepared SurveyPrecinct03 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyTower[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$Recapture,[switch]$Baseline
)
$ErrorActionPreference='Stop'
$base='SurveyPrecinct03'
function Invoke-TowerPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Tower-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=tower -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log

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
        & $py scripts/unreal/tower_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-TowerPass $base compare_building before 'Building capture complete'
        return
    }
    if (!(Test-Path 'runs/tower/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        & runs/street-venv/Scripts/python.exe scripts/unreal/tower_export.py
        if ($LASTEXITCODE){throw 'Tower export failed'}
        Invoke-TowerPass $Level precinct_level build "Tower saved $Level"
    }
    Invoke-TowerPass $Level compare_building after 'Building capture complete'
} finally { Pop-Location }
