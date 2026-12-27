[CmdletBinding()]
param(
    [string]$BackupPath,
    [string]$BackupRoot = 'D:\Fea Skin\backups'
)

$ErrorActionPreference = 'Stop'

if (-not $BackupPath) {
    $latest = Get-ChildItem -LiteralPath $BackupRoot -Directory -Filter 'vanilla-*' |
        Sort-Object Name -Descending | Select-Object -First 1
    if (-not $latest) { throw "Yedek bulunamadi: $BackupRoot" }
    $BackupPath = $latest.FullName
}

$sumsPath = Join-Path $BackupPath 'SHA256SUMS.txt'
if (-not (Test-Path -LiteralPath $sumsPath)) { throw "SHA256SUMS.txt yok: $sumsPath" }

$bad = 0
$ok = 0
foreach ($line in Get-Content -LiteralPath $sumsPath) {
    if ($line -notmatch '^([0-9a-fA-F]{64}) [ *](.+)$') { continue }
    $expected = $matches[1].ToLowerInvariant()
    $rel = $matches[2].Replace('/', '\')
    $file = Join-Path $BackupPath $rel
    if (-not (Test-Path -LiteralPath $file)) {
        Write-Host "MISSING $rel"
        $bad++
        continue
    }
    $actual = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $expected) {
        Write-Host "MISMATCH $rel"
        $bad++
    }
    else {
        $ok++
    }
}

Write-Host ("VERIFY ok={0} bad={1} backup={2}" -f $ok, $bad, $BackupPath)
if ($bad -gt 0) { exit 1 }