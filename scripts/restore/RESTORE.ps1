[CmdletBinding()]
param(
    [string]$BackupPath,
    [string]$BackupRoot = 'D:\Fea Skin\backups',
    [switch]$Apply,
    [switch]$Force,
    [switch]$IncludeBundles,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
if (-not $Apply) { $DryRun = $true }

if (-not $BackupPath) {
    $candidates = Get-ChildItem -LiteralPath $BackupRoot -Directory -Filter 'vanilla-*' -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending
    if ($IncludeBundles) {
        # Yalnizca 4 bundle'in TAMAMINI tasiyan yedekler secilebilir; kismi
        # (orn. sadece tiles) bir yedek diger bundle'lari yamali birakirdi.
        $bundleNames = @(
            'ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle',
            'ui-tileslayouts_assets_all.bundle',
            'ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle',
            'ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle'
        )
        $candidates = $candidates | Where-Object {
            $dir = Join-Path $_.FullName 'files\bundles'
            @($bundleNames | Where-Object { -not (Test-Path -LiteralPath (Join-Path $dir $_)) }).Count -eq 0
        }
    }
    $latest = $candidates | Select-Object -First 1
    if (-not $latest) { throw "Yedek bulunamadi: $BackupRoot (IncludeBundles=$([bool]$IncludeBundles))" }
    $BackupPath = $latest.FullName
}

$metaPath = Join-Path $BackupPath 'manifest.json'
$sumsPath = Join-Path $BackupPath 'SHA256SUMS.txt'
if (-not (Test-Path -LiteralPath $metaPath)) { throw "manifest.json yok: $metaPath" }
if (-not (Test-Path -LiteralPath $sumsPath)) { throw "SHA256SUMS.txt yok: $sumsPath" }

$meta = Get-Content -LiteralPath $metaPath -Raw | ConvertFrom-Json
$sums = @{}
foreach ($line in Get-Content -LiteralPath $sumsPath) {
    if ($line -match '^([0-9a-fA-F]{64}) [ *](.+)$') {
        $sums[$matches[2]] = $matches[1].ToLowerInvariant()
    }
}

$bad = New-Object System.Collections.Generic.List[string]
foreach ($rel in $sums.Keys) {
    $file = Join-Path $BackupPath ($rel.Replace('/', '\'))
    if (-not (Test-Path -LiteralPath $file)) { $bad.Add("MISSING $rel"); continue }
    $actual = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $sums[$rel]) { $bad.Add("MISMATCH $rel") }
}

Write-Host ("RESTORE backup={0} files={1} bad={2} apply={3}" -f $BackupPath, $sums.Count, $bad.Count, [bool]$Apply)
foreach ($b in $bad) { Write-Host "  $b" }
if ($bad.Count -gt 0 -and -not $Force) { throw 'Yedek dogrulamasi basarisiz. -Force ile zorlamadikca geri yuklenmez.' }

if ($DryRun) {
    foreach ($t in $meta.targets) {
        Write-Host ("  DRY-RUN {0} -> {1} (existed={2}, addedBySkin={3})" -f $t.id, $t.target, $t.existed, $t.addedBySkin)
    }
    return
}

$log = New-Object System.Collections.Generic.List[string]
$log.Add("RESTORE $(Get-Date -Format o) backup=$BackupPath force=$Force")

foreach ($t in $meta.targets) {
    if (-not $t.existed) { continue }
    $prefix = 'files/' + $t.id
    $targetPath = [string]$t.target
    $isDir = Test-Path -LiteralPath $targetPath -PathType Container

    foreach ($rel in $sums.Keys) {
        if ($rel -ne $prefix -and -not $rel.StartsWith($prefix + '/')) { continue }
        $sub = ''
        if ($rel.Length -gt $prefix.Length) { $sub = $rel.Substring($prefix.Length).TrimStart('/') }
        $dest = if ($sub) { Join-Path $targetPath ($sub.Replace('/', '\')) } else { $targetPath }
        $parent = Split-Path -Parent $dest
        if ($parent) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
        Copy-Item -LiteralPath (Join-Path $BackupPath ($rel.Replace('/', '\'))) -Destination $dest -Force
        $log.Add("COPY $rel -> $dest")
    }

    if ($t.addedBySkin -and $isDir) {
        foreach ($f in Get-ChildItem -LiteralPath $targetPath -Recurse -File) {
            $relToTarget = $f.FullName.Substring($targetPath.Length).TrimStart('\').Replace('\', '/')
            $backupRel = $prefix + '/' + $relToTarget
            if (-not $sums.ContainsKey($backupRel)) {
                Remove-Item -LiteralPath $f.FullName -Force
                $log.Add("REMOVE-ADDED $($f.FullName)")
            }
        }
    }
}

$badAfter = 0
foreach ($t in $meta.targets) {
    if (-not $t.existed) { continue }
    $prefix = 'files/' + $t.id
    $targetPath = [string]$t.target
    foreach ($rel in $sums.Keys) {
        if ($rel -ne $prefix -and -not $rel.StartsWith($prefix + '/')) { continue }
        $sub = ''
        if ($rel.Length -gt $prefix.Length) { $sub = $rel.Substring($prefix.Length).TrimStart('/') }
        $dest = if ($sub) { Join-Path $targetPath ($sub.Replace('/', '\')) } else { $targetPath }
        if (-not (Test-Path -LiteralPath $dest)) { $badAfter++; continue }
        $actual = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actual -ne $sums[$rel]) { $badAfter++ }
    }
}

$log.Add("RESULT badAfter=$badAfter")
New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
$log | Set-Content -LiteralPath (Join-Path $BackupRoot ('restore-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.log')) -Encoding UTF8
Write-Host ("RESTORE DONE badAfter={0}" -f $badAfter)
if ($badAfter -gt 0) { exit 1 }