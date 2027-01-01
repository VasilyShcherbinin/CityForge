# Run from a prepared SurveyCentre10 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyBenchmark[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$ProfileOnly,[switch]$LookOnly,[switch]$Recapture,[switch]$Baseline,[switch]$Profile
)
$ErrorActionPreference='Stop'
$base='SurveyCentre10'
function Invoke-BenchmarkPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Study-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=benchmark -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
    if ($LookOnly){$options+=" -CFLookOnly"}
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
        Invoke-BenchmarkPass $map finish_profile profile "Finish profile complete $map"
        return
    }
    if ($Baseline){
        & $py scripts/unreal/benchmark_views.py
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-BenchmarkPass $base compare_building before 'Building capture complete'
        if ($Profile){Invoke-BenchmarkPass $base finish_profile profile "Finish profile complete $base"}
        return
    }
    if (!(Test-Path 'runs/benchmark/poses.json')){throw 'Run -Baseline before building a revision'}
    if (!$Recapture){
        if (!$LookOnly){
            & $py scripts/unreal/benchmark_textures.py
            if ($LASTEXITCODE){throw 'Texture build failed'}
            & runs/street-venv/Scripts/python.exe scripts/unreal/benchmark_export.py
            if ($LASTEXITCODE){throw 'Street export failed'}
            & $py scripts/unreal/benchmark_ground.py
            if ($LASTEXITCODE){throw 'Collision failed'}
        }
        Invoke-BenchmarkPass $Level benchmark_level build "Benchmark saved $Level"
    }
    Invoke-BenchmarkPass $Level compare_building after 'Building capture complete'
    if ($Profile){Invoke-BenchmarkPass $Level finish_profile profile "Finish profile complete $Level"}
} finally { Pop-Location }
