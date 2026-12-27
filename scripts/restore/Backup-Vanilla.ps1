[CmdletBinding()]
param(
    [string]$ManifestPath = 'D:\Fea Skin\src\config\deploy-manifest.json',
    [string]$BackupRoot = 'D:\Fea Skin\backups',
    [string]$UserDataRoot,
    [string]$GameRoot,
    [string]$BundleRoot,
    [switch]$IncludeBundles,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

function Resolve-FeaTemplate {
    param([string]$Value, [string]$UserRoot, [string]$Game)
    if ($null -eq $Value) { return $null }
    $v = $Value.Replace('{{userDataRoot}}', $UserRoot)
    $v = $v.Replace('{{gameRoot}}', $Game)
    return $v
}

$manifest = Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json
$userRoot = if ($UserDataRoot) { $UserDataRoot } else { $manifest.userDataRoot }
$game = if ($GameRoot) { $GameRoot } else { $manifest.gameRoot }

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupDir = Join-Path $BackupRoot ('vanilla-' + $stamp)

if ($DryRun) {
    Write-Host "DRY-RUN backup hedefi: $backupDir"
    foreach ($t in $manifest.targets) {
        $targetPath = Resolve-FeaTemplate $t.target $userRoot $game
        $exists = Test-Path -LiteralPath $targetPath
        Write-Host ("  {0} | {1} | exists={2}" -f $t.id, $targetPath, $exists)
    }
    return
}

New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
$hashLines = New-Object System.Collections.Generic.List[string]
$targetRecords = New-Object System.Collections.Generic.List[object]

foreach ($t in $manifest.targets) {
    $targetPath = Resolve-FeaTemplate $t.target $userRoot $game
    $exists = Test-Path -LiteralPath $targetPath
    $fileCount = 0
    if ($exists) {
        $dest = Join-Path (Join-Path $backupDir 'files') $t.id
        if (Test-Path -LiteralPath $targetPath -PathType Container) {
            New-Item -ItemType Directory -Force -Path $dest | Out-Null
            Copy-Item -Path (Join-Path $targetPath '*') -Destination $dest -Recurse -Force
        }
        else {
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
            Copy-Item -LiteralPath $targetPath -Destination $dest -Force
        }
        $base = if (Test-Path -LiteralPath $dest -PathType Container) { $dest } else { Split-Path -Parent $dest }
        foreach ($f in Get-ChildItem -LiteralPath $base -Recurse -File) {
            $rel = $f.FullName.Substring($backupDir.Length).TrimStart('\').Replace('\', '/')
            $hash = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
            $hashLines.Add(('{0} *{1}' -f $hash, $rel))
            $fileCount++
        }
    }
    $targetRecords.Add([pscustomobject]@{
        id          = $t.id
        target      = $targetPath
        source      = $t.source
        addedBySkin = [bool]$t.addedBySkin
        existed     = $exists
        fileCount   = $fileCount
    })
}

if ($IncludeBundles) {
    if (-not $BundleRoot) { $BundleRoot = $game }
    if (-not $BundleRoot -or -not (Test-Path -LiteralPath $BundleRoot)) {
        throw "BundleRoot bulunamadi: $BundleRoot"
    }
    $bundleNames = @(
        'ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle',
        'ui-tileslayouts_assets_all.bundle',
        'ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle',
        'ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle',
        'ui-visualtreeassets_assets_introvisualtreeassetpreload.bundle'
    )
    $bundleDest = Join-Path (Join-Path $backupDir 'files') 'bundles'
    New-Item -ItemType Directory -Force -Path $bundleDest | Out-Null
    $bundleCount = 0
    foreach ($name in $bundleNames) {
        $src = Join-Path $BundleRoot $name
        if (-not (Test-Path -LiteralPath $src)) { Write-Host "SKIP bundle (yok): $name"; continue }
        $current = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLowerInvariant()
        $previous = @()
        Get-ChildItem -LiteralPath $BackupRoot -Directory -Filter 'vanilla-*' -ErrorAction SilentlyContinue | ForEach-Object {
            $prev = Join-Path $_.FullName ("files\bundles\$name")
            if (Test-Path -LiteralPath $prev) {
                $previous += (Get-FileHash -LiteralPath $prev -Algorithm SHA256).Hash.ToLowerInvariant()
            }
        }
        if ($previous | Where-Object { $_ -ne $current }) {
            Write-Host "KORUNDU $name : onceki vanilla yedek farkli (yamali veya surum farki). Uzerine yazilmadi."
            continue
        }
        Copy-Item -LiteralPath $src -Destination (Join-Path $bundleDest $name) -Force
        $hashLines.Add(('{0} *{1}' -f $current, "files/bundles/$name"))
        $bundleCount++
    }
    $targetRecords.Add([pscustomobject]@{
        id          = 'bundles'
        target      = $BundleRoot
        source      = ''
        addedBySkin = $false
        existed     = $true
        fileCount   = $bundleCount
    })
    Write-Host ("BACKUP bundles={0} -> {1}" -f $bundleCount, $bundleDest)
}

$sumsPath = Join-Path $backupDir 'SHA256SUMS.txt'
$hashLines | Set-Content -LiteralPath $sumsPath -Encoding ASCII

$meta = [pscustomobject]@{
    timestamp    = (Get-Date).ToString('o')
    manifestPath = (Resolve-Path -LiteralPath $ManifestPath).Path
    userDataRoot = $userRoot
    gameRoot     = $game
    fileCount    = $hashLines.Count
    targets      = $targetRecords
}
$meta | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $backupDir 'manifest.json') -Encoding UTF8

Write-Host ("BACKUP {0} files={1}" -f $backupDir, $hashLines.Count)