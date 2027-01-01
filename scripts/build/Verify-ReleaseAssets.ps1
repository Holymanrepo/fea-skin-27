[CmdletBinding()]
param(
    [string]$ProjectRoot,
    [Parameter(Mandatory = $true)]
    [string]$Version,
    [string]$InputDir,
    [string]$SkinZipPath,
    [long]$MinCompanionBytes = 52428800,
    [string]$ExpectedGuardHash = '65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6',
    [string]$ExpectedClubProfilesHash = '5ced6b9c4a4118d0cbba73039265abd8ca31b836e513ee867f2f186fd4e3fa2a',
    [switch]$RequireSkinZip
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.Security

if (-not $ProjectRoot) {
    $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
    $ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $scriptDir '..\..')).Path
}
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
if (-not $InputDir) { $InputDir = Join-Path $ProjectRoot 'dist' }
$InputDir = (Resolve-Path -LiteralPath $InputDir).Path

$ExpectedGuardHash = $ExpectedGuardHash.ToLowerInvariant()
$ExpectedClubProfilesHash = $ExpectedClubProfilesHash.ToLowerInvariant()

function Fail([string]$Message) {
    throw "VERIFY-RELEASE-ASSETS FAILED: $Message"
}

function Get-FileSha256([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Get-BytesSha256([byte[]]$Bytes) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        return (($sha.ComputeHash($Bytes) | ForEach-Object { $_.ToString('x2') }) -join '')
    } finally {
        $sha.Dispose()
    }
}

function Get-EntryBytes($Archive, [string]$Name) {
    $entry = $Archive.GetEntry($Name)
    if (-not $entry) { return $null }
    $stream = $entry.Open()
    try {
        $ms = New-Object System.IO.MemoryStream
        $stream.CopyTo($ms)
        $bytes = $ms.ToArray()
        return ,$bytes
    } finally {
        $stream.Dispose()
    }
}

function Get-EntryNames($Archive) {
    return @($Archive.Entries | ForEach-Object { $_.FullName })
}

function Assert-ForwardSlashEntries([string[]]$Names, [string]$Context) {
    foreach ($n in $Names) {
        if ($n.Contains('\')) {
            Fail "$Context contains a ZIP entry with backslash separators: $n"
        }
    }
}

function Assert-NoForbiddenEntries([string[]]$Names, [string]$Context) {
    foreach ($n in $Names) {
        $leaf = ($n -replace '\\', '/').Split('/')[-1]
        if ($leaf -ieq 'Trophy.rar' -or $n -imatch '(?i)trophy\.rar$') {
            Fail "$Context contains forbidden Trophy.rar entry: $n"
        }
        if ($n -imatch '(?i)\.tar\.gz$') {
            Fail "$Context contains forbidden .tar.gz entry: $n"
        }
    }
}

function Assert-ReadmeText([string]$Text, [string]$Context) {
    if ($Text -notmatch 'Zeus69') {
        Fail "$Context README.md is missing the Zeus69 credit"
    }
    if ($Text -notmatch 'sortitoutsi\.net') {
        Fail "$Context README.md is missing the sortitoutsi.net credit URL"
    }
    if ($Text -notmatch 'ui-visualtreeassets_assets_matchvisualtreeassetpreload\.bundle') {
        Fail "$Context README.md is missing the separate bundle warning"
    }
}

function Assert-Payload($Archive, [string]$Context) {
    $manifestBytes = Get-EntryBytes $Archive 'payload/manifest.json'
    if ($null -eq $manifestBytes) { Fail "$Context is missing payload/manifest.json" }
    try {
        $manifest = [System.Text.Encoding]::UTF8.GetString($manifestBytes) | ConvertFrom-Json
    } catch {
        Fail "$Context has an invalid payload/manifest.json: $($_.Exception.Message)"
    }
    if ($manifest.version -ne $Version) {
        Fail "$Context payload/manifest.json version '$($manifest.version)' does not match '$Version'"
    }

    $clubBytes = Get-EntryBytes $Archive 'payload/club-profiles.json'
    if ($null -eq $clubBytes) { Fail "$Context is missing payload/club-profiles.json" }
    $clubHash = Get-BytesSha256 $clubBytes
    if ($clubHash -ne $ExpectedClubProfilesHash) {
        Fail "$Context payload/club-profiles.json SHA-256 $clubHash != $ExpectedClubProfilesHash"
    }

    $guardBytes = Get-EntryBytes $Archive 'payload/skin/fea-27/modules/stadium-city.uss'
    if ($null -eq $guardBytes) { Fail "$Context is missing payload/skin/fea-27/modules/stadium-city.uss" }
    $guardHash = Get-BytesSha256 $guardBytes
    if ($guardHash -ne $ExpectedGuardHash) {
        Fail "$Context stadium-city.uss SHA-256 $guardHash != $ExpectedGuardHash"
    }

    $gtaManifest = Get-EntryBytes $Archive 'payload/gta-skin/gta-skin-manifest.json'
    if ($null -eq $gtaManifest) { Fail "$Context is missing payload/gta-skin/gta-skin-manifest.json" }

    $names = Get-EntryNames $Archive
    $gtaImages = @($names | Where-Object { $_ -match '^payload/skin/fea-27/assets/gta-skin/.+\.jpe?g$' })
    if ($gtaImages.Count -eq 0) {
        Fail "$Context is missing payload/skin/fea-27/assets/gta-skin/* images"
    }
    $payloadGtaImages = @($names | Where-Object { $_ -match '^payload/gta-skin/assets/gta-skin/.+\.jpe?g$' })
    if ($payloadGtaImages.Count -eq 0) {
        Fail "$Context is missing payload/gta-skin/assets/gta-skin/* images"
    }
}

function Assert-WindowsPe([byte[]]$Bytes, [string]$Context) {
    if ($Bytes.Length -lt 64) { Fail "$Context executable is too small ($($Bytes.Length) bytes)" }
    if ($Bytes[0] -ne 0x4D -or $Bytes[1] -ne 0x5A) {
        Fail "$Context executable is missing the MZ header"
    }
    $pe = [BitConverter]::ToInt32($Bytes, 0x3C)
    if ($pe -lt 0 -or ($pe + 24 + 68 + 2) -ge $Bytes.Length) {
        Fail "$Context executable has an invalid PE offset ($pe)"
    }
    $signature = [BitConverter]::ToUInt32($Bytes, $pe)
    if ($signature -ne 0x00004550) {
        Fail "$Context executable is missing the PE signature"
    }
    $machine = [BitConverter]::ToUInt16($Bytes, $pe + 4)
    if ($machine -ne 0x8664) {
        Fail ("$Context executable machine is 0x{0:X4}, expected 0x8664 (x64)" -f $machine)
    }
    $subsystem = [BitConverter]::ToUInt16($Bytes, $pe + 24 + 68)
    if ($subsystem -ne 2) {
        Fail "$Context executable subsystem is $subsystem, expected 2 (Windows GUI)"
    }
}

function Get-FrontendAssetNeedles([string]$Root) {
    $indexPath = Join-Path $Root 'tools\skin-engine\dist\index.html'
    if (-not (Test-Path -LiteralPath $indexPath)) {
        Fail "Frontend dist/index.html not found: $indexPath"
    }
    $html = Get-Content -LiteralPath $indexPath -Raw
    $needles = @()
    $matches = [regex]::Matches($html, '(?:src|href)="/(assets/[^"]+)"')
    foreach ($m in $matches) { $needles += $m.Groups[1].Value }
    if ($needles.Count -eq 0) {
        Fail "No /assets/ references found in $indexPath"
    }
    return $needles
}

function Assert-EmbeddedFrontend([byte[]]$Bytes, [string[]]$Needles, [string]$Context) {
    $latin1 = [System.Text.Encoding]::GetEncoding(28591).GetString($Bytes)
    foreach ($needle in $Needles) {
        if ($latin1.IndexOf($needle, [System.StringComparison]::Ordinal) -lt 0) {
            Fail "$Context executable does not contain embedded frontend asset '$needle' (probably a dev-url build)"
        }
    }
}

function Assert-CompanionZip([string]$Path, [string]$Kind, [string[]]$FrontendNeedles) {
    if (-not (Test-Path -LiteralPath $Path)) { Fail "Missing Companion asset: $Path" }
    $item = Get-Item -LiteralPath $Path
    $sha = Get-FileSha256 $item.FullName
    if ($item.Length -lt $MinCompanionBytes) {
        Fail "$($item.Name) is $($item.Length) bytes, below the $MinCompanionBytes byte size floor"
    }
    $archive = [System.IO.Compression.ZipFile]::OpenRead($item.FullName)
    try {
        $names = Get-EntryNames $archive
        Assert-NoForbiddenEntries $names $item.Name
        Assert-ForwardSlashEntries $names $item.Name

        $readmeBytes = Get-EntryBytes $archive 'README.md'
        if ($null -eq $readmeBytes) { Fail "$($item.Name) is missing README.md" }
        Assert-ReadmeText ([System.Text.Encoding]::UTF8.GetString($readmeBytes)) $item.Name

        Assert-Payload $archive $item.Name

        switch ($Kind) {
            'windows' {
                $exeName = "FEA-27-Companion-$Version.exe"
                if ($names -notcontains $exeName) { Fail "$($item.Name) is missing $exeName" }
                if ($names -notcontains 'fea-cli.exe') { Fail "$($item.Name) is missing fea-cli.exe" }
                $exeBytes = Get-EntryBytes $archive $exeName
                Assert-WindowsPe $exeBytes "$($item.Name):$exeName"
                Assert-EmbeddedFrontend $exeBytes $FrontendNeedles "$($item.Name):$exeName"
            }
            'linux' {
                if ($names -notcontains 'fea-companion.sh') { Fail "$($item.Name) is missing fea-companion.sh" }
                if ($names -notcontains 'bin/fea-cli') { Fail "$($item.Name) is missing bin/fea-cli" }
                if ($names -notcontains 'README-LINUX.txt') { Fail "$($item.Name) is missing README-LINUX.txt" }
            }
            'macos' {
                if ($names -notcontains 'FEA-27-Companion.command') { Fail "$($item.Name) is missing FEA-27-Companion.command" }
                if ($names -notcontains 'README-MACOS.txt') { Fail "$($item.Name) is missing README-MACOS.txt" }
            }
        }
        Write-Host ("VERIFY OK {0}  size={1}  sha256={2}  entries={3}" -f $item.Name, $item.Length, $sha, $names.Count)
    } finally {
        $archive.Dispose()
    }
}

$frontendNeedles = Get-FrontendAssetNeedles $ProjectRoot

$winZip = Join-Path $InputDir "FEA-27-Companion-$Version-windows-x64.zip"
$linuxZip = Join-Path $InputDir "FEA-27-Companion-$Version-linux-x64.zip"
$macZip = Join-Path $InputDir "FEA-27-Companion-$Version-macos-universal.zip"
$setupExe = Join-Path $InputDir "FEA-27.Companion_${Version}_x64-setup.exe"

Assert-CompanionZip $winZip 'windows' $frontendNeedles
Assert-CompanionZip $linuxZip 'linux' $frontendNeedles
Assert-CompanionZip $macZip 'macos' $frontendNeedles

if (-not (Test-Path -LiteralPath $setupExe)) { Fail "Missing Companion setup installer: $setupExe" }
$setupItem = Get-Item -LiteralPath $setupExe
if ($setupItem.Length -lt $MinCompanionBytes) {
    Fail "$($setupItem.Name) is $($setupItem.Length) bytes, below the $MinCompanionBytes byte size floor"
}
$setupHeader = [System.IO.File]::ReadAllBytes($setupItem.FullName)
if ($setupHeader.Length -lt 2 -or $setupHeader[0] -ne 0x4D -or $setupHeader[1] -ne 0x5A) {
    Fail "$($setupItem.Name) is not a valid MZ executable"
}
Write-Host ("VERIFY OK {0}  size={1}  sha256={2}" -f $setupItem.Name, $setupItem.Length, (Get-FileSha256 $setupItem.FullName))

$resolvedSkinZip = $SkinZipPath
if (-not $resolvedSkinZip) {
    $candidate = Join-Path $InputDir "fea-skin-$Version.zip"
    if (Test-Path -LiteralPath $candidate) {
        $resolvedSkinZip = $candidate
    } else {
        $legacy = Join-Path $InputDir "FEA-Skin-27-v$Version.zip"
        if (Test-Path -LiteralPath $legacy) { $resolvedSkinZip = $legacy }
    }
}
if ($RequireSkinZip -and -not $resolvedSkinZip) {
    Fail "Skin ZIP not found (expected fea-skin-$Version.zip)"
}
if ($resolvedSkinZip) {
    if (-not (Test-Path -LiteralPath $resolvedSkinZip)) { Fail "Skin ZIP not found: $resolvedSkinZip" }
    $skinItem = Get-Item -LiteralPath $resolvedSkinZip
    $skinArchive = [System.IO.Compression.ZipFile]::OpenRead($skinItem.FullName)
    try {
        $names = Get-EntryNames $skinArchive
        Assert-NoForbiddenEntries $names $skinItem.Name
        Assert-ForwardSlashEntries $names $skinItem.Name
        foreach ($n in $names) {
            if ($n -imatch '(?i)\.exe$') { Fail "$($skinItem.Name) must not contain an .exe: $n" }
            if ($n -imatch '(?i)\.bundle$') { Fail "$($skinItem.Name) must not contain a .bundle: $n" }
        }
        $readmeBytes = Get-EntryBytes $skinArchive 'README.md'
        if ($null -eq $readmeBytes) { Fail "$($skinItem.Name) is missing README.md" }
        Assert-ReadmeText ([System.Text.Encoding]::UTF8.GetString($readmeBytes)) $skinItem.Name
        $guardBytes = Get-EntryBytes $skinArchive 'skin/fea-27/modules/stadium-city.uss'
        if ($null -eq $guardBytes) { Fail "$($skinItem.Name) is missing skin/fea-27/modules/stadium-city.uss" }
        if ((Get-BytesSha256 $guardBytes) -ne $ExpectedGuardHash) {
            Fail "$($skinItem.Name) stadium-city.uss hash mismatch"
        }
        Write-Host ("VERIFY OK {0}  size={1}  sha256={2}  entries={3}" -f $skinItem.Name, $skinItem.Length, (Get-FileSha256 $skinItem.FullName), $names.Count)
    } finally {
        $skinArchive.Dispose()
    }
}

Write-Host "VERIFY-RELEASE-ASSETS DONE ($Version)"
