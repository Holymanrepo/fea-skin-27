[CmdletBinding()]
param(
    [string]$ProjectRoot,
    [string]$PatchPath,
    [string]$GameDir,
    [string]$CliPath,
    [string]$EngineHome,
    [string]$BackupRoot,
    [switch]$SkipBackup,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

if (-not $ProjectRoot) { $ProjectRoot = (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) }
if (-not $PatchPath) { $PatchPath = Join-Path $ProjectRoot 'src\patches\fea-ui-patch.json' }
if (-not $CliPath) { $CliPath = Join-Path $ProjectRoot 'tools\skin-engine\target\release\fea-cli.exe' }
if (-not $EngineHome) { $EngineHome = Join-Path $ProjectRoot 'backups\engine-home' }
if (-not $BackupRoot) { $BackupRoot = Join-Path $ProjectRoot 'backups' }

# --- Pre-flight -------------------------------------------------------------
if (-not (Test-Path -LiteralPath $PatchPath)) { throw "Patch dosyasi yok: $PatchPath" }
try { $patch = Get-Content -LiteralPath $PatchPath -Raw | ConvertFrom-Json }
catch { throw "Gecersiz patch JSON: $PatchPath ($($_.Exception.Message))" }
if (-not $patch.bundles -or $patch.bundles.Count -lt 1) { throw "Patch JSON bundle icermiyor: $PatchPath" }
if (-not (Test-Path -LiteralPath $CliPath)) { throw "fea-cli bulunamadi: $CliPath (once cargo build --release)" }

# --- FM27 running check -----------------------------------------------------
$running = Get-Process -ErrorAction SilentlyContinue |
    Where-Object { $_.ProcessName -in @('fm', 'Football Manager 27') }
if ($running) {
    Write-Host 'FM27_RUNNING - Football Manager 27 acik. Bundle yamalamasi baslatilmadi.'
    $running | ForEach-Object { Write-Host ("  {0} (pid {1})" -f $_.ProcessName, $_.Id) }
    exit 2
}

$targetArgs = @()
if ($GameDir) { $targetArgs += @('--game-dir', $GameDir) }

# --- Resolve the live install through the engine ----------------------------
$statusJson = & $CliPath status @targetArgs --home $EngineHome --json
if ($LASTEXITCODE -ne 0) { throw "fea-cli status basarisiz: $statusJson" }
$snapshot = $statusJson | ConvertFrom-Json
if (-not $snapshot.bundleDir) { throw 'FM27 bundle klasoru bulunamadi. --game-dir verin.' }
Write-Host ("BUNDLE_DIR {0}" -f $snapshot.bundleDir)

# --- Verify every patched object against its recorded SHA-256 ---------------
$verifyJson = & $CliPath verify @targetArgs --patch $PatchPath --home $EngineHome --json
if ($LASTEXITCODE -ne 0) { throw "fea-cli verify basarisiz: $verifyJson" }
$checks = $verifyJson | ConvertFrom-Json

$rows = foreach ($check in $checks) {
    $state = switch ($check.state) {
        'match' { 'MATCH' }
        'alreadyPatched' { 'MATCH' }
        'noPatch' { 'MATCH' }
        default { 'MISMATCH' }
    }
    [pscustomobject]@{
        Bundle  = $check.bundle
        State   = $state
        Entries = $check.entries
        Raw     = $check.state
    }
}

Write-Host 'SHA-256 dogrulama:'
$rows | ForEach-Object {
    Write-Host ("  {0,-9} {1} (VTA={2}, raw={3})" -f $_.State, $_.Bundle, $_.Entries, $_.Raw)
}

if ($rows | Where-Object { $_.State -ne 'MATCH' }) {
    Write-Host 'MISMATCH - Hicbir bundle dosyasina dokunulmadi.'
    exit 1
}

if ($DryRun) {
    Write-Host 'DRY-RUN - dogrulama gecti; yama uygulanmadi.'
    exit 0
}

# --- Back up the clean bundles before the first write -----------------------
if (-not $SkipBackup) {
    $backupScript = Join-Path $ProjectRoot 'scripts\restore\Backup-Vanilla.ps1'
    & $backupScript `
        -ManifestPath (Join-Path $ProjectRoot 'src\config\deploy-manifest.json') `
        -BackupRoot $BackupRoot `
        -UserDataRoot $snapshot.userDir `
        -BundleRoot $snapshot.bundleDir `
        -IncludeBundles | Out-Host
}

# --- Apply ------------------------------------------------------------------
$patchOut = & $CliPath patch @targetArgs --patch $PatchPath --home $EngineHome
if ($LASTEXITCODE -ne 0) { throw "fea-cli patch basarisiz: $patchOut" }
$patchOut | Write-Host

Write-Host 'PATCH-BUNDLES PASS'
exit 0
