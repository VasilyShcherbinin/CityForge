# Install a verified standalone driving study without modifying existing maps.
param(
    [Parameter(Mandatory)][string]$Project,
    [ValidatePattern('^(Empress|Quay)[A-Za-z0-9]*$')][string]$Level='Empress03',
    [switch]$UpdateShortcut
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
    foreach($file in (Get-ChildItem "$src/Content/CityForge/$parent" -Recurse -File)){
        $dest=Join-Path $base $file.FullName.Substring($src.Length+1)
        if ((Get-FileHash $dest).Hash -ne (Get-FileHash $file.FullName).Hash){throw "Parent mismatch $dest"}
    }
}
$preview=Get-Content "$repo/runs/$study/comparison.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if($preview.level -ne $Level -or $preview.views.Count -ne $viewCount){throw 'Capture both maps first'}
foreach($rel in 'Content/CityForge/Drive/L_Drive.umap','Content/CityForge/Drive/ground.bin','Plugins/CityForgeDrive/Binaries/Win64/UnrealEditor-CityForgeDrive.dll'){
    if ((Get-FileHash "$src/$rel").Hash -ne (Get-FileHash "$base/$rel").Hash){throw "Mismatched Drive prerequisite $rel"}
}
$files=@(Get-Item "$src/$folder/L_$Level.umap"; Get-ChildItem "$src/$folder/Meshes/*.uasset" -File)
$family=if ($study -eq 'quay') {'Quay'} else {'Empress'}
$expected=@("L_$Level.umap")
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
    if ($study -eq 'quay') {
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
