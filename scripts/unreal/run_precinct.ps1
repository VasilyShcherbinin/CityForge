# Run from a prepared SurveyGrove04 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyPrecinct[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [ValidatePattern('^B\d\d(_B\d\d)*$')][string]$Cameras,[switch]$ProfileOnly,[switch]$Recapture,[switch]$Baseline,[switch]$Profile
)
$ErrorActionPreference='Stop'
$base='SurveyGrove04'
function Invoke-PrecinctPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Precinct-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=precinct -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log

    if ($Cameras -and $Script -eq 'compare_building') {
        $options+=' -CFCameras='+$Cameras
    }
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

    if ($ProfileOnly){
        $map=if ($Baseline){$base}else{$Level}
        Invoke-PrecinctPass $map finish_profile profile "Finish profile complete $map"
        return
    }
    if ($Baseline){
        & $py scripts/unreal/precinct_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-PrecinctPass $base compare_building before 'Building capture complete'
        if ($Profile){Invoke-PrecinctPass $base finish_profile profile "Finish profile complete $base"}
        return
    }
    if (!(Test-Path 'runs/precinct/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        & runs/street-venv/Scripts/python.exe scripts/unreal/precinct_export.py
        if ($LASTEXITCODE){throw 'Precinct export failed'}
        & $py scripts/unreal/precinct_ground.py
        if ($LASTEXITCODE){throw 'Terrain checks failed'}
        Invoke-PrecinctPass $Level precinct_level build "Precinct saved $Level"
    }
    Invoke-PrecinctPass $Level compare_building after 'Building capture complete'
    if ($Profile){Invoke-PrecinctPass $Level finish_profile profile "Finish profile complete $Level"}
} finally { Pop-Location }
