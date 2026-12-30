# FEA Skin 27

![FEA Skin 27](docs/assets/v0.3.4/companion-profiles.png)

**Clean-room Football Manager 27 skin** with 103 club profiles, cross-platform Companion tooling, and a dark club-derived UI.

## Badges

![Version](https://img.shields.io/badge/version-0.3.4-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![Profiles](https://img.shields.io/badge/club%20profiles-103-green)
![Clean Room](https://img.shields.io/badge/clean--room-no%20BepInEx%20%7C%20no%20Harmony-success)

## Feature Highlights

- 103 club profiles, including Ligue 1 2026-2027 top 10.
- Deterministic dark `--fea-btn-*` surfaces with club-colored borders/bars.
- Clean-room USS modules: pre-match telemetry, post-match dressing room, matchday goal detail.
- 26-sheet / 186-file live skin layout.
- FEA-27 Companion v0.3.4 for install, profile switching, backups, and Extras tooling.
- Optional separate BepInEx goal-portrait addon is **not** part of this clean-room skin release.

## Architecture Summary

```text
src/
  config/        skin.json, club-profiles.json, deploy manifests
  styles/        fea-theme.uss, fea-base.uss, modules/*.uss
  layouts/       declarative panel JSON
  patches/       fea-ui-patch.json
tools/skin-engine/
  core/          Rust engine
  src-tauri/     Tauri desktop shell
  src/           React UI
```

Clean-room rules:
- No BepInEx, HarmonyLib, third-party DLLs, PAK modifications, or dynamic hooks in FEA Skin 27.
- `stadium-city.uss` SHA-256 must remain `65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6`.

## Installation

### Windows
1. Download the Companion installer or run `Build-Skin.ps1`.
2. Install FEA Skin 27 with the Companion or deploy the verified draft.
3. Keep Olympique de Marseille theme/backdrop hashes intact on live installs.

### macOS / Linux
1. Build with the cross-platform scripts.
2. Use the Companion's platform-safe paths.
3. Verify `stadium-city.uss` and profile hashes after deployment.

## FEA-27 Companion

Extras tab includes:
- Stadium pack download and Zip Slip-safe extraction from:
  `https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.2.0/FEA-27-Stadiums-User-v0.1.0.zip`
- Target: `graphics/FEA-Stadiums`
- Timestamped backup when target exists
- Re-validation after extraction
- Update detection and Windows sidecar swap/rollback, with safe macOS/Linux handling.

## Visual Gallery

![Companion profiles](docs/assets/v0.3.4/companion-profiles.png)
![Companion leagues](docs/assets/v0.3.4/companion-leagues.png)

Additional verified screenshots are stored under `docs/screens/`.

## Integrity

- `club-profiles.json`: `0950a7a139be106d96060684ac1d11bf7a0711625ed2301fc12afaa10070c2ca`
- `stadium-city.uss`: `65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6`
- Live OM `fea-theme.uss`: `bd990e448c81779070db111e3265de68722171029425bd4fe9cbfd280aa7d7e4`
- Live OM `fea-backdrop.uss`: `e074aeb6e44ac47ff0b89e1282f5d21198ff294eefeb048988b508c3852e2cdb`

## Changelog

### v0.3.4
- Fixed white Pre-Match/Team News center lineup card.
- Fixed clipped xG-history header and live-score club names.
- Documented and safely guarded native Turkish `SYRYP` label.
- Added clean-room `matchday-goal-detail.uss` and panel JSON.
- Companion stadium ZIP download/extract and update swap/rollback flow.

## License

See repository license.
