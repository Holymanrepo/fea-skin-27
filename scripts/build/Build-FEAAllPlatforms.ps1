[CmdletBinding()]
param(
    [string]$ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path,
    [string]$Version = '0.2.0',
    [string]$SkinVersion = '0.1.0',
    [string]$GtaVersion = '0.1.0',
    [string]$OutputRoot,
    [ValidateSet('All','win-x64','linux-x64','osx-arm64')]
    [string]$Platform = 'All',
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
if (-not $OutputRoot) { $OutputRoot = Join-Path $ProjectRoot 'dist' }

$guardHash = '65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6'
$guardRel  = 'skin/fea-27/modules/stadium-city.uss'
$contact   = 'X: @femrealbayrak'
$checksumsFile = Join-Path $OutputRoot 'SHA256SUMS.txt'

$rids = if ($Platform -eq 'All') { @('linux-x64','osx-arm64') } else { @($Platform) }
# win-x64 is provided by Build-FEAInstaller.ps1; this script handles non-Windows payloads only.
$rids = $rids | Where-Object { $_ -ne 'win-x64' }

$feaDist = Join-Path $OutputRoot ("fea-skin-$SkinVersion")
$gtaDist = Join-Path $OutputRoot ("gta-skin-$GtaVersion")

if ($DryRun) {
    Write-Host '=== FEA ALL-PLATFORMS DRY-RUN ==='
    Write-Host ("Version: {0} (Skin: {1})" -f $Version, $SkinVersion)
    Write-Host ("OutputRoot: {0}" -f $OutputRoot)
    Write-Host ("RID targets: {0}" -f ($rids -join ', '))
    Write-Host ("Guard: {0} MATCH (source)" -f $guardHash)
    foreach ($rid in $rids) {
        Write-Host ("  {0}: {1}" -f $rid, (Join-Path $OutputRoot ("fea-installer-$Version-$rid.tar.gz")))
    }
    Write-Host 'win-x64: korunur (Build-FEAInstaller.ps1 ciktisi, degistirilmez)'
    Write-Host 'DRY-RUN OK - dosya yazilmadi.'
    exit 0
}

if (-not (Test-Path -LiteralPath $feaDist)) { throw "FEA dist yok: $feaDist" }

# verify source guard
$guardSrc = Join-Path $ProjectRoot 'src\styles\modules\stadium-city.uss'
if (-not (Test-Path -LiteralPath $guardSrc) -or ((Get-FileHash -LiteralPath $guardSrc -Algorithm SHA256).Hash.ToLowerInvariant() -ne $guardHash)) {
    throw 'GUARD_MISMATCH - src/styles/modules/stadium-city.uss'
}

function Get-Sha256([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }

foreach ($rid in $rids) {
    $staging = Join-Path $OutputRoot ("fea-installer-$Version-$rid")
    $archive = Join-Path $OutputRoot ("fea-installer-$Version-$rid.tar.gz")
    if (Test-Path -LiteralPath $staging) { Remove-Item -LiteralPath $staging -Recurse -Force }
    if (Test-Path -LiteralPath $archive) { Remove-Item -LiteralPath $archive -Force }
    New-Item -ItemType Directory -Force -Path (Join-Path $staging 'payload\skin\fea-27') | Out-Null

    Copy-Item -Path (Join-Path $feaDist 'skin\fea-27\*') -Destination (Join-Path $staging 'payload\skin\fea-27') -Recurse -Force
    Copy-Item -LiteralPath (Join-Path $ProjectRoot 'src\config\club-profiles.json') -Destination (Join-Path $staging 'payload\club-profiles.json') -Force

    if (-not (Test-Path -LiteralPath $gtaDist)) {
        $gtaStaging = Join-Path $ProjectRoot 'src\styles\assets\gta-skin-staging'
        $gtaManifest = Join-Path $ProjectRoot 'src\config\gta-skin-manifest.json'
        if (Test-Path -LiteralPath $gtaStaging) {
            New-Item -ItemType Directory -Force -Path (Join-Path $gtaDist 'assets\gta-skin') | Out-Null
            Copy-Item -Path (Join-Path $gtaStaging '*.jpeg') -Destination (Join-Path $gtaDist 'assets\gta-skin') -Force
            if (Test-Path -LiteralPath $gtaManifest) {
                Copy-Item -LiteralPath $gtaManifest -Destination (Join-Path $gtaDist 'gta-skin-manifest.json') -Force
            }
        }
    }
    if (-not (Test-Path -LiteralPath $gtaDist)) {
        throw "GTA Skin dist bulunamadi (zorunlu): $gtaDist"
    }
    New-Item -ItemType Directory -Force -Path (Join-Path $staging 'payload\gta-skin') | Out-Null
    Copy-Item -Path (Join-Path $gtaDist '*') -Destination (Join-Path $staging 'payload\gta-skin') -Recurse -Force

    # guard check (staged)
    $stagedGuard = Join-Path $staging ("payload\" + $guardRel.Replace('/', '\'))
    if (-not (Test-Path -LiteralPath $stagedGuard) -or ((Get-Sha256 $stagedGuard) -ne $guardHash)) {
        throw "GUARD_MISMATCH - staged payload ($rid)"
    }

    # manifest.json
    $payloadRoot = Join-Path $staging 'payload'
    $files = @()
    Get-ChildItem -LiteralPath $payloadRoot -File -Recurse | Sort-Object FullName | ForEach-Object {
        $rel = $_.FullName.Substring($payloadRoot.Length + 1).Replace('\', '/')
        $files += [ordered]@{ path = $rel; size = $_.Length; sha256 = (Get-Sha256 $_.FullName) }
    }
    $manifest = [ordered]@{
        schema  = 1
        version = $Version
        contact = $contact
        platform = $rid
        guard   = [ordered]@{ path = $guardRel; sha256 = $guardHash }
        files   = $files
    }
    $manifestJson = ($manifest | ConvertTo-Json -Depth 6) + "`n"
    [System.IO.File]::WriteAllText((Join-Path $payloadRoot 'manifest.json'), $manifestJson, (New-Object System.Text.UTF8Encoding($false)))

    # README note
    $readme = @"
FEA Skin 27 - $rid payload
Version: $Version
Contact: $contact

Bu arsiv Windows kurucusunun (FEA-27-Setup.exe) tükettigi payload ile ayni icerigi tasir.
Windows disi platformlarda kurulum icin payload/ klasorunu FM27 skin dizinine kopyalayin
ve fea-27/skin.json + manifest.json + guard (stadium-city.uss) dogrulamasini yapin.
Guard SHA-256: $guardHash
"@
    [System.IO.File]::WriteAllText((Join-Path $staging 'README.txt'), $readme, (New-Object System.Text.UTF8Encoding($false)))

    # tar.gz (Windows tar)
    Push-Location $OutputRoot
    try {
        & tar -czf $archive -C $staging '.'
        if ($LASTEXITCODE -ne 0) { throw "tar failed for $rid" }
    } finally {
        Pop-Location
    }

    # append SHA256SUMS
    $existing = @()
    if (Test-Path -LiteralPath $checksumsFile) {
        $existing = @(Get-Content -LiteralPath $checksumsFile -Encoding UTF8 | Where-Object { $_.Trim() })
    }
    $line = "$(Get-Sha256 $archive) *$(Split-Path -Leaf $archive)"
    if (($existing | Where-Object { $_ -match ('\*' + [regex]::Escape((Split-Path -Leaf $archive)) + '$') }) -eq $null) {
        [System.IO.File]::WriteAllText($checksumsFile, (($existing + $line) -join "`n") + "`n", (New-Object System.Text.UTF8Encoding($false)))
    }

    Write-Host ("FEA-PLATFORM {0} -> {1} ({2} dosya)" -f $rid, $archive, $files.Count)
}

Write-Host 'BUILD-FEA-ALL-PLATFORMS DONE'