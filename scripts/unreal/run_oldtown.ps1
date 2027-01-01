# Run from a prepared SurveyParade01 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyOldTown[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [ValidatePattern('^[A-Za-z0-9_]+$')][string]$Cameras='All',[switch]$Recapture,[switch]$Baseline
)
$ErrorActionPreference='Stop'
$base='SurveyParade01'
function Invoke-OldTownPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="OldTown-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=oldtown -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log

    $options+=" -CFCameras=$Cameras"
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
        & $py scripts/unreal/oldtown_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-OldTownPass $base compare_building before 'Building capture complete'
        return
    }
    if (!(Test-Path 'runs/oldtown/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        & runs/street-venv/Scripts/python.exe scripts/unreal/oldtown_export.py
        if ($LASTEXITCODE){throw 'OldTown export failed'}
        & $py scripts/unreal/oldtown_ground.py
        if ($LASTEXITCODE){throw 'OldTown ground failed'}
        Invoke-OldTownPass $Level oldtown_level build "OldTown saved $Level"
    }
    Invoke-OldTownPass $Level compare_building after 'Building capture complete'
} finally { Pop-Location }
