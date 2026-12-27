[CmdletBinding()]
param(
    [string]$ManifestPath = 'D:\Fea Skin\src\config\deploy-manifest.json',
    [string]$ProjectRoot = 'D:\Fea Skin',
    [string]$Version,
    [string]$BackupRoot = 'D:\Fea Skin\backups',
    [string]$UserDataRoot,
    [string]$GameRoot,
    [switch]$SkipBackup,
    [switch]$SkipBundles,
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

# Deploy her zaman en guncel dist'i kullanir: -Version verilirse o, yoksa en yeni fea-skin-*.
$distRoot = Join-Path $ProjectRoot 'dist'
$distDir = if ($Version) {
    Join-Path $distRoot "fea-skin-$Version"
}
else {
    Get-ChildItem -LiteralPath $distRoot -Directory -Filter 'fea-skin-*' -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1 -ExpandProperty FullName
}
if (-not $distDir -or -not (Test-Path -LiteralPath $distDir)) {
    throw "Deploy edilecek dist bulunamadi: $distRoot (Version='$Version')"
}
$distSkin = Join-Path $distDir 'skin\fea-27'
if (-not (Test-Path -LiteralPath $distSkin)) {
    throw "Skin klasoru bulunamadi: $distSkin"
}
Write-Host "DEPLOY SOURCE $distSkin"

if (-not $SkipBackup) {
    $backupScript = Join-Path $PSScriptRoot '..\restore\Backup-Vanilla.ps1'
    & $backupScript -ManifestPath $ManifestPath -BackupRoot $BackupRoot -UserDataRoot $userRoot -GameRoot $game
}

$log = New-Object System.Collections.Generic.List[string]
$log.Add("DEPLOY $(Get-Date -Format o) userDataRoot=$userRoot")

foreach ($t in $manifest.targets) {
    $source = if ($t.id -eq 'skin') { $distSkin } else { Join-Path $ProjectRoot $t.source }
    $dest = Resolve-FeaTemplate $t.target $userRoot $game
    if (-not (Test-Path -LiteralPath $source)) {
        Write-Host ("SKIP {0} (kaynak yok: {1})" -f $t.id, $source)
        $log.Add("SKIP $($t.id) source=$source")
        continue
    }
    if ($DryRun) {
        Write-Host ("DRY-RUN {0} {1} -> {2}" -f $t.id, $source, $dest)
        continue
    }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Path (Join-Path $source '*') -Destination $dest -Recurse -Force
    $count = (Get-ChildItem -LiteralPath $source -Recurse -File).Count
    Write-Host ("DEPLOY {0} files={1} -> {2}" -f $t.id, $count, $dest)
    $log.Add("DEPLOY $($t.id) files=$count target=$dest")

    if ($t.id -eq 'skin') {
        $srcTheme = Join-Path $source 'fea-theme.uss'
        $dstTheme = Join-Path $dest 'fea-theme.uss'
        if (-not (Test-Path -LiteralPath $srcTheme)) { throw "Kaynakta fea-theme.uss yok: $srcTheme" }
        if (-not (Test-Path -LiteralPath $dstTheme)) { throw "Hedefte fea-theme.uss yok: $dstTheme" }
        $srcHash = (Get-FileHash -LiteralPath $srcTheme -Algorithm SHA256).Hash
        $dstHash = (Get-FileHash -LiteralPath $dstTheme -Algorithm SHA256).Hash
        if ($srcHash -ne $dstHash) {
            throw "fea-theme.uss dogrulama basarisiz: src=$srcHash dst=$dstHash"
        }
        Write-Host ("VERIFY fea-theme.uss sha256={0} mtime={1}" -f $dstHash.Substring(0, 12), (Get-Item -LiteralPath $dstTheme).LastWriteTime.ToString('s'))
        $log.Add("VERIFY fea-theme.uss sha256=$dstHash")
    }
}

if (-not $SkipBundles -and $manifest.bundlePatch -and $manifest.bundlePatch.enabled) {
    if ($DryRun) {
        Write-Host ("DRY-RUN bundlePatch {0}" -f $manifest.bundlePatch.script)
    }
    else {
        $bundleScript = Join-Path $ProjectRoot $manifest.bundlePatch.script
        $bundlePatch = Join-Path $ProjectRoot $manifest.bundlePatch.patch
        & $bundleScript -ProjectRoot $ProjectRoot -PatchPath $bundlePatch
        $bundleExit = $LASTEXITCODE
        if ($bundleExit -eq 2) {
            Write-Warning 'FM27 acik: bundle yamasi atlandi (Patch-Bundles exit 2).'
            $log.Add('SKIP bundles (FM27 running)')
        }
        elseif ($bundleExit -ne 0) {
            throw "Patch-Bundles basarisiz (exit $bundleExit)."
        }
        else {
            $log.Add('PATCH bundles OK')
        }
    }
}

$logDir = Join-Path $ProjectRoot 'docs\architecture'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log | Add-Content -LiteralPath (Join-Path $logDir 'deploy-log.txt') -Encoding UTF8
Write-Host 'DEPLOY DONE'