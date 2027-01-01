# FEA-27 Companion v0.3.3

**X: @femrealbayrak** · Football Manager 27 · Windows / Linux (Proton/Lutris) / macOS · **MIT License** · **clean-white** tasarım / design

**Grafik Düzeltmeleri — Gömülü Payload Tam Derleme** / **Graphics Fixes — Full Embedded Payload Build**
Paket tarihi / Packaged: 2026-12-29

---

## Türkçe

v0.3.3, v0.3.2 hotfix'ini (Save/Load alt bar görünürlüğü) tüm platform paketlerinin **içine**
gömen tam derlemedir.

### Yenilikler ve düzeltmeler
- **Save/Load alt bar görünürlüğü (`Kaydet` / `İptal` / `Sil` / `Yükle`):**
  Alt bardaki sol/sağ grupların `%100` genişleyip butonları kliplenmesine yol açan kapsam
  kuralı daraltıldı. Alt bar artık `flex-shrink: 0; min-height: 56px; flex-wrap: nowrap;
  overflow: visible` ile her zaman görünür; kayıt listesi alt bara yer bırakacak şekilde
  sınırlandı.
- **`#LoadGameDetailsFloatingBlock` dengesi:** Sağ önizleme paneli `max-width: 420px` (iç kart
  `420px`), `margin-right: 16px`, tüm alt kapsayıcılar `min-width: 0; max-width: 100%;
  overflow: hidden`. Uzun kayıt adı, oyun türü, tarih ve Ülke / En Düşük Lig tablosu modal
  dışına taşmaz; metinler `text-overflow: ellipsis` ile kırpılır.
- **Gömülü payload güncellendi:** Windows kurucu EXE, Windows taşınabilir ZIP, Linux x64
  `.tar.gz` ve macOS Universal `.tar.gz` yeni skin ile yeniden derlendi. Paketlerin içindeki
  `modules/save-load-dialog.uss` SHA-256:
  `edd4bddef54b90bd8641077010728bd1cd7cd4071b7aec7466f9d741144a91af`
  (`stadium-city.uss` guard: `65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6`).
- **3 platform ZIP'i** (TR + EN README ve `SHA256.txt` dahil) yeniden üretildi.
- Companion "Değişiklik Günlüğü" ekranına v0.3.3 notu eklendi (5 dil: TR/EN/DE/PT/FR).

### İndirme (v0.3.3)

| Platform | Paket | İçerik |
|---|---|---|
| Windows x64 | [FEA-27-Companion-0.3.3-windows-x64.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.3/FEA-27-Companion-0.3.3-windows-x64.zip) | slim setup EXE + README_TR/EN + SHA256.txt |
| macOS Universal | [FEA-27-Companion-0.3.3-macos-universal.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.3/FEA-27-Companion-0.3.3-macos-universal.zip) | macOS paketi + README_TR/EN + SHA256.txt |
| Linux x64 | [FEA-27-Companion-0.3.3-linux-x64.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.3/FEA-27-Companion-0.3.3-linux-x64.zip) | Linux paketi + README_TR/EN + SHA256.txt |

Tek tek paketler ve tüm SHA-256 listesi:
[SHA256SUMS.txt](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.3/SHA256SUMS.txt).

| Dosya | Boyut (bayt) | SHA-256 |
|---|---:|---|
| `FEA-27-Companion-0.3.3-windows-x64.zip` | 81.374.204 | `c79f8391a35bfb2e7f7fb9b0833affd95bf256505a55087aec0038f8c7674705` |
| `FEA-27-Companion-0.3.3-macos-universal.zip` | 110.800.647 | `f1fa4d95d64544a6ed044afb804735784d185b7fdd425a240506c5b3cefd719e` |
| `FEA-27-Companion-0.3.3-linux-x64.zip` | 111.347.962 | `37ccacd6c7376559631ed33bb7f216b23f44735e02e9a42281ad4b5409899a7a` |
| `FEA-27-Companion-0.3.3-win-x64-setup.exe` | 81.365.335 | `6d9407e1789e1bb1fcbe1cbe3e4b9679246a30d03a477aa1aead6c92294e3de4` |
| `FEA-27-Companion-0.3.3-win-x64-setup-slim.exe` | 81.365.335 | `6d9407e1789e1bb1fcbe1cbe3e4b9679246a30d03a477aa1aead6c92294e3de4` |
| `fea-companion-0.3.3-win-x64.zip` | 116.117.978 | `5a52ab0d3aea3f6ce04aa4104c54500703abb10241077a96a94d9ef49399df3e` |
| `fea-companion-0.3.3-linux-x64.tar.gz` | 111.311.639 | `58ce62224c571c97032247657f94c2043abfdf4b9410792d61e8cf3162095027` |
| `fea-companion-0.3.3-macos-universal.tar.gz` | 110.764.348 | `8f6ac227932fa8f3186f99092a1563e7f69678a7e1ff1290460da3c5c2b2d714` |
| `SHA256SUMS.txt` | 3.556 | `888a369dcb977093d2c469e1afb369c74780b7a2d3befd0e0011837d626586f8` |

> **FEA Stadiums_User (16.645 dosya / 1,83 GiB)** ayrı indirilir:
> [FEA-27-Stadiums-User-v0.1.0.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.2.0/FEA-27-Stadiums-User-v0.1.0.zip).
> Eksik indirilirse stadyum arka planları görünmez olur ve saha–tribün geçişlerinde
> kopukluklar oluşur.

### Kurulum özeti
1. Football Manager 27'yi kapat.
2. Platformunuza uygun ZIP'i indir ve çıkar.
3. Windows: setup EXE'yi çalıştır · macOS: `tar -xzf` + `xattr -cr FEA-27-Companion.command` ·
   Linux: `tar -xzf` + `chmod +x fea-companion.sh bin/fea-cli` + `./fea-companion.sh`.
4. FEA-27 Companion'u aç, kulüp profilini seç; gerekirse **Onar / Vanilya'ya Dön**.
5. FEA Stadiums_User paketinin eksiksiz olduğunu doğrula.
6. Oyunda: `Tercihler → Önbelleği Temizle → Temayı Yeniden Yükle`.

### Doğrulama
- Guard `modules/stadium-city.uss`: `src` = `dist` = canlı FM27 **MATCH**
  (`65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6`).
- `save-load-dialog.uss`: `src` = `dist/fea-skin-0.3.2` = canlı FM27 = yeni v0.3.3 paketleri
  (`edd4bddef54b90bd8641077010728bd1cd7cd4071b7aec7466f9d741144a91af`), parantez dengesi 78/78.
- `cargo test -p fea-core`: **26 passed, 0 failed**.
- `dist/SHA256SUMS.txt`: 35 satır, eski `0.1.0`–`0.3.2` satırları bayt bayt korundu,
  disk doğrulaması **35/35 OK (MISMATCH=0, MISSING=0)**.

---

## English

v0.3.3 is a full rebuild that bakes the v0.3.2 hotfix (Save/Load bottom bar visibility)
into every platform package.

### What's new / fixed
- **Save/Load bottom bar visibility (`Save` / `Cancel` / `Delete` / `Load`):** The blanket
  selector rule that forced the bottom-bar groups to 100% width (and clipped the buttons out of
  view) was scoped to the modal body only. The bar is now always visible (`flex-shrink: 0;
  min-height: 56px; flex-wrap: nowrap; overflow: visible`) and the save list makes room for it.
- **`#LoadGameDetailsFloatingBlock` balance:** The right preview panel is capped at
  `max-width: 420px` (inner card `420px`) with `margin-right: 16px`, and all descendants use
  `min-width: 0; max-width: 100%; overflow: hidden`. Long save name, game type, date and the
  Country / Lowest League table no longer overflow the modal; text is ellipsised.
- **Embedded payload updated:** The Windows setup EXE, Windows portable ZIP, Linux x64
  `.tar.gz` and macOS Universal `.tar.gz` were rebuilt with the new skin. The embedded
  `modules/save-load-dialog.uss` SHA-256 is
  `edd4bddef54b90bd8641077010728bd1cd7cd4071b7aec7466f9d741144a91af`
  (`stadium-city.uss` guard: `65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6`).
- **3 platform ZIPs** (including TR + EN README and `SHA256.txt`) were regenerated.
- Added the v0.3.3 entry to the Companion Changelog screen in 5 languages (TR/EN/DE/PT/FR).

### Download (v0.3.3)

| Platform | Package | Contents |
|---|---|---|
| Windows x64 | [FEA-27-Companion-0.3.3-windows-x64.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.3/FEA-27-Companion-0.3.3-windows-x64.zip) | slim setup EXE + README_TR/EN + SHA256.txt |
| macOS Universal | [FEA-27-Companion-0.3.3-macos-universal.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.3/FEA-27-Companion-0.3.3-macos-universal.zip) | macOS package + README_TR/EN + SHA256.txt |
| Linux x64 | [FEA-27-Companion-0.3.3-linux-x64.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.3/FEA-27-Companion-0.3.3-linux-x64.zip) | Linux package + README_TR/EN + SHA256.txt |

Individual packages and the full SHA-256 list:
[SHA256SUMS.txt](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.3/SHA256SUMS.txt).

> **FEA Stadiums_User (16,645 files / 1.83 GiB)** is a separate download:
> [FEA-27-Stadiums-User-v0.1.0.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.2.0/FEA-27-Stadiums-User-v0.1.0.zip).
> If it is missing, stadium backgrounds will not render and pitch–stand transitions
> will look broken.

### Install summary
1. Close Football Manager 27.
2. Download and extract the ZIP for your platform.
3. Windows: run the setup EXE · macOS: `tar -xzf` + `xattr -cr FEA-27-Companion.command` ·
   Linux: `tar -xzf` + `chmod +x fea-companion.sh bin/fea-cli` + `./fea-companion.sh`.
4. Open FEA-27 Companion, pick a club profile; use **Repair / Return to Vanilla** if needed.
5. Verify the FEA Stadiums_User pack is complete.
6. In game: `Preferences → Clear Cache → Reload Skin`.

### Verification
- Guard `modules/stadium-city.uss`: `src` = `dist` = live FM27 **MATCH**
  (`65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6`).
- `save-load-dialog.uss`: `src` = `dist/fea-skin-0.3.2` = live FM27 = new v0.3.3 packages
  (`edd4bddef54b90bd8641077010728bd1cd7cd4071b7aec7466f9d741144a91af`), braces 78/78.
- `cargo test -p fea-core`: **26 passed, 0 failed**.
- `dist/SHA256SUMS.txt`: 35 lines; old `0.1.0`–`0.3.2` lines are byte-for-byte preserved;
  disk verification **35/35 OK (MISMATCH=0, MISSING=0)**.

---

**Kurulum / Install:** FM27 kapalıyken / with FM27 closed → paketi çıkar / extract → Companion →
Install → profil seç / pick a profile → FM27 `Preferences → Clear Cache → Reload Skin`.

**Geri dönüş / Rollback:** Companion → Settings → Restore / Uninstall.
