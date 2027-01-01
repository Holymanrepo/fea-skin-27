# FEA-27 Companion v0.3.2

**X: @femrealbayrak** · Football Manager 27 · Windows / Linux (Proton/Lutris) / macOS

---

## Türkçe

v0.3.2, oyun içi okunabilirliği ve Companion deneyimini tamamlayan bir bakım sürümü:
Kayıt/Yükleme penceresi, "İşleniyor" ekranı, ana menü banner kontrastı, 5 dilli arayüz ve
sadeleştirilmiş Ekstralar.

> **HOTFIX (29.12.2026) — Save/Load alt bar düzeltmesi:** Kaydet/Yükle modalının alt
> barında **Kaydet / İptal / Sil / Yükle** butonlarının kaybolmasına yol açan kural
> kapsamı düzeltildi. Alt bar artık `flex-shrink: 0; min-height: 56px; overflow: visible`
> ile her zaman görünür; kayıt listesi alt bara yer bırakacak şekilde sınırlanır.
> Düzeltilen dosya:
> `modules/save-load-dialog.uss` (SHA-256
> `edd4bddef54b90bd8641077010728bd1cd7cd4071b7aec7466f9d741144a91af`).
> **DİKKAT:** Bu hotfix nedeniyle 3 platform ZIP'i ve `SHA256SUMS.txt` yeniden üretilip
> yüklendi; yeni SHA-256 değerleri yukarıdaki tabloda ve
> `dist/SHA256SUMS.txt` / release `SHA256SUMS.txt` dosyasındadır. Eski hash'ler geçersizdir.

### İndirme (v0.3.2)

| Platform | Paket | İçerik |
|---|---|---|
| Windows x64 | [FEA-27-Companion-0.3.2-windows-x64.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.2/FEA-27-Companion-0.3.2-windows-x64.zip) | slim setup EXE + README_TR/EN + SHA256.txt |
| macOS Universal | [FEA-27-Companion-0.3.2-macos-universal.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.2/FEA-27-Companion-0.3.2-macos-universal.zip) | macOS paketi + README_TR/EN + SHA256.txt |
| Linux x64 | [FEA-27-Companion-0.3.2-linux-x64.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.2/FEA-27-Companion-0.3.2-linux-x64.zip) | Linux paketi + README_TR/EN + SHA256.txt |

Tüm dosyaların SHA-256 listesi:
[SHA256SUMS.txt](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.2/SHA256SUMS.txt).

| Paket (hotfix sonrası) | Boyut | SHA-256 |
|---|---:|---|
| `FEA-27-Companion-0.3.2-windows-x64.zip` | 81.371.293 B | `5df22d0f9a5183bdf2aa2f079de0c6fea73a6adaac625cc2790b2696a6362fb3` |
| `FEA-27-Companion-0.3.2-macos-universal.zip` | 110.799.821 B | `d59e50f448a4a66748cef87f83de7a88d3a4f2cd86e03d3376601ef2bfb8c1e7` |
| `FEA-27-Companion-0.3.2-linux-x64.zip` | 111.346.891 B | `1be162561079c78b70ee3da2273ac2cf3abef62c9063c821bbd49c7358dac8cd` |
| `SHA256SUMS.txt` | 2.710 B | `008b3e0cfdc561b9c6bbade74763b50485ecca1496bf876bce7e2f0225487979` |

> **FEA Stadiums_User (16.645 dosya / 1,83 GiB)** ayrı indirilir:
> [FEA-27-Stadiums-User-v0.1.0.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.2.0/FEA-27-Stadiums-User-v0.1.0.zip).
> Eksik indirilirse stadyum arka planları görünmez olur ve saha–tribün geçişlerinde
> kopukluklar oluşur.

### Kayıt / Yükleme penceresi
- `modules/save-load-dialog.uss` genişletildi: `LoadGameBody` ve `SaveGameBody` için
  **1060 px** modal (min 960 px, max 1220 px).
- Sol kayıt listesi **%56** genişlik (min 530 px), sağ detay paneli `#HasSave` **%40**.
- Kayıt adı, tarih ve boyut artık **tek satırda** okunur; sekme ve aksiyon chip'lerinin
  kontrastı koyu zeminde netleştirildi.
- Değişiklik yalnızca `.report-states-card-states-fm-menu_load-game` köküne sınırlıdır;
  oyunun diğer kartları etkilenmez.

### "İşleniyor" ekranı ve takvim
- Gerçek VTA/USS zinciri hedeflendi:
  `ProcessingCard` → `#ElementBindingRoot` → `#FigmaBaseCardTemplate-99` →
  `.figma-base-card-modal-surface.figma-base-card-template-inner-frame`.
- Dış scrim: `.sicard-container-large` / `.sipopup-container--dimmed` + `#GameWorldBackground`.
- Sol kart: `PortalIncomingMessagesTile` → `#MainFrame.siblock-border` +
  `#ProcessingHeader` / `.processingpanelheader.sigradient`.
- Sağ üst: `SON DAKİKA` → `PortalNewsTimedTile_8x4` / `NewsItemPortalWidget_Large` +
  `#NewsDynamicBckground` `#*SIGradient_LeftToRight` opaklık yumuşatması + `BreakingNewsIndicator`.
- Alt: `2030 TAKVİMİ` → `CalendarTile_8x4` → `CalendarWeek_tile8x4` `#WeekDays` →
  `CalendarDay_tileHero` / `CalendarDay_tile8x4` `.calendar-tile8x4` +
  `.calendar-day-current` / `.calendar-header-gradient`.
- Sabit koyu-kırmızı/bordo kabuk yerine **koyu arduvaz-cam** zemin ve dinamik
  `--fea-club-primary` / `--fea-club-secondary` vurguları kullanıldı; sıkışık takvim
  hücreleri açıldı.

### Banner kontrastı
- `fea-skin-banner.png` ve `fea-skin-wordmark.png` içindeki koyu lacivert yazı pikselleri
  yüksek kontrastlı **buz beyazına** (`#f4f8fc`) yükseltildi (`fea-menu-neon.uss`,
  `obsidian-surfaces.uss`).

### 5 dil
- Companion arayüzü tam olarak **TR / EN / DE / PT / FR** dillerini destekler
  (üst çubuk ve Ayarlar dil seçici dahil, tüm ekranlar).

### Sade Ekstralar
- Son kullanıcı için ham 5-bundle SHA-256 listesi ve geliştirici rozetleri kaldırıldı.
- Arka plandaki korunan snapshot/rollback motoru silinmeden tek bir
  **"Onar / Vanilya'ya Dön"** aksiyonu ve **FEA-27 Stadyum Grafik Paketi (~1.65 GiB)**
  doğrulama kartı bırakıldı.

### Paketler
| Dosya | SHA-256 |
|---|---|
| `FEA-27-Companion-0.3.2-win-x64-setup.exe` | `06B4AC9E5C29BC830DDD59D7CEBF9D437F77C6760EF23E2A987881A05BC5E808` |
| `fea-companion-0.3.2-win-x64.zip` | `7BFBD4FD6D780F37F342359CBA558E57D35BECEDE3CA2C96B16A81ADD35557B4` |
| `fea-companion-0.3.2-linux-x64.tar.gz` | `FF6C887F46224005D78BD0312859CF21EE49864D5D690AB3881873CAEAAD4739` |
| `fea-companion-0.3.2-macos-universal.tar.gz` | `924F4E786565B3AC8428DEAC4F048E24A3794F5684EC424F51A04698D1CF3841` |

`dist/SHA256SUMS.txt` içindeki `0.1.0`–`0.3.1` satırları birebir korunur; yalnızca
`0.3.2` satırları eklenir/güncellenir.

### Doğrulama
- Guard `modules/stadium-city.uss` SHA-256:
  `65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6`
  (src = dist = canlı kurulum **MATCH**).
- `skin.json`: 22 sheet (BOM'suz UTF-8).
- Durum/jurnal/log yalnızca `%LOCALAPPDATA%\FEA-27 Installer` altında tutulur.

---

## English

v0.3.2 is a polish release for in-game readability and the Companion: Save/Load dialog,
the "Processing" screen, main-menu banner contrast, a 5-language UI and a slimmer Extras page.

> **HOTFIX (29.12.2026) — Save/Load bottom bar fix:** The selector scope that could hide
> the **Save / Cancel / Delete / Load** buttons in the Save/Load modal bottom bar was
> corrected. The bar is now always visible (`flex-shrink: 0; min-height: 56px;
> overflow: visible`) and the save list is constrained to leave room for it. Fixed file:
> `modules/save-load-dialog.uss` (SHA-256
> `edd4bddef54b90bd8641077010728bd1cd7cd4071b7aec7466f9d741144a91af`).
> **NOTE:** Because of this hotfix the 3 platform ZIPs and `SHA256SUMS.txt` were
> regenerated and re-uploaded; use the new SHA-256 values in the table above and in
> `dist/SHA256SUMS.txt` / the release `SHA256SUMS.txt` asset. Previous hashes are stale.

### Download (v0.3.2)

| Platform | Package | Contents |
|---|---|---|
| Windows x64 | [FEA-27-Companion-0.3.2-windows-x64.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.2/FEA-27-Companion-0.3.2-windows-x64.zip) | slim setup EXE + README_TR/EN + SHA256.txt |
| macOS Universal | [FEA-27-Companion-0.3.2-macos-universal.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.2/FEA-27-Companion-0.3.2-macos-universal.zip) | macOS package + README_TR/EN + SHA256.txt |
| Linux x64 | [FEA-27-Companion-0.3.2-linux-x64.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.2/FEA-27-Companion-0.3.2-linux-x64.zip) | Linux package + README_TR/EN + SHA256.txt |

SHA-256 list for every file:
[SHA256SUMS.txt](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.2/SHA256SUMS.txt).

| Package (after hotfix) | Size | SHA-256 |
|---|---:|---|
| `FEA-27-Companion-0.3.2-windows-x64.zip` | 81,371,293 B | `5df22d0f9a5183bdf2aa2f079de0c6fea73a6adaac625cc2790b2696a6362fb3` |
| `FEA-27-Companion-0.3.2-macos-universal.zip` | 110,799,821 B | `d59e50f448a4a66748cef87f83de7a88d3a4f2cd86e03d3376601ef2bfb8c1e7` |
| `FEA-27-Companion-0.3.2-linux-x64.zip` | 111,346,891 B | `1be162561079c78b70ee3da2273ac2cf3abef62c9063c821bbd49c7358dac8cd` |
| `SHA256SUMS.txt` | 2,710 B | `008b3e0cfdc561b9c6bbade74763b50485ecca1496bf876bce7e2f0225487979` |

> **FEA Stadiums_User (16,645 files / 1.83 GiB)** is a separate download:
> [FEA-27-Stadiums-User-v0.1.0.zip](https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.2.0/FEA-27-Stadiums-User-v0.1.0.zip).
> If it is missing, stadium backgrounds will not render and pitch–stand transitions
> will look broken.

### Save / Load dialog
- `modules/save-load-dialog.uss` expanded: **1060 px** modal for `LoadGameBody` and
  `SaveGameBody` (min 960 px, max 1220 px).
- Left save list **56%** wide (min 530 px), right detail panel `#HasSave` **40%**.
- Save name, date and size now read on **one line**; tab and action chip contrast was
  raised on the dark surface.
- Scoped to the `.report-states-card-states-fm-menu_load-game` root only; other game
  cards are untouched.

### "Processing" screen and calendar
- The real VTA/USS chain is targeted:
  `ProcessingCard` → `#ElementBindingRoot` → `#FigmaBaseCardTemplate-99` →
  `.figma-base-card-modal-surface.figma-base-card-template-inner-frame`.
- Outer scrim: `.sicard-container-large` / `.sipopup-container--dimmed` + `#GameWorldBackground`.
- Left card: `PortalIncomingMessagesTile` → `#MainFrame.siblock-border` +
  `#ProcessingHeader` / `.processingpanelheader.sigradient`.
- Top right: `SON DAKİKA` → `PortalNewsTimedTile_8x4` / `NewsItemPortalWidget_Large` +
  `#NewsDynamicBckground` `#*SIGradient_LeftToRight` opacity smoothing + `BreakingNewsIndicator`.
- Bottom: `2030 TAKVİMİ` → `CalendarTile_8x4` → `CalendarWeek_tile8x4` `#WeekDays` →
  `CalendarDay_tileHero` / `CalendarDay_tile8x4` `.calendar-tile8x4` +
  `.calendar-day-current` / `.calendar-header-gradient`.
- Replaced the fixed dark-red/maroon shell with a **dark slate-glass** ground and dynamic
  `--fea-club-primary` / `--fea-club-secondary` accents; cramped calendar cells were opened up.

### Banner contrast
- Dark navy text pixels in `fea-skin-banner.png` and `fea-skin-wordmark.png` were lifted to
  high-contrast **ice white** (`#f4f8fc`) (`fea-menu-neon.uss`, `obsidian-surfaces.uss`).

### 5 languages
- The Companion UI fully supports **TR / EN / DE / PT / FR** (including the top-bar and
  Settings language pickers, across every screen).

### Slimmer Extras
- The raw 5-bundle SHA-256 list and developer badges were removed for end users.
- The protected snapshot/rollback engine stays in place; the page now exposes a single
  **"Repair / Return to Vanilla"** action and a **FEA-27 Stadium Graphics Pack (~1.65 GiB)**
  verification card.

### Packages
See the hash table above. Lines for `0.1.0`–`0.3.1` in `dist/SHA256SUMS.txt` are preserved
verbatim; only `0.3.2` lines are added/updated.

### Verification
- Guard `modules/stadium-city.uss` SHA-256:
  `65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6`
  (src = dist = live install **MATCH**).
- `skin.json`: 22 sheets (UTF-8 without BOM).
- State/journal/log live only under `%LOCALAPPDATA%\FEA-27 Installer`.

---

**Kurulum / Install:** FM27 kapalıyken / with FM27 closed → Companion → Install →
profil seç / pick a profile → FM27 `Preferences → Reload Skin`.

**Geri dönüş / Rollback:** Companion → Settings → Restore / Uninstall.
