# FAZ 1 DOĞRULAMA RAPORU

Tarih: 2026-12-23
Kapsam: B1–B11, I1–I9.

| Kapı | Test | Sonuç | Kanıt |
|---|---|---|---|
| I1 | Klasör yapısı | PASS | `src`, `scripts`, `dist`, `docs`, `backups`, `tools` mevcut |
| I2 | Temizlik kapısı | PASS | 11 kopyada `hollyman|wts-|wts_|asf-|vantage|sinyor|fmu-|rr-skin` eşleşmesi: 0 |
| I3 | Çöp kapısı | PASS | `.bak`, `bin`, `obj`, `node_modules`, `target`: 0 |
| I4 | Hash manifesti | PASS | 11/11 kaynak SHA256 = hedef SHA256 |
| I5 | Deploy yedeği geri dönüşü | PASS | Sandbox: backup → deploy → RESTORE. Dosya hash'i ilk hâle döndü (`AFE39EC4...`), eklenen `b-added.txt` silindi |
| I6 | RESTORE kesinti testi | PASS | Bozuk yedek hash'inde `-Force` olmadan işlem durdu; hedef `TARGET-MODIFIED-I6B` değişmedi |
| I7 | Seçici kapsamı | PASS | 42 seçici, 0 tam tekrar, 0 token tekrarı; 9 Vanilla ad eşleşmesi, 33 allowlist |
| I8 | Build | PASS | 6/6 sheet mevcut, mutlak yol 0, `dist\fea-skin-0.1.0.zip` üretildi |
| I9 | Rapor | PASS | Bu dosya |

## Notlar

- `_sandbox_test` I5/I6 sonrası silindi.
- Canlı oyun klasörüne hiçbir yazma yapılmadı.
- Seçici tekilleştirme: `.person-picture-circle-frame` ve `.thumbnails-alt-person-picture #hasImage > #Person` yalnızca `src\styles\fea-base.uss` içinde.
- Modül 3 kapsamı: bundle patch yok; `tools\scripts\rebuild_player_faces.py` Faz 2 için hazır.