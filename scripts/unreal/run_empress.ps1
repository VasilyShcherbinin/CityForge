# Build and compare an Empress Heights revision from an existing Drive level.
param(
    [ValidatePattern('^Empress[A-Za-z0-9]*$')][string]$Level='Empress03',
    [string]$Editor='D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe',
    [switch]$Fetch,
    [switch]$Recapture
)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\..\.."
$repo=(Get-Location).Path
$project="$repo\unreal\CityForge"
$env:PYTHONUTF8='1'
$py='.venv/Scripts/python.exe'
$bpy='runs/street-venv/Scripts/python.exe'
$spec='studies/ocean-village/empress.json'
$geo='unreal/CityForge/Saved/Empress/geometry.npz'
$out='runs/empress'
function Invoke-EmpressEditor($Script,$Name,$Marker) {
    $log="$project\Saved\Logs\Empress$Name.log"
    $start=Get-Date
    $arguments=@(
        ('"{0}\CityForge.uproject"' -f $project),
        ('-ExecutePythonScript="{0}\{1}.py"' -f $PSScriptRoot,$Script),
        "-CFLevel=$Name -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log=Empress$Name.log"
    )
    $proc=Start-Process -FilePath $Editor -ArgumentList $arguments -Wait -PassThru -WindowStyle Hidden
    if ($proc.ExitCode -ne 0 -or (Get-Item $log).LastWriteTime -lt $start -or
        !(Select-String -Path $log -SimpleMatch $Marker -Quiet)) { throw "Review $log" }
    if ($Script -eq 'compare_building') {
        foreach ($pose in (Get-Content "$out/poses.json" -Raw | ConvertFrom-Json)) {
            $file=Get-Item "$out/$Name/$($pose.name).png"
            if ($file.LastWriteTime -lt $start -or !$file.Length) {throw "Stale capture $file"}
        }
    }
}
$extra=@()
if ($Fetch) { $extra+='--fetch' }
& $py scripts/audit/photo_pose.py $spec $out @extra
if ($LASTEXITCODE) {throw 'Check source images and camera controls'}
if (!$Recapture) {
    if (Test-Path "$project/Content/CityForge/$Level") {throw 'Build into a fresh revision'}
    & $bpy scripts/unreal/exclude_empress.py runs/v2/glb/CityForge
    if ($LASTEXITCODE) {throw 'Envelope subtraction failed'}
    & $bpy scripts/unreal/empress.py
    if ($LASTEXITCODE) {throw 'New mesh export failed'}
    Invoke-EmpressEditor empress_level $Level "Empress level saved $Level"
}
& $py scripts/audit/roof_compare.py way/31119372 $geo "$out/roof.json"
if ($LASTEXITCODE) {throw 'Roof test failed'}
Invoke-EmpressEditor compare_building Drive 'Building capture complete'
Invoke-EmpressEditor compare_building $Level 'Building capture complete'
& $py scripts/audit/facade_compare.py $spec $out $geo $Level
if ($LASTEXITCODE) {throw 'Profile comparison failed'}
& $py scripts/audit/quality.py --drive --revision $out
if ($LASTEXITCODE) {throw 'Review results before regrading'}
Write-Output "$repo\runs\empress\index.html"
