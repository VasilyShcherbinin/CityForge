# Install a verified standalone driving study without modifying existing maps.
param(
    [Parameter(Mandatory)][string]$Project,
    [ValidatePattern('^(Empress|Quay|Survey)[A-Za-z0-9]*$')][string]$Level='Empress03',
    [switch]$UpdateShortcut,
    [switch]$UpgradeDrive
)
$ErrorActionPreference='Stop'
$base=(Get-Item -LiteralPath $Project).DirectoryName
$repo=(Resolve-Path "$PSScriptRoot/../..").Path
$src="$repo/unreal/CityForge"
$folder="Content/CityForge/$Level"
$study='empress'
$viewCount=5
$parent='Drive'
if ($Level.StartsWith('Quay')) {
    $study='quay'
    $viewCount=11
    $parent='Empress03'
}
if ($Level.StartsWith('Survey')) {
    $study='suspects'
    $viewCount=39
    $parent='Quay03'
}
if ($Level.StartsWith('SurveyVillage')) {
    $study='village'
    $viewCount=78
    $parent='Survey03'
}
if ($study -ne 'empress') {
    foreach($file in (Get-ChildItem "$src/Content/CityForge/$parent" -Recurse -File)){
        $dest=Join-Path $base $file.FullName.Substring($src.Length+1)
        if ((Get-FileHash $dest).Hash -ne (Get-FileHash $file.FullName).Hash){throw "Parent mismatch $dest"}
    }
}
$preview=Get-Content "$repo/runs/$study/comparison.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if($preview.level -ne $Level -or $preview.views.Count -ne $viewCount){throw 'Capture both maps first'}
foreach($rel in 'Content/CityForge/Drive/L_Drive.umap','Content/CityForge/Drive/ground.bin','Plugins/CityForgeDrive/Binaries/Win64/UnrealEditor-CityForgeDrive.dll'){
    if ($study -eq 'suspects' -and $rel.EndsWith('.dll')) { continue }
    if ((Get-FileHash "$src/$rel").Hash -ne (Get-FileHash "$base/$rel").Hash){throw "Mismatched Drive prerequisite $rel"}
}
$files=@(Get-Item "$src/$folder/L_$Level.umap"; Get-ChildItem "$src/$folder/Meshes/*.uasset" -File)
$family=if ($study -eq 'village') {'SurveyVillage'} elseif ($study -eq 'quay') {'Quay'} elseif ($study -eq 'suspects') {'Survey'} else {'Empress'}
$expected=@("L_$Level.umap")
if ($study -in 'suspects','village') {
    $files+=Get-Item "$src/$folder/ground.bin"
    $expected+='ground.bin'
}
if ($study -eq 'quay') {
    $files+=Get-Item "$src/$folder/Materials/M_CF_slate.uasset"
    $expected+='M_CF_slate.uasset'
}
foreach ($part in $family,($family+'Base')) {
    $manifest=Get-Content "$src/Saved/$part/manifest.json" -Raw | ConvertFrom-Json
    foreach ($entry in $manifest.files) { $expected+=[IO.Path]::ChangeExtension($entry.file,'.uasset') }
}
if (Compare-Object $expected $files.Name) {throw 'Level assets do not match export manifests'}
foreach ($view in $preview.views) {
    if ((Get-FileHash "$repo/runs/$study/$($view.after)").Hash -ne $view.after_sha256){throw 'Stale capture'}
}
if ($study -eq 'suspects') {
    $plugin='Plugins/CityForgeDrive'
    $modules="$plugin/Binaries/Win64/UnrealEditor.modules"
    if ((Get-FileHash "$base/$modules").Hash -ne (Get-FileHash "$src/$modules").Hash){throw 'Engine build mismatch'}
    $known=@{
        'Binaries/Win64/UnrealEditor-CityForgeDrive.dll'='02F3CA8512F9F0DCFAD4ECCE9A33F36B00FB55B8E47BA71497716779D613F4AD'
        'Source/CityForgeDrive/CityDrive.cpp'='DCDC1A33D5982443ACF063CD11C5CDE795888DED0331316CE4D7C732FF49052D'
    }
    $updates=@()
    foreach ($name in $known.Keys) {
        $current=(Get-FileHash "$base/$plugin/$name").Hash
        if ($current -eq (Get-FileHash "$src/$plugin/$name").Hash){continue}
        if (!$UpgradeDrive -or $current -ne $known[$name]){throw "Install matching survey plugin first. Existing file left intact $name"}
        $updates+=$name
    }
    foreach ($name in $updates) {
        $backup="$repo/runs/suspects/PreviousDrive/$name"
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($backup))
        if (!(Test-Path $backup)){[IO.File]::Copy("$base/$plugin/$name",$backup,$false)}
        if ((Get-FileHash $backup).Hash -ne $known[$name]){throw "Backup mismatch $name"}
    }
    foreach ($name in $updates) {
        [IO.File]::Copy("$src/$plugin/$name","$base/$plugin/$name",$true)
        if ((Get-FileHash "$src/$plugin/$name").Hash -ne (Get-FileHash "$base/$plugin/$name").Hash){throw "Plugin verification failed $name"}
    }
}
if (Test-Path "$base/$folder"){
    foreach($file in $files){
        $dest=Join-Path $base $file.FullName.Substring($src.Length+1)
        if (!(Test-Path $dest) -or (Get-FileHash $dest).Hash -ne (Get-FileHash $file.FullName).Hash){throw "Existing content left intact at $base/$folder"}
    }
} else {
    foreach($file in $files) {
        $dest=Join-Path $base $file.FullName.Substring($src.Length+1)
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dest))
        [IO.File]::Copy($file.FullName,$dest,$false)
        if ((Get-FileHash $dest).Hash -ne (Get-FileHash $file.FullName).Hash){ throw "File mismatch $dest" }
    }
}
Write-Output "Verified $($files.Count) installed files"
if ($UpdateShortcut) {
    $path=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Drive Southampton.lnk'
    $shell=New-Object -ComObject WScript.Shell
    $link=$shell.CreateShortcut($path)
    $from="/Game/CityForge/$parent/L_$parent"
    if (!$link.Arguments.StartsWith('"'+(Resolve-Path $Project).Path+'" '+$from+' -game ')){throw 'Unexpected shortcut left intact'}
    $backup="$repo/runs/$study/Original Drive Southampton.lnk"
    [IO.File]::Copy($path,$backup,$false)
    $link.Arguments=$link.Arguments.Replace($from,"/Game/CityForge/$Level/L_$Level")
    $link.Save()
    Write-Output $shell.CreateShortcut($path).Arguments
    if ($study -ne 'empress') {
        $audit=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Southampton Building Quality.lnk'
        $new=(Resolve-Path "$repo/runs/quality/$Level/index.html").Path
        if ((Test-Path $audit) -and $shell.CreateShortcut($audit).TargetPath -eq (Resolve-Path "$repo/runs/quality/$parent/index.html").Path) {
            [IO.File]::Copy($audit,"$repo/runs/$study/Original Southampton Building Quality.lnk",$false)
            $link=$shell.CreateShortcut($audit)
            $link.TargetPath=$new
            $link.WorkingDirectory=Split-Path $new
            $link.Save()
            Write-Output $shell.CreateShortcut($audit).TargetPath
        }
    }
}
