param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyTide[A-Za-z0-9]+$')][string]$Level,
    [string]$Encoder="C:/Program Files/SteelSeries/GG/apps/moments/ffmpeg.exe"
)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path "$PSScriptRoot/../..").Path
$frames="$repo/unreal/CityForge/Saved/Review/Flight/$Level"
$dest="$repo/runs/tide/$Level/Marina.mp4"
for ($i=0;$i -lt 192;$i++){
    $src=Join-Path $frames ('{0:D4}.png' -f $i)
    if (!(Test-Path $src)){throw $src}
}
& $Encoder -loglevel error -y -framerate 24 -i "$frames/%04d.png" -frames:v 192 -an -c:v h264_nvenc -b:v 22M -pix_fmt yuv420p -movflags +faststart $dest
if ($LASTEXITCODE){throw "Video encode failed"}
& $Encoder -loglevel error -xerror -i $dest -f null -
if ($LASTEXITCODE){throw "Video decode failed"}
