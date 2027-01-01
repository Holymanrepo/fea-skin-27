[CmdletBinding()]
param(
    [string]$ProjectRoot,
    [string]$Tag = 'v0.3.7',
    [string]$Version,
    [string]$Repo = 'Holymanrepo/fea-skin-27',
    [string]$SkinZipName,
    [long]$MinCompanionBytes = 52428800,
    [switch]$AllowExtraAssets,
    [switch]$NoUpload
)

$ErrorActionPreference = 'Stop'
if (-not $ProjectRoot) {
    $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
    $ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $scriptDir '..\..')).Path
}
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
if (-not $Version) { $Version = $Tag.TrimStart('v', 'V') }
if (-not $SkinZipName) { $SkinZipName = "fea-skin-$Version.zip" }

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$work = Join-Path $env:TEMP "fea-release-checksums\$Tag"
if (Test-Path $work) { Remove-Item $work -Recurse -Force }
New-Item -ItemType Directory -Force -Path $work | Out-Null

Push-Location $work
& gh release download $Tag --repo $Repo
if ($LASTEXITCODE -ne 0) { Pop-Location; throw "gh release download failed for $Tag ($LASTEXITCODE)" }
Pop-Location

$expected = @(
    "FEA-27-Companion-$Version-linux-x64.zip",
    "FEA-27-Companion-$Version-macos-universal.zip",
    "FEA-27-Companion-$Version-windows-x64.zip",
    "FEA-27.Companion_${Version}_x64-setup.exe",
    $SkinZipName
)

$files = @(Get-ChildItem -LiteralPath $work -File | Where-Object { $_.Name -ne 'SHA256SUMS.txt' })
foreach ($f in $files) {
    if ($f.Name -imatch '(?i)trophy\.rar$' -or $f.Name -imatch '(?i)\.tar\.gz$') {
        throw "FORBIDDEN_RELEASE_ASSET: $($f.Name)"
    }
}
foreach ($name in $expected) {
    if (-not (Test-Path -LiteralPath (Join-Path $work $name))) {
        throw "MISSING_RELEASE_ASSET: $name"
    }
}
if (-not $AllowExtraAssets) {
    $extras = @($files | Where-Object { $expected -notcontains $_.Name })
    if ($extras.Count -gt 0) {
        throw ("UNEXPECTED_RELEASE_ASSETS: " + (($extras | ForEach-Object { $_.Name }) -join ', '))
    }
}

$verifyScript = Join-Path $ProjectRoot 'scripts\build\Verify-ReleaseAssets.ps1'
& $verifyScript -ProjectRoot $ProjectRoot -Version $Version -InputDir $work -SkinZipPath (Join-Path $work $SkinZipName) -MinCompanionBytes $MinCompanionBytes -RequireSkinZip

$lines = @()
Get-ChildItem -LiteralPath $work -File | Where-Object { $_.Name -ne 'SHA256SUMS.txt' } | Sort-Object Name | ForEach-Object {
    $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    $lines += "$hash  $($_.Name)"
}
$sumsPath = Join-Path $work 'SHA256SUMS.txt'
[System.IO.File]::WriteAllText($sumsPath, (($lines -join "`n") + "`n"), $utf8NoBom)

if (-not $NoUpload) {
    & gh release upload $Tag $sumsPath --repo $Repo --clobber
    if ($LASTEXITCODE -ne 0) { throw "gh release upload SHA256SUMS.txt failed ($LASTEXITCODE)" }
    Write-Host "SHA256SUMS.txt uploaded for $Tag"
}
Get-Content -LiteralPath $sumsPath
