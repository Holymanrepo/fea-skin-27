[CmdletBinding()]
param(
    [string]$ProjectRoot,
    [string]$Version = '0.3.2',
    [string]$Tag,
    [string]$Repo = 'Holymanrepo/fea-skin-27',
    [switch]$Upload,
    [switch]$SkipChecksums,
    [switch]$SkipChecksumsUpload
)

# Builds three per-platform release ZIPs (windows-x64, macos-universal, linux-x64).
# Each ZIP contains the platform package, README_TR.md, README_EN.md and SHA256.txt.
# Existing lines in dist/SHA256SUMS.txt are preserved byte for byte; only the lines
# for the three generated ZIPs are replaced or appended.
# With -Upload the ZIPs are pushed to the GitHub release (gh release upload --clobber).
# The current dist/SHA256SUMS.txt is uploaded together with them unless
# -SkipChecksumsUpload is given.

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem

if (-not $ProjectRoot) {
    $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
    $ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $scriptDir '..')).Path
}
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path

if (-not $Tag) { $Tag = "v$Version" }

$guardHash = '65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$distRoot  = Join-Path $ProjectRoot 'dist'
$sumsFile  = Join-Path $distRoot 'SHA256SUMS.txt'
$templateDir = Join-Path $PSScriptRoot 'templates\release'
$dateStamp = Get-Date -Format 'yyyy-MM-dd'

function Get-Sha256([string]$Path) {
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Format-Size([int64]$Bytes) {
    '{0:N2} MiB' -f ($Bytes / 1MB)
}

# 1. Guard: the protected stylesheet must never change.
$guardSrc = Join-Path $ProjectRoot 'src\styles\modules\stadium-city.uss'
if (-not (Test-Path -LiteralPath $guardSrc)) { throw "Guard source missing: $guardSrc" }
if ((Get-Sha256 $guardSrc) -ne $guardHash.ToLowerInvariant()) {
    throw "GUARD_MISMATCH: $guardSrc"
}
Write-Host "GUARD MATCH $guardHash"

# 2. Platform definitions: first existing candidate wins.
$platforms = @(
    [pscustomobject]@{
        Id = 'windows-x64'; Label = 'Windows x64'; Folder = 'windows'
        Candidates = @("FEA-27-Companion-$Version-win-x64-setup-slim.exe", "FEA-27-Companion-$Version-win-x64-setup.exe")
    },
    [pscustomobject]@{
        Id = 'macos-universal'; Label = 'macOS Universal (arm64 + x64)'; Folder = 'macos'
        Candidates = @("fea-companion-$Version-macos-universal.tar.gz")
    },
    [pscustomobject]@{
        Id = 'linux-x64'; Label = 'Linux x64'; Folder = 'linux'
        Candidates = @("fea-companion-$Version-linux-x64.tar.gz")
    }
)

# 3. Existing checksum lines (used to verify the source packages).
$known = @{}
if (Test-Path -LiteralPath $sumsFile) {
    foreach ($line in (Get-Content -LiteralPath $sumsFile -Encoding UTF8)) {
        if ($line -match '^([0-9a-fA-F]{64}) \*(.+)$') { $known[$Matches[2]] = $Matches[1].ToLowerInvariant() }
    }
}

$readmeTr = [System.IO.File]::ReadAllText((Join-Path $templateDir 'README_TR.md'), [System.Text.Encoding]::UTF8)
$readmeEn = [System.IO.File]::ReadAllText((Join-Path $templateDir 'README_EN.md'), [System.Text.Encoding]::UTF8)

$stageRoot = Join-Path $env:TEMP "fea-release-zips\$Version"
$made = @()

foreach ($platform in $platforms) {
    $package = $null
    foreach ($candidate in $platform.Candidates) {
        $path = Join-Path $distRoot $candidate
        if (Test-Path -LiteralPath $path) { $package = Get-Item -LiteralPath $path; break }
    }
    if (-not $package) {
        Write-Warning "No package for $($platform.Id); skipped (looked for: $($platform.Candidates -join ', '))"
        continue
    }

    $hash = Get-Sha256 $package.FullName
    if ($known.ContainsKey($package.Name)) {
        if ($known[$package.Name] -ne $hash) { throw "SHA256 mismatch for $($package.Name): $hash <> $($known[$package.Name])" }
        Write-Host "PACKAGE OK $($package.Name) $hash"
    } else {
        Write-Warning "No SHA256SUMS entry for $($package.Name); using computed $hash"
    }

    $zipBase = "FEA-27-Companion-$Version-$($platform.Id)"
    $stage = Join-Path $stageRoot $zipBase
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $stage | Out-Null

    Copy-Item -LiteralPath $package.FullName -Destination (Join-Path $stage $package.Name) -Force

    $packageList = '  - `{0}` - {1}' -f $package.Name, (Format-Size $package.Length)
    foreach ($pair in @(@($readmeTr, 'README_TR.md'), @($readmeEn, 'README_EN.md'))) {
        $text = $pair[0]
        $text = $text.Replace('{{VERSION}}', $Version)
        $text = $text.Replace('{{PLATFORM_LABEL}}', $platform.Label)
        $text = $text.Replace('{{DATE}}', $dateStamp)
        $text = $text.Replace('{{PACKAGE_LIST}}', $packageList)
        $text = $text.Replace('{{PRIMARY_PACKAGE}}', $package.Name)
        [System.IO.File]::WriteAllText((Join-Path $stage $pair[1]), $text, $utf8NoBom)
    }
    [System.IO.File]::WriteAllText((Join-Path $stage 'SHA256.txt'), ("$hash *$($package.Name)`n"), $utf8NoBom)

    $zip = Join-Path $distRoot "$zipBase.zip"
    if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force }
    [System.IO.Compression.ZipFile]::CreateFromDirectory($stage, $zip, [System.IO.Compression.CompressionLevel]::Optimal, $true)
    $zipItem = Get-Item -LiteralPath $zip
    $zipHash = Get-Sha256 $zipItem.FullName
    Write-Host ("ZIP {0} {1} bytes {2}" -f $zipItem.Name, $zipItem.Length, $zipHash)
    $made += [pscustomobject]@{ Name = $zipItem.Name; Path = $zipItem.FullName; Hash = $zipHash }
}

if ($made.Count -eq 0) { throw 'No platform ZIP was produced.' }

# 4. Update dist/SHA256SUMS.txt: replace lines for the generated ZIPs, keep everything else.
if (-not $SkipChecksums) {
    $raw = if (Test-Path -LiteralPath $sumsFile) { [System.IO.File]::ReadAllText($sumsFile) } else { '' }
    $nl = if ($raw.Contains("`r`n")) { "`r`n" } else { "`n" }
    $lines = if ($raw.Trim().Length -gt 0) { @($raw.TrimEnd("`r", "`n") -split "`r?`n") } else { @() }
    $oldLines = @($lines)
    foreach ($item in $made) {
        $line = "$($item.Hash) *$($item.Name)"
        $pattern = '\*' + [regex]::Escape($item.Name) + '$'
        $index = -1
        for ($i = 0; $i -lt $lines.Count; $i++) { if ($lines[$i] -match $pattern) { $index = $i; break } }
        if ($index -ge 0) { $lines[$index] = $line } else { $lines += $line }
    }
    [System.IO.File]::WriteAllText($sumsFile, (($lines -join $nl) + $nl), $utf8NoBom)

    # Old lines must still be present in their original order.
    $newNames = $made.Name
    $oldKept = @($lines | Where-Object { $name = ($_ -split ' \*')[-1]; $newNames -notcontains $name })
    $expectedOld = @($oldLines | Where-Object { $name = ($_ -split ' \*')[-1]; $newNames -notcontains $name })
    if (($oldKept -join "`n") -ne ($expectedOld -join "`n")) { throw 'Old SHA256SUMS lines changed.' }
    Write-Host "SHA256SUMS updated: $($lines.Count) lines"
}

# 5. Optional GitHub upload.
if ($Upload) {
    $gh = Get-Command gh -ErrorAction SilentlyContinue
    if (-not $gh) { throw 'gh CLI not found.' }
    $paths = @($made | ForEach-Object { $_.Path })
    if (-not $SkipChecksumsUpload) {
        if (Test-Path -LiteralPath $sumsFile) {
            $paths += $sumsFile
        } else {
            Write-Warning "SHA256SUMS.txt not found; only the platform ZIPs will be uploaded."
        }
    }
    & gh release upload $Tag $paths --repo $Repo --clobber
    if ($LASTEXITCODE -ne 0) { throw "gh release upload failed ($LASTEXITCODE)" }
    Write-Host "UPLOADED to $Repo $Tag ($($paths.Count) files)"
    & gh release view $Tag --repo $Repo --json assets
}

Write-Host 'PACKAGE-RELEASE-ZIPS DONE'
