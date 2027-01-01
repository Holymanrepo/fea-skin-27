[CmdletBinding()]
param(
    [string]$ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path,
    [string]$Version = '0.3.7',
    [string]$GtaVersion = '0.1.0',
    [string]$LinuxCliPath = '',
    [long]$MinCompanionBytes = 52428800,
    [switch]$SkipTauriBuild
)

$ErrorActionPreference = 'Stop'

New-Item -ItemType Directory -Force -Path 'D:\ai\temp' | Out-Null
$env:TEMP = 'D:\ai\temp'
$env:TMP = 'D:\ai\temp'

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$guardHash = '65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6'
$guardRel  = 'skin/fea-27/modules/stadium-city.uss'
$contact   = 'X: @femrealbayrak'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Get-Sha256([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function New-ZipFromDirectory([string]$SourceDir, [string]$ZipPath) {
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

function Assert-VersionConsistency([string]$Ver) {
    $tauriConfPath = Join-Path $ProjectRoot 'tools\skin-engine\src-tauri\tauri.conf.json'
    $pkgPath      = Join-Path $ProjectRoot 'tools\skin-engine\package.json'
    $cargoPath    = Join-Path $ProjectRoot 'tools\skin-engine\Cargo.toml'
    $tauriConf = Get-Content -LiteralPath $tauriConfPath -Raw | ConvertFrom-Json
    $pkg       = Get-Content -LiteralPath $pkgPath -Raw | ConvertFrom-Json
    $cargoText = Get-Content -LiteralPath $cargoPath -Raw
    $match = [regex]::Match($cargoText, '(?s)\[workspace\.package\].*?version\s*=\s*"([^"]+)"')
    $cargoVersion = if ($match.Success) { $match.Groups[1].Value } else { '' }
    if ($tauriConf.version -ne $Ver) { throw "VERSION_MISMATCH: tauri.conf.json=$($tauriConf.version) expected=$Ver" }
    if ($pkg.version -ne $Ver) { throw "VERSION_MISMATCH: package.json=$($pkg.version) expected=$Ver" }
    if ($cargoVersion -ne $Ver) { throw "VERSION_MISMATCH: Cargo.toml workspace=$cargoVersion expected=$Ver" }
    $expectedResourceKey = "../../../dist/fea-companion-payload-$Ver/"
    $resourceKeys = @($tauriConf.bundle.resources.PSObject.Properties.Name)
    if ($resourceKeys -notcontains $expectedResourceKey) {
        throw "PAYLOAD_RESOURCE_MISMATCH: tauri.conf.json bundle.resources does not contain $expectedResourceKey"
    }
    Write-Host ("VERSION_CHECK OK {0}" -f $Ver)
}

# 1. Verify source guard BEFORE doing anything
$guardSrc = Join-Path $ProjectRoot 'src\styles\modules\stadium-city.uss'
if (-not (Test-Path -LiteralPath $guardSrc) -or ((Get-Sha256 $guardSrc) -ne $guardHash)) {
    throw "GUARD_MISMATCH - $guardSrc"
}
Write-Host ("GUARD_PRE MATCH {0}" -f $guardHash)
Assert-VersionConsistency -Ver $Version

# 2. Build clean skin & stage payload (WITHOUT ~1.65 GiB FEA-27-Stadiums-User)
$buildSkinScript = Join-Path $ProjectRoot 'scripts\build\Build-Skin.ps1'
& $buildSkinScript -ProjectRoot $ProjectRoot -Version $Version

$distRoot    = Join-Path $ProjectRoot 'dist'
$skinDist    = Join-Path $distRoot ("fea-skin-$Version")
$gtaDist     = Join-Path $distRoot ("gta-skin-$GtaVersion")
$payloadRoot = Join-Path $distRoot ("fea-companion-payload-$Version")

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

if (Test-Path -LiteralPath $payloadRoot) { Remove-Item -LiteralPath $payloadRoot -Recurse -Force }
New-Item -ItemType Directory -Force -Path (Join-Path $payloadRoot 'skin\fea-27') | Out-Null
Copy-Item -Path (Join-Path $skinDist 'skin\fea-27\*') -Destination (Join-Path $payloadRoot 'skin\fea-27') -Recurse -Force
Copy-Item -LiteralPath (Join-Path $ProjectRoot 'src\config\club-profiles.json') -Destination (Join-Path $payloadRoot 'club-profiles.json') -Force

New-Item -ItemType Directory -Force -Path (Join-Path $payloadRoot 'gta-skin') | Out-Null
Copy-Item -Path (Join-Path $gtaDist '*') -Destination (Join-Path $payloadRoot 'gta-skin') -Recurse -Force

$stagedGuard = Join-Path $payloadRoot ($guardRel.Replace('/', '\'))
if ((Get-Sha256 $stagedGuard) -ne $guardHash) {
    throw 'GUARD_MISMATCH - staged payload stadium-city.uss'
}
if (-not (Test-Path -LiteralPath (Join-Path $payloadRoot 'skin\fea-27\assets\gta-skin\gta-skin-manifest.json'))) {
    throw 'PAYLOAD_INCOMPLETE - skin/fea-27/assets/gta-skin/gta-skin-manifest.json missing'
}

$manifestFiles = @()
Get-ChildItem -LiteralPath $payloadRoot -File -Recurse | Sort-Object FullName | ForEach-Object {
    $rel = $_.FullName.Substring($payloadRoot.Length + 1).Replace('\', '/')
    $manifestFiles += [ordered]@{
        path   = $rel
        size   = $_.Length
        sha256 = (Get-Sha256 $_.FullName)
    }
}
$manifestObj = [ordered]@{
    schema  = 1
    version = $Version
    contact = $contact
    guard   = [ordered]@{ path = $guardRel; sha256 = $guardHash }
    files   = $manifestFiles
}
[System.IO.File]::WriteAllText((Join-Path $payloadRoot 'manifest.json'), (($manifestObj | ConvertTo-Json -Depth 6) + "`n"), $utf8NoBom)
Write-Host ("PAYLOAD_READY {0} ({1} files)" -f $payloadRoot, $manifestFiles.Count)

# 3. Frontend + Rust engine checks & builds
$engineDir = Join-Path $ProjectRoot 'tools\skin-engine'
Push-Location $engineDir
try {
    if (-not (Test-Path -LiteralPath (Join-Path $engineDir 'node_modules'))) {
        & npm install
        if ($LASTEXITCODE -ne 0) { throw 'npm install failed' }
    }
    & npx tsc --noEmit
    if ($LASTEXITCODE -ne 0) { throw 'tsc --noEmit failed' }

    & cargo check --workspace
    if ($LASTEXITCODE -ne 0) { throw 'cargo check --workspace failed' }

    & cargo test -p fea-core
    if ($LASTEXITCODE -ne 0) { throw 'cargo test -p fea-core failed' }

    & cargo build --release -p fea-cli
    if ($LASTEXITCODE -ne 0) { throw 'cargo build --release -p fea-cli failed' }

    if (-not $SkipTauriBuild) {
        & npx tauri build --bundles nsis
        if ($LASTEXITCODE -ne 0) { throw 'npx tauri build --bundles nsis failed' }
    }
} finally {
    Pop-Location
}

# 4. Windows x64 outputs (v0.3.4-parity setup.exe + portable zip)
$winGuiExe = Join-Path $engineDir 'target\release\fea-companion.exe'
$winCliExe = Join-Path $engineDir 'target\release\fea-cli.exe'
$winSetupOut = Join-Path $distRoot ("FEA-27.Companion_${Version}_x64-setup.exe")
$winZipStage = Join-Path $distRoot ("fea-companion-$Version-win-x64")
$winZipOut   = Join-Path $distRoot ("FEA-27-Companion-$Version-windows-x64.zip")
$commonReadme = @"
# FEA-27 Companion

Cross-platform Companion for FEA Skin 27.

## Credits
- Zeus69 - https://sortitoutsi.net

## Note
The binary game bundle ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle is intentionally NOT included in this archive. Keep it outside and apply it separately per the deployment guide.
"@

if (-not $SkipTauriBuild) {
    $nsisExe = Get-ChildItem -LiteralPath (Join-Path $engineDir 'target\release\bundle\nsis') -Filter "*_${Version}_*-setup.exe" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $nsisExe) {
        $nsisExe = Get-ChildItem -LiteralPath (Join-Path $engineDir 'target\release\bundle\nsis') -Filter '*-setup.exe' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    }
    if (-not $nsisExe) { throw 'NSIS setup.exe not found' }
    Copy-Item -LiteralPath $nsisExe.FullName -Destination $winSetupOut -Force
    Write-Host ("WIN_SETUP {0}" -f $winSetupOut)

    if (Test-Path -LiteralPath $winZipStage) { Remove-Item -LiteralPath $winZipStage -Recurse -Force }
    if (Test-Path -LiteralPath $winZipOut) { Remove-Item -LiteralPath $winZipOut -Force }
    New-Item -ItemType Directory -Force -Path (Join-Path $winZipStage 'payload') | Out-Null
    Copy-Item -LiteralPath $winGuiExe -Destination (Join-Path $winZipStage ("FEA-27-Companion-$Version.exe")) -Force
    Copy-Item -LiteralPath $winCliExe -Destination (Join-Path $winZipStage 'fea-cli.exe') -Force
    Copy-Item -Path (Join-Path $payloadRoot '*') -Destination (Join-Path $winZipStage 'payload') -Recurse -Force
    [System.IO.File]::WriteAllText((Join-Path $winZipStage 'README.md'), $commonReadme, $utf8NoBom)
    New-ZipFromDirectory -SourceDir $winZipStage -ZipPath $winZipOut
    Write-Host ("WIN_PORTABLE_ZIP {0}" -f $winZipOut)
}

# 5. Linux x64 cross-compiled static musl fea-cli + Garuda/Proton/Lutris launcher package
$sysroot = (& rustc --print sysroot).Trim()
$lldPath = Join-Path $sysroot 'lib\rustlib\x86_64-pc-windows-msvc\bin\rust-lld.exe'
$linuxOut = Join-Path $distRoot ("FEA-27-Companion-$Version-linux-x64.zip")
$linuxStage = Join-Path $distRoot ("fea-companion-$Version-linux-x64")
if (Test-Path -LiteralPath $linuxStage) { Remove-Item -LiteralPath $linuxStage -Recurse -Force }
if (Test-Path -LiteralPath $linuxOut) { Remove-Item -LiteralPath $linuxOut -Force }
New-Item -ItemType Directory -Force -Path (Join-Path $linuxStage 'bin') | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $linuxStage 'payload') | Out-Null
Copy-Item -Path (Join-Path $payloadRoot '*') -Destination (Join-Path $linuxStage 'payload') -Recurse -Force

if ($LinuxCliPath) {
    if (-not (Test-Path -LiteralPath $LinuxCliPath)) { throw "LINUX_CLI_MISSING - $LinuxCliPath" }
    $linuxCli = (Resolve-Path -LiteralPath $LinuxCliPath).Path
    Write-Host ("LINUX_CLI_PREBUILT {0}" -f $linuxCli)
} else {
    $installedTargets = (& rustup target list --installed) -join "`n"
    if ($installedTargets -notmatch 'x86_64-unknown-linux-musl') {
        & rustup target add x86_64-unknown-linux-musl
    }

    $prevLinker = $env:CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER
    $prevRustflags = $env:RUSTFLAGS
    try {
        $env:CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER = $lldPath
        $env:RUSTFLAGS = '-C linker-flavor=ld.lld'
        Push-Location $engineDir
        & cargo build --release -p fea-cli --target x86_64-unknown-linux-musl
        if ($LASTEXITCODE -ne 0) { throw 'Linux musl cross-compile failed' }
    } finally {
        Pop-Location
        $env:CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER = $prevLinker
        $env:RUSTFLAGS = $prevRustflags
    }

    $linuxCli = Join-Path $engineDir 'target\x86_64-unknown-linux-musl\release\fea-cli'
}
$elfBytes = [System.IO.File]::ReadAllBytes($linuxCli)[0..3]
if ($elfBytes[0] -ne 0x7F -or $elfBytes[1] -ne 0x45 -or $elfBytes[2] -ne 0x4C -or $elfBytes[3] -ne 0x46) {
    throw 'Linux fea-cli binary is not a valid ELF executable!'
}
Copy-Item -LiteralPath $linuxCli -Destination (Join-Path $linuxStage 'bin\fea-cli') -Force

$linuxSh = @'
#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLI="$ROOT/bin/fea-cli"
PAYLOAD="$ROOT/payload"
chmod +x "$CLI" 2>/dev/null || true

echo "=== FEA-27 Companion (Garuda / Linux / Steam Proton / Lutris) ==="
echo "State dir: ${XDG_DATA_HOME:-$HOME/.local/share}/fea-27-companion"
"$CLI" status --payload "$PAYLOAD" || true
echo ""
echo "1) Tam Kurulum (23 USS + 35 VTA Bundle Yamasi + Otomatik GTA Skin + Desktop Baslatici)"
echo "2) Tema Profili Uygula (103 Profil: Dunya Ligleri + GTA Skin)"
echo "3) Bundle'lari Vanilla'ya Geri Yukle"
echo "4) Kaldir (Uninstall)"
echo "5) Stadyum Paketi (FEA-Stadiums) Durumunu Kontrol Et"
echo "0) Cikis"
read -r -p "Secim: " choice
case "$choice" in
  1)
    read -r -p "Kulup slug/ID (bos = varsayilan): " prof
    if [ -n "$prof" ]; then
      "$CLI" install --payload "$PAYLOAD" --profile "$prof" --shortcut
    else
      "$CLI" install --payload "$PAYLOAD" --shortcut
    fi
    "$CLI" shortcut --exe "$ROOT/fea-companion.sh" || true
    ;;
  2)
    "$CLI" profiles --payload "$PAYLOAD"
    read -r -p "Kulup slug/ID: " prof
    "$CLI" apply-profile "$prof" --payload "$PAYLOAD"
    ;;
  3) "$CLI" restore ;;
  4) "$CLI" uninstall ;;
  5) "$CLI" stadiums ;;
  *) exit 0 ;;
esac
'@ -replace "`r`n", "`n"
[System.IO.File]::WriteAllText((Join-Path $linuxStage 'fea-companion.sh'), $linuxSh, $utf8NoBom)

$linuxReadme = @"
FEA-27 Companion v$Version (Linux x64 - Garuda / Steam Proton / Lutris)
Contact: $contact
Guard SHA-256: $guardHash

Kullanim:
  unzip FEA-27-Companion-$Version-linux-x64.zip -d FEA-27-Companion-$Version-linux-x64
  cd FEA-27-Companion-$Version-linux-x64
  chmod +x fea-companion.sh bin/fea-cli
  ./fea-companion.sh

Ozellikler:
- Steam Proton (compatdata), Lutris YAML/Wine prefix ve Garuda/Arch dizinlerini otomatik tespit eder.
- State/journal/backup dosyalari ~/.local/share/fea-27-companion altinda izole tutulur.
- ~1.65 GiB FEA-27-Stadiums-User paketi dahil degildir; Proton Documents/Sports Interactive/Football Manager 27/graphics/FEA-Stadiums altina acin.
"@ -replace "`r`n", "`n"
[System.IO.File]::WriteAllText((Join-Path $linuxStage 'README-LINUX.txt'), $linuxReadme, $utf8NoBom)
[System.IO.File]::WriteAllText((Join-Path $linuxStage 'README.md'), $commonReadme, $utf8NoBom)

New-ZipFromDirectory -SourceDir $linuxStage -ZipPath $linuxOut
Write-Host ("LINUX_X64 {0}" -f $linuxOut)

# 6. macOS (arm64 / x64 Universal) launcher + Python engine matching fea-core paths & guard
$macOut = Join-Path $distRoot ("FEA-27-Companion-$Version-macos-universal.zip")
$macStage = Join-Path $distRoot ("fea-companion-$Version-macos-universal")
if (Test-Path -LiteralPath $macStage) { Remove-Item -LiteralPath $macStage -Recurse -Force }
if (Test-Path -LiteralPath $macOut) { Remove-Item -LiteralPath $macOut -Force }
New-Item -ItemType Directory -Force -Path (Join-Path $macStage 'payload') | Out-Null
Copy-Item -Path (Join-Path $payloadRoot '*') -Destination (Join-Path $macStage 'payload') -Recurse -Force

$macCmd = @'
#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PAYLOAD="$ROOT/payload"
USER_DIR="$HOME/Library/Application Support/Sports Interactive/Football Manager 27"
STATE_DIR="$HOME/Library/Application Support/FEA-27 Companion"
GUARD_EXPECTED="65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6"
mkdir -p "$STATE_DIR/logs" "$STATE_DIR/backups" "$USER_DIR/skins"

if pgrep -x "fm" >/dev/null 2>&1; then
  echo "HATA: Football Manager 27 acik. Lutfen once oyunu kapatin."
  exit 2
fi

python3 - "$PAYLOAD" "$USER_DIR" "$STATE_DIR" "$GUARD_EXPECTED" <<'PY'
import hashlib, json, os, shutil, sys
from pathlib import Path

payload = Path(sys.argv[1])
user_dir = Path(sys.argv[2])
state_dir = Path(sys.argv[3])
guard_expected = sys.argv[4]

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().lower()

manifest = json.loads((payload / "manifest.json").read_text("utf-8"))
guard_file = payload / "skin/fea-27/modules/stadium-city.uss"
if sha256(guard_file) != guard_expected:
    raise SystemExit("GUARD_MISMATCH")

for entry in manifest["files"]:
    fp = payload / entry["path"]
    if not fp.is_file() or sha256(fp) != entry["sha256"].lower():
        raise SystemExit(f"SHA256_MISMATCH: {entry['path']}")

dst = user_dir / "skins/fea-27"
dst_new = user_dir / "skins/fea-27.fea-new"
dst_old = user_dir / "skins/fea-27.fea-old"
shutil.rmtree(dst_new, ignore_errors=True)
shutil.rmtree(dst_old, ignore_errors=True)
shutil.copytree(payload / "skin/fea-27", dst_new)
if sha256(dst_new / "modules/stadium-city.uss") != guard_expected:
    shutil.rmtree(dst_new, ignore_errors=True)
    raise SystemExit("STAGED_GUARD_MISMATCH")
if dst.exists():
    dst.rename(dst_old)
dst_new.rename(dst)
shutil.rmtree(dst_old, ignore_errors=True)

gta_src = payload / "gta-skin"
if gta_src.is_dir():
    (user_dir / "graphics").mkdir(parents=True, exist_ok=True)
    gta_dst = user_dir / "graphics/gta-skin"
    gta_new = user_dir / "graphics/gta-skin.fea-new"
    gta_old = user_dir / "graphics/gta-skin.fea-old"
    shutil.rmtree(gta_new, ignore_errors=True)
    shutil.rmtree(gta_old, ignore_errors=True)
    shutil.copytree(gta_src, gta_new)
    if gta_dst.exists():
        gta_dst.rename(gta_old)
    gta_new.rename(gta_dst)
    shutil.rmtree(gta_old, ignore_errors=True)

print(f"macOS FEA-27 + GTA Skin kuruldu -> {dst}")
print("Not: StandaloneOSX bundle VTA hash farki nedeniyle macOS'ta 23 USS + 103 tema (Dunya Ligleri + GTA Skin) uygulanir; tam .app/.dmg GUI icin CI artifact'i kullanin.")
PY
'@ -replace "`r`n", "`n"
[System.IO.File]::WriteAllText((Join-Path $macStage 'FEA-27-Companion.command'), $macCmd, $utf8NoBom)

$macReadme = @"
FEA-27 Companion v$Version (macOS arm64 / x64 Universal)
Contact: $contact
Guard SHA-256: $guardHash

Hedef Kullanici Klasoru:
  ~/Library/Application Support/Sports Interactive/Football Manager 27

Izole Durum & Yedek Klasoru:
  ~/Library/Application Support/FEA-27 Companion

Kullanim:
  unzip FEA-27-Companion-$Version-macos-universal.zip -d FEA-27-Companion-$Version-macos-universal
  cd FEA-27-Companion-$Version-macos-universal
  chmod +x FEA-27-Companion.command
  ./FEA-27-Companion.command

Notlar:
- Cift tiklanabilir FEA-27-Companion.command ile kurulur (Gatekeeper uyarisi cikarsa: xattr -cr FEA-27-Companion.command).
- ~1.65 GiB FEA-27-Stadiums-User paketi dahil degildir; ~/Library/Application Support/Sports Interactive/Football Manager 27/graphics/FEA-Stadiums altina acin.
"@ -replace "`r`n", "`n"
[System.IO.File]::WriteAllText((Join-Path $macStage 'README-MACOS.txt'), $macReadme, $utf8NoBom)
[System.IO.File]::WriteAllText((Join-Path $macStage 'README.md'), $commonReadme, $utf8NoBom)

New-ZipFromDirectory -SourceDir $macStage -ZipPath $macOut
Write-Host ("MACOS_UNIVERSAL {0}" -f $macOut)

# 7. Append/update ONLY v$Version lines in dist/SHA256SUMS.txt (preserve older versions verbatim)
$checksumsFile = Join-Path $distRoot 'SHA256SUMS.txt'
$versionPattern = "(?<![0-9A-Za-z.])" + [regex]::Escape($Version) + "(?![0-9A-Za-z.])"
$preserved = @()
if (Test-Path -LiteralPath $checksumsFile) {
    $preserved = @(Get-Content -LiteralPath $checksumsFile -Encoding UTF8 | Where-Object {
        $_.Trim() -and ($_ -notmatch $versionPattern)
    })
}

$targets = @($linuxOut, $macOut)
if (-not $SkipTauriBuild) {
    $targets = @($winSetupOut, $winZipOut, $linuxOut, $macOut)
}
$newLines = foreach ($t in $targets) {
    if (Test-Path -LiteralPath $t) {
        "$(Get-Sha256 $t) *$(Split-Path -Leaf $t)"
    }
}
[System.IO.File]::WriteAllText($checksumsFile, ((@($preserved) + @($newLines)) -join "`n") + "`n", $utf8NoBom)

# 8. Hard release-asset validation (size floor, names, forbidden entries, payload, PE, embedded frontend)
$verifyScript = Join-Path $ProjectRoot 'scripts\build\Verify-ReleaseAssets.ps1'
if (-not (Test-Path -LiteralPath $verifyScript)) { throw "VERIFY_SCRIPT_MISSING - $verifyScript" }
& $verifyScript -ProjectRoot $ProjectRoot -Version $Version -InputDir $distRoot -MinCompanionBytes $MinCompanionBytes

# 9. Final guard check
if ((Get-Sha256 $guardSrc) -ne $guardHash) {
    throw "POST_BUILD_GUARD_MISMATCH - $guardSrc"
}
Write-Host ("GUARD_POST MATCH {0}" -f $guardHash)
Write-Host 'BUILD-FEA-COMPANION DONE'
