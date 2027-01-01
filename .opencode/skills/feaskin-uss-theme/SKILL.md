---
name: Fea Skin USS Theme
description: Fea Skin USS/tema kuralları, BOM'suz UTF-8 skin.json, eksik dosya doğrulaması ve eski marka/önek izi temizliği için kullanılır.
---

# USS ve Tema Kuralları

## Seçiciler ve Kapsam
- USS kurallarını mümkün olan en dar kapsamda yaz; genel `#Id` seçicileri yalnızca hedeflenen ekranla sınırla (örn. maç alt şeridi için `.squad-overview-item #Conditionicon`).
- `docs/MATCH-FACES-PLAYBOOK.md` içinde "üst sınıf kısıtlaması konulmaz" denilen çalışan yüz kurallarını (`.fea-subs-face-slot`, `.fea-match-face` vb.) gereksiz ata sınıflarla bozma.
- Tema değişkenleri `src/styles/fea-theme.uss` içinde tanımlıdır; yeni renk/ölçü eklerken mevcut `--fea-*` değişkenlerini kullan.
- Ortak taban kuralları `src/styles/fea-base.uss` içinde kalır; modüle özgü kurallar `src/styles/modules/*.uss` altında tutulur.

## skin.json ve Dosya Bütünlüğü
- `src/config/skin.json` BOM'suz UTF-8 olmalıdır; geçerli JSON olduğunu ve tüm `Sheets` girdilerinin `src/styles` altında gerçekten var olduğunu doğrula.
- Yeni bir USS dosyası eklendiğinde `skin.json` içindeki `Sheets` listesine eklenir; `Build-Skin.ps1` eksik sheet varsa build'i durdurur.
- Build sonrası `dist/fea-skin-<sürüm>/skin/fea-27` altındaki USS dosyalarının `src/styles` ile aynı içerikte olduğunu doğrula.

## Görsel ve Yol Kuralları
- USS göreli `url("../images/...")` yolları için görsellerin `src/styles/images` altındaki ayna kopyalarını koru; `src/images` ile çelişen yol bırakma.
- Görsel dosyalarını değiştirmeden önce mevcut boyut/şeffaflık gereksinimlerini ilgili playbook'tan doğrula.

## İz Temizliği
- `src/` altında değiştirilen veya oluşturulan metin dosyalarında (USS, JSON, MD, PS1, PY) eski marka veya önek izi bırakma; bu tür izler kullanıcı tarafından yasaklanmıştır.
- Build ve deploy sonrası `src/` ve `dist/fea-skin-<sürüm>/skin/` altındaki metin dosyalarını iz taramasından geçir; bulguları PASS/FAIL olarak raporla.
- Referans aliasları yalnızca `opencode.jsonc` içindeki yapılandırma anahtarları olarak kalır; USS, skin.json veya yama metinlerine taşınmaz.
