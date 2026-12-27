[CmdletBinding()]
param(
    [string]$ProjectRoot = 'D:\Fea Skin',
    [string]$UserDataRoot,
    [string]$ManifestPath = 'D:\Fea Skin\src\config\deploy-manifest.json',
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

$manifest = Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json
$userRoot = if ($UserDataRoot) { $UserDataRoot } else { $manifest.userDataRoot }

foreach ($id in @('stadiums', 'cities')) {
    $t = $manifest.targets | Where-Object { $_.id -eq $id } | Select-Object -First 1
    if (-not $t) { continue }
    $source = Join-Path $ProjectRoot $t.source
    $dest = $t.target.Replace('{{userDataRoot}}', $userRoot).Replace('{{gameRoot}}', $manifest.gameRoot)
    if (-not (Test-Path -LiteralPath $source)) { Write-Host "SKIP $id (kaynak yok)"; continue }
    if ($DryRun) { Write-Host "DRY-RUN $id $source -> $dest"; continue }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Path (Join-Path $source '*') -Destination $dest -Recurse -Force
    Write-Host "GRAPHICS $id -> $dest"
}

Write-Host 'GRAPHICS DONE'