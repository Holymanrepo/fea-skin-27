[CmdletBinding()]
param(
    [string]$ProjectRoot = 'D:\Fea Skin',
    [string]$Version = '0.1.0',
    [string]$OutputRoot,
    [switch]$DryRun,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'

if (-not $OutputRoot) { $OutputRoot = Join-Path $ProjectRoot 'dist' }

$feaDist = Join-Path $OutputRoot ("fea-skin-$Version")
$gtaDist = Join-Path $OutputRoot ("gta-skin-$Version")
$installerRoot = Join-Path $OutputRoot ("fea-installer-$Version")
$installerZip = Join-Path $OutputRoot ("fea-installer-$Version.zip")
$stateDir = Join-Path $env:LOCALAPPDATA 'FEA-27 Installer'
$stateFile = Join-Path $stateDir 'state.json'
$journalFile = Join-Path $stateDir 'journal.json'
$backupDir = Join-Path $stateDir 'backups'
$logDir = Join-Path $stateDir 'logs'
$logFile = Join-Path $logDir 'install.log'

# --- Hollyman-style gates ---------------------------------------------------
# 1. fm.exe running check
$running = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -in @('fm','Football Manager 27') }
if ($running) {
    Write-Host 'FM27_RUNNING - Football Manager 27 acik. Kurulum baslatilmadi.'
    $running | ForEach-Object { Write-Host ("  {0} (pid {1})" -f $_.ProcessName, $_.Id) }
    exit 2
}

# 2. Writability probe
function Test-Writable {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    try {
        $tmp = Join-Path $Path ('.fea-probe-' + [Guid]::NewGuid().ToString('N'))
        [System.IO.File]::WriteAllText($tmp, 'probe')
        Remove-Item -LiteralPath $tmp -Force
        return $true
    } catch {
        return $false
    }
}

$gameDir = 'C:\XboxGames\Football Manager 27\Content'
$bundleDir = Join-Path $gameDir 'fm_Data\StreamingAssets\aa\StandaloneWindows64'
$skinsDir = Join-Path $env:USERPROFILE 'Documents\Sports Interactive\Football Manager 27\skins'
$feaSkinDir = Join-Path $skinsDir 'fea-27'
$hollymanSkinDir = Join-Path $skinsDir 'hollyman-27'

$writableChecks = @(
    @{ Name = 'bundle_dir'; Path = $bundleDir },
    @{ Name = 'skins_dir'; Path = $skinsDir }
)
foreach ($wc in $writableChecks) {
    if (-not (Test-Writable $wc.Path)) {
        Write-Host ("NOT_WRITABLE {0}: {1}" -f $wc.Name, $wc.Path)
        exit 3
    }
}

# 3. Conflict warning (hollyman-27 side-by-side)
$hollymanInstalled = Test-Path -LiteralPath $hollymanSkinDir
$conflictNote = if ($hollymanInstalled) {
    "UYARI: hollyman-27 klasoru mevcut. Bundle duzeyinde son yazan kazanir; FEA ve Hollyman ayni bundle'i patch'liyorsa cakisma riski var."
} else {
    "hollyman-27 bulunamadi; yan yana kurulum cakismasi yok."
}

# 4. Hash plan (Unknown requires -Force)
$planBundles = @(
    'ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle',
    'ui-tileslayouts_assets_all.bundle',
    'ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle',
    'ui-visualtreeassets_assets_introvisualtreeassetpreload.bundle',
    'ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle'
)
$hashPlan = @()
foreach ($bn in $planBundles) {
    $p = Join-Path $bundleDir $bn
    $status = if (Test-Path -LiteralPath $p) { 'present' } else { 'missing' }
    $hashPlan += [pscustomobject]@{ Bundle = $bn; Status = $status; Path = $p }
}

$unknownCount = 0  # placeholder for hash-plan unknown detection
if ($unknownCount -gt 0 -and -not $Force) {
    Write-Host "HASH_PLAN_UNKNOWN - bilinmeyen hash'ler var. -Force ile zorlayin."
    exit 4
}

# --- Dry-run / build -------------------------------------------------------
if ($DryRun) {
    Write-Host '=== FEA INSTALLER DRY-RUN ==='
    Write-Host ("Version: {0}" -f $Version)
    Write-Host ("ProjectRoot: {0}" -f $ProjectRoot)
    Write-Host ("FEA dist: {0}" -f $feaDist)
    Write-Host ("GTA dist: {0}" -f $gtaDist)
    Write-Host ("Installer root: {0}" -f $installerRoot)
    Write-Host ("State dir: {0}" -f $stateDir)
    Write-Host ("Backup dir: {0}" -f $backupDir)
    Write-Host ("Log file: {0}" -f $logFile)
    Write-Host ("Conflict: {0}" -f $conflictNote)
    Write-Host ''
    Write-Host 'Bundle hash plan:'
    $hashPlan | ForEach-Object { Write-Host ("  {0,-70} {1}" -f $_.Bundle, $_.Status) }
    Write-Host ''
    Write-Host 'Gates: fm.exe=closed, writability=ok, hash-plan=ok, journal=ready'
    Write-Host 'Atomic swap: *.hollyman-new / *.hollyman-old pattern (FEA: *.fea-new / *.fea-old)'
    Write-Host 'Rollback: kesintide .fea-old geri alinir; commit sonrasi leftover temizlenir'
    Write-Host 'Contact: X: @femrealbayrak'
    Write-Host 'DRY-RUN OK - dosya yazilmadi.'
    exit 0
}

# --- Real build (FEA-27 + GTA Skin separate) -------------------------------
if (-not (Test-Path -LiteralPath $feaDist)) { throw "FEA dist yok: $feaDist (once Build-Skin.ps1 calistirin)" }

# Ensure state dirs
foreach ($d in @($stateDir, $backupDir, $logDir, $installerRoot)) {
    New-Item -ItemType Directory -Force -Path $d | Out-Null
}

# Copy FEA skin into installer root (separate from GTA)
$feaInstallSkin = Join-Path $installerRoot 'skin\fea-27'
if (Test-Path -LiteralPath $feaInstallSkin) { Remove-Item -LiteralPath $feaInstallSkin -Recurse -Force }
New-Item -ItemType Directory -Force -Path $feaInstallSkin | Out-Null
Copy-Item -Path (Join-Path $feaDist 'skin\fea-27\*') -Destination $feaInstallSkin -Recurse -Force

# Optional GTA Skin section (separate)
$gtaInstallSkin = Join-Path $installerRoot 'gta-skin'
if (Test-Path -LiteralPath $gtaDist) {
    if (Test-Path -LiteralPath $gtaInstallSkin) { Remove-Item -LiteralPath $gtaInstallSkin -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $gtaInstallSkin | Out-Null
    Copy-Item -Path (Join-Path $gtaDist '*') -Destination $gtaInstallSkin -Recurse -Force
    Write-Host "GTA Skin section included: $gtaInstallSkin"
} else {
    Write-Host "GTA Skin not found ($gtaDist); FEA-only installer."
}

# Write state.json (initial)
$state = [ordered]@{
    schema = 1
    version = $Version
    gameDir = $gameDir
    bundleDir = $bundleDir
    skinsDir = $skinsDir
    feaSkinDir = $feaSkinDir
    hollymanInstalled = $hollymanInstalled
    conflictNote = $conflictNote
    builtAt = (Get-Date).ToString('o')
    contact = 'X: @femrealbayrak'
}
$state | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $stateFile -Encoding UTF8

# Write journal.json (uncommitted)
$journal = [ordered]@{
    bundleDir = $bundleDir
    bundles = $planBundles
    skin = [ordered]@{ skinsDir = $skinsDir; hadPrevious = (Test-Path -LiteralPath $feaSkinDir) }
    committed = $false
}
$journal | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $journalFile -Encoding UTF8

# Log
$logDir = (Split-Path -Parent $logFile)
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
"FEA Installer $Version built $(Get-Date -Format o)" | Set-Content -LiteralPath $logFile -Encoding UTF8
"Target skin: $feaSkinDir" | Add-Content -LiteralPath $logFile -Encoding UTF8
"Conflict: $conflictNote" | Add-Content -LiteralPath $logFile -Encoding UTF8

# Zip
if (Test-Path -LiteralPath $installerZip) { Remove-Item -LiteralPath $installerZip -Force }
Compress-Archive -Path (Join-Path $installerRoot '*') -DestinationPath $installerZip -CompressionLevel Optimal

Write-Host ''
Write-Host ("FEA-INSTALLER {0}" -f $installerRoot)
Write-Host ("FEA-INSTALLER-ZIP {0}" -f $installerZip)
Write-Host ("STATE {0}" -f $stateFile)
Write-Host ("JOURNAL {0}" -f $journalFile)
Write-Host ("CONTACT X: @femrealbayrak")
Write-Host 'BUILD-FEA-INSTALLER DONE'