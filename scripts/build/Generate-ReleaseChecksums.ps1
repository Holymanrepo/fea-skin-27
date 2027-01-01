[CmdletBinding()]
param(
    [string]$ProjectRoot,
    [string]$Tag = 'v0.3.5',
    [string]$Repo = 'Holymanrepo/fea-skin-27'
)

$ErrorActionPreference = 'Stop'
if (-not $ProjectRoot) {
    $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
    $ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $scriptDir '..\..')).Path
}
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path

$work = Join-Path $env:TEMP "fea-release-checksums\$Tag"
if (Test-Path $work) { Remove-Item $work -Recurse -Force }
New-Item -ItemType Directory -Force -Path $work | Out-Null

Push-Location $work
& gh release download $Tag --repo $Repo
Pop-Location

$lines = @()
Get-ChildItem $work -File | Where-Object { $_.Name -ne 'SHA256SUMS.txt' } | Sort-Object Name | ForEach-Object {
    $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    $lines += "$hash  $($_.Name)"
}
$sumsPath = Join-Path $work 'SHA256SUMS.txt'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($sumsPath, (($lines -join "`n") + "`n"), $utf8NoBom)

& gh release upload $Tag $sumsPath --repo $Repo --clobber
Write-Host "SHA256SUMS.txt uploaded for $Tag"
Get-Content $sumsPath