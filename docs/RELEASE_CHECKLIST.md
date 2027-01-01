# FEA Skin 27 — Release Checklist (v0.3.5+)

Every release of FEA Skin 27 MUST follow these steps. This checklist is permanent.

## Pre-release guards
- `stadium-city.uss` SHA-256 MUST remain `65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6`.
- Record the current `club-profiles.json` SHA-256 (post-0.34+); do not silently change it.
- No BepInEx, HarmonyLib, DLL, or PAK files in the skin release.

## Build
1. `RESTORE.ps1 -IncludeBundles -Apply -Force` (clean vanilla bundles)
2. `Build-Skin.ps1 -Version <ver>`
3. `Patch-Bundles.ps1`
4. `Deploy.ps1`

## Release archive (MANDATORY — exactly one ZIP)
Run on the release machine:
- Windows: `powershell -ExecutionPolicy Bypass -File scripts/build/Package-ReleaseArchive.ps1 -Version <ver> -Force`
- Linux/macOS: `bash scripts/build/package-release-archive.sh <ver>`

This writes exactly one `FEA-Skin-27-<ver>.zip` into the user's Downloads folder:
- Windows: `%USERPROFILE%\Downloads\FEA-Skin-27-<ver>.zip`
- Linux: `$XDG_DOWNLOAD_DIR` (or `$HOME/Downloads`)/`FEA-Skin-27-<ver>.zip`
- macOS: `~/Downloads/FEA-Skin-27-<ver>.zip`

The ZIP contains the clean-room skin payload + `README.md` and MUST NOT contain
`ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle` (keep it outside with a warning note).

`README.md` MUST include the Zeus69 credit: https://sortitoutsi.net

The ZIP MUST NOT contain any `.exe`.

## Companion artifacts (MANDATORY — all platforms)
Every release MUST attach 4 `.zip` assets + `SHA256SUMS.txt`:
1. `FEA-Skin-27-<ver>.zip` (clean-room skin + README.md)
2. `FEA-27-Companion-<ver>-windows-x64.zip` (containing the Windows .exe + README.md)
3. `FEA-27-Companion-<ver>-linux-x64.zip` (containing the Linux binary + README.md)
4. `FEA-27-Companion-<ver>-macos.zip` (containing the macOS binary + README.md)
5. `SHA256SUMS.txt` (generated from the exact uploaded `.zip` files)

Upload via `gh release upload <ver> ... --clobber`.
Regenerate checksums with `scripts/build/Generate-ReleaseChecksums.ps1 -Tag <ver>`.

## Report (MANDATORY)
After the archive step, report:
- Windows / Linux / macOS Downloads paths
- ZIP SHA-256
- Commit SHA
- Tag / release URL

## GitHub
- Commit, tag `v<ver>`, push.
- Create GitHub release and upload all 4 assets.
- Release notes MUST mention Zeus69 credit, the separate bundle warning, and the guard hashes.
