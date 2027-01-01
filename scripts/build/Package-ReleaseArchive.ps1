<#
.SYNOPSIS
  Packages exactly one versioned FEA Skin 27 release ZIP into the user's Downloads folder.

.DESCRIPTION
  Creates FEA-Skin-27-v<Version>.zip containing the clean-room skin release payload
  (dist/fea-skin-<Version>) plus a README.md (Zeus69 credit). The binary game
  bundle ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle is excluded
  with a warning if encountered. Resolves the platform-correct Downloads directory
  and reports Windows / Linux / macOS paths.

  Deduplication: if the target ZIP already exists the script fails cleanly unless
  -Force is supplied, in which case it is overwritten (no duplicate accumulation).
#>
[CmdletBinding()]
param(
    [string]$ProjectRoot,
    [string]$Version = '0.3.7',
    [string]$PayloadDir,
    [string]$ArchiveName,
    [string]$DownloadsDir,
    [string]$ExpectedClubProfilesHash = '',
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

function New-ForwardSlashZip([string]$SourceDir, [string]$ZipPath) {
    $srcFull = (Resolve-Path -LiteralPath $SourceDir).Path.TrimEnd('\', '/')
    if (Test-Path -LiteralPath $ZipPath) { Remove-Item -LiteralPath $ZipPath -Force }
    $zip = [System.IO.Compression.ZipFile]::Open($ZipPath, [System.IO.Compression.ZipArchiveMode]::Create)
    try {
        Get-ChildItem -LiteralPath $srcFull -Recurse -File | Sort-Object FullName | ForEach-Object {
            $rel = $_.FullName.Substring($srcFull.Length + 1).Replace('\', '/')
            [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $_.FullName, $rel, [System.IO.Compression.CompressionLevel]::Optimal) | Out-Null
        }
    } finally {
        $zip.Dispose()
    }
}

if (-not $ProjectRoot) {
    $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
    $ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $scriptDir '..\..')).Path
}
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path

if (-not $ArchiveName) { $ArchiveName = "fea-skin-$Version.zip" }
if (-not $PayloadDir) { $PayloadDir = Join-Path $ProjectRoot "dist\fea-skin-$Version" }
$PayloadDir = (Resolve-Path -LiteralPath $PayloadDir).Path

$guardHash = '65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$templateDir = Join-Path $ProjectRoot 'scripts\templates\release'
$templatePath = Join-Path $templateDir 'README.md'

# --- platform detection -----------------------------------------------------
$isWin = $false; $isLinux = $false; $isMac = $false
if ($PSVersionTable.PSVersion.Major -ge 6) {
    $isWin = [bool]$IsWindows; $isLinux = [bool]$IsLinux; $isMac = [bool]$IsMacOS
} else {
    $isWin = ($env:OS -eq 'Windows_NT')
}
if (-not ($isWin -or $isLinux -or $isMac)) {
    if ($env:USERPROFILE) { $isWin = $true } elseif ($env:HOME) { $isLinux = $true }
}

function Get-DownloadsDirForCurrent {
    if ($DownloadsDir) { return (Resolve-Path -LiteralPath $DownloadsDir).Path }
    if ($isWin) {
        if ($env:USERPROFILE) { return (Join-Path $env:USERPROFILE 'Downloads') }
    } elseif ($isLinux) {
        if ($env:XDG_DOWNLOAD_DIR) { return $env:XDG_DOWNLOAD_DIR }
        if ($env:HOME) { return (Join-Path $env:HOME 'Downloads') }
    } elseif ($isMac) {
        if ($env:HOME) { return (Join-Path $env:HOME 'Downloads') }
    }
    throw 'Unable to resolve a Downloads directory for the current platform.'
}

# --- guard checks -----------------------------------------------------------
$guardSrc = Join-Path $ProjectRoot 'src\styles\modules\stadium-city.uss'
if (-not (Test-Path -LiteralPath $guardSrc)) { throw "Guard source missing: $guardSrc" }
$actualGuard = (Get-FileHash -LiteralPath $guardSrc -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actualGuard -ne $guardHash.ToLowerInvariant()) {
    throw "GUARD_MISMATCH: stadium-city.uss $actualGuard <> $guardHash"
}
Write-Host "GUARD MATCH stadium-city.uss $guardHash"

$clubProfilesSrc = Join-Path $ProjectRoot 'src\config\club-profiles.json'
$actualCp = 'unknown'
if (Test-Path -LiteralPath $clubProfilesSrc) {
    $actualCp = (Get-FileHash -LiteralPath $clubProfilesSrc -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($ExpectedClubProfilesHash) {
        if ($actualCp -ne $ExpectedClubProfilesHash.ToLowerInvariant()) {
            throw "CLUB_PROFILES_HASH_MISMATCH: $actualCp <> $ExpectedClubProfilesHash"
        }
        Write-Host "GUARD MATCH club-profiles.json $actualCp"
    } else {
        Write-Host "club-profiles.json SHA256 (current): $actualCp"
    }
} else {
    Write-Warning "club-profiles.json not found; skipping hash check."
}

# --- resolve output path ----------------------------------------------------
$downloadsDir = Get-DownloadsDirForCurrent
if (-not (Test-Path -LiteralPath $downloadsDir)) {
    New-Item -ItemType Directory -Force -Path $downloadsDir | Out-Null
}
$outZip = Join-Path $downloadsDir $ArchiveName

if (Test-Path -LiteralPath $outZip) {
    if (-not $Force) {
        throw "TARGET_EXISTS: $outZip already present. Use -Force to overwrite."
    }
    Remove-Item -LiteralPath $outZip -Force
    Write-Host "Overwriting existing archive: $outZip"
}

# --- cross-platform report paths -------------------------------------------
$winPath = if ($env:USERPROFILE) { Join-Path $env:USERPROFILE "Downloads\$ArchiveName" } else { "%USERPROFILE%\Downloads\$ArchiveName" }
$linuxPath = if ($env:XDG_DOWNLOAD_DIR) { Join-Path $env:XDG_DOWNLOAD_DIR $ArchiveName } else { '$HOME/Downloads/' + $ArchiveName }
$macPath = '$HOME/Downloads/' + $ArchiveName

# --- stage payload ----------------------------------------------------------
$stageRoot = Join-Path $env:TEMP "fea-release-archive\$Version"
if (Test-Path -LiteralPath $stageRoot) { Remove-Item -LiteralPath $stageRoot -Recurse -Force }
New-Item -ItemType Directory -Force -Path $stageRoot | Out-Null

# Copy payload contents (not the payload dir itself).
$bundlePattern = '*matchvisualtreeassetpreload*.bundle'
$bundleFound = $false
Get-ChildItem -LiteralPath $PayloadDir -Force | ForEach-Object {
    if ($_.Name -like $bundlePattern) {
        $bundleFound = $true
        Write-Warning "Excluding binary game bundle from ZIP (keep outside): $($_.FullName)"
        return
    }
    Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $stageRoot $_.Name) -Recurse -Force
}
if (-not $bundleFound) {
    # also scan recursively for the named bundle
    $nested = Get-ChildItem -LiteralPath $PayloadDir -Recurse -Filter 'ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle' -ErrorAction SilentlyContinue
    foreach ($b in $nested) {
        $bundleFound = $true
        Write-Warning "Excluding binary game bundle from ZIP (keep outside): $($b.FullName)"
    }
    if ($bundleFound) {
        # remove any accidentally copied bundle
        Get-ChildItem -LiteralPath $stageRoot -Recurse -Filter 'ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle' -ErrorAction SilentlyContinue |
            ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force -Recurse }
    }
}

# --- README.md --------------------------------------------------------------
if (-not (Test-Path -LiteralPath $templatePath)) { throw "README template missing: $templatePath" }
$readme = [System.IO.File]::ReadAllText($templatePath, [System.Text.Encoding]::UTF8)
$commitSha = ''
try { $commitSha = (git -C $ProjectRoot rev-parse HEAD 2>$null).Trim() } catch { $commitSha = '' }
if (-not $commitSha) { $commitSha = 'unknown' }
$readme = $readme.Replace('{{VERSION}}', $Version)
$readme = $readme.Replace('{{GUARD_HASH}}', $guardHash.ToLowerInvariant())
$readme = $readme.Replace('{{CLUB_PROFILES_HASH}}', $actualCp.ToLowerInvariant())
$readme = $readme.Replace('{{DATE}}', (Get-Date -Format 'yyyy-MM-dd'))
$readme = $readme.Replace('{{COMMIT_SHA}}', $commitSha)
[System.IO.File]::WriteAllText((Join-Path $stageRoot 'README.md'), $readme, $utf8NoBom)

# Optional release notes include
$releaseNotesCandidates = @(
    (Join-Path $ProjectRoot "dist\release-assets-v$Version\RELEASE_NOTES.md"),
    (Join-Path $ProjectRoot "docs\RELEASE_v$Version.md")
)
foreach ($rn in $releaseNotesCandidates) {
    if (Test-Path -LiteralPath $rn) {
        Copy-Item -LiteralPath $rn -Destination (Join-Path $stageRoot "RELEASE_NOTES_v$Version.md") -Force
        break
    }
}

# --- create zip -------------------------------------------------------------
New-ForwardSlashZip -SourceDir $stageRoot -ZipPath $outZip

# --- verify ----------------------------------------------------------------
if (-not (Test-Path -LiteralPath $outZip)) { throw "ZIP not created: $outZip" }
$item = Get-Item -LiteralPath $outZip
if ($item.Length -le 0) { throw "ZIP is empty: $outZip" }

$hasReadme = $false
$archive = [System.IO.Compression.ZipFile]::OpenRead($outZip)
try {
    foreach ($e in $archive.Entries) {
        if ($e.FullName -ieq 'README.md') { $hasReadme = $true; break }
    }
} finally { $archive.Dispose() }
if (-not $hasReadme) { throw "ZIP does not contain README.md: $outZip" }

$zipHash = (Get-FileHash -LiteralPath $outZip -Algorithm SHA256).Hash.ToLowerInvariant()

# --- report ----------------------------------------------------------------
Write-Host ''
Write-Host '=== FEA Skin 27 Release Archive ==='
Write-Host ("Version : {0}" -f $Version)
Write-Host ("Archive : {0}" -f $outZip)
Write-Host ("Size    : {0} bytes" -f $item.Length)
Write-Host ("SHA256  : {0}" -f $zipHash)
Write-Host ''
Write-Host 'Cross-platform Downloads paths:'
[pscustomobject]@{ Platform = 'Windows'; Path = $winPath } | Format-Table -AutoSize
[pscustomobject]@{ Platform = 'Linux';   Path = $linuxPath } | Format-Table -AutoSize
[pscustomobject]@{ Platform = 'macOS';   Path = $macPath } | Format-Table -AutoSize
Write-Host ''
Write-Host ("README.md present: {0}" -f $hasReadme)
Write-Host 'PACKAGE-RELEASE-ARCHIVE DONE'

# Machine-readable summary
[pscustomobject]@{
    Version   = $Version
    Archive   = $outZip
    SizeBytes = $item.Length
    SHA256    = $zipHash
    README    = $hasReadme
    WindowsPath = $winPath
    LinuxPath   = $linuxPath
    macOSPath   = $macPath
    CommitSHA   = $commitSha
}
