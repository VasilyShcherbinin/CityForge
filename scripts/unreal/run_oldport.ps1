# Run from a prepared SurveyOldTown05 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyOldPort[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [ValidatePattern('^[A-Za-z0-9_]+$')][string]$Cameras='All',[switch]$Recapture,[switch]$Baseline,[switch]$Profile
)
$ErrorActionPreference='Stop'
$base='SurveyOldTown05'
function Invoke-OldPortPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="OldPort-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=oldport -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log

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
            Invoke-OldPortPass $map finish_profile profile "Finish profile complete $map"
        }
        return
    }
    if ($Baseline){
        & $py scripts/unreal/oldport_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-OldPortPass $base compare_building before 'Building capture complete'
        return
    }
    if (!(Test-Path 'runs/oldport/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        & runs/street-venv/Scripts/python.exe scripts/unreal/oldport_export.py
        if ($LASTEXITCODE){throw 'OldPort export failed'}
        & $py scripts/unreal/oldport_ground.py
        if ($LASTEXITCODE){throw 'OldPort ground failed'}
        Invoke-OldPortPass $Level oldport_level build "OldPort saved $Level"
    }
    Invoke-OldPortPass $Level compare_building after 'Building capture complete'
} finally { Pop-Location }
