# Run from a prepared SurveyPortrait02 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyGrove[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$ProfileOnly,[switch]$Recapture,[switch]$Baseline,[switch]$Profile
)
$ErrorActionPreference='Stop'
$base='SurveyPortrait02'
function Invoke-GrovePass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Grove-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=grove -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log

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
        Invoke-GrovePass $map finish_profile profile "Finish profile complete $map"
        return
    }
    if ($Baseline){
        & $py scripts/unreal/grove_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-GrovePass $base compare_building before 'Building capture complete'
        if ($Profile){Invoke-GrovePass $base finish_profile profile "Finish profile complete $base"}
        return
    }
    if (!(Test-Path 'runs/grove/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        & $py scripts/unreal/grove_textures.py
        if ($LASTEXITCODE){throw 'Bark maps failed'}
        & runs/street-venv/Scripts/python.exe scripts/unreal/grove_export.py
        if ($LASTEXITCODE){throw 'Vegetation export failed'}
        & $py scripts/unreal/grove_ground.py
        if ($LASTEXITCODE){throw 'Terrain checks failed'}
        Invoke-GrovePass $Level grove_level build "Grove saved $Level"
    }
    Invoke-GrovePass $Level compare_building after 'Building capture complete'
    if ($Profile){Invoke-GrovePass $Level finish_profile profile "Finish profile complete $Level"}
} finally { Pop-Location }
