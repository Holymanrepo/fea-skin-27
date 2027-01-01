# Hollyman Skin ↔ FEA-27 Clean-Room Parity

**Tarih / Date:** 2026-12-28
**Kaynaklar / Sources:**
- FEA-27: `src/config/club-profiles.json` (93 profil), `src/config/skin.json` (22 sheet), `src/patches/fea-ui-patch.json`, `src/styles/…`, `dist/SHA256SUMS.txt`
- Hollyman: public repo `https://github.com/Holymanrepo/hollyman-skin` (main, read-only klon), `README.md`, `app/core/src/variants.rs`, `skin/hollyman-27/…`

**Yöntem / Method:** Clean-room karşılaştırma. Hollyman kodundan veya varlıklarından hiçbir şey
kopyalanmadı; yalnızca herkese açık repo davranışı ve FEA'nın kendi verisi okundu. Eşleşmeler
slug bazında deterministik olarak karşılaştırıldı; renk paletleri 10 anahtarın tamamı üzerinden
(`bgDark, bg, surfaceDark, surface, surfaceRaised, surfaceLight, surfaceHover, primary,
secondary, onPrimary`) test edildi.

> Kapsam notu: Hollyman 52 tema (47 kulüp + 5 özel) sunar; FEA-27 93 profil (81 kulüp +
> 1 imza + 11 GTA VI) sunar. Bu belge iki ürünü aynı kılan ve ayıran noktaları raporlar.

---

## 1. Özet (TR)

| Ölçü | Hollyman | FEA-27 |
|---|---:|---:|
| Toplam tema/profil | 52 | 93 |
| Kulüp teması | 47 | 81 |
| İmza/özel tema | 5 | 1 imza + 11 GTA VI |
| Lig kapsamı | 7 lig | 9 lig + GTA Skin |
| Ortak slug (kulüp+imza) | 48 | 48 |
| Ortak slug'larda birebir aynı palet | 48 / 48 | 48 / 48 |
| Companion dili | 7 (TR, EN, DE, ES, FR, IT, PT) | 5 (TR, EN, DE, PT, FR) |
| Companion yığını | Rust + Tauri + React | Rust (`fea-core`/`fea-cli`) + Tauri + React |
| Yalnız bu üründe olanlar | Crown Gold, GTA VI Vice Sunset, GTA VI Midnight Cyan, Pitch Emerald | 20 Trendyol 1. Lig, 13 Championship, SC Internacional, 11 kulübe bağlı GTA VI |

FEA-27, Hollyman'ın kulüp palet kataloğunu **birebir koruyarak** genişletir: ortak 48
profilin tamamı 10 palet anahtarında da aynıdır. FEA'nın farkı kapsam (Türk alt ligleri,
Championship, GTA VI) ve kendi Companion/dağıtım mimarisidir.

---

## 2. Trendyol Süper Lig Alt Kulüpleri (Büyük üçlü dışı)

Büyük üçlü (`fenerbahce-kadikoy`, `galatasaray-aslan`, `besiktas-kartal`) de katalogda vardır;
aşağıdaki tablo Süper Lig'in diğer 6 profilini tek tek listeler. Tüm renkler
`club-profiles.json`'dan alınmıştır; `Rozet` = Companion kulüp rozeti (`PNG`) veya kalkan
`fallback`.

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | onPrimary | bgDark | surface | surfaceRaised | Rozet | Hollyman'de |
|---|---|---:|---:|---|---|---|---|---|---|---|---|
| Trabzonspor | `trabzonspor-firtina` | 1879 | 70086091 | `#38bdf8` | `#e11d48` | `#0c1420` | `#12050f` | `#36152f` | `#471d3e` | PNG | var |
| Kocaelispor | `kocaelispor` | 1876 | 70086096 | `#22c55e` | `#f8fafc` | `#041208` | `#040d07` | `#12331f` | `#19452a` | PNG | var |
| Göztepe | `goztepe` | 130338 | 70096158 | `#facc15` | `#ef4444` | `#140506` | `#140506` | `#3d1519` | `#521d22` | PNG | var |
| Konyaspor | `konyaspor` | 130344 | 70046268 | `#34d399` | `#f8fafc` | `#04140c` | `#040e09` | `#143b28` | `#1c4f36` | PNG | var |
| Samsunspor | `samsunspor` | 1878 | 70081853 | `#ef4444` | `#f8fafc` | `#ffffff` | `#140507` | `#3d141c` | `#521c26` | PNG | var |
| Gaziantep FK | `gaziantep-fk` | 130341 | 70081855 | `#dc2626` | `#facc15` | `#ffffff` | `#110506` | `#341418` | `#471c22` | PNG | var |

**Stadyum eşleşmesi:** Altı kulübün de gerçek FM27 `stadiumId` değeri vardır (yukarıda).
Kulüp ve GTA profillerinin tamamında `clubId`/`stadiumId` doludur; tek istisna `signature`
(`frankenstein-fenerbahce`, kulüp/stadyum bağı yoktur).

**Rozet ve yüzey eşleşmesi:** Altı profil de hazır kabul edilir: hero JPG
(`src/styles/assets/clubs/<slug>.jpg`) + Companion rozeti (`src/companion-assets/clubs/<slug>.png`)
mevcuttur. Yüzey tonları kulübün ana renginden türetilmiş koyu cam ailesidir (`bgDark` →
`surface` → `surfaceRaised` sırasıyla açılır).

**Hollyman paritesi:** Bu 6 kulübün tamamı Hollyman'da da vardır ve 10 palet anahtarının
tamamı birebir aynıdır (bkz. §1). Hollyman'da Süper Lig 9 takımdır; FEA'da da 9 takımdır.

---

## 3. Tüm Ligler Kapsamı (93 profil, lig bazlı)

`Hero` = skin hero görseli (kulüp JPG'si veya GTA staging JPEG'i). `Rozet` = Companion kulüp
logosu (`PNG`) ya da kalkan `fallback`. **Hazır** = hero + rozet; **fallback** = rozet yok.

### 3.1 Lig özeti

| Lig | FEA profil | Hollyman karşılığı | Hazır | Fallback | Not |
|---|---:|---:|---:|---:|---|
| super-lig | 9 | 9 | 9 | 0 | Paletler ortak slug'larda birebir |
| trendyol-1-lig | 20 | 0 | 20 | 0 | Yalnız FEA |
| premier-league | 13 | 13 | 13 | 0 | Birebir palet |
| championship | 13 | 0 | 13 | 0 | Yalnız FEA |
| la-liga | 5 | 5 | 5 | 0 | Birebir palet |
| serie-a | 5 | 5 | 5 | 0 | Birebir palet |
| bundesliga | 5 | 5 | 5 | 0 | Birebir palet |
| primeira-liga | 5 | 5 | 5 | 0 | Birebir palet |
| brasileirao | 6 | 5 | 6 | 0 | FEA'da ek SC Internacional |
| gta-skin | 11 | 0 (2 genel GTA VI teması) | 0 | 11 | Rozet yerine hero + kalkan fallback |
| signature | 1 | 1 | 0 | 1 | Frankenstein ortak; rozet fallback |
| **Toplam** | **93** | **52** | **81** | **12** | |

**Hazır / fallback ayrımı:** 81 kulüp profilinin tamamı hazırdır. 12 profil dinamik kalkan
fallback kullanır: `frankenstein-fenerbahce` ve 11 `*-gta-vi` profili (bunlarda kulüp rozeti
yerine GTA hero görseli + kalkan kullanılır).

### 3.2 Profil tabloları

#### super-lig (9)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Beşiktaş Kara Kartal | `besiktas-kartal` | 1866 | 70086181 | #f4f4f5 | #e11d48 | assets/clubs/besiktas-kartal.jpg | PNG |
| Fenerbahçe 120. Yıl | `fenerbahce-kadikoy` | 1870 | 1301242 | #ffd100 | #3b82f6 | assets/clubs/fenerbahce-kadikoy.jpg | PNG |
| Galatasaray | `galatasaray-aslan` | 1871 | 70023831 | #fdb912 | #dc2626 | assets/clubs/galatasaray-aslan.jpg | PNG |
| Gaziantep FK | `gaziantep-fk` | 130341 | 70081855 | #dc2626 | #facc15 | assets/clubs/gaziantep-fk.jpg | PNG |
| Göztepe | `goztepe` | 130338 | 70096158 | #facc15 | #ef4444 | assets/clubs/goztepe.jpg | PNG |
| Kocaelispor | `kocaelispor` | 1876 | 70086096 | #22c55e | #f8fafc | assets/clubs/kocaelispor.jpg | PNG |
| Konyaspor | `konyaspor` | 130344 | 70046268 | #34d399 | #f8fafc | assets/clubs/konyaspor.jpg | PNG |
| Samsunspor | `samsunspor` | 1878 | 70081853 | #ef4444 | #f8fafc | assets/clubs/samsunspor.jpg | PNG |
| Trabzonspor | `trabzonspor-firtina` | 1879 | 70086091 | #38bdf8 | #e11d48 | assets/clubs/trabzonspor-firtina.jpg | PNG |

#### trendyol-1-lig (20)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Ankara Keçiörengücü | `ankara-keciorengucu` | 454840 | 130401 | #c084fc | #f8fafc | assets/clubs/ankara-keciorengucu.jpg | PNG |
| Antalyaspor | `antalyaspor` | 1865 | 70081852 | #ef4444 | #f8fafc | assets/clubs/antalyaspor.jpg | PNG |
| Bandırmaspor | `bandirmaspor` | 130304 | 453171 | #fb7185 | #f8fafc | assets/clubs/bandirmaspor.jpg | PNG |
| Batman Petrolspor | `batman-petrolspor` | 130375 | 70099989 | #ef4444 | #f8fafc | assets/clubs/batman-petrolspor.jpg | PNG |
| Bodrum FK | `bodrum-fk` | 70016859 | 70087383 | #22c55e | #f8fafc | assets/clubs/bodrum-fk.jpg | PNG |
| Boluspor | `boluspor` | 130354 | 130400 | #ef4444 | #f8fafc | assets/clubs/boluspor.jpg | PNG |
| Bursaspor | `bursaspor` | 1867 | 70061165 | #22c55e | #ffffff | assets/clubs/bursaspor.jpg | PNG |
| Esenler Erokspor | `esenler-erokspor` | 70095984 | 70087057 | #facc15 | #22c55e | assets/clubs/esenler-erokspor.jpg | PNG |
| Fatih Karagümrük | `fatih-karagumruk` | 458631 | 450553 | #ef4444 | #f4f4f5 | assets/clubs/fatih-karagumruk.jpg | PNG |
| Iğdır FK | `igdir-fk` | 70108557 | 462445 | #10b981 | #f8fafc | assets/clubs/igdir-fk.jpg | PNG |
| İstanbulspor | `istanbulspor` | 1874 | 70087408 | #facc15 | #f8fafc | assets/clubs/istanbulspor.jpg | PNG |
| Kayserispor | `kayserispor` | 1875 | 70014610 | #facc15 | #ef4444 | assets/clubs/kayserispor.jpg | PNG |
| Manisa FK | `manisa-fk` | 70042969 | 462452 | #f8fafc | #94a3b8 | assets/clubs/manisa-fk.jpg | PNG |
| Mardin 1969 Spor | `mardin-1969-spor` | 70108691 | 70064114 | #ef4444 | #38bdf8 | assets/clubs/mardin-1969-spor.jpg | PNG |
| Muğlaspor | `muglaspor` | 456063 | 465793 | #22c55e | #ffffff | assets/clubs/muglaspor.jpg | PNG |
| Pendikspor | `pendikspor` | 130362 | 130407 | #ef4444 | #ffffff | assets/clubs/pendikspor.jpg | PNG |
| Sarıyer | `sariyer` | 1301254 | 1301255 | #f8fafc | #38bdf8 | assets/clubs/sariyer.jpg | PNG |
| Sivasspor | `sivasspor` | 130382 | 70080939 | #ef4444 | #ffffff | assets/clubs/sivasspor.jpg | PNG |
| Ümraniyespor | `umraniyespor` | 453567 | 70042938 | #ef4444 | #f8fafc | assets/clubs/umraniyespor.jpg | PNG |
| Vanspor FK | `vanspor-fk` | 1881 | 1301250 | #ef4444 | #f4f4f5 | assets/clubs/vanspor-fk.jpg | PNG |

#### premier-league (13)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Arsenal | `arsenal-emirates` | 602 | 5114336 | #ef4444 | #e5c158 | assets/clubs/arsenal-emirates.jpg | PNG |
| Aston Villa | `astonvilla-claret` | 603 | 603 | #95bfe5 | #facc15 | assets/clubs/astonvilla-claret.jpg | PNG |
| Brighton & Hove Albion | `brighton-albion` | 618 | 126070 | #38bdf8 | #facc15 | assets/clubs/brighton-albion.jpg | PNG |
| Chelsea | `chelsea-stamford` | 630 | 630 | #3b82f6 | #f5b800 | assets/clubs/chelsea-stamford.jpg | PNG |
| Everton | `everton-fc` | 650 | 2000002647 | #3b82f6 | #f8fafc | assets/clubs/everton-fc.jpg | PNG |
| Leeds United | `leeds-united` | 671 | 671 | #facc15 | #f8fafc | assets/clubs/leeds-united.jpg | PNG |
| Liverpool | `liverpool-anfield` | 676 | 676 | #f43f5e | #00c2b2 | assets/clubs/liverpool-anfield.jpg | PNG |
| Manchester City | `mancity-etihad` | 679 | 5114325 | #6cabdd | #fbbf24 | assets/clubs/mancity-etihad.jpg | PNG |
| Manchester United | `manutd-oldtrafford` | 680 | 680 | #e11d48 | #fbe122 | assets/clubs/manutd-oldtrafford.jpg | PNG |
| Newcastle United | `newcastle-magpies` | 688 | 688 | #41b6e6 | #f8fafc | assets/clubs/newcastle-magpies.jpg | PNG |
| Sunderland | `sunderland-afc` | 722 | 722 | #ef4444 | #f8fafc | assets/clubs/sunderland-afc.jpg | PNG |
| Tottenham Hotspur | `tottenham-lilywhite` | 728 | 28096287 | #e2e8f0 | #38bdf8 | assets/clubs/tottenham-lilywhite.jpg | PNG |
| West Ham United | `west-ham-united` | 735 | 29076584 | #7dd3fc | #f43f5e | assets/clubs/west-ham-united.jpg | PNG |

#### championship (13)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Millwall | `millwall` | 686 | 686 | #60a5fa | #ffffff | assets/clubs/millwall.jpg | PNG |
| Norwich City | `norwich-city` | 691 | 691 | #facc15 | #22c55e | assets/clubs/norwich-city.jpg | PNG |
| Portsmouth | `portsmouth` | 699 | 699 | #3b82f6 | #facc15 | assets/clubs/portsmouth.jpg | PNG |
| Preston North End | `preston-north-end` | 700 | 700 | #f8fafc | #60a5fa | assets/clubs/preston-north-end.jpg | PNG |
| QPR | `qpr` | 701 | 701 | #38bdf8 | #ffffff | assets/clubs/qpr.jpg | PNG |
| Sheffield United | `sheffield-united` | 708 | 708 | #ef4444 | #f8fafc | assets/clubs/sheffield-united.jpg | PNG |
| Southampton | `southampton` | 713 | 5102453 | #ef4444 | #ffffff | assets/clubs/southampton.jpg | PNG |
| Stoke City | `stoke-city` | 721 | 100076 | #ef4444 | #f8fafc | assets/clubs/stoke-city.jpg | PNG |
| Swansea City | `swansea-city` | 724 | 4000723 | #f8fafc | #d4af37 | assets/clubs/swansea-city.jpg | PNG |
| Watford | `watford` | 732 | 732 | #facc15 | #ef4444 | assets/clubs/watford.jpg | PNG |
| West Bromwich Albion | `west-bromwich` | 734 | 734 | #f8fafc | #60a5fa | assets/clubs/west-bromwich.jpg | PNG |
| Wolves | `wolves` | 740 | 740 | #fdb913 | #f8fafc | assets/clubs/wolves.jpg | PNG |
| Wrexham | `wrexham` | 741 | 741 | #ef4444 | #22c55e | assets/clubs/wrexham.jpg | PNG |

#### la-liga (5)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Athletic Club | `athletic-bilbao` | 1664 | 67089814 | #dc2626 | #f8fafc | assets/clubs/athletic-bilbao.jpg | PNG |
| Atlético Madrid | `atletico-madrid` | 1687 | 67089815 | #ef4444 | #60a5fa | assets/clubs/atletico-madrid.jpg | PNG |
| FC Barcelona | `fc-barcelona` | 1708 | 1040 | #f59e0b | #e11d48 | assets/clubs/fc-barcelona.jpg | PNG |
| Real Betis | `real-betis` | 1733 | 7452614 | #22c55e | #facc15 | assets/clubs/real-betis.jpg | PNG |
| Real Madrid | `real-madrid` | 1736 | 1056 | #f8fafc | #eab308 | assets/clubs/real-madrid.jpg | PNG |

#### serie-a (5)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| AC Milan | `ac-milan` | 1099 | 156312 | #ef4444 | #f8fafc | assets/clubs/ac-milan.jpg | PNG |
| AS Roma | `as-roma` | 1100 | 1211 | #f59e0b | #ef4444 | assets/clubs/as-roma.jpg | PNG |
| Inter Milan | `inter-milan` | 1135 | 1205 | #3b82f6 | #eab308 | assets/clubs/inter-milan.jpg | PNG |
| Juventus | `juventus-fc` | 1139 | 1209 | #f8fafc | #eab308 | assets/clubs/juventus-fc.jpg | PNG |
| Napoli | `ssc-napoli` | 1150 | 1229 | #38bdf8 | #f8fafc | assets/clubs/ssc-napoli.jpg | PNG |

#### bundesliga (5)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Borussia Dortmund | `bvb-dortmund` | 907 | 1293 | #fde047 | #f8fafc | assets/clubs/bvb-dortmund.jpg | PNG |
| Eintracht Frankfurt | `eintracht-frankfurt` | 912 | 1299 | #e11d48 | #f8fafc | assets/clubs/eintracht-frankfurt.jpg | PNG |
| FC Bayern München | `bayern-munich` | 915 | 8700726 | #ef4444 | #f8fafc | assets/clubs/bayern-munich.jpg | PNG |
| Hamburger SV | `hamburger-sv` | 947 | 1315 | #38bdf8 | #f8fafc | assets/clubs/hamburger-sv.jpg | PNG |
| VfB Stuttgart | `vfb-stuttgart` | 960 | 1347 | #f8fafc | #ef4444 | assets/clubs/vfb-stuttgart.jpg | PNG |

#### primeira-liga (5)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| FC Porto | `fc-porto` | 1478 | 745265 | #3b82f6 | #ffffff | assets/clubs/fc-porto.jpg | PNG |
| SC Braga | `sc-braga` | 1488 | 741568 | #dc2626 | #ffffff | assets/clubs/sc-braga.jpg | PNG |
| SL Benfica | `sl-benfica` | 1487 | 741564 | #ef4444 | #ffd700 | assets/clubs/sl-benfica.jpg | PNG |
| Sporting CP | `sporting-cp` | 1489 | 741565 | #22c55e | #ffffff | assets/clubs/sporting-cp.jpg | PNG |
| Vitória SC | `vitoria-sc` | 1494 | 1458 | #e5e7eb | #c8102e | assets/clubs/vitoria-sc.jpg | PNG |

#### brasileirao (6)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Bahia | `ec-bahia` | 315 | 19047509 | #38bdf8 | #ef4444 | assets/clubs/ec-bahia.jpg | PNG |
| Corinthians | `corinthians` | 319 | 19141329 | #f8fafc | #ef4444 | assets/clubs/corinthians.jpg | PNG |
| Cruzeiro | `cruzeiro` | 321 | 102531 | #3b82f6 | #f8fafc | assets/clubs/cruzeiro.jpg | PNG |
| Flamengo | `flamengo` | 322 | 102987 | #ef4444 | #f8fafc | assets/clubs/flamengo.jpg | PNG |
| Palmeiras | `palmeiras` | 329 | 19065975 | #22c55e | #f8fafc | assets/clubs/palmeiras.jpg | PNG |
| Sport Club Internacional | `sc-internacional` | 326 | 102537 | #ef4444 | #ffffff | assets/clubs/sc-internacional.jpg | PNG |

#### gta-skin (11)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Arsenal — GTA VI | `arsenal-gta-vi` | 602 | 5114336 | #ff4d6d | #ffd166 | gta-skin-staging/arsenal-gta-vi.jpeg | fallback |
| Aston Villa — GTA VI | `aston-villa-gta-vi` | 603 | 603 | #38bdf8 | #f472b6 | gta-skin-staging/aston-villa-gta-vi.jpeg | fallback |
| Brighton — GTA VI | `brighton-gta-vi` | 618 | 126070 | #38bdf8 | #facc15 | gta-skin-staging/brighton-gta-vi.jpeg | fallback |
| Chelsea — GTA VI | `chelsea-gta-vi` | 630 | 630 | #60a5fa | #fbbf24 | gta-skin-staging/chelsea-gta-vi.jpeg | fallback |
| Hull City — GTA VI | `hull-city-gta-vi` | 665 | 5105217 | #f59e0b | #f8fafc | gta-skin-staging/hull-city-gta-vi.jpeg | fallback |
| Leeds United — GTA VI | `leeds-united-gta-vi` | 671 | 671 | #facc15 | #f8fafc | gta-skin-staging/leeds-united-gta-vi.jpeg | fallback |
| Manchester City — GTA VI | `manchester-city-gta-vi` | 679 | 5114325 | #38bdf8 | #f472b6 | gta-skin-staging/manchester-city-gta-vi.jpeg | fallback |
| Manchester United — GTA VI | `manchester-united-gta-vi` | 680 | 680 | #fbbf24 | #ef4444 | gta-skin-staging/manchester-united-gta-vi.jpeg | fallback |
| Newcastle United — GTA VI | `newcastle-gta-vi` | 688 | 688 | #f8fafc | #38bdf8 | gta-skin-staging/newcastle-gta-vi.jpeg | fallback |
| SL Benfica — GTA VI | `benfica-gta-vi` | 1487 | 741564 | #ff3b5c | #fbbf24 | gta-skin-staging/benfica-gta-vi.jpeg | fallback |
| Tottenham Hotspur — GTA VI | `tottenham-hotspur-gta-vi` | 728 | 28096287 | #f8fafc | #38bdf8 | gta-skin-staging/tottenham-hotspur-gta-vi.jpeg | fallback |

#### signature (1)

| Kulüp | Slug | clubId | stadiumId | Primary | Secondary | Hero | Rozet |
|---|---|---:|---:|---|---|---|---|
| Frankenstein — Fenerbahçe | `frankenstein-fenerbahce` | — | — | #ffd400 | #ffffff | assets/clubs/frankenstein-fenerbahce.jpg | fallback |

---

## 4. GTA VI Profilleri

FEA-27'de GTA VI, **kulübe bağlı** 11 temadır: her profil gerçek `clubId`/`stadiumId`,
kendi gece/neon paleti ve kendi GTA hero JPEG'ini taşır (kaynak: `gta-skin-manifest.json`,
`src/styles/assets/gta-skin-staging/`). `manchester-united-gta-vi` dahildir.

| Profil | clubId/stadiumId | Primary / Secondary | bgDark | surface | Karakter |
|---|---|---|---|---|---|
| `arsenal-gta-vi` | 602 / 5114336 | `#ff4d6d` / `#ffd166` | `#14050a` | `#441426` | kızıl-pembe gece |
| `aston-villa-gta-vi` | 603 / 603 | `#38bdf8` / `#f472b6` | `#130510` | `#3f1436` | mor-buz mavisi |
| `benfica-gta-vi` | 1487 / 741564 | `#ff3b5c` / `#fbbf24` | `#140507` | `#43131d` | kırmızı-altın |
| `brighton-gta-vi` | 618 / 126070 | `#38bdf8` / `#facc15` | `#040b1a` | `#122d5c` | lacivert-buz |
| `chelsea-gta-vi` | 630 / 630 | `#60a5fa` / `#fbbf24` | `#04091a` | `#13285e` | kobalt-altın |
| `hull-city-gta-vi` | 665 / 5105217 | `#f59e0b` / `#f8fafc` | `#0d0804` | `#33220e` | amber gece |
| `leeds-united-gta-vi` | 671 / 671 | `#facc15` / `#f8fafc` | `#050917` | `#162954` | sarı-lacivert |
| `manchester-city-gta-vi` | 679 / 5114325 | `#38bdf8` / `#f472b6` | `#040c17` | `#133054` | gök mavisi-pembe |
| `manchester-united-gta-vi` | 680 / 680 | `#fbbf24` / `#ef4444` | `#140407` | `#41131e` | altın-kırmızı |
| `newcastle-gta-vi` | 688 / 688 | `#f8fafc` / `#38bdf8` | `#06080c` | `#1a2233` | siyah-beyaz-buz |
| `tottenham-hotspur-gta-vi` | 728 / 28096287 | `#f8fafc` / `#38bdf8` | `#040816` | `#132452` | beyaz-lacivert |

**Hollyman karşılaştırması:** Hollyman'da GTA VI kulübe bağlı değildir; 2 genel özel tema
vardır ve bunların paletleri `app/core/src/variants.rs`'te tanımlıdır:

| Hollyman teması | Primary / Secondary | bgDark | surface | Açıklama |
|---|---|---|---|---|
| GTA VI Vice Sunset | `#ff4fa8` / `#ffd13b` | `#07031a` | `#1b1147` | Neon magenta + gün batımı altını |
| GTA VI Midnight Cyan | `#2ee6e6` / `#ff4fa8` | `#040814` | `#12244a` | Vice turkuaz + derin indigo |

Fark: Hollyman iki **marka teması** sunar; FEA on bir **kulüp kimliğine bağlı** GTA VI
varyantı sunar ve her biri için ayrı hero görseli paketler. İki ürünün GTA paletleri ortak
slug taşımadığı için birebir eşleşme iddiası yoktur; ikisi de koyu gece zemin + yüksek
doygun neon vurgu yaklaşımını kullanır.

---

## 5. FEA-27 Ayırt Edici Özellikler

### 5.1 Companion: kurulum ve geri alma (Rust / Tauri / React)
- Çekirdek Rust (`fea-core`) + CLI (`fea-cli`); arayüz Tauri 2 kabuğunda React/TypeScript.
- Yüklenen payload `manifest.json` ile dosya dosya SHA-256 taşır; kurulum öncesi guard ve
  hash planı doğrulanır.
- Yazma işlemi atomiktir: `fea-27.fea-new` hazırlanır, `fea-27` → `fea-27.fea-old` olarak
  yeniden adlandırılır, yeni klasör yerine konur; hata halinde geri alma (rollback) yapılır.
- Durum, jurnal ve log yalnızca `%LOCALAPPDATA%\FEA-27 Installer` altında tutulur
  (`state.json`, `journal.json`, `backups\<sha256>`, `logs\install.log`).
- Arayüz 5 dillidir (TR/EN/DE/PT/FR).
- Hollyman Companion da Rust + Tauri + React'tir; ancak Ed25519 imzalı `channels/stable.json`
  doğrulaması ve 7 dilli arayüzüyle farklı bir dağıtım modeli kullanır. FEA'nın modeli
  imzalı kanal yerine payload manifest + guard + atomik swap üzerinedir.

### 5.2 `FEA.Broadcast.dll` v0.5.15
- Kaynak: `plugins/FEA.Broadcast/` (BepInEx 6 / IL2CPP eklentisi, `net6.0`).
- Derlenmiş çıktı: `plugins/FEA.Broadcast/bin/Release/net6.0/FEA.Broadcast.dll`
  (39.936 bayt, SHA-256 `23E2C06899AFE3C4F4C6326516E08258C85B6ACCC1E99E3F7938D5F6A302D8D4`).
- Ayarlar (`FEA.Broadcast.cfg`): `EnableBroadcast`, `EnableCaPaBadge`, `EnableSquadValue`,
  `EnableTrendIcons`.
- Bu, skin payload'undan ayrı bir **opsiyonel eklenti katmanıdır**. Hollyman ise
  "zero BepInEx / zero DLL injection" modelini benimser; iki ürünün bu noktadaki farkı
  bilinçli bir mimari tercihtir.

### 5.3 FEA Stadiums_User
- Ayrı indirilen stadyum grafik paketi; Companion payload'una dahil edilmez (indirme boyutu
  küçük kalır).
- Canlı kurulumda `graphics/FEA-Stadiums`: **16.645 dosya / 1.83 GiB** ölçüldü.
- Proje notu 16.646 dosya / ~1.65 GiB raporlar; bu sayı disk ölçümüyle birebir
  eşleşmedi (bkz. §6). Hollyman'da eşdeğer işlev ayrı "stadium/city graphics slot"
  yapılandırmasıyla sağlanır.

### 5.4 35 VTA / 5 bundle ve `stadium-city.uss` guard
- `fea-ui-patch.json` güncel hali: **18** VTA (gameworld) + **7** VTA (tileslayouts) +
  **9** VTA (global) = **34 VTA**, 3 yamalı bundle.
- `deploy-manifest.json` 5 bundle yuvası izler: gameworld, tiles, global, match, intro.
  Match ve intro için yama yoktur; intro bundle **vanilla** kalır (`B118BE2F…D0055E`).
- Proje notu 35 VTA raporlar; doğrulanan güncel JSON 34 kayıt içerir (fark §6'da).
- Guard: `modules/stadium-city.uss` SHA-256
  `65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6` —
  `src` = `dist` = canlı kurulum **MATCH**. Bu dosya değiştirilmez.

### 5.5 NationFlagFallback ve bağımsız sınırlar
- `src/styles/modules/fea-player-header.uss` içinde ulusal bayrak yalnızca **USS ile**
  sınırlandırılır: çerçeve 20 px (`#NationFlag`, `#NationFlag_Small`,
  `.wtss-player-header__nation-flag-frame`, `#NationButton`), asıl bayrak 18 px ve
  `-unity-background-scale-mode: scale-to-fit`; küçük bayrakta 6 px sağ boşluk.
- Bayrak dokusu ve oyunun kendi fallback davranışı VTA tarafında kalır; FEA bu görseli
  yamalamaz. Bu nedenle sınırlar **bağımsızdır**: bayrak, FEA'nın 34 VTA'lık yama setinden
  etkilenmez, yalnızca yerleşim/boyut kısıtları uygulanır.
- Hollyman'da bu dosya adı/`NationFlag` sınırları bulunmaz (aramada eşleşme yok); iki
  ürünün oyuncu başlığı yaklaşımı ayrıdır.

---

## 6. Doğruluk: Doğrulananlar ve Doğrulanamayanlar

### Doğrulanan
- 93 profil, 10 lig/kategori grubu; 81 kulüp + 1 imza + 11 GTA VI.
- 81 kulüp profilinin tamamında hero JPG ve Companion rozeti var; 12 profil fallback.
- 11 GTA VI hero JPEG'i staging'de mevcut; `gta-skin-manifest.json` ile listelenir.
- Ortak 48 Hollyman slug'ının tamamı 10 palet anahtarında birebir aynı.
- `skin.json` = 22 sheet; BOM'suz UTF-8.
- `stadium-city.uss` guard: src = dist = canlı **MATCH**.
- `cargo test -p fea-core`: **26 passed, 0 failed**.
- v0.3.2 dört arşivin SHA-256'sı `dist/SHA256SUMS.txt` ile birebir uyumlu; eski
  `0.1.0`–`0.3.1` satırları korunuyor.
- `FEA.Broadcast.dll` v0.5.15: 39.936 bayt, SHA-256 `23E2C068…D8D4` (AGENTS ile MATCH).
- Kaynak/script/docs içinde `C:\Users\Emre` kişisel yol sızıntısı yok; "Emre" eşleşmeleri
  yalnızca herkese açık `@femrealbayrak` tutamacıdır.

### Raporlanan / doğrulanamayan
| Konu | Raporlanan | Doğrulanan | Durum |
|---|---|---|---|
| VTA sayısı | 35 VTA / 5 bundle | 34 VTA (3 yamalı bundle) + 5 izlenen bundle yuvası | **Raporlanan sayı veriyle eşleşmiyor** |
| FEA Stadiums_User | 16.646 dosya / ~1.65 GiB | 16.645 dosya / 1.83 GiB (canlı) | **Raporlanan sayı disk ölçümüyle eşleşmiyor** |
| FEA.Broadcast canlı kurulum | Korunan DLL | Kaynak `bin/Release` derlemesi doğrulandı; FM kurulumunda ayrı DLL bulunamadı | **Kısmi** |
| Hollyman tema sayısı | 52 | `variants.rs`'ten 52 blok ayrıştırıldı | Doğrulandı (upstream değişebilir) |
| Hollyman 7 dil | README | i18n dosyaları (de, en, es, fr, it, pt, tr) | Doğrulandı |

Hollyman rakamları herkese açık `main` dalının 2026-12-28 anlık görüntüsüdür; upstream
değişirse bu belge yeniden üretilmelidir. Eksik/eşleşmeyen hiçbir kulüp, lig veya profil
uydurulmadı; kapsam dışı olanlar "Hollyman'de yok" veya "doğrulanamayan" olarak yazıldı.
