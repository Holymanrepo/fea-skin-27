# Maç Panosu Playbook'u (v0.2.5)

**DURUM: ARŞİVLENDİ (PASİF)** — Taktik panosu canlı skinden kaldırılmıştır.
Yeniden kurulum bilgileri aşağıda korunmuştur; gerektiğinde tek seferde
yeniden kurulabilir (`docs/MATCH-BOARD-PLAYBOOK.md`).

Bu belge, canlı maç ekranındaki taktik panosunun mimarisini, kullanılan
bundle'ı ve görsel yollarını kaydeder.

## 1. Kapsam

**13 VTA / 3 Bundle**

| Bundle | VTA |
|---|---:|
| `ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle` | 9 |
| `ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle` | 3 |
| `ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle` | 1 |

## 2. Pano Kabuğu

- **Bundle:** `ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle`
- **VTA:** `SquadOverview` → **path_id `4934403862489788947`**
- **Delta:** `src\patches\fea-ui-patch.json` (`SquadOverview` girdisi)

## 3. Element Ağacı

| Öğe | Rol |
|---|---|
| `FeaBoardVars` | `fea_board_open` ve `fea_board_tab` oturum değişkenleri |
| `FeaBoardSwitch` | Panoyu aç/kapat (`fea_board_open`) |
| `FeaBoardToggle` / `FeaBoardClose` | Açma ve kapatma düğmeleri |
| `FeaBoardOpen` → `FeaBoardFrame` → `FeaBoardScreen` | Yüzen çerçeve ve yarı saydam yüzey |
| `FeaBoardClip` | Üst metal klips |
| `FeaBoardHeader` → `FeaBoardTab0..2` | Pas / Isı / İstatistik sekmeleri (`fea_board_tab`) |
| `FeaBoardContentSwitch` | Aktif sekme içeriği |
| `FeaBoardPassWrap` | Yerel `PassMapMatch_Block` şablonu |
| `FeaBoardHeatWrap` | Yerel `HeatMapsMatch_Block` şablonu |
| `FeaBoardStatsWrap` | Yerel maç istatistik şablonu (varsa) |

## 4. Görsel Yollar

- USS: `src\styles\modules\match-board.uss`
- PNG: `src\images\fea-board-clip.png` (220x56, şeffaf)
- Ayna kopya: `src\styles\images\fea-board-clip.png` (USS göreli `url("../images/...")` için)
- Canlı hedef: `...\skins\fea-27\images\fea-board-clip.png`

## 5. Güvenli Yama Sırası

1. FM27 kapalı olmalı.
2. `RESTORE.ps1 -IncludeBundles -Apply -Force`
3. `build_fea_ui_patch.py` yalnızca temiz vanilla bundle'lardan çalıştırılır.
4. `Build-Skin.ps1` → `Patch-Bundles.ps1` → `Deploy.ps1`
5. Metin dosyalarında eski marka/önek izi taranır.

## 6. Addressables CRC Uyumu

- `catalog.bin` içindeki `AssetBundleRequestOptions.m_Crc` değeri, bundle
  dosyasının değil **açılmış (uncompressed) içeriğin** CRC32'sidir.
- Bu üç UI bundle'ında `m_Hash` sıfırdır; `useCrcForCachedBundle=false` ve
  `useUnityWebRequestForLocalBundles=false`. Catalog hiçbir yama adımında
  değiştirilmez; `Backup-Vanilla.ps1` / `RESTORE.ps1` yalnızca bundle
  dosyalarını yedekler.
- `fea-cli`, UnityFS'i yeniden paketlerken orijinal açılmış içeriğin CRC32
  değerini korur (sona CRC'yi hedefe çeken 4 bayt ekler). Böylece catalog
  değeri yamalı bundle için de birebir geçerli kalır.
- `RESTORE.ps1 -IncludeBundles` dört bundle'ın (gameworld, tiles, global,
  match) tamamını taşıyan bir yedek ister.

Maç yüzleri listesi için `docs/MATCH-FACES-PLAYBOOK.md` dosyasına bakın.
