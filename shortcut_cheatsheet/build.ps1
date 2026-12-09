# Build add-on zip with version in file name. Run:  .\build.ps1
$ErrorActionPreference = 'Stop'

$srcDir  = 'D:\Blender插件\shortcut_cheatsheet'
$srcFile = Join-Path $srcDir '__init__.py'
$outDir  = 'D:\新建文件夹'

if (-not (Test-Path $srcFile)) { throw "source not found: $srcFile" }

$text = Get-Content $srcFile -Raw -Encoding UTF8
$m = [regex]::Match($text, '"version"\s*:\s*\((\d+),\s*(\d+),\s*(\d+)\)')
if (-not $m.Success) { throw 'no version tuple in source' }
$ver = "$($m.Groups[1].Value).$($m.Groups[2].Value).$($m.Groups[3].Value)"

$stage = Join-Path $env:TEMP ("cheatsheet_build_" + $ver)
Remove-Item $stage -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path (Join-Path $stage 'shortcut_cheatsheet') -Force | Out-Null
Copy-Item $srcFile (Join-Path $stage 'shortcut_cheatsheet\__init__.py') -Force

$zip = Join-Path $outDir ("shortcut_cheatsheet-" + $ver + ".zip")
Remove-Item $zip -Force -ErrorAction SilentlyContinue
Compress-Archive -Path (Join-Path $stage 'shortcut_cheatsheet') -DestinationPath $zip -Force

Get-ChildItem $outDir -Filter 'shortcut_cheatsheet.zip' -ErrorAction SilentlyContinue | Remove-Item -Force

Write-Output ("built: " + $zip)
# 额外的固定名副本：供 releases/latest/download/shortcut_cheatsheet.zip 长期直链使用
$fixed = Join-Path $outDir 'shortcut_cheatsheet.zip'
Copy-Item $zip $fixed -Force
Write-Output ("fixed: " + $fixed)