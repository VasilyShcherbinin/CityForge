# Run from a prepared SurveyBenchmark04 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyPortrait[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$RoofOnly,[switch]$ProfileOnly,[switch]$Recapture,[switch]$Baseline,[switch]$Profile
)
$ErrorActionPreference='Stop'
$base='SurveyBenchmark04'
function Invoke-PortraitPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Portrait-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=portrait -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
    if ($RoofOnly){$options+=" -CFAngles"}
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

    if ($RoofOnly){
        & $py scripts/unreal/portrait_views.py --roof
        if ($LASTEXITCODE){throw 'Roof cameras failed'}
        Invoke-PortraitPass $Level compare_building roof 'Building capture complete'
        return
    }
    if ($ProfileOnly){
        $map=if ($Baseline){$base}else{$Level}
        Invoke-PortraitPass $map finish_profile profile "Finish profile complete $map"
        return
    }
    if ($Baseline){
        & $py scripts/unreal/portrait_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-PortraitPass $base compare_building before 'Building capture complete'
        if ($Profile){Invoke-PortraitPass $base finish_profile profile "Finish profile complete $base"}
        return
    }
    if (!(Test-Path 'runs/portrait/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        & runs/street-venv/Scripts/python.exe scripts/unreal/portrait_export.py
        if ($LASTEXITCODE){throw 'Facade export failed'}
        Invoke-PortraitPass $Level portrait_level build "Portrait saved $Level"
    }
    Invoke-PortraitPass $Level compare_building after 'Building capture complete'
    if ($Profile){Invoke-PortraitPass $Level finish_profile profile "Finish profile complete $Level"}
} finally { Pop-Location }
