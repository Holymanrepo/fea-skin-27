# ASF Volt FM27 → FEA Skin 27: Maç Ekranı Tarama ve Aktarım Planı

Bu dosya, `D:\FM27 YEDEK\SKINS\ASF FM27\skins 27.12.26.zip` içindeki ASF Volt FM27 skin’inin maç ekranı ile ilgili bulgularını ve FEA Skin 27’ye clean-room uyumlu aktarım planını içerir.

Kaynak zip: `D:\FM27 YEDEK\SKINS\ASF FM27\skins 27.12.26.zip`  
Boyut: 172.481.600 byte  
Entry sayısı: 138

Önemli not: ASF’nin maç ekranı özelleştirmesi tek katmanlı değildir. Çoğu yerde **USS + değiştirilmiş VTA/bundle** birlikte kullanılmıştır. Bu nedenle FEA Skin 27’nin clean-room kuralına (BepInEx, HarmonyLib, DLL, PAK, bundle patch yok) doğrudan kopyalama uygun değildir. ASF’den selector, layout, görsel mantığı ve boyutlar çıkarılıp FEA token’larıyla yeniden yazılmalıdır.

---

## 1. Kaynak paket envanteri

ASF paketi içinde başlıca şu gruplar vardır:

### 1.1 Skin dosyaları
- `skins/ASF skin FM27 Volt/skin.json`
- `skins/ASF skin FM27 Volt/styles/*.uss`
- `skins/ASF skin FM27 Volt/images/*`
- `skins/ASF skin FM27 Volt/fonts/*`
- `skins/ASF skin FM27 Volt/asf-logo.uss`
- `skins/ASF skin FM27 Volt/header-number-font.uss`

### 1.2 Grafik ve config dosyaları
- `skins/README FILES!!!/...`
- Background ayarları
- Competition backgrounds
- Cities config
- Person backgrounds config
- Trophies
- TV logos
- Stadiums
- Players and Staff Backgrounds

### 1.3 Bundle / VTA yamaları
- `skins/StandaloneWindows64/ui-backgrounds_assets_.bundle`
- `skins/StandaloneWindows64/ui-mainmenu-assets_assets_all.bundle`
- `skins/StandaloneWindows64/ui-prematch-backgrounds_assets_common.bundle`
- `skins/StandaloneWindows64/ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle`
- `skins/StandaloneWindows64/ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle`
- `skins/StandaloneWindows64/ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle`

### 1.4 Yardımcı / riskli paketler
- `skins/ASF_Graphics_Config_v3.1.zip`
- `skins/ASF_Lineup_Plugins_FULL_PACK.zip`
- `skins/ASF_Lineup_Time_BepInEx_v1.4.5.zip`
- `skins/Faster Game Startup/*.bundle`

Bu yardımcı paketler FEA clean-room release’ine dahil edilmemelidir.

---

## 2. ASF maç açılış / takım dizilişi ekranı

### 2.1 Nasıl yapılmış
ASF’nin pre-match / lineup ekranı iki katmandan oluşur:

1. **Bundle/VTA katmanı**
   - `ui-prematch-backgrounds_assets_common.bundle`
   - `ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle`
   - `ui-backgrounds_assets_.bundle`

2. **USS katmanı**
   - `styles/match.uss`
   - `asf-logo.uss`
   - `header-number-font.uss`

### 2.2 Ana class ailesi
- `.asf-prematch-default`
- `.asf-tnt-*` (TNT Sports tarzı pre-match lineup)

### 2.3 Diziliş ekranı detayları
- Form satırı gizlenir:
  - `.asf-prematch-default .team-lineup-sitv-form`
  - `.asf-prematch-default .team-lineup-sitv-form-text`
- “Set For / All Matches / Next Match” satırı:
  - `.asf-setfor-row`
  - yükseklik: 40px
  - karbon buton: `rgba(20,29,34,0.85)`
  - border: `#4D4958`
  - aktif: `#4D4958`
- TNT blokları padding sıfırlanır:
  - `.asf-tnt-contents`
  - `.asf-tnt-strip`
  - `.asf-tnt-strip-bg`
  - `.asf-tnt-body`
  - `.asf-tnt-bodybg`
  - `.asf-tnt-pitchplacement`
  - `.asf-tnt-subs`
- Beyaz şerit:
  - “LINEUP | 4-2-3-1”
  - `rotate: -90deg`
  - beyaz zemin üstünde koyu metin `#1D2A30`
  - 20px, bold, letter-spacing 6px
- Arka plan:
  - `tnt-lineup-background.png`
  - `stretch-to-fill`
  - tint: `rgba(255,255,255,0.7)`
- Kulüp renk parlaması:
  - `.asf-tnt-glow { opacity: 0.25 }`
- Takım adı:
  - beyaz, 31px, letter-spacing 6px
- Formasyon yerleşimi:
  - wrapper ile tüm diziliş taşınır: `translate: -49px -18px`
  - scale: `1.034 1.138`
- Oyuncu kartları:
  - scale telafisi: `0.919 0.835`
- Oyuncu kart tipografisi:
  - numara: 66px
  - ad: 22px
  - soyad: 26px bold
- TNT sayı fontu:
  - `header-number-font.uss`
  - `TNTSportsSerif-Bold.ttf`
- Sağ kolon:
  - menajer etiketi/adı/soyadı
  - yedekler satır satır (first, surname, number)
  - numara min-width: 40px, sağa hizalı
- XI listesi varyantı:
  - `.asf-tnt-xi` içinde isimler beyaz
- Ek lineup varyantları:
  - Premier League pitch: `asf-pl-pitch`
  - Premier League sayı: `asf-pl-card-number` (`PremierLeague-Heavy.ttf`)
  - Bundesliga pitch çizgisi: `.pitch-lines-grey`

---

## 3. Skorbord (maç içi scoreboard)

### 3.1 Nasıl yapılmış
ASF skorbordu iki katmandan oluşur:

1. **Bundle/VTA katmanı**
   - `ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle`
   - Scoreboard VTA: pid `-6243489578598291996`
   - OverviewHeader VTA: pid `-7819803725380563227`

2. **USS katmanı**
   - `styles/scoreboard-fa.uss`
   - `styles/match.uss`

Yorumda açıkça belirtilmiş: “Same bundle elements as scoreboard-classic.uss (classes asf-scoreboard-*), style only.” Yani elementler bundle/VTA’da var; ASF sadece USS ile stil veriyor.

### 3.2 Skorbord detayları
- Kök:
  - `.asf-scoreboard-host { align-self: flex-start }`
  - `.asf-scoreboard`: relative, height 36px, row, `padding-left: 308px`
- Sol logo plakası:
  - `.asf-scoreboard-competition`: absolute left 0, 44x36, karbon `#141d22`, sol köşeler radius 4px
- Logo büyütme:
  - `TemplateContainer { scale: 1.1 1.1 }`
- Saat plakası:
  - `.asf-scoreboard-clock`: 74x36, karbon
  - saat metni: 20px beyaz bold
- Progress gizli:
  - `.asf-scoreboard-progress { display: none }`
- Uzatma/+N:
  - `.asf-scoreboard-added-time`: saat plakasının devamı, sağ radius
  - `+N`: 20px
- Takım plakası:
  - `.asf-scoreboard-teams`: absolute left 44, açık gri `#CECBCD`
- Takım blokları:
  - home/away: 104x36
  - ikon: 32x32
  - takım adı: 19px, karbon `#141d22`, ellipsis, ortalı
- Forma renk şeritleri:
  - `.asf-scoreboard-strip`: üstte 4px yükseklik, 132px genişlik
  - home/away offset’leri farklı
- Kırmızı kart stepper:
  - top -10px
  - 11x5 kırmızı küçük barlar (`#EF0F0F`)
- Skor:
  - 56x36 alan
  - skor metni 20px karbon
  - ayraç 2px genişlikte `#8A9098`
- Aggregate (iki maç toplamı):
  - skorun altında 56x18
  - açık gri zemin
  - üst border `#4D4958`
  - 10px metin
- Konum düzeltmesi:
  - `#MenuTitle .asf-scoreboard { translate: -8px 6px }`
- Dil/isim taşması önlemi:
  - takım blok padding: 0 4px
  - badge-name arası küçük margin

### 3.3 Sağ üst TV kanal logosu
ASF, OverviewHeader VTA’sına `#fea-tv-channel-vis` ve `#fea-tv-channel-bug` elementleri ekler.

- `#fea-tv-channel-vis`: `fea-tv-channel-vis` class’ı
- `#fea-tv-channel-bug`: `fea-tv-channel-bug` class’ı
- Binding: `match.IsInOverview` + `InvertDirectBinding = 1`
- Amaç: 3D saha açıkken kanal logosu görünür, Overview kartlarında gizlenir.
- USS ile `background-image: url("assets/scoreboards/bein-sports-1-canli.png")` atanır.

---

## 4. Oyuncu kartı, popup ve maç UI detayları

### 4.1 Nasıl yapılmış
- USS: `styles/match.uss`
- Bundle/VTA: match VTA bundle değişmiş; class’lar `asf-match-*`, `asf-tablet-*` olarak enjekte edilmiş görünüyor.

### 4.2 Oyuncu kartı / maç UI detayları
- Oyuncu kartı:
  - `.asf-match-player-card.squad-overview-item` şeffaf iç katmanlar
  - hover: `rgba(38,37,45,0.8)`
- Alt isim ortalama:
  - `.asf-match-player-card .asf-match-sub-name { middle-center }`
- Yedek kartı:
  - `.asf-match-sub-card` hover `0.8` karbon
- Squad sidebar:
  - `#SquadInfoSidebar` aynı hover davranışı
- Native 3D action-menu seçim rengi:
  - `.asf-match-positive-host .list-popup__item:*`
  - `.virtualised-list__item--selected`
  - sadece `#4D4958` (grafit)
- TV logo seçici:
  - `.asf-tv-panel`: 160px, border/radius, 0.5/0.8 karbon
  - yatay scrollbar gizli
- Match tablet (MONITOR):
  - `.asf-tablet-screen`: `rgba(20,29,34,0.9)`, radius 14px
  - toggle butonu karbon/grafit
  - açık/kapalı dot: yeşil/kırmızı
- Tablet sekmeleri:
  - `.asf-tablet-tab`: 12px radius, aktif grafit
- Pass/Heat/Stats içerikleri:
  - arka planlar çoğunlukla şeffaf
  - tablo satırları native arka planından arındırılmış
- Stats paneli:
  - satır 38px
  - `player | stat label | team` düzeni
  - bar track: `#4D4958`
  - value: `#CECBCD`
- Oyuncu raporu header’ı:
  - 968x229 / 219 düzenine ölçeklenmiş
  - foto: 185x219
  - içerik scale ile büyütülmüş
- “Goal popup” özel ASF class’ı yok:
  - yorumda sadece “ASF popups: stock PersonPicture inside goal / card popup portrait frame (118 x 140)” notu var.
  - gol kartı görünümü büyük ölçüde native popup + genel card/popup stilleriyle geliyor.

### 4.3 Person picture / profil fotoğrafı detayları
- Tooltip/header/attributes bağlamına göre ölçek.
- Maç oyuncu raporu fotoğrafı ayrıca büyütülmüş.
- Square corners, fill disc kaldırma.
- Attributes photo: 294x348 kaynak, scale 1.049.
- Manager/staff profile photo: 294x348 layout px, scale 1.049.
- News tiles: 24px → 36px.

---

## 5. Diğer maç ekranı detayları

- Match header/controller:
  - `.match-header`, `.prematch-header-date` margin
  - controller butonları alpha-light arka planlarla
- Dugout/floating element:
  - hover: `rgba(38,37,45,0.8)`
- Team talk/speak-to panelleri:
  - `0.75` karbon arka plan
  - `.interaction-_interaction-hub-base-default`
  - `.asf-team-talk-card-75`
- Pre-match stadium card/prediction:
  - `.asf-pred-*`
  - bar: home club colour | draw graphite | away club colour
  - referee top row
- Fitness kartları:
  - kalp gizli: `.asf-fit-heart { display: none }`
  - Condition/Sharpness sayısal gösterim
- Live table/event list:
  - `.asf-noodd` ile odd row bandı kaldırılmış
- Tactics pitch:
  - maçla ilişkili ama ayrı modül
  - pitch container/border/goalkeeper renkleri ASF tokenlarıyla ayarlanmış

---

## 6. ASF’nin teknik yöntemi

1. **VTA/bundle enjeksiyonu**
   - match/mainmenu/background/prematch bundle’larında `asf-*` class’lı elementler veya düzen değişiklikleri.

2. **USS styling**
   - bu class’lara boyut, renk, font, pozisyon, hover.

3. **Root-level görsel referansları**
   - `asf-logo.uss` gibi root USS’ten `images/...` yükleme.

4. **Font override**
   - `header-number-font.uss` ile TNT/Premier League sayı fontları.

5. **Specificity hack**
   - `.class.class` (çifte selector) ile native kuralları ezme.

6. **Bundle dışı yardımcı paketler**
   - lineup plugin/BepInEx zip’leri (FEA clean-room dışında).

---

## 7. FEA Skin 27’ye aktarım planı (clean-room)

### 7.1 Doğrudan alınmayacaklar
- `StandaloneWindows64/*.bundle` yamaları
- `Faster Game Startup` bundle’ları
- `ASF_Lineup_*BepInEx*.zip` / plugin DLL’leri
- ASF’nin hardcoded marka/font/görsellerini olduğu gibi release’e koymak (lisans/marka/clean-room kontrolü gerekir)

### 7.2 FEA’da yeniden yazılacaklar (USS-only, FEA-owned)

#### A. Skorbord (öncelik yüksek)
Hedef:
- `src/styles/modules/match-scoreboard.uss` (yeni) veya mevcut match modülüne izole blok.

ASF’den alınacak mantık:
- 36px bar
- 44px logo
- 74px clock
- 104px takım blokları
- 56px skor
- 4px renk şeridi
- 11x5 kırmızı kart
- aggregate alt şerit

FEA token eşlemesi:
- `#141d22` → `--fea-ft-surface`
- `#CECBCD` → `--fea-ft-surface-raised` / soft surface
- `#FFFFFF` → `--fea-ft-text`
- `#4D4958` → `--fea-ft-border`
- kırmızı kart → `--fea-ft-negative`

Selector stratejisi:
- Önce native FM scoreboard selector’larını bul (`#scorebar`, mevcut scoreboard container/class).
- ASF `asf-*` class’ları bundle olmadan yoksa işe yaramaz.

#### B. Pre-match lineup açılış ekranı
Hedef:
- `src/styles/modules/prematch-tactical-telemetry.uss` içine scoped native override veya yeni `match-lineup.uss`.

ASF’den alınacak mantık:
- form satırını gizleme
- takım adı/formation tipografisi
- yedek listesi hizası
- set-for satırı buton düzeni

FEA token eşlemesi:
- koyu yüzey: `--fea-pm-surface`
- vurgu: `--fea-pm-team-primary` / `--fea-pm-team-secondary`
- metin: `--fea-pm-text`

TNT görseli yerine:
- FEA uyumlu background kullan
- veya tamamen token tabanlı koyu yüzey

#### C. Oyuncu kartı / maç popup
Hedef:
- mevcut `src/styles/modules/match-goal-cleanwhite.uss`
- mevcut `src/styles/modules/matchday-goal-detail.uss`

ASF’den alınacak mantık:
- hover `0.8` koyuluk
- iç katmanları şeffaflama
- 118x140 portrait frame
- card header/body ayrımı

Goal popup için:
- native goal popup selector’larını FM bundle’dan çıkar
- FEA `.fea-cw-goal-*` ile paralel native override katmanı yaz

#### D. Match tablet / action menu / stats
Hedef:
- gerekirse ayrı modül: `match-tablet.uss`

ASF’den alınacak mantık:
- action menu seçimi (`#4D4958`) FEA token’ına bağlanmalı
- tablet ve stats, bundle class bağımlılığı yüksek; native selector kanıtı olmadan release’e alınmamalı

---

## 8. Uygulama sırası

1. Native match bundle’dan gerçek scoreboard/pre-match lineup/goal popup selector’larını çıkar:
   - `ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle`
   - gerekirse global/gameworld bundle’ları

2. ASF `asf-*` class’larını native selector’lara map et:
   - hangi ASF kuralı hangi native elemente karşılık geliyor?

3. FEA-owned USS modüllerini yaz:
   - `skin.json`’a ekle

4. Görselleri `src/styles/assets/match/` altına koy:
   - path’leri skin root/USS konumuna göre doğrula

5. Build:
   - `scripts/build/Build-Skin.ps1`

6. Doğrulama:
   - UTF-8 no BOM + LF
   - `stadium-city.uss` hash MATCH
   - `club-profiles.json` hash MATCH
   - Rust testleri
   - `git diff --check`
   - clean-room taraması

7. Canlı test:
   - açılış/diziliş
   - scoreboard
   - gol kartı
   - oyuncu kartı
   - tablet

---

## 9. Risk ve karar noktaları

### Risk 1: ASF class’ları bundle-enjekte
- ASF’nin çoğu class’ı bundle-enjekte; FEA’da aynı class yoksa USS çalışmaz.
- Çözüm: native class/id/template selector kullan veya yalnızca bizim patch’lediğimiz VTA’lara scoped override ekle.

### Risk 2: root USS image path’leri farklı çalışır
- Çözüm: FEA’da görsel path’ini USS dosyasının konumuna göre test et.

### Risk 3: marka/lisans
- ASF görselleri, fontları ve bundle patch’leri doğrudan FEA release’ine alınmamalı.
- Çözüm: FEA-owned asset ve selector katmanı oluştur.

### Karar noktası
- “ASF görünümünü birebir kopya” mı?
- “ASF düzen mantığını FEA dark token’larıyla uyarlama” mı?

FEA için önerilen: ikinci seçenek.

---

## 10. Özet

ASF’nin maç ekranı özelleştirmesi **bundle patch + USS** ile yapılmıştır. Açılış ekranı, skorbord, oyuncu kartı ve maç UI detayları ASF’den öğrenilebilir, ancak FEA’ya entegre edilirken clean-room kuralı korunmalı ve tüm kurallar FEA token’larıyla yeniden yazılmalıdır.