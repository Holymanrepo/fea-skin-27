---
name: Fea Skin Deploy
description: FM27 süreç kontrolü, RESTORE → Build → Patch → Deploy zinciri ve canlı geri okuma doğrulaması için kullanılır.
---

# Deploy ve Güvenli Yama Zinciri

## Ön Kontrol
- Her bundle yamalama/build/deploy öncesi FM27 süreçlerini kontrol et: `fm` ve `Football Manager 27`. Oyun açıksa hiçbir bundle işlemine başlamadan dur ve kullanıcıya bildir.
- Arka plan görevi başlatma; komutları sırayla ve tamamlanmasını bekle.
- Proje kökü `D:\Fea Skin`, vanilla kaynak `D:\FM27 YEDEK\YEDEK KLASÖRÜ\StandaloneWindows64`, canlı hedef `C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64` ve kullanıcı verisi `C:\Users\Emre\Documents\Sports Interactive\Football Manager 27` olarak doğrulanır.

## Zorunlu Sıra (Çift Yama Önleme)
1. `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\restore\RESTORE.ps1 -IncludeBundles -Apply -Force` — dört bundle'ın tamamını taşıyan doğrulanmış vanilla yedeğe dön.
2. `python tools\scripts\build_fea_ui_patch.py` — yalnızca temiz vanilla kaynaklardan `src\patches\fea-ui-patch.json` üret; `[RefIds OK]` ve `[OK]` satırlarını doğrula (12 VTA / 2 Bundle).
3. `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build\Build-Skin.ps1 -Version <sürüm>` — dist paketini oluştur; eksik sheet hatası olmamalı.
4. `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\deploy\Patch-Bundles.ps1` — SHA-256 doğrulaması `MATCH` olmalı ve `PATCH-BUNDLES PASS` görülmeli.
5. `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\deploy\Deploy.ps1 -Version <sürüm>` — skin dosyaları deploy edilir, `fea-theme.uss` SHA-256 doğrulanır, `DEPLOY DONE` görülmeli.

## Geri Okuma ve Doğrulama
- `src\patches\fea-ui-patch.json` ile `dist\fea-skin-<sürüm>\skin\fea-27\patches\fea-ui-patch.json` ve kullanıcı verisindeki kopyanın bayt-eşit olduğunu doğrula.
- Patch sonrası hedeflenen VTA'larda `references.RefIds` artan sıralı ve bütünlüklü olmalı; `validate_vta_refids` sonucunu raporla.
- Deploy edilen bundle'ların açılmış (uncompressed) içerik CRC32'si vanilla yedekle aynı olmalıdır; patch dosyası CRC32'sini de raporla.
- `fea-cli verify` / `Patch-Bundles.ps1` çıktısında tüm satırlar `MATCH` olmalı; `MISMATCH` varsa bundle'a dokunulmamış kabul edilir ve hata bildirilir.
- Sonuç raporu kısa ve kanıtlı olmalı: sürüm, CRC32, Build/Patch/Deploy, RefIds ve iz temizliği PASS/FAIL.
