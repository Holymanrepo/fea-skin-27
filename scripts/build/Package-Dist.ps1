[CmdletBinding()]
param(
    [string]$ProjectRoot = 'D:\Fea Skin',
    [string]$Version = '0.1.0'
)

$ErrorActionPreference = 'Stop'
$src = Join-Path $ProjectRoot ("dist\fea-skin-$Version")
$zip = Join-Path $ProjectRoot ("dist\fea-skin-$Version.zip")

if (-not (Test-Path -LiteralPath $src)) { throw "Dist yok: $src" }
if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force }
Compress-Archive -Path (Join-Path $src '*') -DestinationPath $zip -CompressionLevel Optimal
Write-Host ("PACKAGE {0}" -f $zip)