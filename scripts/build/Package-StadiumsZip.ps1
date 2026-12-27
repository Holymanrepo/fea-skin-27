[CmdletBinding()]
param(
    [string]$ProjectRoot = 'D:\Fea Skin',
    [string]$Version = '0.1.0',
    [string]$OutputRoot,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

if (-not $OutputRoot) { $OutputRoot = Join-Path $ProjectRoot 'dist' }

$src = Join-Path $ProjectRoot 'src'
$clubsSrc = Join-Path $src 'styles\assets\clubs'

# Resolve logo paths via glob (avoid Turkish char encoding issues)
$baseDir = (Get-ChildItem -LiteralPath 'D:\TAKIM LOGOLARI' -Directory | Where-Object { $_.Name -like 'FM27 MA*' } | Select-Object -First 1).FullName
$trendyolLogo = (Get-ChildItem -LiteralPath (Join-Path $baseDir 'trendyol-1-lig-2026-2027') -File -Filter 'trendyol-1-lig.png' | Select-Object -First 1).FullName
$champLogo = (Get-ChildItem -LiteralPath (Join-Path $baseDir 'championship') -File -Filter 'efl-championship-logo-png.png' | Select-Object -First 1).FullName

$stadiumsDist = Join-Path $OutputRoot ("FEA-27-Stadiums-v$Version")
$stadiumsZip = Join-Path $OutputRoot ("FEA-27-Stadiums-v$Version.zip")

# --- Collect club JPGs ---
$clubJpgs = Get-ChildItem -LiteralPath $clubsSrc -File -Filter '*.jpg' -ErrorAction SilentlyContinue
if (-not $clubJpgs -or $clubJpgs.Count -lt 1) { throw "Kulup JPG bulunamadi: $clubsSrc" }

# --- Validate league logos ---
foreach ($logo in @($trendyolLogo, $champLogo)) {
    if (-not (Test-Path -LiteralPath $logo)) { throw "Lig logosu bulunamadi: $logo" }
}

Write-Host 'StadiumsZip dogrulama:'
Write-Host ("  Kulup JPG: {0}" -f $clubJpgs.Count)
Write-Host ("  Trendyol 1. Lig logosu: {0}" -f (Split-Path -Leaf $trendyolLogo))
Write-Host ("  Championship logosu: {0}" -f (Split-Path -Leaf $champLogo))
Write-Host ("  Cikti: {0}" -f $stadiumsDist)
Write-Host ("  Zip: {0}" -f $stadiumsZip)

if ($DryRun) {
    Write-Host ''
    Write-Host 'DRY-RUN - dosya yazilmadi.'
    Write-Host ("  Toplam JPG: {0}" -f $clubJpgs.Count)
    Write-Host ("  Lig logosu: 2")
    Write-Host ("  Hedef: {0}\skin-assets\clubs\*.jpg + skin-assets\leagues\*.png" -f $stadiumsDist)
    exit 0
}

# --- Build directory ---
if (Test-Path -LiteralPath $stadiumsDist) { Remove-Item -LiteralPath $stadiumsDist -Recurse -Force }
$clubsDst = Join-Path $stadiumsDist 'skin-assets\clubs'
$leaguesDst = Join-Path $stadiumsDist 'skin-assets\leagues'
New-Item -ItemType Directory -Force -Path $clubsDst, $leaguesDst | Out-Null

# Copy club JPGs
foreach ($f in $clubJpgs) {
    Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $clubsDst $f.Name) -Force
}

# Copy league logos
Copy-Item -LiteralPath $trendyolLogo -Destination (Join-Path $leaguesDst 'trendyol-1-lig.png') -Force
Copy-Item -LiteralPath $champLogo -Destination (Join-Path $leaguesDst 'efl-championship-logo-png.png') -Force

# --- manifest.json ---
$manifest = [ordered]@{
    name = 'FEA-27 Stadiums'
    version = $Version
    builtAt = (Get-Date).ToString('o')
    clubCount = $clubJpgs.Count
    leagueLogos = @('trendyol-1-lig.png','efl-championship-logo-png.png')
    note = 'Stadium/club graphics pack. Separate from FEA-27 skin and GTA Skin.'
    contact = 'X: @femrealbayrak'
}
$manifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $stadiumsDist 'manifest.json') -Encoding UTF8

# --- README-STADIUMS.txt ---
$readme = @"
FEA-27 Stadiums Pack v$Version
==============================

Icerik:
- skin-assets/clubs/*.jpg : Kulup hero gorselleri ($($clubJpgs.Count) adet)
- skin-assets/leagues/*.png : Lig logolari (Trendyol 1. Lig, EFL Championship)

Kurulum:
1. FM27 kapaliyken "skin-assets" icerigini Documents\Sports Interactive\Football Manager 27\graphics\ altina kopyalayin.
2. Oyunu acin.

Iletisim: X: @femrealbayrak
"@
$readme | Set-Content -LiteralPath (Join-Path $stadiumsDist 'README-STADIUMS.txt') -Encoding UTF8

# --- SHA256SUMS.txt ---
$hashLines = New-Object System.Collections.Generic.List[string]
$base = $stadiumsDist
Get-ChildItem -LiteralPath $base -Recurse -File | ForEach-Object {
    $rel = $_.FullName.Substring($base.Length).TrimStart('\').Replace('\', '/')
    $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    $hashLines.Add(('{0} *{1}' -f $hash, $rel))
}
$hashLines | Set-Content -LiteralPath (Join-Path $base 'SHA256SUMS.txt') -Encoding ASCII

# --- Zip ---
if (Test-Path -LiteralPath $stadiumsZip) { Remove-Item -LiteralPath $stadiumsZip -Force }
Compress-Archive -Path (Join-Path $stadiumsDist '*') -DestinationPath $stadiumsZip -CompressionLevel Optimal

Write-Host ''
Write-Host ("STADIUMS-PACKAGE {0}" -f $stadiumsDist)
Write-Host ("STADIUMS-ZIP     {0}" -f $stadiumsZip)
Write-Host ("CLUBS            {0}" -f $clubJpgs.Count)
Write-Host ("LEAGUE-LOGOS     2")
Write-Host 'PACKAGE-STADIUMS-ZIP DONE'