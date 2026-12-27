# FAZ 2 DOĞRULAMA RAPORU (v0.1.0 MVP)

Tarih: 2026-12-23
Kapsam: B2-1..B2-8, I2-1..I2-8.

| Kapı | Test | Sonuç | Kanıt |
|---|---|---|---|
| I2-1 | Seçici tekilliği (tam + token) | PASS | 42 seçici, 0 tam tekrar, 0 token tekrarı |
| I2-2 | USS sözdizimi ve özellik beyaz listesi | PASS | `background-color`, `color`, `border-*`, `border-radius`, `margin-*`, `padding`, `min-/max-/width/height`, `overflow` |
| I2-3 | `config.xml` şema testi | PASS | `record > boolean preload/amap + list maps > record from/to` (WTS albania kanıtı) |
| I2-4 | `stadium-map.json` / `city-map.json` JSON şema testi | PASS | `schemaVersion`, `sourceRoot`, `targetRoot`, `entries[]` zorunlu |
| I2-5 | Sandbox backup/restore | PASS | `_sandbox_test` altında backup → deploy → RESTORE; hash eşleşti, ek dosya silindi, sandbox temizlendi |
| I2-6 | Oyun içi 4 ekran | PENDING_USER_TEST | Portal, Oyuncu Profili, Taktik/Maç, Stadyum |
| I2-7 | Regresyon | PASS | Faz 1 I1–I8 PASS; 11 seçici izin listesi dışı (tema `:root`, `fea-base` ortak seçiciler, native ID'ler) |
| I2-8 | Rapor | PASS | Bu dosya |

## Notlar

- `Deploy.ps1` yalnızca `-DryRun` ile çalıştırıldı; canlı oyun klasörüne yazma yapılmadı.
- `Build-Skin.ps1 -Version 0.1.0` → 6/6 sheet; `Package-Dist.ps1 -Version 0.1.0` → `dist\fea-skin-0.1.0.zip`.
- I2-6 sahte PASS yazılmadı; kullanıcı tarafından 4 ekran kontrolü bekleniyor.