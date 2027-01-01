# FEA-27 Companion {{VERSION}} — {{PLATFORM_LABEL}}

**X: @femrealbayrak** · Football Manager 27 · **MIT License** · **clean-white** tasarım

Paket tarihi: {{DATE}}

---

## Bu Pakette

{{PACKAGE_LIST}}

---

## Adım Adım Kurulum (FM27)

1. **Football Manager 27'yi kapat.** Oyun açıkken Companion dosya yazmaz.
2. **Bu arşivi çıkar** ve platformuna uygun paketi kur / çalıştır
   (ayrıntılar için Platform Notları).
3. **FEA-27 Companion'ı aç.** Kulüp profilini seç (Süper Lig, Trendyol 1. Lig,
   Championship, Premier League, La Liga, Serie A, Bundesliga, Primeira Liga,
   Brasileirão, GTA Skin). Tema bozulduysa **Onar / Vanilya'ya Dön** aksiyonunu kullan.
4. **FEA Stadiums_User paketini doğrula.** Stadyum grafik paketi ayrı indirilir
   (**16.645 dosya / 1,83 GiB**) ve `graphics/FEA-Stadiums` altında eksiksiz olmalıdır.
   > Eksik indirilirse stadyum arka planları görünmez olur ve saha–tribün geçişlerinde
   > kopukluklar oluşur.
5. **Oyunda:** `Tercihler → Önbelleği Temizle → Temayı Yeniden Yükle`
   (Preferences → Clear Cache → Reload Skin).

---

## Platform Notları

### Windows 10/11 (x64)
- `{{PRIMARY_PACKAGE}}` dosyasını çalıştır veya taşınabilir ZIP'i bir klasöre çıkar.
- **SmartScreen / izin uyarısı:** *Daha fazla bilgi → Yine de çalıştır*; yönetici izni
  isteğini onayla. Yayıncı: `FEA Skin (@femrealbayrak)`.
- Durum, jurnal ve log yalnızca `%LOCALAPPDATA%\FEA-27 Installer` altında tutulur
  (`state.json`, `journal.json`, `logs\install.log`, `backups\`).
- Oyun klasörü: `%USERPROFILE%\Documents\Sports Interactive\Football Manager 27`.

### macOS 10.15+ (Universal: arm64 + x64)
- `.tar.gz` dosyasını çıkar: `tar -xzf <dosya>.tar.gz`
- **Gatekeeper / karantina:** `xattr -cr FEA-27-Companion.command`
  (gerekirse çıkan klasör için de `xattr -cr <klasör>`).
- `FEA-27-Companion.command` dosyasına çift tıkla; izin yoksa `chmod +x` uygula.
- Kullanıcı klasörü:
  `~/Library/Application Support/Sports Interactive/Football Manager 27`.

### Linux x64 (Steam Proton / Lutris / Garuda)
- `.tar.gz` dosyasını çıkar: `tar -xzf <dosya>.tar.gz`
- Çalıştırma izni ver: `chmod +x fea-companion.sh bin/fea-cli`
- Başlat: `./fea-companion.sh`
  (Proton `compatdata`, Lutris Wine prefix ve Garuda/Arch dizinleri otomatik aranır).
- Durum ve yedekler: `~/.local/share/fea-27-companion`.

---

## Paket Doğrulama

Bu arşivdeki `SHA256.txt`, paket dosyalarının SHA-256 değerlerini içerir:

- Windows (PowerShell): `Get-FileHash .\<dosya> -Algorithm SHA256`
- Linux / macOS: `sha256sum -c SHA256.txt` veya `shasum -a 256 -c SHA256.txt`

Eşleşmeyen dosyayı yeniden indir; bozuk arşivi çalıştırma.

---

## Lisans

**MIT License** · Copyright (c) 2026 FEA Skin · tam metin:
<https://github.com/Holymanrepo/fea-skin-27/blob/master/LICENSE>

Arayüz **clean-white** tasarım dilini kullanır. Football Manager 27 ve ilgili markalar
Sports Interactive / SEGA'ya aittir; bu bağımsız bir hayran projesidir.
