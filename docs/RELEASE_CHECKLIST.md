# FEA Skin 27 — Release Checklist (v0.3.7+)

Every release of FEA Skin 27 MUST follow these steps. This checklist is permanent.

## Pre-release guards
- `stadium-city.uss` SHA-256 MUST remain `65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6`.
- `club-profiles.json` SHA-256 MUST be `5ced6b9c4a4118d0cbba73039265abd8ca31b836e513ee867f2f186fd4e3fa2a`; if it changes, stop and report it.
- `.gitattributes` keeps guarded `.uss` files as `-text` so Windows checkouts cannot change the LF bytes.
- No BepInEx, HarmonyLib, DLL, or PAK files in the skin release.
- No `Trophy.rar` and no `*.tar.gz` anywhere in the release assets or inside release ZIPs.

## Build (skin + Companion)
1. `RESTORE.ps1 -IncludeBundles -Apply -Force` (clean vanilla bundles)
2. `Build-Skin.ps1 -Version <ver>`
3. `Patch-Bundles.ps1`
4. `Deploy.ps1`
5. Build the Companion assets:
   - Windows: `powershell -ExecutionPolicy Bypass -File scripts/build/Build-FEACompanion.ps1 -Version <ver>`
   - If the Windows musl C cross-compiler is missing, build the Linux `fea-cli` ELF (for example in WSL) and pass it with `-LinuxCliPath <path>`.
   - `Build-FEACompanion.ps1` runs `cargo check --workspace`, `cargo test -p fea-core`, `cargo build --release -p fea-cli`, and `npx tauri build --bundles nsis`, then runs the hard validator itself.
6. Build the skin ZIP:
   - `powershell -ExecutionPolicy Bypass -File scripts/build/Package-ReleaseArchive.ps1 -Version <ver> -ArchiveName "fea-skin-<ver>.zip" -Force`
   - Output: `%USERPROFILE%\Downloads\fea-skin-<ver>.zip` (Linux/macOS equivalent is reported by the script).

## Required release assets (exactly these + SHA256SUMS.txt)
1. `FEA-27-Companion-<ver>-windows-<arch>.zip` → exact name: `FEA-27-Companion-<ver>-windows-x64.zip`
   - Contains `FEA-27-Companion-<ver>.exe`, `fea-cli.exe`, `payload/`, `README.md`.
2. `FEA-27-Companion-<ver>-linux-x64.zip`
   - Contains `fea-companion.sh`, `bin/fea-cli`, `payload/`, `README-LINUX.txt`, `README.md`.
3. `FEA-27-Companion-<ver>-macos-universal.zip`
   - Contains `FEA-27-Companion.command`, `payload/`, `README-MACOS.txt`, `README.md`.
4. `FEA-27.Companion_<ver>_x64-setup.exe`
5. `fea-skin-<ver>.zip`
6. `SHA256SUMS.txt` (generated from the exact uploaded files)

Hard-fail rules enforced by `scripts/build/Verify-ReleaseAssets.ps1`:
- Any Companion ZIP or setup exe smaller than 50 MB (`52428800` bytes) fails.
- `Trophy.rar` or any `*.tar.gz` in the asset set or inside a ZIP fails.
- Every Companion ZIP must contain `README.md` with the Zeus69 credit (`https://sortitoutsi.net`) and the separate-bundle warning for `ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle`.
- Every Companion ZIP must contain `payload/manifest.json` (version == `<ver>`), `payload/club-profiles.json` (expected SHA-256), `payload/skin/fea-27/modules/stadium-city.uss` (guard SHA-256), and both GTA-skin image trees.
- ZIP entry names must use `/` separators (no backslashes).
- The Windows Companion `.exe` must be `MZ`, PE machine `0x8664` (x64), subsystem `2` (Windows GUI), and contain the current frontend asset from `tools/skin-engine/dist/index.html`; a dev-url-only build fails.
- `fea-skin-<ver>.zip` must not contain any `.exe` or `.bundle`; it must contain `README.md` (Zeus69 credit + bundle warning) and `skin/fea-27/modules/stadium-city.uss` with the guard hash.

## Mandatory local Windows EXE gate (BEFORE any GitHub upload)
Run from the repository root:
1. `cd tools/skin-engine`
2. `cargo test -p fea-core`
3. `cargo build --release -p fea-companion`
   - Note: a plain `cargo build --release -p fea-companion` does not enable Tauri's `custom-protocol` feature. The packaged exe MUST come from `npx tauri build --bundles nsis` inside `Build-FEACompanion.ps1`.
4. Extract `FEA-27-Companion-<ver>.exe` from the built `FEA-27-Companion-<ver>-windows-x64.zip`.
5. Verify: starts with `MZ`, PE machine `0x8664`, subsystem `2`, contains the current `dist/assets/index-*.js` entry, record exact byte size and SHA-256.
6. Copy that exact file to `C:\Users\Emre\Desktop\GTA VI\FEA-27-Companion-<ver>.exe`.
7. Launch it on this Windows PC and wait ~10 seconds. Confirm:
   - process is alive and responding
   - main window title is `FEA-27 Companion`
   - WebView2 child processes exist
   - no “Bu uygulama bilgisayarınızda çalışamıyor” dialog
   - no `ERR_CONNECTION_REFUSED` (embedded frontend is loaded)
   - inspect `%LOCALAPPDATA%\FEA-27 Installer\logs\companion.log`
   - record exact size, SHA-256, process/log status, then close the app.
8. Only after all of the above pass may the assets be uploaded.

## Publish and verify
- Create/confirm the target release (do not mutate previous version releases).
- Upload the assets with `gh release upload v<ver> ... --repo Holymanrepo/fea-skin-27 --clobber`.
- Generate/upload checksums:
  - `powershell -ExecutionPolicy Bypass -File scripts/build/Generate-ReleaseChecksums.ps1 -Tag v<ver> -Version <ver>`
  - This downloads the exact release assets, re-runs `Verify-ReleaseAssets.ps1` with `-RequireSkinZip`, rejects missing/extra/forbidden assets, and uploads `SHA256SUMS.txt`.
- Verify:
  - `gh release view v<ver> --repo Holymanrepo/fea-skin-27 --json assets`
- Report:
  - Windows / Linux / macOS Downloads paths
  - every asset SHA-256
  - Commit SHA
  - Tag / release URL

## CI notes
- `companion-crossplatform.yml` is build-only; auto-upload was removed. Do not re-enable it without enforcing the full asset contract.
- `skin-release-archive.yml` is manual `workflow_dispatch` only and uses `fea-skin-<ver>.zip`.
- `companion-release.yml` creates draft releases on `companion-v*`; it is not part of the `v<ver>` release asset set unless explicitly aligned and gated.
