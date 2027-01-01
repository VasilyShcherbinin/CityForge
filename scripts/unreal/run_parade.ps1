param(
    [ValidatePattern('^SurveyParade[0-9]+$')][string]$Level='SurveyParade01',
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$Baseline,[switch]$Recapture,[switch]$Staged
)
$ErrorActionPreference='Stop'
function Invoke-ParadePass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Parade-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=parade -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
    $run=Start-Process -FilePath $Editor -ArgumentList $options -WindowStyle Hidden -PassThru -Wait
    $path="unreal/CityForge/Saved/Logs/$log"
    if ($run.ExitCode -ne 0 -or !(Select-String -Quiet -SimpleMatch $Success $path) -or
        (Select-String -Quiet 'Failed to compile Material|: Error:|Fatal error' $path)){throw "Review $path"}
}
Push-Location "$PSScriptRoot/../.."
try {
    $project=(Resolve-Path 'unreal/CityForge/CityForge.uproject').Path
    if ($Baseline) {
        node demo/grove/parade.mjs --poses
        if ($LASTEXITCODE){throw 'Camera setup failed'}
        Invoke-ParadePass SurveyStation06 compare_building before 'Building capture complete'
        return
    }
    if (!$Recapture -and !$Staged) {
        node demo/grove/parade.mjs
        if ($LASTEXITCODE){throw 'Geometry setup failed'}
        & runs/street-venv/Scripts/python.exe scripts/unreal/parade_export.py
        if ($LASTEXITCODE){throw 'Parade export failed'}
    }
    if (!$Recapture) {
        Invoke-ParadePass $Level parade_level build "Parade saved $Level"
    }
    Invoke-ParadePass $Level compare_building after 'Building capture complete'
} finally { Pop-Location }
