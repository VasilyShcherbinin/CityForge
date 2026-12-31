# Run from a prepared SurveyOldPort03 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyOldWest[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [ValidatePattern('^[A-Za-z0-9_]+$')][string]$Cameras='All',[switch]$Recapture,[switch]$Baseline,[switch]$Profile
)
$ErrorActionPreference='Stop'
$base='SurveyOldPort03'
function Invoke-OldWestPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="OldWest-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=oldwest -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log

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

    if ($Profile){
        foreach($map in @($base,$Level)){
            Invoke-OldWestPass $map finish_profile profile "Finish profile complete $map"
        }
        return
    }
    if ($Baseline){
        & $py scripts/unreal/oldwest_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-OldWestPass $base compare_building before 'Building capture complete'
        return
    }
    if (!(Test-Path 'runs/oldwest/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        & runs/street-venv/Scripts/python.exe scripts/unreal/oldwest_export.py
        if ($LASTEXITCODE){throw 'OldWest export failed'}
        & $py scripts/unreal/oldport_ground.py --west
        if ($LASTEXITCODE){throw 'OldWest ground failed'}
        Invoke-OldWestPass $Level oldport_level build "OldWest saved $Level"
    }
    Invoke-OldWestPass $Level compare_building after 'Building capture complete'
} finally { Pop-Location }
