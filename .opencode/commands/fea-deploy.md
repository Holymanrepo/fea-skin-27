---
description: FM27 kontrolü ile tam derleme/deploy zincirini çalıştırır
agent: feaskin-builder
subagent: false
---

Sürüm: `$1` (sürüm verilmemişse dur ve kullanıcıdan sürüm iste).

Fea Skin için tam build/deploy zincirini uygula:
1. FM27 süreçlerini (`fm`, `Football Manager 27`) kontrol et; oyun açıksa hiçbir işlem yapmadan dur ve bildir.
2. Arka plan görevi başlatmadan sırayla çalıştır:
   - `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\restore\RESTORE.ps1 -IncludeBundles -Apply -Force`
   - `python tools\scripts\build_fea_ui_patch.py`
   - `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build\Build-Skin.ps1 -Version $1`
   - `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\deploy\Patch-Bundles.ps1`
   - `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\deploy\Deploy.ps1 -Version $1`
3. Build çıktısında `[RefIds OK]` ve 12 VTA / 2 Bundle kapsamını, Patch-Bundles çıktısında `MATCH` ve `PATCH-BUNDLES PASS` satırlarını, Deploy çıktısında `DEPLOY DONE` ve `fea-theme.uss` doğrulamasını kontrol et.
4. Deploy sonrası patch dosyası kopyalarının bayt-eşitliğini ve açılmış bundle içeriği CRC32'sinin vanilla ile aynı kaldığını doğrula; metin dosyalarında eski marka/önek izi taraması yap.
5. Kısa sonuç raporu ver: CRC32, Build $1 / Patch-Bundles / Deploy ve iz temizliği PASS/FAIL.
