[CmdletBinding()]
param(
    [string]$ProjectRoot,
    [string]$Version = '0.2.0',
    [string]$SkinVersion = '0.1.0',
    [string]$GtaVersion = '0.1.0',
    [string]$OutputRoot,
    [string]$GameDir,
    [switch]$DryRun,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'

if (-not $ProjectRoot) {
    $ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
}

if (-not $OutputRoot) { $OutputRoot = Join-Path $ProjectRoot 'dist' }

$guardHash = '65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6'
$guardRel  = 'skin/fea-27/modules/stadium-city.uss'
$contact   = 'X: @femrealbayrak'

$feaDist         = Join-Path $OutputRoot ("fea-skin-$SkinVersion")
$gtaDist         = Join-Path $OutputRoot ("gta-skin-$GtaVersion")
$installerRoot   = Join-Path $OutputRoot ("fea-installer-$Version")
$installerZip    = Join-Path $OutputRoot ("fea-installer-$Version.zip")
$setupExe        = Join-Path $OutputRoot ("FEA-27-Setup-$Version.exe")
$publishExe      = Join-Path $ProjectRoot 'tools\fea-installer\publish\FEA-27-Setup.exe'
$checksumsFile   = Join-Path $OutputRoot 'SHA256SUMS.txt'
$stateDir        = Join-Path $env:LOCALAPPDATA 'FEA-27 Installer'
$stateFile       = Join-Path $stateDir 'state.json'
$journalFile     = Join-Path $stateDir 'journal.json'
$backupDir       = Join-Path $stateDir 'backups'
$logDir          = Join-Path $stateDir 'logs'
$logFile         = Join-Path $logDir 'install.log'
$skinsDir        = Join-Path $env:USERPROFILE 'Documents\Sports Interactive\Football Manager 27\skins'
$feaSkinDir      = Join-Path $skinsDir 'fea-27'
$hollymanSkinDir = Join-Path $skinsDir 'hollyman-27'

function Get-Sha256([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Resolve-GameDir {
    param([string]$Override)
    $candidates = New-Object System.Collections.Generic.List[string]
    if ($Override) { $candidates.Add($Override) }
    if ($env:FEA27_GAME_DIR) { $candidates.Add($env:FEA27_GAME_DIR) }
    if (Test-Path -LiteralPath $stateFile) {
        try {
            $saved = Get-Content -LiteralPath $stateFile -Raw -Encoding UTF8 | ConvertFrom-Json
            if ($saved.gameDir) { $candidates.Add([string]$saved.gameDir) }
        } catch { }
    }
    $driveRoot = [System.IO.Path]::GetPathRoot([System.Environment]::SystemDirectory)
    $pf   = ${env:ProgramFiles}
    $pf86 = ${env:ProgramFiles(x86)}
    $candidates.Add((Join-Path $driveRoot 'XboxGames\Football Manager 27\Content'))
    if ($pf)   { $candidates.Add((Join-Path $pf   'XboxGames\Football Manager 27\Content')) }
    if ($pf86) { $candidates.Add((Join-Path $pf86 'Steam\steamapps\common\Football Manager 27')) }
    if ($pf)   { $candidates.Add((Join-Path $pf   'Steam\steamapps\common\Football Manager 27')) }

    foreach ($hive in @([Microsoft.Win32.Registry]::CurrentUser, [Microsoft.Win32.Registry]::LocalMachine)) {
        try {
            $uninstall = $hive.OpenSubKey('Software\Microsoft\Windows\CurrentVersion\Uninstall')
            if ($null -eq $uninstall) { continue }
            foreach ($subName in $uninstall.GetSubKeyNames()) {
                $sub = $uninstall.OpenSubKey($subName)
                if ($null -eq $sub) { continue }
                $display  = $sub.GetValue('DisplayName')
                $location = $sub.GetValue('InstallLocation')
                if ($display -and $location -and ($display -match 'Football Manager 27')) {
                    $candidates.Add([string]$location)
                }
                $sub.Dispose()
            }
            $uninstall.Dispose()
        } catch { }
    }

    foreach ($c in ($candidates | Where-Object { $_ } | Select-Object -Unique)) {
        $trimmed = $c.TrimEnd('\', '/')
        $content = if (Test-Path -LiteralPath (Join-Path $trimmed 'fm_Data')) { $trimmed } else { Join-Path $trimmed 'Content' }
        if ((Test-Path -LiteralPath (Join-Path $content 'fm.exe')) -and
            (Test-Path -LiteralPath (Join-Path $content 'fm_Data\StreamingAssets\aa\StandaloneWindows64'))) {
            return $content
        }
    }
    return $null
}

$gameDir = Resolve-GameDir -Override $GameDir
if (-not $gameDir) {
    Write-Host 'GAME_DIR_NOT_FOUND - FM27 Content yolu bulunamadi. -GameDir veya FEA27_GAME_DIR kullanin.'
    exit 1
}
$bundleDir = Join-Path $gameDir 'fm_Data\StreamingAssets\aa\StandaloneWindows64'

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
    'UYARI: hollyman-27 klasoru mevcut. Bundle duzeyinde son yazan kazanir; FEA ve Hollyman ayni bundle''i patch''liyorsa cakisma riski var.'
} else {
    'hollyman-27 bulunamadi; yan yana kurulum cakismasi yok.'
}

# 4. Guard check (source) + hash plan
$guardSrc = Join-Path $ProjectRoot 'src\styles\modules\stadium-city.uss'
if (-not (Test-Path -LiteralPath $guardSrc) -or ((Get-Sha256 $guardSrc) -ne $guardHash)) {
    Write-Host 'GUARD_MISMATCH - src/styles/modules/stadium-city.uss beklenen hash ile uyusmuyor.'
    exit 4
}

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
    $present = Test-Path -LiteralPath $p
    $hashPlan += [pscustomobject]@{
        Bundle = $bn
        Status = $(if ($present) { 'present' } else { 'missing' })
        Sha256 = $(if ($present) { Get-Sha256 $p } else { $null })
    }
}

# --- Dry-run ----------------------------------------------------------------
if ($DryRun) {
    Write-Host '=== FEA INSTALLER DRY-RUN ==='
    Write-Host ("Version: {0} (Skin: {1}, GTA: {2})" -f $Version, $SkinVersion, $GtaVersion)
    Write-Host ("ProjectRoot: {0}" -f $ProjectRoot)
    Write-Host ("GameDir: {0}" -f $gameDir)
    Write-Host ("FEA dist: {0}" -f $feaDist)
    Write-Host ("GTA dist: {0}" -f $gtaDist)
    Write-Host ("Installer root: {0}" -f $installerRoot)
    Write-Host ("State dir: {0}" -f $stateDir)
    Write-Host ("Backup dir: {0}" -f $backupDir)
    Write-Host ("Log file: {0}" -f $logFile)
    Write-Host ("Conflict: {0}" -f $conflictNote)
    Write-Host ("Guard: {0} MATCH" -f $guardHash)
    Write-Host ''
    Write-Host 'Bundle hash plan:'
    $hashPlan | ForEach-Object { Write-Host ("  {0,-70} {1,-8} {2}" -f $_.Bundle, $_.Status, $_.Sha256) }
    Write-Host ''
    Write-Host 'Gates: fm.exe=closed, writability=ok, guard=match, manifest=ready'
    Write-Host 'Atomic swap: fea-27.fea-new / fea-27.fea-old (skin) + bundle snapshot (restore)'
    Write-Host ("Contact: {0}" -f $contact)
    Write-Host 'DRY-RUN OK - dosya yazilmadi.'
    exit 0
}

# --- Real build (FEA-27 payload + optional GTA + manifest) -------------------
if (-not (Test-Path -LiteralPath $feaDist)) { throw "FEA dist yok: $feaDist (once Build-Skin.ps1 calistirin)" }
if (-not (Test-Path -LiteralPath $publishExe)) { throw "Publish EXE yok: $publishExe (once dotnet publish calistirin)" }

foreach ($d in @($stateDir, $backupDir, $logDir)) {
    New-Item -ItemType Directory -Force -Path $d | Out-Null
}

if (Test-Path -LiteralPath $installerRoot) { Remove-Item -LiteralPath $installerRoot -Recurse -Force }
if (Test-Path -LiteralPath $installerZip)  { Remove-Item -LiteralPath $installerZip -Force }
New-Item -ItemType Directory -Force -Path $installerRoot | Out-Null

$stagedExe = Join-Path $installerRoot ("FEA-27-Setup-$Version.exe")
Copy-Item -LiteralPath $publishExe -Destination $stagedExe -Force
Copy-Item -LiteralPath $stagedExe -Destination $setupExe -Force

$payloadRoot = Join-Path $installerRoot 'payload'
New-Item -ItemType Directory -Force -Path (Join-Path $payloadRoot 'skin\fea-27') | Out-Null
Copy-Item -Path (Join-Path $feaDist 'skin\fea-27\*') -Destination (Join-Path $payloadRoot 'skin\fea-27') -Recurse -Force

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
New-Item -ItemType Directory -Force -Path (Join-Path $payloadRoot 'gta-skin') | Out-Null
Copy-Item -Path (Join-Path $gtaDist '*') -Destination (Join-Path $payloadRoot 'gta-skin') -Recurse -Force
Write-Host "GTA Skin payload included (mandatory)."

$profilesSrc = Join-Path $ProjectRoot 'src\config\club-profiles.json'
if (Test-Path -LiteralPath $profilesSrc) {
    Copy-Item -LiteralPath $profilesSrc -Destination (Join-Path $payloadRoot 'club-profiles.json') -Force
}

# Guard check (staged payload)
$stagedGuard = Join-Path $payloadRoot ($guardRel.Replace('/', '\'))
if (-not (Test-Path -LiteralPath $stagedGuard) -or ((Get-Sha256 $stagedGuard) -ne $guardHash)) {
    throw 'GUARD_MISMATCH - staged payload stadium-city.uss hash uyusmuyor.'
}

# manifest.json (BOM'suz UTF-8, goreli yollar + SHA-256)
$files = @()
Get-ChildItem -LiteralPath $payloadRoot -File -Recurse | Sort-Object FullName | ForEach-Object {
    $rel = $_.FullName.Substring($payloadRoot.Length + 1).Replace('\', '/')
    $files += [ordered]@{
        path   = $rel
        size   = $_.Length
        sha256 = (Get-Sha256 $_.FullName)
    }
}
$manifest = [ordered]@{
    schema  = 1
    version = $Version
    contact = $contact
    guard   = [ordered]@{ path = $guardRel; sha256 = $guardHash }
    files   = $files
}
$manifestJson = ($manifest | ConvertTo-Json -Depth 6) + "`n"
[System.IO.File]::WriteAllText((Join-Path $payloadRoot 'manifest.json'), $manifestJson, (New-Object System.Text.UTF8Encoding($false)))

# state.json (runtime machine yollari; %LOCALAPPDATA% altinda)
$state = [ordered]@{
    schema            = 1
    version           = $Version
    gameDir           = $gameDir
    bundleDir         = $bundleDir
    skinsDir          = $skinsDir
    feaSkinDir        = $feaSkinDir
    hollymanInstalled = $hollymanInstalled
    conflictNote      = $conflictNote
    builtAt           = (Get-Date).ToString('o')
    contact           = $contact
}
[System.IO.File]::WriteAllText($stateFile, (($state | ConvertTo-Json -Depth 4) + "`n"), (New-Object System.Text.UTF8Encoding($false)))

# journal.json (uncommitted)
$journal = [ordered]@{
    schema    = 1
    version   = $Version
    bundleDir = $bundleDir
    bundles   = $planBundles
    skin      = [ordered]@{ skinsDir = $skinsDir; hadPrevious = (Test-Path -LiteralPath $feaSkinDir) }
    committed = $false
}
[System.IO.File]::WriteAllText($journalFile, (($journal | ConvertTo-Json -Depth 4) + "`n"), (New-Object System.Text.UTF8Encoding($false)))

# Log
"FEA Installer $Version built $(Get-Date -Format o)" | Set-Content -LiteralPath $logFile -Encoding UTF8
"Target skin: $feaSkinDir" | Add-Content -LiteralPath $logFile -Encoding UTF8
"Conflict: $conflictNote" | Add-Content -LiteralPath $logFile -Encoding UTF8
"Guard: $guardHash MATCH" | Add-Content -LiteralPath $logFile -Encoding UTF8

# Zip staging root (EXE + payload/)
Compress-Archive -Path (Join-Path $installerRoot '*') -DestinationPath $installerZip -CompressionLevel Optimal

# Append SHA256SUMS lines for this version only (0.1.0 lines untouched)
$existing = @()
if (Test-Path -LiteralPath $checksumsFile) {
    $existing = @(Get-Content -LiteralPath $checksumsFile -Encoding UTF8 | Where-Object { $_.Trim() })
}
$newLines = @()
foreach ($item in @(
    @{ Hash = (Get-Sha256 $installerZip); Name = "fea-installer-$Version.zip" },
    @{ Hash = (Get-Sha256 $setupExe);    Name = "FEA-27-Setup-$Version.exe" }
)) {
    $line = "$($item.Hash) *$($item.Name)"
    if ($existing -notcontains $line -and ($existing | Where-Object { $_ -match ('\*' + [regex]::Escape($item.Name) + '$') }) -eq $null) {
        $newLines += $line
    }
}
if ($newLines.Count -gt 0) {
    $merged = @($existing) + @($newLines)
    [System.IO.File]::WriteAllText($checksumsFile, (($merged -join "`n") + "`n"), (New-Object System.Text.UTF8Encoding($false)))
}

Write-Host ''
Write-Host ("FEA-INSTALLER {0}" -f $installerRoot)
Write-Host ("FEA-INSTALLER-ZIP {0}" -f $installerZip)
Write-Host ("SETUP-EXE {0}" -f $setupExe)
Write-Host ("MANIFEST {0} ({1} dosya)" -f (Join-Path $payloadRoot 'manifest.json'), $files.Count)
Write-Host ("GUARD {0} MATCH" -f $guardHash)
Write-Host ("STATE {0}" -f $stateFile)
Write-Host ("JOURNAL {0}" -f $journalFile)
Write-Host ("CONTACT {0}" -f $contact)
Write-Host 'BUILD-FEA-INSTALLER DONE'
