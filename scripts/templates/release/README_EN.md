# FEA-27 Companion {{VERSION}} — {{PLATFORM_LABEL}}

**X: @femrealbayrak** · Football Manager 27 · **MIT License** · **clean-white** design

Packaged: {{DATE}}

---

## Included

{{PACKAGE_LIST}}

---

## Step-by-step Install (FM27)

1. **Close Football Manager 27.** The Companion never writes while the game is running.
2. **Extract this archive** and install / run the package for your platform
   (see Platform Notes).
3. **Open FEA-27 Companion.** Pick a club profile (Süper Lig, Trendyol 1. Lig,
   Championship, Premier League, La Liga, Serie A, Bundesliga, Primeira Liga,
   Brasileirão, GTA Skin). If a theme looks broken, use **Repair / Return to Vanilla**.
4. **Verify the FEA Stadiums_User pack.** The stadium graphics pack is a separate
   download (**16,645 files / 1.83 GiB**) and must be complete under
   `graphics/FEA-Stadiums`.
   > If it is missing, stadium backgrounds will not render and pitch–stand
   > transitions will look broken.
5. **In game:** `Preferences → Clear Cache → Reload Skin`
   (`Tercihler → Önbelleği Temizle → Temayı Yeniden Yükle`).

---

## Platform Notes

### Windows 10/11 (x64)
- Run `{{PRIMARY_PACKAGE}}` or extract the portable ZIP into a folder.
- **SmartScreen / permission prompt:** *More info → Run anyway*; accept the
  administrator prompt. Publisher: `FEA Skin (@femrealbayrak)`.
- State, journal and logs live only under `%LOCALAPPDATA%\FEA-27 Installer`
  (`state.json`, `journal.json`, `logs\install.log`, `backups\`).
- Game folder: `%USERPROFILE%\Documents\Sports Interactive\Football Manager 27`.

### macOS 10.15+ (Universal: arm64 + x64)
- Extract the `.tar.gz`: `tar -xzf <file>.tar.gz`
- **Gatekeeper / quarantine:** `xattr -cr FEA-27-Companion.command`
  (and `xattr -cr <folder>` on the extracted folder if needed).
- Double-click `FEA-27-Companion.command`; if it is not executable use `chmod +x`.
- User folder:
  `~/Library/Application Support/Sports Interactive/Football Manager 27`.

### Linux x64 (Steam Proton / Lutris / Garuda)
- Extract the `.tar.gz`: `tar -xzf <file>.tar.gz`
- Make it executable: `chmod +x fea-companion.sh bin/fea-cli`
- Launch: `./fea-companion.sh`
  (Proton `compatdata`, Lutris Wine prefixes and Garuda/Arch paths are detected
  automatically).
- State and backups: `~/.local/share/fea-27-companion`.

---

## Package Verification

`SHA256.txt` in this archive lists the SHA-256 values of the package files:

- Windows (PowerShell): `Get-FileHash .\<file> -Algorithm SHA256`
- Linux / macOS: `sha256sum -c SHA256.txt` or `shasum -a 256 -c SHA256.txt`

Re-download any file that does not match; never run a corrupted archive.

---

## License

**MIT License** · Copyright (c) 2026 FEA Skin · full text:
<https://github.com/Holymanrepo/fea-skin-27/blob/master/LICENSE>

The interface follows a **clean-white** design language. Football Manager 27 and
related trademarks belong to Sports Interactive / SEGA; this is an independent fan
project.
