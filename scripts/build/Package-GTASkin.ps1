[CmdletBinding()]
param(
    [string]$ProjectRoot = 'D:\Fea Skin',
    [string]$ManifestPath,
    [string]$Version = '0.1.0',
    [string]$OutputRoot,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

if (-not $ManifestPath) { $ManifestPath = Join-Path $ProjectRoot 'src\config\gta-skin-manifest.json' }
if (-not $OutputRoot) { $OutputRoot = Join-Path $ProjectRoot 'dist' }

if (-not (Test-Path -LiteralPath $ManifestPath)) { throw "Manifest yok: $ManifestPath" }
$manifest = Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json
if (-not $manifest.files -or $manifest.files.Count -lt 1) { throw "Manifest bos: $ManifestPath" }

$stagingDir = $manifest.stagingDir
if (-not $stagingDir) { $stagingDir = Join-Path $ProjectRoot 'src\styles\assets\gta-skin-staging' }
if (-not (Test-Path -LiteralPath $stagingDir)) { throw "Staging klasoru yok: $stagingDir" }

$feaDist = Join-Path $OutputRoot ("fea-skin-$Version")
$gtaDist = Join-Path $OutputRoot ("gta-skin-$Version")
$gtaZip  = Join-Path $OutputRoot ("gta-skin-$Version.zip")
$clubsDir = Join-Path $ProjectRoot 'src\styles\assets\clubs'

# --- Verify staging files + hashes ------------------------------------------
$rows = New-Object System.Collections.Generic.List[object]
$bad = 0
foreach ($f in $manifest.files) {
    $src = Join-Path $stagingDir $f.normalized
    $exists = Test-Path -LiteralPath $src
    $hashOk = $false
    $actualHash = ''
    if ($exists) {
        $actualHash = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToUpperInvariant()
        $hashOk = ($actualHash -eq $f.hash.ToUpperInvariant())
    }
    $collidesClub = Test-Path -LiteralPath (Join-Path $clubsDir $f.normalized)
    if (-not $exists -or -not $hashOk) { $bad++ }
    $rows.Add([pscustomobject]@{
        Original  = $f.original
        Normalized = $f.normalized
        Exists    = $exists
        HashOk    = $hashOk
        ClubCollision = $collidesClub
        Source    = $src
    })
}

Write-Host 'GTA Skin staging dogrulama:'
$rows | ForEach-Object {
    $state = if ($_.Exists -and $_.HashOk) { 'OK' } else { 'BAD' }
    $coll = if ($_.ClubCollision) { ' CLUB-COLLISION' } else { '' }
    Write-Host ("  {0,-4} {1} -> {2}{3}" -f $state, $_.Original, $_.Normalized, $coll)
}

$clubCollisions = @($rows | Where-Object { $_.ClubCollision })
if ($bad -gt 0) { throw "Staging dogrulama hatasi: $bad dosya bozuk/eksik." }
if ($clubCollisions.Count -gt 0) {
    throw ("Kulup JPG cakismasi: " + ($clubCollisions.Normalized -join ', '))
}

# --- Separation check -------------------------------------------------------
Write-Host ''
Write-Host ("Ana paket (dokunulmaz): {0}" -f $feaDist)
Write-Host ("GTA paketi (ayri):      {0}" -f $gtaDist)
Write-Host ("GTA zip (ayri):         {0}" -f $gtaZip)
Write-Host ("Kulup JPG klasoru (dokunulmaz): {0}" -f $clubsDir)

if ($DryRun) {
    Write-Host ''
    Write-Host 'DRY-RUN - dosya yazilmadi; ayrim dogrulandi.'
    Write-Host ("  GTA dosya sayisi: {0}" -f $rows.Count)
    Write-Host ("  Hedef: {0}\assets\gta-skin\*.jpeg" -f $gtaDist)
    Write-Host '  Ana FEA-27 dist ve assets/clubs degistirilmedi.'
    exit 0
}

# --- Build GTA package ------------------------------------------------------
if (Test-Path -LiteralPath $gtaDist) { Remove-Item -LiteralPath $gtaDist -Recurse -Force }
$gtaAssets = Join-Path $gtaDist 'assets\gta-skin'
New-Item -ItemType Directory -Force -Path $gtaAssets | Out-Null

foreach ($r in $rows) {
    Copy-Item -LiteralPath $r.Source -Destination (Join-Path $gtaAssets $r.Normalized) -Force
}

# Copy manifest + summary
Copy-Item -LiteralPath $ManifestPath -Destination (Join-Path $gtaDist 'gta-skin-manifest.json') -Force
$summary = [pscustomobject]@{
    name = 'GTA Skin'
    version = $Version
    builtAt = (Get-Date).ToString('o')
    fileCount = $rows.Count
    sourceManifest = (Split-Path -Leaf $ManifestPath)
    stagingDir = $stagingDir
    separatedFrom = $feaDist
}
$summary | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $gtaDist 'package-info.json') -Encoding UTF8

if (Test-Path -LiteralPath $gtaZip) { Remove-Item -LiteralPath $gtaZip -Force }
Compress-Archive -Path (Join-Path $gtaDist '*') -DestinationPath $gtaZip -CompressionLevel Optimal

Write-Host ''
Write-Host ("GTA-PACKAGE {0}" -f $gtaDist)
Write-Host ("GTA-ZIP     {0}" -f $gtaZip)
Write-Host ("FILES       {0}" -f $rows.Count)
