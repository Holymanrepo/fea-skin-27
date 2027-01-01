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

$gtaStagedInSkin = Join-Path $skin 'assets\gta-skin-staging'
$gtaFinalInSkin  = Join-Path $skin 'assets\gta-skin'
if (Test-Path -LiteralPath $gtaStagedInSkin) {
    if (Test-Path -LiteralPath $gtaFinalInSkin) { Remove-Item -LiteralPath $gtaFinalInSkin -Recurse -Force }
    Copy-Item -LiteralPath $gtaStagedInSkin -Destination $gtaFinalInSkin -Recurse -Force
    Remove-Item -LiteralPath $gtaStagedInSkin -Recurse -Force
    $gtaManifestSrc = Join-Path $src 'config\gta-skin-manifest.json'
    if (Test-Path -LiteralPath $gtaManifestSrc) {
        Copy-Item -LiteralPath $gtaManifestSrc -Destination (Join-Path $gtaFinalInSkin 'gta-skin-manifest.json') -Force
    }
}

$imageSrc = Join-Path $src 'images'
if (Test-Path -LiteralPath $imageSrc) {
    $imageDst = Join-Path $skin 'images'
    New-Item -ItemType Directory -Force -Path $imageDst | Out-Null
    Copy-Item -Path (Join-Path $imageSrc '*') -Destination $imageDst -Recurse -Force
}

$layoutSrc = Join-Path $src 'layouts'
if (Test-Path -LiteralPath $layoutSrc) {
    $layoutDst = Join-Path $skin 'panels'
    New-Item -ItemType Directory -Force -Path $layoutDst | Out-Null
    Copy-Item -Path (Join-Path $layoutSrc '*') -Destination $layoutDst -Recurse -Force
}

$patchSrc = Join-Path $src 'patches'
if (Test-Path -LiteralPath $patchSrc) {
    $patchDst = Join-Path $skin 'patches'
    New-Item -ItemType Directory -Force -Path $patchDst | Out-Null
    Copy-Item -Path (Join-Path $patchSrc '*') -Destination $patchDst -Recurse -Force
}
$graphicsSrc = Join-Path $src 'graphics'
if (Test-Path -LiteralPath $graphicsSrc) {
    Copy-Item -LiteralPath $graphicsSrc -Destination (Join-Path $dist 'graphics') -Recurse -Force
}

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
$buildInfoJson = (($info | ConvertTo-Json) -replace "`r`n", "`n") + "`n"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Join-Path $dist 'build-info.json'), $buildInfoJson, $utf8NoBom)

if ($missing.Count -gt 0) { throw ("Eksik sheet: " + ($missing -join ', ')) }
Write-Host ("BUILD {0} sheets={1}" -f $dist, $skinJson.Sheets.Count)