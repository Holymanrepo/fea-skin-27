---
name: Fea Skin VTA Patcher
description: Fea Skin VTA yamalarında RefIds bütünlüğü, TextBinding bayt hizalama, CRC32 koruma ve vanilla düğüm koruma kurallarını uygular.
---

# VTA Patcher Kuralları

## Kaynak ve Kapsam
- Yama yalnızca `tools/scripts/build_fea_ui_patch.py` ile ve temiz vanilla bundle'lardan üretilir: `D:\FM27 YEDEK\YEDEK KLASÖRÜ\StandaloneWindows64`.
- Yamalı canlı oyun klasöründen (`C:\XboxGames\...`) veya referans skin klasöründen yama girdisi okunmaz; referanslar sadece çalışan yapıyı alan alan karşılaştırmak için kullanılır.
- Varsayılan kapsam 12 VTA / 2 Bundle'dır. Kullanıcı görevi açıkça aksini söylemedikçe kapsam dışındaki VTA'lara ve match bundle'a dokunma.
- `AGENTS.md`, `docs/MATCH-FACES-PLAYBOOK.md` ve `docs/MATCH-BOARD-PLAYBOOK.md` kapsam/karalisteyi doğrular.

## RefIds Bütünlüğü
- Kayıt öncesi `references.RefIds` artan `rid` sırasına göre sıralanır; rid'ler mükerrer olmamalıdır.
- `m_Children`, `m_Parent` ve `m_SerializedData` alanlarındaki her rid, `RefIds` içinde bulunmalıdır (`-2` kök referansı hariç).
- Statik kontrol için `validate_vta_refids(tree, label)` kullanılır; hata durumunda kayıt yapılmaz.
- Bundle bellekte kaydedilip UnityPy ile geri yüklendikten sonra aynı VTA'lar için `validate_vta_refids` tekrar çalıştırılır ve `[RefIds OK] ...` raporu alınır. Sonuç `PASS`/`FAIL` olarak raporlanır.

## TextBinding ve Bayt Hizalama
- `SIText` / `UxmlSerializedData` elle eksik alanlarla kurulmaz; çalışan vanilla şablonun tamamı `copy.deepcopy` edilir, yalnızca `rid`, `uxmlAssetId`, `name`, `m_Classes` ve hedeflenen binding alanları güncellenir.
- VisualArg akışları `pack_arg` yardımcılarıyla üretilir: tip adı uzunluğu 1 bayt, gövde uzunluğu little-endian uint32, string uzunluğu 1 bayt olmalıdır. Uzunluk baytı ile gerçek içerik uzunluğu birebir eşleşmezse oyun `GetInt`/`TypedValue` aşamasında NullReferenceException üretebilir.
- Condition değeri için çalışan referans düğümün yapısı birebir kullanılır: `m_target.m_guid = 4a641eaac3243834da3039a8246f896b`, 3 argüman (BindingPath + RawConditionDataCollection AssetReference + `StyleClass` String), binding yolu `playerinfo.Condition` (tam sayı). `ConditionP` gibi farklı bir yol kullanma.
- Yeni düğüm adı `FeaConditionValue`, USS sınıfları `fea-condition-value` / `fea-condition-value-small` olur; `DebugDisplay` ve `_UxmlAttributeFlags` alanları referansla aynı kalır.

## Vanilla Düğüm Koruma
- Vanilla ağaç düğümleri silinmez veya yeniden adlandırılmaz; gizleme gerekiyorsa USS ile yapılır (örn. `Conditionicon` ağaçta kalır).
- Yeni düğümler ilgili ebeveynin `m_Children` listesine doğru konumda eklenir; mevcut düğümlerin `m_Parent` / `m_Children` bağları bozulmaz.
- Delta üretimi `orig_raw` ile `patched_raw` arasında doğrulanır (`apply_delta(orig, ops) == patched`) ve SHA-256 değerleri kaydedilir.

## CRC32 ve Paketleme
- `catalog.bin` hiçbir adımda değiştirilmez. Addressables `m_Crc` değeri bundle dosyasının değil açılmış (uncompressed) CAB içeriğinin CRC32'sidir.
- `fea-cli` patch sırasında orijinal açılmış içerik CRC32'sini korur; sona eklenen 4 düzeltme baytı bunu sağlar. Patch sonrası deploy edilen bundle'ın açılmış içerik CRC32'si vanilla backup ile aynı olmalıdır.
- Raporlamada delta/ patch CRC32'si ve korunan bundle CRC32 değerleri belirtilir.
