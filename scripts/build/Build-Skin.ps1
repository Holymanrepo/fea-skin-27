[CmdletBinding()]
param(
    [string]$ProjectRoot = 'D:\Fea Skin',
    [string]$Version = '0.1.0'
)

$ErrorActionPreference = 'Stop'
$src = Join-Path $ProjectRoot 'src'
$dist = Join-Path $ProjectRoot ("dist\fea-skin-$Version")
$skin = Join-Path $dist 'skin\fea-27'

if (Test-Path -LiteralPath $dist) { Remove-Item -LiteralPath $dist -Recurse -Force }
New-Item -ItemType Directory -Force -Path $skin | Out-Null

Copy-Item -Path (Join-Path $src 'styles\*') -Destination $skin -Recurse -Force
Copy-Item -LiteralPath (Join-Path $src 'config\skin.json') -Destination (Join-Path $skin 'skin.json') -Force

$imageSrc = Join-Path $src 'images'
if (Test-Path -LiteralPath $imageSrc) {
    $imageDst = Join-Path $skin 'images'
    New-Item -ItemType Directory -Force -Path $imageDst | Out-Null
    Copy-Item -Path (Join-Path $imageSrc '*') -Destination $imageDst -Recurse -Force
}

$patchSrc = Join-Path $src 'patches'
if (Test-Path -LiteralPath $patchSrc) {
    $patchDst = Join-Path $skin 'patches'
    New-Item -ItemType Directory -Force -Path $patchDst | Out-Null
    Copy-Item -Path (Join-Path $patchSrc '*') -Destination $patchDst -Recurse -Force
}
Copy-Item -LiteralPath (Join-Path $src 'graphics') -Destination (Join-Path $dist 'graphics') -Recurse -Force

$skinJson = Get-Content -LiteralPath (Join-Path $skin 'skin.json') -Raw | ConvertFrom-Json
$missing = @()
foreach ($sheet in $skinJson.Sheets) {
    $p = Join-Path $skin $sheet
    if (-not (Test-Path -LiteralPath $p)) { $missing += $sheet }
}

$info = [pscustomobject]@{
    name        = $skinJson.Name
    version     = $Version
    builtAt     = (Get-Date).ToString('o')
    sheetCount  = $skinJson.Sheets.Count
    missing     = $missing
}
$info | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $dist 'build-info.json') -Encoding UTF8

if ($missing.Count -gt 0) { throw ("Eksik sheet: " + ($missing -join ', ')) }
Write-Host ("BUILD {0} sheets={1}" -f $dist, $skinJson.Sheets.Count)