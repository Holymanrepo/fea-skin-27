import { createContext, useContext, useState, type ReactNode } from "react";

export type Locale = "tr" | "en" | "de" | "pt" | "fr";

export const LOCALE_OPTIONS: Array<{ id: Locale; code: string; label: string }> = [
  { id: "tr", code: "TR", label: "Türkçe" },
  { id: "en", code: "EN", label: "English" },
  { id: "de", code: "DE", label: "Deutsch" },
  { id: "pt", code: "PT", label: "Português" },
  { id: "fr", code: "FR", label: "Français" },
];

export interface TranslationBundle {
  appName: string;
  nav: {
    home: string;
    themes: string;
    extras: string;
    guide: string;
    changelog: string;
    settings: string;
  };
  window: {
    minimise: string;
    maximise: string;
    restore: string;
    close: string;
    language: string;
  };
  stores: Record<string, string>;
  leagues: Record<string, string>;
  common: {
    cancel: string;
    ok: string;
    close: string;
    change: string;
    notFound: string;
    defaultLabel: string;
    loading: string;
    active: string;
    apply: string;
    applying: string;
    applied: string;
    recheck: string;
  };
  home: {
    profilesPill: (count: number) => string;
    checkingEnv: string;
    statusChecking: string;
    statusGameRunning: string;
    statusReadyInstalled: string;
    statusNeedsRepair: string;
    statusReadyToInstall: string;
    headlineInstalled: (ver: string) => string;
    headlineNeedsRepair: string;
    headlineInstall: (ver: string) => string;
    description: (count: number) => string;
    shortcutToggle: string;
    gtaAutoIncluded: string;
    ctaRepair: string;
    ctaReinstall: string;
    ctaInstall: string;
    ctaThemes: (count: number) => string;
    ctaExtras: string;
    errorTitle: string;
    gameRunningTitle: string;
    gameRunningBody: string;
    sideBySideTitle: string;
    guardMismatchTitle: string;
    guardMismatchBody: string;
    factActiveProfile: string;
    factStatus: string;
    factStatusOk: string;
    factStatusReady: string;
    factStatusError: string;
    factThemePack: string;
    factThemePackInstalled: string;
    factThemePackPending: string;
    factGamePath: string;
  };
  firstRun: {
    title: string;
    subtitleMultiGame: string;
    subtitlePickGame: string;
    subtitlePickUser: string;
    gameCardTitle: string;
    useThis: string;
    hintMac: string;
    hintLinux: string;
    hintWin: string;
    chooseFolder: string;
    userCardTitle: string;
    userHint: string;
  };
  themes: {
    title: (count: number) => string;
    subtitle: string;
    tabAll: (count: number) => string;
    tabSignature: string;
    tabWorldLeagues: string;
    tabGta: (count: number) => string;
    searchPlaceholder: string;
    notInstalledTitle: string;
    notInstalledBody: string;
    notInstalledAction: string;
    allWorldLeagues: string;
    clubCount: (count: number) => string;
    gtaCollectionTitle: string;
    gtaCollectionSubtitle: (count: number) => string;
    signatureBadge: string;
    paletteTooltip: string;
  };
  extras: {
    title: string;
    subtitle: string;
    statusCardTitle: string;
    statusCardBodyInstalled: string;
    statusCardBodyPending: string;
    statusBadgeInstalled: string;
    statusBadgeGameRunning: string;
    statusBadgeNeedsRepair: string;
    statusBadgeVanilla: string;
    repairTitle: string;
    repairBody: string;
    repairNoBackupHint: string;
    repairButton: string;
    stadiumCardTitle: string;
    stadiumCardBody: string;
    stadiumBadgeReady: (count: string) => string;
    stadiumBadgeCustom: (count: number) => string;
    stadiumBadgeNested: string;
    stadiumBadgeMissingConfig: string;
    stadiumBadgeNotInstalled: string;
    stadiumFolderRow: string;
    stadiumConfigReady: (mb: string) => string;
    stadiumConfigMissing: string;
    stadiumOpenFolder: string;
    stadiumVerifyButton: string;
    stadiumNestedTitle: string;
    stadiumNestedBody: string;
    stadiumMissingConfigTitle: string;
    stadiumMissingConfigBody: (count: number) => string;
  };
  guide: {
    title: string;
    subtitle: string;
    step1Title: string;
    step1Line1: string;
    step1Line2: string;
    step1Line3: string;
    step2Title: (count: number) => string;
    step2Line1: string;
    step2Line2: string;
    step3Title: string;
    step3Win: string;
    step3Linux: string;
    step3Mac: string;
  };
  changelog: {
    title: string;
    subtitle: string;
    v034Title: string;
    v034Items: string[];
    v033Title: string;
    v033Items: string[];
    v032Title: string;
    v032Items: string[];
    v031Title: string;
    v031Items: string[];
    v030Title: string;
    v030Items: string[];
    v010Title: string;
    v010Items: string[];
  };
  settings: {
    title: string;
    foldersCard: string;
    gameFolder: string;
    openGameFolder: string;
    userFolder: string;
    openUserFolder: string;
    recoveryCard: string;
    backupFolder: string;
    openBackupFolder: string;
    repairActionTitle: string;
    repairActionBody: string;
    repairActionButton: string;
    uninstallTitle: string;
    uninstallBody: string;
    uninstallButton: string;
    appCard: string;
    languageTitle: string;
    languageBody: string;
    shortcutTitle: string;
    shortcutBodyExists: string;
    shortcutBodyCreate: string;
    shortcutRecreate: string;
    shortcutCreate: string;
    logsTitle: string;
    openLogsButton: string;
  };
  update: {
    bannerTitle: (version: string) => string;
    download: string;
    downloading: string;
    releasePage: string;
    notNow: string;
    progress: (percent: number) => string;
    downloadedTitle: string;
    savedTo: (path: string) => string;
    sha256Match: string;
    sha256Mismatch: string;
    closeGameWarning: string;
    rateLimited: string;
    networkError: string;
    upToDate: (version: string) => string;
    checking: string;
    checkAgain: string;
    settingsCardTitle: string;
    settingsCardBody: (current: string) => string;
    latestVersion: (version: string) => string;
    downloadError: string;
    currentVersion: (version: string) => string;
  };
  progress: {
    cancelling: string;
    preparing: string;
    hideDetails: string;
    showDetails: string;
    almostDone: string;
    noLogsYet: string;
  };
  dialogs: {
    installingTask: string;
    installedTitle: (ver: string) => string;
    installedStatusLabel: string;
    installedStatusOk: string;
    installedShortcut: (path: string) => string;
    installedReloadHint: string;
    pickGameFolder: string;
    pickUserFolder: string;
    pickStadiumFolder: string;
    invalidFolderTitle: string;
    repairTask: string;
    repairConfirmTitle: string;
    repairConfirmBody: string;
    repairConfirmButton: string;
    repairDoneTitle: string;
    repairDoneBody: (count: number) => string;
    uninstallTask: string;
    uninstallConfirmTitle: string;
    uninstallConfirmBody: string;
    uninstallConfirmButton: string;
    uninstallDoneTitle: string;
    uninstallDoneBody: string;
    shortcutDoneTitle: string;
  };
}

const commonLeagues: Record<string, string> = {
  "super-lig": "Süper Lig",
  "trendyol-1-lig": "Trendyol 1. Lig",
  "premier-league": "Premier League",
  championship: "EFL Championship",
  bundesliga: "Bundesliga",
  "serie-a": "Serie A",
  "la-liga": "La Liga",
  "ligue-1": "Ligue 1",
  "primeira-liga": "Primeira Liga",
  brasileirao: "Brasileirão",
  "gta-skin": "GTA Skin",
};

const strings: Record<Locale, TranslationBundle> = {
  tr: {
    appName: "FEA-27 Companion",
    nav: {
      home: "Ana Sayfa",
      themes: "Temalar",
      extras: "Ekstralar",
      guide: "Rehber",
      changelog: "Değişiklikler",
      settings: "Ayarlar",
    },
    window: {
      minimise: "Küçült",
      maximise: "Büyüt",
      restore: "Geri Yükle",
      close: "Kapat",
      language: "Dil",
    },
    stores: {
      steam: "Steam",
      epic: "Epic Games",
      gamePass: "Xbox / Game Pass",
      proton: "Steam Proton",
      lutris: "Lutris / Wine",
      manual: "Özel Klasör",
    },
    leagues: commonLeagues,
    common: {
      cancel: "İptal",
      ok: "Tamam",
      close: "Kapat",
      change: "Değiştir",
      notFound: "Bulunamadı",
      defaultLabel: "Varsayılan",
      loading: "Yükleniyor...",
      active: "Aktif",
      apply: "Uygula",
      applying: "Uygulanıyor...",
      applied: "Uygulandı",
      recheck: "Yeniden Kontrol Et",
    },
    home: {
      profilesPill: (count) => `${count} Tema Profili • Dünya Ligleri & GTA Skin`,
      checkingEnv: "Oyun klasörleri ve kurulum durumu denetleniyor...",
      statusChecking: "Kontrol ediliyor...",
      statusGameRunning: "FM27 Açık (Kilitli)",
      statusReadyInstalled: "FEA-27 Kurulu ve Aktif",
      statusNeedsRepair: "Kurulum Tamamlanmalı (Onarım Gerekli)",
      statusReadyToInstall: "Kuruluma Hazır",
      headlineInstalled: (ver) => `FEA Skin 27 v${ver} kurulu ve güncel`,
      headlineNeedsRepair: "Taktik, Kulüp ve TV ekranları için kurulum onarımı gerekiyor",
      headlineInstall: (ver) => `FEA Skin 27 v${ver} tek tıkla kurulum`,
      description: (count) =>
        `${count} kulüp ve GTA Skin teması, Kayıt/Yükleme ve İlerleniyor ekran iyileştirmeleri ile otomatik yedekli tek tık kurulum.`,
      shortcutToggle: "Masaüstü kısayolu / başlatıcı oluştur",
      gtaAutoIncluded: "GTA Skin Paketi Otomatik Kurulur",
      ctaRepair: "Kurulumu Onar",
      ctaReinstall: "Yeniden Kur / Güncelle",
      ctaInstall: "FEA-27 Kur",
      ctaThemes: (count) => `Temalar (${count})`,
      ctaExtras: "Ekstralar & Stadyumlar",
      errorTitle: "İşlem durduruldu",
      gameRunningTitle: "Football Manager 27 şu anda açık",
      gameRunningBody: "Kurulum, tema onarımı veya vanilyaya dönüş için önce oyunu kapatın.",
      sideBySideTitle: "Yan Yana Kurulum Uyarısı",
      guardMismatchTitle: "Paket Bütünlük Uyarısı",
      guardMismatchBody: "Kurulum paketi doğrulaması başarısız olduğu için işlem güvenlik amacıyla durduruldu.",
      factActiveProfile: "Aktif Tema",
      factStatus: "Paket Doğrulama",
      factStatusOk: "Doğrulandı",
      factStatusReady: "Hazır",
      factStatusError: "Uyuşmazlık",
      factThemePack: "Oyun Arayüzü",
      factThemePackInstalled: "Aktif",
      factThemePackPending: "Vanilya / Bekliyor",
      factGamePath: "FM27 Yolu",
    },
    firstRun: {
      title: "FM27 Klasörlerini Seç",
      subtitleMultiGame: "Birden fazla Football Manager 27 kurulumu bulundu. Kullanmak istediğinizi seçin.",
      subtitlePickGame: "Football Manager 27 kurulum klasörü otomatik bulunamadı; lütfen oyun dizinini seçin.",
      subtitlePickUser: "Son adım: Football Manager 27 kullanıcı veri klasörünü seçin.",
      gameCardTitle: "FM27 Oyun Klasörü",
      useThis: "Bunu Kullan",
      hintMac: "Football Manager 27.app paketini seçin.",
      hintLinux: "Steam / Proton / Lutris içindeki Football Manager 27 klasörünü seçin.",
      hintWin: "fm.exe dosyasını içeren Content veya Football Manager 27 klasörünü seçin.",
      chooseFolder: "Klasör Seç",
      userCardTitle: "FM27 Kullanıcı Veri Klasörü",
      userHint: "skins, graphics ve games klasörlerinin bulunduğu Sports Interactive / Football Manager 27 dizinini seçin.",
    },
    themes: {
      title: (count) => `Kulüp Temaları (${count} Profil)`,
      subtitle: "Seçilen kulüp veya GTA Skin teması oyun renklerini ve arka planını anında günceller.",
      tabAll: (count) => `Tümü (${count})`,
      tabSignature: "İmza",
      tabWorldLeagues: "Dünya Ligleri",
      tabGta: (count) => `GTA Skin (${count})`,
      searchPlaceholder: "Kulüp, lig, slug veya ID ara...",
      notInstalledTitle: "FEA-27 henüz kurulu değil",
      notInstalledBody: "Tema uygulamak için önce Ana Sayfadan FEA-27 kurulumunu tamamlayın (GTA Skin paketleri otomatik yüklenir).",
      notInstalledAction: "Ana Sayfadan Kur",
      allWorldLeagues: "Tüm Dünya Ligleri",
      clubCount: (count) => `${count} kulüp`,
      gtaCollectionTitle: "GTA Skin Koleksiyonu",
      gtaCollectionSubtitle: (count) => `${count} kulüp • Otomatik yüklü`,
      signatureBadge: "İMZA",
      paletteTooltip: "10 renkli kulüp paleti",
    },
    extras: {
      title: "Kurulum Onarımı & Stadyum Paketi",
      subtitle: "Tek tıkla orijinal oyun görünümüne (Vanilya) dönüş ve ayrı ~1.65 GiB stadyum grafik paketi kontrolü.",
      statusCardTitle: "Kurulum Durumu / Onar (Vanilya'ya Dön)",
      statusCardBodyInstalled:
        "FEA-27 ve otomatik GTA Skin koleksiyonu aktif. Dilediğiniz zaman korunan yedekten tek tıkla orijinal (Vanilya) oyun dosyalarına dönebilirsiniz.",
      statusCardBodyPending:
        "FEA-27 henüz tam kurulu değil veya oyun orijinal (Vanilya) görünümünde. Ana Sayfadan tek tıkla kurabilirsiniz.",
      statusBadgeInstalled: "FEA-27 Aktif",
      statusBadgeGameRunning: "FM27 Açık",
      statusBadgeNeedsRepair: "Onarım Bekliyor",
      statusBadgeVanilla: "Vanilya (Orijinal)",
      repairTitle: "Onar / Vanilya'ya Dön",
      repairBody: "Oyun arayüz dosyalarını korunan orijinal yedeğinden geri yükleyerek FM27'yi temiz vanilya durumuna döndürür.",
      repairNoBackupHint: "İlk kurulum yapıldığında orijinal oyun yedeği otomatik olarak oluşturulur.",
      repairButton: "Onar / Vanilya'ya Dön",
      stadiumCardTitle: "FEA-27 Stadyum Grafik Paketi (~1.65 GiB)",
      stadiumCardBody:
        "Stadyum paketi kurucu boyutunu şişirmemek için ayrı indirilir; arşivi aşağıdaki grafik klasörüne açıp buradan doğrulayın.",
      stadiumBadgeReady: (count) => `Hazır (${count} görsel)`,
      stadiumBadgeCustom: (count) => `Özel (${count} görsel)`,
      stadiumBadgeNested: "İç İçe Klasör",
      stadiumBadgeMissingConfig: "config.xml Eksik",
      stadiumBadgeNotInstalled: "Kurulu Değil",
      stadiumFolderRow: "Hedef Stadyum Klasörü",
      stadiumConfigReady: (mb) => `config.xml hazır (${mb} MB)`,
      stadiumConfigMissing: "config.xml bulunamadı",
      stadiumOpenFolder: "Stadyum Klasörünü Aç",
      stadiumVerifyButton: "Klasör Seç & Doğrula",
      stadiumNestedTitle: "İç İçe Klasör Tespit Edildi",
      stadiumNestedBody: "config.xml bir alt klasörde bulundu; dosyaları doğrudan FEA-Stadiums ana klasörüne taşıyın:",
      stadiumMissingConfigTitle: "config.xml Eksik",
      stadiumMissingConfigBody: (count) =>
        `Klasörde ${count} görsel bulundu ancak config.xml yok. Tam stadyum eşleşmesi için FEA-27-Stadiums-User arşivini kullanın.`,
    },
    guide: {
      title: "Kurulum & Kullanım Rehberi",
      subtitle: "Windows, Linux (Steam Proton / Lutris) ve macOS için hızlı başlangıç adımları.",
      step1Title: "1. Hızlı Kurulum",
      step1Line1: "1. Football Manager 27'yi kapatın (oyun açıkken kurulum güvenlik kilidi devreye girer).",
      step1Line2: "2. Ana Sayfada FEA-27 Kur düğmesine basın: orijinal oyun dosyalarınız otomatik yedeklenir, FEA-27 ve tüm GTA Skin paketleri kurulur.",
      step1Line3: "3. Oyun içinde Tercihler → Önbelleği Temizle → Temayı Yeniden Yükle adımlarını uygulayın.",
      step2Title: (count) => `2. Dünya Ligleri, GTA Skin (${count} Tema) & Stadyumlar`,
      step2Line1: "Temalar sekmesinden Dünya Ligleri, İmza veya GTA Skin profillerinden birini seçip Uygula diyerek renkleri anında değiştirebilirsiniz.",
      step2Line2: "~1.65 GiB boyutundaki FEA-27 Stadyum Grafik Paketi ayrı indirilir; Ekstralar sekmesindeki hedef klasöre çıkartıp doğrulayabilirsiniz.",
      step3Title: "3. Platform Bilgileri",
      step3Win: "Windows: Otomatik yedekler ve günlükler %LOCALAPPDATA%\\FEA-27 Installer klasöründe güvenle saklanır.",
      step3Linux: "Linux: Steam Proton ve Lutris kurulumları otomatik bulunur; veriler ~/.local/share/fea-27-companion altındadır.",
      step3Mac: "macOS: Kullanıcı klasörü ~/Library/Application Support/Sports Interactive/Football Manager 27 altındadır.",
    },
    changelog: {
      title: "Değişiklik Günlüğü",
      subtitle: "FEA Skin 27 & FEA-27 Companion sürüm notları.",
      v034Title: "v0.3.4 — Fransa Ligue 1 (2026-27 İlk 10 Kulüp) & Koyu Kulüp Buton Teması",
      v034Items: [
        "Dünya Ligleri arasına Fransa Ligue 1 eklendi: 2026-2027 sezonu güncel ilk 10 kulübü (PSG, Marseille, Paris FC, Lyon, Monaco, Rennes, Lille, Lorient, Brest ve Lens) resmi logoları, sinematik stadyum başlangıç ekranları ve oyun içi forma/arma renk paletleriyle dahil edildi (toplam 103 profil).",
        "Tüm 103 kulüp ve GTA Skin temasında oyun içi butonlar, aktif filtre hapları ve Devam Et butonu göz yormayan koyu kulüp tonlarına geçirildi.",
        "FEA-27 Companion arayüzündeki tüm birincil/ikincil butonlar ve filtre sekmeleri seçili kulübün koyu buton paletine bağlandı; maç içi Clean White gol kartı (23 USS) gömülü pakete eklendi.",
      ],
      v033Title: "v0.3.3 - Kayıt/Yükleme Alt Bar Düzeltmesi (Gömülü Payload Güncellemesi)",
      v033Items: [
        "Kaydet/Yükle modalında alt bardaki Kaydet, İptal, Sil ve Yükle butonlarının kaybolmasına neden olan kapsam kuralı düzeltildi; alt bar artık her zaman görünür.",
        "Kayıt listesi alt bara yer bırakacak şekilde sınırlandı; sağ önizleme paneli (#LoadGameDetailsFloatingBlock) modal dışına taşmaz ve uzun metinler üç nokta ile kırpılır.",
        "Windows kurucu EXE, Linux ve macOS paketleri yeni skin ile yeniden derlendi; gömülü save-load-dialog.uss güncellendi.",
      ],
      v032Title: "v0.3.2 — Çoklu Dil (TR/EN/DE/PT/FR), Kayıt & İlerleniyor İyileştirmesi ve Sade Ekstralar",
      v032Items: [
        "Kayıtlı Oyun Yükle / Kaydet penceresi genişletildi; kayıt adı, tarih ve boyut sütunlarının üst üste binmesi giderildi.",
        "İlerleniyor ekranına dinamik kulüp tema renkleri eklendi ve arka plan stadyum dokusundaki siyah çizgi/dikiş temizlendi.",
        "Ana menü FEA SKIN banner'ı ve aksiyon buton/chip kontrastları yükseltildi.",
        "Almanca (DE), Portekizce (PT) ve Fransızca (FR) arayüz çevirileri eklendi.",
        "Ekstralar sekmesi son kullanıcılar için sadeleştirildi ve tek tıkla Onar / Vanilya'ya Dön aksiyonu bağlandı.",
      ],
      v031Title: "v0.3.1 — Dünya Ligleri, Resmi Logolar & Otomatik GTA Skin",
      v031Items: [
        "Trendyol 1. Lig (20), EFL Championship (13) ve Sport Club Internacional resmi logoları ve kulüp renk paletleri eklendi.",
        "Temalar sekmesi Dünya Ligleri + GTA Skin yapısına geçirildi; 11 GTA Skin paketi kuruluma otomatik dahil edildi (93 profil).",
      ],
      v030Title: "v0.3.0 — Çok Platformlu FEA-27 Companion",
      v030Items: [
        "Windows, Linux ve macOS için hızlı, canlı renk önizlemeli yeni Companion arayüzü yayınlandı.",
      ],
      v010Title: "v0.1.0 – v0.2.0 — İlk FEA-27 Çekirdeği",
      v010Items: [
        "FEA TV, Kupa Müzesi, Taktik yüzleri/sahası ve ayrı ~1.65 GiB Stadyum Paketi desteği tamamlandı.",
      ],
    },
    settings: {
      title: "Ayarlar & Kaldırma",
      foldersCard: "FM27 Klasörleri",
      gameFolder: "Oyun Klasörü",
      openGameFolder: "Oyun Klasörünü Aç",
      userFolder: "Kullanıcı Veri Klasörü",
      openUserFolder: "Kullanıcı Klasörünü Aç",
      recoveryCard: "Yedekler & Kaldırma",
      backupFolder: "Otomatik Yedek Klasörü",
      openBackupFolder: "Yedek Klasörünü Aç",
      repairActionTitle: "Onar / Vanilya'ya Dön",
      repairActionBody: "Tema dosyalarını silmeden oyun arayüzünü korunan orijinal vanilya yedeğine döndürür.",
      repairActionButton: "Vanilya'ya Dön",
      uninstallTitle: "FEA-27 Skin'i Tamamen Kaldır",
      uninstallBody: "Orijinal oyun dosyalarını geri yükler ve skins/fea-27 klasörünü kaldırır. Stadyum grafik paketine dokunulmaz.",
      uninstallButton: "Kaldır",
      appCard: "Dil, Başlatıcı & Günlükler",
      languageTitle: "Arayüz Dili",
      languageBody: "FEA-27 Companion dilini seçin.",
      shortcutTitle: "Masaüstü Kısayolu / Başlatıcı",
      shortcutBodyExists: "Masaüstü kısayolu mevcut.",
      shortcutBodyCreate: "Masaüstüne hızlı erişim kısayolu oluşturur.",
      shortcutRecreate: "Yeniden Oluştur",
      shortcutCreate: "Kısayol Oluştur",
      logsTitle: "Kurulum Günlükleri",
      openLogsButton: "Günlükleri Aç",
    },
    update: {
      bannerTitle: (version) => `Yeni sürüm mevcut: v${version}`,
      download: "İndir",
      downloading: "İndiriliyor…",
      releasePage: "Release Sayfası",
      notNow: "Şimdi Değil",
      progress: (percent) => `İndiriliyor: %${percent}`,
      downloadedTitle: "İndirme tamamlandı",
      savedTo: (path) => `Kaydedilen dosya: ${path}`,
      sha256Match: "SHA-256 MATCH",
      sha256Mismatch: "SHA-256 eşleşmedi",
      closeGameWarning: "Kurulum için önce FM27'yi kapatın.",
      rateLimited: "GitHub rate limit aşıldı. Daha sonra tekrar deneyin veya Release Sayfası'nı açın.",
      networkError: "Sürüm sunucusuna ulaşılamadı. Bağlantınızı kontrol edip tekrar deneyin.",
      upToDate: (version) => `Uygulama güncel (v${version}).`,
      checking: "Sürüm kontrol ediliyor…",
      checkAgain: "Güncellemeleri Kontrol Et",
      settingsCardTitle: "Güncellemeler & Hakkında",
      settingsCardBody: (current) => `Mevcut sürüm: v${current}. Yeni sürüm varsa buradan indirebilirsiniz; indirme yalnızca sizin tıklamanızla başlar.`,
      latestVersion: (version) => `Son sürüm: v${version}`,
      downloadError: "İndirme sırasında bir hata oluştu:",
      currentVersion: (version) => `Mevcut sürüm: v${version}`,
    },
    progress: {
      cancelling: "İptal ediliyor...",
      preparing: "Hazırlanıyor...",
      hideDetails: "Ayrıntıları Gizle",
      showDetails: "İşlem Günlüğü",
      almostDone: "Neredeyse tamamlandı...",
      noLogsYet: "Henüz kayıt yok.",
    },
    dialogs: {
      installingTask: "FEA-27 Kuruluyor",
      installedTitle: (ver) => `FEA-27 v${ver} Kuruldu`,
      installedStatusLabel: "Kurulum Durumu:",
      installedStatusOk: "Tamamlandı (Otomatik yedek ve GTA Skin dahil)",
      installedShortcut: (path) => `Kısayol: ${path}`,
      installedReloadHint: "FM27 içinde Tercihler → Önbelleği Temizle → Temayı Yeniden Yükle adımlarını uygulayın.",
      pickGameFolder: "FM27 Oyun Klasörünü Seç",
      pickUserFolder: "FM27 Kullanıcı Klasörünü Seç",
      pickStadiumFolder: "FEA-Stadiums Klasörünü Seç",
      invalidFolderTitle: "Geçersiz Klasör",
      repairTask: "Orijinal Vanilya Dosyaları Geri Yükleniyor",
      repairConfirmTitle: "Onar / Vanilya'ya Dönülsün mü?",
      repairConfirmBody: "FM27 arayüz dosyaları korunan orijinal vanilya yedeğinden geri yüklenecek.",
      repairConfirmButton: "Vanilya'ya Dön",
      repairDoneTitle: "Vanilya Geri Yükleme Tamamlandı",
      repairDoneBody: (count) => `${count} orijinal oyun paketi başarıyla vanilya durumuna döndürüldü.`,
      uninstallTask: "FEA-27 Kaldırılıyor",
      uninstallConfirmTitle: "FEA-27 Kaldırılsın mı?",
      uninstallConfirmBody: "Oyun orijinal vanilya görünümüne döner ve skins/fea-27 kaldırılır. Stadyum paketiniz korunur.",
      uninstallConfirmButton: "Kaldır",
      uninstallDoneTitle: "Kaldırma Tamamlandı",
      uninstallDoneBody: "FEA-27 kaldırıldı ve orijinal oyun dosyaları geri yüklendi (FEA-Stadiums korundu).",
      shortcutDoneTitle: "Kısayol Oluşturuldu",
    },
  },

  en: {
    appName: "FEA-27 Companion",
    nav: {
      home: "Home",
      themes: "Themes",
      extras: "Extras",
      guide: "Guide",
      changelog: "Changelog",
      settings: "Settings",
    },
    window: {
      minimise: "Minimise",
      maximise: "Maximise",
      restore: "Restore",
      close: "Close",
      language: "Language",
    },
    stores: {
      steam: "Steam",
      epic: "Epic Games",
      gamePass: "Xbox / Game Pass",
      proton: "Steam Proton",
      lutris: "Lutris / Wine",
      manual: "Custom Folder",
    },
    leagues: commonLeagues,
    common: {
      cancel: "Cancel",
      ok: "OK",
      close: "Close",
      change: "Change",
      notFound: "Not found",
      defaultLabel: "Default",
      loading: "Loading...",
      active: "Active",
      apply: "Apply",
      applying: "Applying...",
      applied: "Applied",
      recheck: "Check Again",
    },
    home: {
      profilesPill: (count) => `${count} Theme Profiles • World Leagues & GTA Skin`,
      checkingEnv: "Checking game folders and installation state...",
      statusChecking: "Checking...",
      statusGameRunning: "FM27 Running (Locked)",
      statusReadyInstalled: "FEA-27 Installed & Active",
      statusNeedsRepair: "Setup Incomplete (Repair Needed)",
      statusReadyToInstall: "Ready to Install",
      headlineInstalled: (ver) => `FEA Skin 27 v${ver} is installed and up to date`,
      headlineNeedsRepair: "Repair required to activate Tactics, Club and Broadcast screens",
      headlineInstall: (ver) => `One-click setup for FEA Skin 27 v${ver}`,
      description: (count) =>
        `${count} World League & GTA Skin palettes, enhanced Save/Load and Processing screens, with automatic vanilla backup.`,
      shortcutToggle: "Create desktop shortcut / launcher",
      gtaAutoIncluded: "GTA Skin Pack Automatically Included",
      ctaRepair: "Repair Setup",
      ctaReinstall: "Reinstall / Update",
      ctaInstall: "Install FEA-27",
      ctaThemes: (count) => `Themes (${count})`,
      ctaExtras: "Extras & Stadiums",
      errorTitle: "Action stopped",
      gameRunningTitle: "Football Manager 27 is currently running",
      gameRunningBody: "Please close FM27 before installing, repairing or restoring to vanilla.",
      sideBySideTitle: "Side-by-Side Skin Notice",
      guardMismatchTitle: "Package Integrity Warning",
      guardMismatchBody: "Package verification failed; installation was blocked to protect your game files.",
      factActiveProfile: "Active Theme",
      factStatus: "Package Check",
      factStatusOk: "Verified",
      factStatusReady: "Ready",
      factStatusError: "Mismatch",
      factThemePack: "Game UI State",
      factThemePackInstalled: "Active",
      factThemePackPending: "Vanilla / Pending",
      factGamePath: "FM27 Path",
    },
    firstRun: {
      title: "Select FM27 Folders",
      subtitleMultiGame: "Multiple Football Manager 27 installations were detected. Choose the one you want to use.",
      subtitlePickGame: "Football Manager 27 could not be detected automatically; please select your game folder.",
      subtitlePickUser: "One last step: select your Football Manager 27 user data folder.",
      gameCardTitle: "FM27 Game Folder",
      useThis: "Use This",
      hintMac: "Select the Football Manager 27.app bundle.",
      hintLinux: "Select the Football Manager 27 folder inside Steam / Proton / Lutris.",
      hintWin: "Select the Content or Football Manager 27 folder containing fm.exe.",
      chooseFolder: "Select Folder",
      userCardTitle: "FM27 User Data Folder",
      userHint: "Select the Sports Interactive / Football Manager 27 folder containing skins, graphics and games.",
    },
    themes: {
      title: (count) => `Club Themes (${count} Profiles)`,
      subtitle: "Applying a club or GTA Skin theme atomically updates game colours, backdrops and live Companion preview.",
      tabAll: (count) => `All (${count})`,
      tabSignature: "Signature",
      tabWorldLeagues: "World Leagues",
      tabGta: (count) => `GTA Skin (${count})`,
      searchPlaceholder: "Search club, league, slug or ID...",
      notInstalledTitle: "FEA-27 is not installed yet",
      notInstalledBody: "Complete the FEA-27 installation on the Home tab first (all GTA Skin packs are installed automatically).",
      notInstalledAction: "Install from Home",
      allWorldLeagues: "All World Leagues",
      clubCount: (count) => `${count} clubs`,
      gtaCollectionTitle: "GTA Skin Collection",
      gtaCollectionSubtitle: (count) => `${count} clubs • Auto-installed`,
      signatureBadge: "SIGNATURE",
      paletteTooltip: "10-colour club palette",
    },
    extras: {
      title: "Setup Repair & Stadium Pack",
      subtitle: "One-click return to clean Vanilla FM27 and verification for the separate ~1.65 GiB Stadium Graphics Pack.",
      statusCardTitle: "Installation Status / Repair (Return to Vanilla)",
      statusCardBodyInstalled:
        "FEA-27 and the automatic GTA Skin collection are active. You can revert your game UI to clean Vanilla at any time from your protected backup.",
      statusCardBodyPending:
        "FEA-27 is currently not active or your game is in Vanilla state. You can install it with one click from the Home tab.",
      statusBadgeInstalled: "FEA-27 Active",
      statusBadgeGameRunning: "FM27 Running",
      statusBadgeNeedsRepair: "Repair Needed",
      statusBadgeVanilla: "Vanilla (Original)",
      repairTitle: "Repair / Return to Vanilla",
      repairBody: "Restores original game UI files from your protected automatic backup to return FM27 to a clean Vanilla state.",
      repairNoBackupHint: "An automatic backup of your original game files is created during the first install.",
      repairButton: "Repair / Return to Vanilla",
      stadiumCardTitle: "FEA-27 Stadium Graphics Pack (~1.65 GiB)",
      stadiumCardBody:
        "Distributed separately to keep the installer lightweight; extract the archive into the graphics folder below and verify here.",
      stadiumBadgeReady: (count) => `Ready (${count} images)`,
      stadiumBadgeCustom: (count) => `Custom (${count} images)`,
      stadiumBadgeNested: "Nested Folder",
      stadiumBadgeMissingConfig: "Missing config.xml",
      stadiumBadgeNotInstalled: "Not Installed",
      stadiumFolderRow: "Target Stadium Folder",
      stadiumConfigReady: (mb) => `config.xml ready (${mb} MB)`,
      stadiumConfigMissing: "config.xml not found",
      stadiumOpenFolder: "Open Stadium Folder",
      stadiumVerifyButton: "Choose & Verify Folder",
      stadiumNestedTitle: "Nested Subfolder Detected",
      stadiumNestedBody: "config.xml was found inside a subfolder; move its contents directly into the FEA-Stadiums root:",
      stadiumMissingConfigTitle: "config.xml Missing",
      stadiumMissingConfigBody: (count) =>
        `Found ${count} images without config.xml. Extract the official FEA-27-Stadiums-User archive for full stadium matching.`,
    },
    guide: {
      title: "Installation & Usage Guide",
      subtitle: "Quick setup steps for Windows, Linux (Steam Proton / Lutris) and macOS.",
      step1Title: "1. Quick Installation",
      step1Line1: "1. Close Football Manager 27 completely (Companion locks actions while the game is open).",
      step1Line2: "2. Click Install FEA-27 on the Home tab: original files are backed up automatically and FEA-27 + GTA Skins are installed.",
      step1Line3: "3. Inside FM27, go to Preferences → Clear Cache → Reload Skin.",
      step2Title: (count) => `2. World Leagues, GTA Skin (${count} Themes) & Stadiums`,
      step2Line1: "Open the Themes tab to pick any World League, Signature or GTA Skin club palette and apply it in one click.",
      step2Line2: "The ~1.65 GiB FEA-27 Stadium Graphics Pack is downloaded separately; extract it to the target path shown in Extras.",
      step3Title: "3. Platform Notes",
      step3Win: "Windows: Isolated backups and logs are stored safely under %LOCALAPPDATA%\\FEA-27 Installer.",
      step3Linux: "Linux: Steam Proton and Lutris prefixes are detected automatically; data lives in ~/.local/share/fea-27-companion.",
      step3Mac: "macOS: User data lives under ~/Library/Application Support/Sports Interactive/Football Manager 27.",
    },
    changelog: {
      title: "Changelog",
      subtitle: "Release history for FEA Skin 27 & FEA-27 Companion.",
      v034Title: "v0.3.4 — France Ligue 1 (2026-27 Top 10 Clubs) & Dark Club Button Theme",
      v034Items: [
        "Added France's Ligue 1 to World Leagues with the 2026-2027 top 10 clubs (PSG, Marseille, Paris FC, Lyon, Monaco, Rennes, Lille, Lorient, Brest and Lens), official crests, cinematic stadium start screens and authentic in-game kit palettes (103 profiles total).",
        "Updated all 103 club and GTA Skin themes to use darker club-toned surfaces for in-game buttons, active filter pills and the Continue button.",
        "Darkened primary/secondary buttons and active tabs across FEA-27 Companion and bundled the Clean White match goal popup stylesheet (23 USS).",
      ],
      v033Title: "v0.3.3 - Save/Load Bottom Bar Fix (Embedded Payload Update)",
      v033Items: [
        "Fixed the selector scope that could hide the Save, Cancel, Delete and Load buttons in the Save/Load modal bottom bar; the bar is always visible now.",
        "Constrained the save list to leave room for the bottom bar; the right preview panel (#LoadGameDetailsFloatingBlock) stays inside the modal and long text is ellipsised.",
        "Rebuilt the Windows setup EXE plus the Linux and macOS packages with the new skin; the embedded save-load-dialog.uss is updated.",
      ],
      v032Title: "v0.3.2 — Multilingual UI (TR/EN/DE/PT/FR), Save/Processing Polish & Simplified Extras",
      v032Items: [
        "Expanded Save/Load Game dialog and fixed row, date and file-size column readability.",
        "Added dynamic club theme colours to the Processing screen and removed the background stadium seam line.",
        "Boosted contrast on the main menu FEA SKIN banner and action chips/buttons.",
        "Added German (DE), Portuguese (PT) and French (FR) translations across the Companion app.",
        "Simplified the Extras tab with a single one-click Repair / Return to Vanilla action.",
      ],
      v031Title: "v0.3.1 — World Leagues, Official Crests & Automatic GTA Skin",
      v031Items: [
        "Added official club/league crests and audited club palettes for Trendyol 1. Lig (20), EFL Championship (13) and SC Internacional.",
        "Renamed Leagues to World Leagues alongside mandatory automatic installation for all 11 GTA Skins (93 profiles).",
      ],
      v030Title: "v0.3.0 — Cross-Platform FEA-27 Companion",
      v030Items: [
        "Launched the cross-platform Companion app with live theme preview for Windows, Linux and macOS.",
      ],
      v010Title: "v0.1.0 – v0.2.0 — Initial FEA-27 Core",
      v010Items: [
        "Delivered FEA TV, Trophy Museum, Tactics faces/pitch switcher and ~1.65 GiB Stadium Pack support.",
      ],
    },
    settings: {
      title: "Settings & Uninstall",
      foldersCard: "FM27 Folders",
      gameFolder: "Game Folder",
      openGameFolder: "Open Game Folder",
      userFolder: "User Data Folder",
      openUserFolder: "Open User Folder",
      recoveryCard: "Backups & Uninstall",
      backupFolder: "Automatic Backup Folder",
      openBackupFolder: "Open Backup Folder",
      repairActionTitle: "Repair / Return to Vanilla",
      repairActionBody: "Restores original game UI files from your protected backup while keeping your downloaded themes intact.",
      repairActionButton: "Return to Vanilla",
      uninstallTitle: "Uninstall FEA-27 Completely",
      uninstallBody: "Restores original game files and removes skins/fea-27. Your FEA-Stadiums pack is never deleted.",
      uninstallButton: "Uninstall",
      appCard: "Language, Launcher & Logs",
      languageTitle: "Interface Language",
      languageBody: "Choose your preferred language for FEA-27 Companion.",
      shortcutTitle: "Desktop Shortcut / Launcher",
      shortcutBodyExists: "Desktop shortcut is present.",
      shortcutBodyCreate: "Creates a desktop shortcut for quick access.",
      shortcutRecreate: "Recreate",
      shortcutCreate: "Create Shortcut",
      logsTitle: "Installation Logs",
      openLogsButton: "Open Logs",
    },
    update: {
      bannerTitle: (version) => `New version available: v${version}`,
      download: "Download",
      downloading: "Downloading…",
      releasePage: "Release Page",
      notNow: "Not Now",
      progress: (percent) => `Downloading: ${percent}%`,
      downloadedTitle: "Download complete",
      savedTo: (path) => `Saved file: ${path}`,
      sha256Match: "SHA-256 MATCH",
      sha256Mismatch: "SHA-256 mismatch",
      closeGameWarning: "Close FM27 before installing.",
      rateLimited: "GitHub rate limit reached. Try again later or open the Release Page.",
      networkError: "Could not reach the release server. Check your connection and try again.",
      upToDate: (version) => `The app is up to date (v${version}).`,
      checking: "Checking for updates…",
      checkAgain: "Check for Updates",
      settingsCardTitle: "Updates & About",
      settingsCardBody: (current) => `Current version: v${current}. If a newer version exists you can download it here; downloads only start when you click.`,
      latestVersion: (version) => `Latest version: v${version}`,
      downloadError: "Download failed:",
      currentVersion: (version) => `Current version: v${version}`,
    },
    progress: {
      cancelling: "Cancelling...",
      preparing: "Preparing...",
      hideDetails: "Hide Details",
      showDetails: "Activity Log",
      almostDone: "Almost finished...",
      noLogsYet: "No entries yet.",
    },
    dialogs: {
      installingTask: "Installing FEA-27",
      installedTitle: (ver) => `FEA-27 v${ver} Installed`,
      installedStatusLabel: "Status:",
      installedStatusOk: "Complete (Automatic backup & GTA Skin included)",
      installedShortcut: (path) => `Shortcut: ${path}`,
      installedReloadHint: "In FM27, open Preferences → Clear Cache → Reload Skin.",
      pickGameFolder: "Select FM27 Game Folder",
      pickUserFolder: "Select FM27 User Data Folder",
      pickStadiumFolder: "Select FEA-Stadiums Folder",
      invalidFolderTitle: "Invalid Folder",
      repairTask: "Restoring Original Vanilla Files",
      repairConfirmTitle: "Repair / Return to Vanilla?",
      repairConfirmBody: "Your FM27 UI files will be restored to clean Vanilla from the protected backup.",
      repairConfirmButton: "Return to Vanilla",
      repairDoneTitle: "Vanilla Restore Complete",
      repairDoneBody: (count) => `${count} original game files were restored to Vanilla successfully.`,
      uninstallTask: "Uninstalling FEA-27",
      uninstallConfirmTitle: "Uninstall FEA-27?",
      uninstallConfirmBody: "FM27 returns to clean Vanilla and skins/fea-27 is removed. Your Stadiums pack is preserved.",
      uninstallConfirmButton: "Uninstall",
      uninstallDoneTitle: "Uninstall Complete",
      uninstallDoneBody: "FEA-27 was removed and original game files were restored (FEA-Stadiums preserved).",
      shortcutDoneTitle: "Shortcut Created",
    },
  },

  de: {
    appName: "FEA-27 Companion",
    nav: {
      home: "Startseite",
      themes: "Themen",
      extras: "Extras",
      guide: "Anleitung",
      changelog: "Änderungen",
      settings: "Einstellungen",
    },
    window: {
      minimise: "Minimieren",
      maximise: "Maximieren",
      restore: "Wiederherstellen",
      close: "Schließen",
      language: "Sprache",
    },
    stores: {
      steam: "Steam",
      epic: "Epic Games",
      gamePass: "Xbox / Game Pass",
      proton: "Steam Proton",
      lutris: "Lutris / Wine",
      manual: "Eigener Ordner",
    },
    leagues: commonLeagues,
    common: {
      cancel: "Abbrechen",
      ok: "OK",
      close: "Schließen",
      change: "Ändern",
      notFound: "Nicht gefunden",
      defaultLabel: "Standard",
      loading: "Wird geladen...",
      active: "Aktiv",
      apply: "Anwenden",
      applying: "Wird angewendet...",
      applied: "Aktiviert",
      recheck: "Erneut prüfen",
    },
    home: {
      profilesPill: (count) => `${count} Themenprofile • Weltligen & GTA Skin`,
      checkingEnv: "Spielordner und Installationsstatus werden geprüft...",
      statusChecking: "Wird geprüft...",
      statusGameRunning: "FM27 läuft (Gesperrt)",
      statusReadyInstalled: "FEA-27 installiert & aktiv",
      statusNeedsRepair: "Einrichtung unvollständig (Reparatur nötig)",
      statusReadyToInstall: "Bereit zur Installation",
      headlineInstalled: (ver) => `FEA Skin 27 v${ver} ist installiert und aktuell`,
      headlineNeedsRepair: "Reparatur erforderlich, um Taktik-, Vereins- und TV-Ansichten zu aktivieren",
      headlineInstall: (ver) => `Ein-Klick-Installation für FEA Skin 27 v${ver}`,
      description: (count) =>
        `${count} Weltligen- & GTA-Skin-Farbpaletten, optimierte Laden/Speichern- und Fortschrittsansichten mit automatischem Vanilla-Backup.`,
      shortcutToggle: "Desktop-Verknüpfung / Starter erstellen",
      gtaAutoIncluded: "GTA-Skin-Paket automatisch enthalten",
      ctaRepair: "Installation reparieren",
      ctaReinstall: "Neu installieren / Aktualisieren",
      ctaInstall: "FEA-27 installieren",
      ctaThemes: (count) => `Themen (${count})`,
      ctaExtras: "Extras & Stadien",
      errorTitle: "Vorgang gestoppt",
      gameRunningTitle: "Football Manager 27 ist derzeit geöffnet",
      gameRunningBody: "Bitte schließen Sie FM27 vor der Installation, Reparatur oder Vanilla-Wiederherstellung.",
      sideBySideTitle: "Hinweis zu parallelen Skins",
      guardMismatchTitle: "Paketprüfung fehlgeschlagen",
      guardMismatchBody: "Die Sicherheitsprüfung des Pakets ist fehlgeschlagen; der Vorgang wurde zum Schutz Ihrer Spieldateien gestoppt.",
      factActiveProfile: "Aktives Thema",
      factStatus: "Paketprüfung",
      factStatusOk: "Geprüft",
      factStatusReady: "Bereit",
      factStatusError: "Fehler",
      factThemePack: "Spieloberfläche",
      factThemePackInstalled: "Aktiv",
      factThemePackPending: "Vanilla / Ausstehend",
      factGamePath: "FM27-Pfad",
    },
    firstRun: {
      title: "FM27-Ordner auswählen",
      subtitleMultiGame: "Es wurden mehrere Football Manager 27-Installationen gefunden. Wählen Sie die gewünschte aus.",
      subtitlePickGame: "Football Manager 27 wurde nicht automatisch gefunden; bitte wählen Sie den Spielordner manuell aus.",
      subtitlePickUser: "Letzter Schritt: Wählen Sie den Benutzerdaten-Ordner von Football Manager 27.",
      gameCardTitle: "FM27-Spielordner",
      useThis: "Diesen verwenden",
      hintMac: "Wählen Sie das Paket Football Manager 27.app aus.",
      hintLinux: "Wählen Sie den Ordner Football Manager 27 unter Steam / Proton / Lutris.",
      hintWin: "Wählen Sie den Ordner Content oder Football Manager 27 mit der Datei fm.exe.",
      chooseFolder: "Ordner wählen",
      userCardTitle: "FM27-Benutzerordner",
      userHint: "Wählen Sie den Ordner Sports Interactive / Football Manager 27 mit skins, graphics und games.",
    },
    themes: {
      title: (count) => `Vereinsthemen (${count} Profile)`,
      subtitle: "Das gewählte Vereins- oder GTA-Skin-Thema aktualisiert Spielfarben und Hintergründe sofort.",
      tabAll: (count) => `Alle (${count})`,
      tabSignature: "Signatur",
      tabWorldLeagues: "Weltligen",
      tabGta: (count) => `GTA Skin (${count})`,
      searchPlaceholder: "Verein, Liga, Slug oder ID suchen...",
      notInstalledTitle: "FEA-27 ist noch nicht installiert",
      notInstalledBody: "Führen Sie zuerst auf der Startseite die FEA-27-Installation aus (alle GTA-Skins werden automatisch mitinstalliert).",
      notInstalledAction: "Zur Startseite",
      allWorldLeagues: "Alle Weltligen",
      clubCount: (count) => `${count} Vereine`,
      gtaCollectionTitle: "GTA-Skin-Kollektion",
      gtaCollectionSubtitle: (count) => `${count} Vereine • Automatisch installiert`,
      signatureBadge: "SIGNATUR",
      paletteTooltip: "10-Farben-Vereinspalette",
    },
    extras: {
      title: "Reparatur & Stadion-Paket",
      subtitle: "Ein-Klick-Rückkehr zum originalen Vanilla-Spiel sowie Prüfung des separaten ~1,65 GiB Stadion-Grafikpakets.",
      statusCardTitle: "Installationsstatus / Reparieren (Zurück zu Vanilla)",
      statusCardBodyInstalled:
        "FEA-27 und die GTA-Skin-Kollektion sind aktiv. Sie können das Spiel jederzeit per Klick aus dem geschützten Backup auf den Originalzustand (Vanilla) zurücksetzen.",
      statusCardBodyPending:
        "FEA-27 ist derzeit nicht aktiv oder das Spiel befindet sich im Vanilla-Zustand. Installation jederzeit über die Startseite möglich.",
      statusBadgeInstalled: "FEA-27 Aktiv",
      statusBadgeGameRunning: "FM27 Läuft",
      statusBadgeNeedsRepair: "Reparatur nötig",
      statusBadgeVanilla: "Vanilla (Original)",
      repairTitle: "Reparieren / Zurück zu Vanilla",
      repairBody: "Stellt die originalen Spieloberflächen-Dateien aus der geschützten Sicherung wieder her.",
      repairNoBackupHint: "Bei der ersten Installation wird automatisch eine Originalsicherung angelegt.",
      repairButton: "Reparieren / Zurück zu Vanilla",
      stadiumCardTitle: "FEA-27 Stadion-Grafikpaket (~1,65 GiB)",
      stadiumCardBody:
        "Wird separat bereitgestellt, um das Installationsprogramm schlank zu halten; entpacken Sie das Archiv in den unten stehenden Ordner.",
      stadiumBadgeReady: (count) => `Bereit (${count} Bilder)`,
      stadiumBadgeCustom: (count) => `Benutzerdefiniert (${count} Bilder)`,
      stadiumBadgeNested: "Verschachtelter Ordner",
      stadiumBadgeMissingConfig: "config.xml fehlt",
      stadiumBadgeNotInstalled: "Nicht installiert",
      stadiumFolderRow: "Zielordner für Stadien",
      stadiumConfigReady: (mb) => `config.xml bereit (${mb} MB)`,
      stadiumConfigMissing: "config.xml nicht gefunden",
      stadiumOpenFolder: "Stadionordner öffnen",
      stadiumVerifyButton: "Ordner wählen & prüfen",
      stadiumNestedTitle: "Unterordner erkannt",
      stadiumNestedBody: "config.xml liegt in einem Unterordner; verschieben Sie den Inhalt direkt in das Stammverzeichnis FEA-Stadiums:",
      stadiumMissingConfigTitle: "config.xml fehlt",
      stadiumMissingConfigBody: (count) =>
        `${count} Bilder gefunden, aber keine config.xml. Bitte verwenden Sie das offizielle FEA-27-Stadiums-User-Archiv.`,
    },
    guide: {
      title: "Installations- & Benutzerhandbuch",
      subtitle: "Schnellstart für Windows, Linux (Steam Proton / Lutris) und macOS.",
      step1Title: "1. Schnelle Einrichtung",
      step1Line1: "1. Beenden Sie Football Manager 27 vollständig (während das Spiel läuft, sind Änderungen gesperrt).",
      step1Line2: "2. Klicken Sie auf der Startseite auf FEA-27 installieren: Originaldateien werden automatisch gesichert und FEA-27 inkl. GTA Skins eingerichtet.",
      step1Line3: "3. Wählen Sie im Spiel Einstellungen → Cache leeren → Skin neu laden.",
      step2Title: (count) => `2. Weltligen, GTA Skin (${count} Themen) & Stadien`,
      step2Line1: "Wählen Sie im Reiter Themen ein beliebiges Weltligen-, Signatur- oder GTA-Skin-Profil aus und aktivieren Sie es mit einem Klick.",
      step2Line2: "Das ~1,65 GiB große Stadion-Grafikpaket wird separat heruntergeladen und im Reiter Extras überprüft.",
      step3Title: "3. Plattform-Hinweise",
      step3Win: "Windows: Sicherungen und Protokolle liegen isoliert unter %LOCALAPPDATA%\\FEA-27 Installer.",
      step3Linux: "Linux: Steam-Proton- und Lutris-Pfade werden automatisch erkannt (~/.local/share/fea-27-companion).",
      step3Mac: "macOS: Benutzerdaten liegen unter ~/Library/Application Support/Sports Interactive/Football Manager 27.",
    },
    changelog: {
      title: "Änderungsprotokoll",
      subtitle: "Versionsverlauf für FEA Skin 27 & FEA-27 Companion.",
      v034Title: "v0.3.4 — Frankreich Ligue 1 (Top-10-Vereine 2026/27) & Dunkles Button-Design",
      v034Items: [
        "Ligue 1 (Frankreich) zu den Weltligen hinzugefügt: aktuelle Top-10-Vereine 2026/27 (PSG, Marseille, Paris FC, Lyon, Monaco, Rennes, Lille, Lorient, Brest und Lens) inklusive offizieller Wappen, Stadion-Startbildschirme und originaler Trikot-Farbpaletten (insgesamt 103 Profile).",
        "Alle 103 Vereins- und GTA-Skin-Profile nutzen nun dunklere, augenschonende Vereinstöne für Schaltflächen, aktive Filter und den Weiter-Button.",
        "Dunklere Schaltflächen im gesamten FEA-27 Companion sowie aktualisiertes Payload (23 USS inkl. Clean-White-Tor-Popup).",
      ],
      v033Title: "v0.3.3 - Korrektur der Speichern/Laden-Fußleiste (Aktualisiertes eingebettetes Payload)",
      v033Items: [
        "Der Selektorkontext, der die Schaltflächen Speichern, Abbrechen, Löschen und Laden in der unteren Leiste des Speichern/Laden-Dialogs ausblenden konnte, wurde korrigiert; die Leiste ist jetzt immer sichtbar.",
        "Die Spielstandliste lässt Platz für die untere Leiste; das rechte Vorschaufeld (#LoadGameDetailsFloatingBlock) bleibt im Modal und lange Texte werden mit Auslassungspunkten gekürzt.",
        "Windows-Setup-EXE sowie Linux- und macOS-Pakete mit dem neuen Skin neu gebaut; die eingebettete save-load-dialog.uss wurde aktualisiert.",
      ],
      v032Title: "v0.3.2 — Mehrsprachigkeit (TR/EN/DE/PT/FR), Laden/Fortschritt-Feinschliff & Vereinfachte Extras",
      v032Items: [
        "Spielstand-Laden/Speichern-Fenster verbreitert; Zeilen-, Datums- und Größenlesbarkeit korrigiert.",
        "Dynamische Vereinsfarben im Fortschrittsbildschirm sowie nahtloser Stadionhintergrund ohne schwarze Kante.",
        "Kontrast des FEA SKIN Hauptmenü-Banners und kleiner Aktions-Chips verbessert.",
        "Vollständige Übersetzungen für Deutsch (DE), Portugiesisch (PT) und Französisch (FR) ergänzt.",
        "Reiter Extras vereinfacht und auf eine klare Aktion Reparieren / Zurück zu Vanilla gebündelt.",
      ],
      v031Title: "v0.3.1 — Weltligen, Offizielle Wappen & Automatische GTA Skins",
      v031Items: [
        "Offizielle Wappen und Vereinsfarben für Trendyol 1. Lig (20), EFL Championship (13) und SC Internacional hinzugefügt.",
        "Weltligen-Filter sowie automatische Installation aller 11 GTA Skins integriert (93 Profile).",
      ],
      v030Title: "v0.3.0 — Plattformübergreifender FEA-27 Companion",
      v030Items: [
        "Neuer Companion für Windows, Linux und macOS mit Live-Farbvorschau.",
      ],
      v010Title: "v0.1.0 – v0.2.0 — Erstes FEA-27 Grundsystem",
      v010Items: [
        "FEA TV, Pokalmuseum, Taktik-Gesichter/Rasenwechsel und ~1,65 GiB Stadionpaket.",
      ],
    },
    settings: {
      title: "Einstellungen & Deinstallation",
      foldersCard: "FM27-Ordner",
      gameFolder: "Spielordner",
      openGameFolder: "Spielordner öffnen",
      userFolder: "Benutzerdaten-Ordner",
      openUserFolder: "Benutzerordner öffnen",
      recoveryCard: "Sicherungen & Deinstallation",
      backupFolder: "Automatischer Sicherungsordner",
      openBackupFolder: "Sicherungsordner öffnen",
      repairActionTitle: "Reparieren / Zurück zu Vanilla",
      repairActionBody: "Stellt die originale Spieloberfläche aus dem Backup wieder her, ohne heruntergeladene Themen zu löschen.",
      repairActionButton: "Zurück zu Vanilla",
      uninstallTitle: "FEA-27 vollständig entfernen",
      uninstallBody: "Stellt die Originaldateien wieder her und entfernt skins/fea-27. Ihr Stadionpaket bleibt erhalten.",
      uninstallButton: "Deinstallieren",
      appCard: "Sprache, Starter & Protokolle",
      languageTitle: "Oberflächensprache",
      languageBody: "Wählen Sie die Sprache für FEA-27 Companion.",
      shortcutTitle: "Desktop-Verknüpfung / Starter",
      shortcutBodyExists: "Desktop-Verknüpfung ist vorhanden.",
      shortcutBodyCreate: "Erstellt eine Verknüpfung auf dem Desktop.",
      shortcutRecreate: "Neu erstellen",
      shortcutCreate: "Verknüpfung erstellen",
      logsTitle: "Installationsprotokolle",
      openLogsButton: "Protokolle öffnen",
    },
    update: {
      bannerTitle: (version) => `Neue Version verfügbar: v${version}`,
      download: "Herunterladen",
      downloading: "Wird heruntergeladen…",
      releasePage: "Release-Seite",
      notNow: "Jetzt nicht",
      progress: (percent) => `Wird heruntergeladen: ${percent}%`,
      downloadedTitle: "Download abgeschlossen",
      savedTo: (path) => `Gespeicherte Datei: ${path}`,
      sha256Match: "SHA-256 MATCH",
      sha256Mismatch: "SHA-256 stimmt nicht überein",
      closeGameWarning: "Schließen Sie FM27 vor der Installation.",
      rateLimited: "GitHub-Rate-Limit erreicht. Versuchen Sie es später erneut oder öffnen Sie die Release-Seite.",
      networkError: "Der Version-Server ist nicht erreichbar. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.",
      upToDate: (version) => `Die App ist aktuell (v${version}).`,
      checking: "Version wird geprüft…",
      checkAgain: "Nach Updates suchen",
      settingsCardTitle: "Updates & Über",
      settingsCardBody: (current) => `Aktuelle Version: v${current}. Falls eine neuere Version vorliegt, können Sie sie hier herunterladen; der Download startet nur per Klick.`,
      latestVersion: (version) => `Neueste Version: v${version}`,
      downloadError: "Download fehlgeschlagen:",
      currentVersion: (version) => `Aktuelle Version: v${version}`,
    },
    progress: {
      cancelling: "Wird abgebrochen...",
      preparing: "Wird vorbereitet...",
      hideDetails: "Details ausblenden",
      showDetails: "Aktivitätsprotokoll",
      almostDone: "Fast fertig...",
      noLogsYet: "Noch keine Einträge.",
    },
    dialogs: {
      installingTask: "FEA-27 wird installiert",
      installedTitle: (ver) => `FEA-27 v${ver} installiert`,
      installedStatusLabel: "Status:",
      installedStatusOk: "Abgeschlossen (inkl. automatischem Backup & GTA Skin)",
      installedShortcut: (path) => `Verknüpfung: ${path}`,
      installedReloadHint: "Wählen Sie in FM27 Einstellungen → Cache leeren → Skin neu laden.",
      pickGameFolder: "FM27-Spielordner auswählen",
      pickUserFolder: "FM27-Benutzerordner auswählen",
      pickStadiumFolder: "FEA-Stadiums-Ordner auswählen",
      invalidFolderTitle: "Ungültiger Ordner",
      repairTask: "Originale Vanilla-Dateien werden wiederhergestellt",
      repairConfirmTitle: "Reparieren / Zurück zu Vanilla?",
      repairConfirmBody: "Ihre FM27-Oberflächendateien werden aus der geschützten Originalsicherung auf Vanilla zurückgesetzt.",
      repairConfirmButton: "Zurück zu Vanilla",
      repairDoneTitle: "Vanilla-Wiederherstellung abgeschlossen",
      repairDoneBody: (count) => `${count} originale Spielpakete wurden erfolgreich wiederhergestellt.`,
      uninstallTask: "FEA-27 wird entfernt",
      uninstallConfirmTitle: "FEA-27 deinstallieren?",
      uninstallConfirmBody: "FM27 kehrt zu Vanilla zurück und skins/fea-27 wird gelöscht. Das Stadionpaket bleibt unangetastet.",
      uninstallConfirmButton: "Deinstallieren",
      uninstallDoneTitle: "Deinstallation abgeschlossen",
      uninstallDoneBody: "FEA-27 wurde entfernt und die Originaldateien wiederhergestellt (FEA-Stadiums behalten).",
      shortcutDoneTitle: "Verknüpfung erstellt",
    },
  },

  pt: {
    appName: "FEA-27 Companion",
    nav: {
      home: "Início",
      themes: "Temas",
      extras: "Extras",
      guide: "Guia",
      changelog: "Novidades",
      settings: "Definições",
    },
    window: {
      minimise: "Minimizar",
      maximise: "Maximizar",
      restore: "Restaurar",
      close: "Fechar",
      language: "Idioma",
    },
    stores: {
      steam: "Steam",
      epic: "Epic Games",
      gamePass: "Xbox / Game Pass",
      proton: "Steam Proton",
      lutris: "Lutris / Wine",
      manual: "Pasta Personalizada",
    },
    leagues: commonLeagues,
    common: {
      cancel: "Cancelar",
      ok: "OK",
      close: "Fechar",
      change: "Alterar",
      notFound: "Não encontrado",
      defaultLabel: "Padrão",
      loading: "A carregar...",
      active: "Ativo",
      apply: "Aplicar",
      applying: "A aplicar...",
      applied: "Aplicado",
      recheck: "Verificar novamente",
    },
    home: {
      profilesPill: (count) => `${count} Perfis de Tema • Ligas Mundiais & GTA Skin`,
      checkingEnv: "A verificar pastas do jogo e estado da instalação...",
      statusChecking: "A verificar...",
      statusGameRunning: "FM27 Aberto (Bloqueado)",
      statusReadyInstalled: "FEA-27 Instalado e Ativo",
      statusNeedsRepair: "Instalação Incompleta (Reparação Necessária)",
      statusReadyToInstall: "Pronto a Instalar",
      headlineInstalled: (ver) => `FEA Skin 27 v${ver} instalado e atualizado`,
      headlineNeedsRepair: "Reparação necessária para ativar os ecrãs de Táticas, Clube e TV",
      headlineInstall: (ver) => `Instalação num clique para FEA Skin 27 v${ver}`,
      description: (count) =>
        `${count} paletas de Ligas Mundiais e GTA Skin, ecrãs Carregar Jogo e A Avançar otimizados, com cópia de segurança automática.`,
      shortcutToggle: "Criar atalho na área de trabalho",
      gtaAutoIncluded: "Pacote GTA Skin Incluído Automaticamente",
      ctaRepair: "Reparar Instalação",
      ctaReinstall: "Reinstalar / Atualizar",
      ctaInstall: "Instalar FEA-27",
      ctaThemes: (count) => `Temas (${count})`,
      ctaExtras: "Extras & Estádios",
      errorTitle: "Operação interrompida",
      gameRunningTitle: "Football Manager 27 está aberto",
      gameRunningBody: "Feche o FM27 antes de instalar, reparar ou voltar ao modo Vanilla.",
      sideBySideTitle: "Aviso de Skins Paralelas",
      guardMismatchTitle: "Aviso de Integridade do Pacote",
      guardMismatchBody: "A verificação de segurança falhou; a instalação foi bloqueada para proteger o seu jogo.",
      factActiveProfile: "Tema Ativo",
      factStatus: "Verificação",
      factStatusOk: "Verificado",
      factStatusReady: "Pronto",
      factStatusError: "Erro",
      factThemePack: "Interface do Jogo",
      factThemePackInstalled: "Ativa",
      factThemePackPending: "Vanilla / Pendente",
      factGamePath: "Caminho do FM27",
    },
    firstRun: {
      title: "Selecionar Pastas do FM27",
      subtitleMultiGame: "Foram encontradas várias instalações do Football Manager 27. Escolha qual pretende utilizar.",
      subtitlePickGame: "Não foi possível localizar o Football Manager 27 automaticamente; selecione a pasta do jogo.",
      subtitlePickUser: "Último passo: selecione a pasta de dados de utilizador do Football Manager 27.",
      gameCardTitle: "Pasta do Jogo FM27",
      useThis: "Usar Esta",
      hintMac: "Selecione a aplicação Football Manager 27.app.",
      hintLinux: "Selecione a pasta Football Manager 27 dentro do Steam / Proton / Lutris.",
      hintWin: "Selecione a pasta Content ou Football Manager 27 que contém fm.exe.",
      chooseFolder: "Escolher Pasta",
      userCardTitle: "Pasta de Dados do Utilizador FM27",
      userHint: "Selecione a pasta Sports Interactive / Football Manager 27 com skins, graphics e games.",
    },
    themes: {
      title: (count) => `Temas de Clubes (${count} Perfis)`,
      subtitle: "O clube ou GTA Skin escolhido atualiza de imediato as cores, fundos e pré-visualização do Companion.",
      tabAll: (count) => `Todos (${count})`,
      tabSignature: "Assinatura",
      tabWorldLeagues: "Ligas Mundiais",
      tabGta: (count) => `GTA Skin (${count})`,
      searchPlaceholder: "Pesquisar clube, liga, slug ou ID...",
      notInstalledTitle: "FEA-27 ainda não está instalado",
      notInstalledBody: "Conclua primeiro a instalação do FEA-27 no separador Início (todos os pacotes GTA Skin são instalados automaticamente).",
      notInstalledAction: "Instalar no Início",
      allWorldLeagues: "Todas as Ligas Mundiais",
      clubCount: (count) => `${count} clubes`,
      gtaCollectionTitle: "Coleção GTA Skin",
      gtaCollectionSubtitle: (count) => `${count} clubes • Instalado automaticamente`,
      signatureBadge: "ASSINATURA",
      paletteTooltip: "Paleta do clube de 10 cores",
    },
    extras: {
      title: "Reparação & Pacote de Estádios",
      subtitle: "Regresso num clique ao visual original (Vanilla) e validação do pacote gráfico separado de ~1,65 GiB.",
      statusCardTitle: "Estado da Instalação / Reparar (Voltar ao Vanilla)",
      statusCardBodyInstalled:
        "O FEA-27 e a coleção GTA Skin estão ativos. Pode restaurar a qualquer momento os ficheiros originais (Vanilla) a partir da cópia de segurança protegida.",
      statusCardBodyPending:
        "O FEA-27 não está ativo ou o jogo encontra-se em modo Vanilla. Instale com um clique a partir do separador Início.",
      statusBadgeInstalled: "FEA-27 Ativo",
      statusBadgeGameRunning: "FM27 Aberto",
      statusBadgeNeedsRepair: "Requer Reparação",
      statusBadgeVanilla: "Vanilla (Original)",
      repairTitle: "Reparar / Voltar ao Vanilla",
      repairBody: "Restaura os ficheiros originais da interface do FM27 a partir da cópia de segurança automática protegida.",
      repairNoBackupHint: "A cópia de segurança original é criada automaticamente durante a primeira instalação.",
      repairButton: "Reparar / Voltar ao Vanilla",
      stadiumCardTitle: "Pacote Gráfico de Estádios FEA-27 (~1,65 GiB)",
      stadiumCardBody:
        "Distribuído em separado para manter o instalador leve; extraia o arquivo na pasta gráfica abaixo e valide aqui.",
      stadiumBadgeReady: (count) => `Pronto (${count} imagens)`,
      stadiumBadgeCustom: (count) => `Personalizado (${count} imagens)`,
      stadiumBadgeNested: "Subpasta Detetada",
      stadiumBadgeMissingConfig: "config.xml em Falta",
      stadiumBadgeNotInstalled: "Não Instalado",
      stadiumFolderRow: "Pasta de Destino dos Estádios",
      stadiumConfigReady: (mb) => `config.xml pronto (${mb} MB)`,
      stadiumConfigMissing: "config.xml não encontrado",
      stadiumOpenFolder: "Abrir Pasta de Estádios",
      stadiumVerifyButton: "Escolher & Validar Pasta",
      stadiumNestedTitle: "Subpasta Interna Detetada",
      stadiumNestedBody: "O ficheiro config.xml está numa subpasta; mova o conteúdo diretamente para a raiz de FEA-Stadiums:",
      stadiumMissingConfigTitle: "config.xml em Falta",
      stadiumMissingConfigBody: (count) =>
        `Foram encontradas ${count} imagens sem config.xml. Extraia o arquivo oficial FEA-27-Stadiums-User.`,
    },
    guide: {
      title: "Guia de Instalação e Utilização",
      subtitle: "Passos rápidos para Windows, Linux (Steam Proton / Lutris) e macOS.",
      step1Title: "1. Instalação Rápida",
      step1Line1: "1. Feche completamente o Football Manager 27 (o Companion bloqueia alterações com o jogo aberto).",
      step1Line2: "2. Clique em Instalar FEA-27 no Início: o backup original é criado automaticamente e o FEA-27 + GTA Skins são instalados.",
      step1Line3: "3. No FM27, aceda a Preferências → Limpar Cache → Recarregar Skin.",
      step2Title: (count) => `2. Ligas Mundiais, GTA Skin (${count} Temas) & Estádios`,
      step2Line1: "No separador Temas escolha qualquer clube das Ligas Mundiais (incluindo Brasileirão e Primeira Liga), Assinatura ou GTA Skin.",
      step2Line2: "O pacote de ~1,65 GiB FEA-27 Stadiums é transferido em separado; extraia-o na pasta indicada em Extras.",
      step3Title: "3. Notas por Plataforma",
      step3Win: "Windows: Cópias de segurança e registos ficam isolados em %LOCALAPPDATA%\\FEA-27 Installer.",
      step3Linux: "Linux: Prefixos Steam Proton e Lutris são detetados automaticamente (~/.local/share/fea-27-companion).",
      step3Mac: "macOS: Dados do utilizador em ~/Library/Application Support/Sports Interactive/Football Manager 27.",
    },
    changelog: {
      title: "Registo de Alterações",
      subtitle: "Histórico de versões do FEA Skin 27 & FEA-27 Companion.",
      v034Title: "v0.3.4 — Ligue 1 de França (Top 10 2026-27) & Botões Escuros",
      v034Items: [
        "Adicionada a Ligue 1 às Ligas Mundiais com os 10 primeiros clubes da época 2026-2027 (PSG, Marseille, Paris FC, Lyon, Monaco, Rennes, Lille, Lorient, Brest e Lens), emblemas oficiais, ecrãs iniciais de estádio e paletas reais do jogo (103 perfis no total).",
        "Todos os 103 temas de clubes e GTA Skin passam a usar tons escuros do clube nos botões, filtros ativos e botão Continuar.",
        "Botões e separadores mais escuros na interface do FEA-27 Companion e payload atualizado (23 USS).",
      ],
      v033Title: "v0.3.3 - Correção da Barra Inferior de Carregar/Guardar (Payload Incorporado Atualizado)",
      v033Items: [
        "Corrigida a regra de escopo que podia ocultar os botões Guardar, Cancelar, Eliminar e Carregar na barra inferior do diálogo Carregar/Guardar; a barra está agora sempre visível.",
        "A lista de jogos guardados foi limitada para deixar espaço à barra inferior; o painel de pré-visualização à direita (#LoadGameDetailsFloatingBlock) permanece dentro do modal e textos longos são truncados com reticências.",
        "Recompilados o instalador Windows EXE e os pacotes Linux e macOS com o novo skin; o save-load-dialog.uss incorporado foi atualizado.",
      ],
      v032Title: "v0.3.2 — Idiomas (TR/EN/DE/PT/FR), Melhorias em Carregar/Avançar e Extras Simplificado",
      v032Items: [
        "Janela de Carregar/Guardar Jogo alargada com leitura nítida de nomes, datas e tamanhos.",
        "Cores dinâmicas do clube no ecrã A Avançar e limpeza da linha/costura escura no estádio de fundo.",
        "Maior contraste no banner FEA SKIN do menu principal e nos botões/chips de ação.",
        "Traduções completas em Alemão (DE), Português (PT) e Francês (FR).",
        "Separador Extras simplificado com um único botão Reparar / Voltar ao Vanilla.",
      ],
      v031Title: "v0.3.1 — Ligas Mundiais, Emblemas Oficiais & GTA Skin Automático",
      v031Items: [
        "Adicionados Sport Club Internacional, Trendyol 1. Lig (20) e EFL Championship (13) com emblemas e cores oficiais.",
        "Ligas Mundiais + instalação automática obrigatória dos 11 pacotes GTA Skin (93 perfis).",
      ],
      v030Title: "v0.3.0 — FEA-27 Companion Multiplataforma",
      v030Items: [
        "Nova aplicação Companion para Windows, Linux e macOS com pré-visualização de cores em tempo real.",
      ],
      v010Title: "v0.1.0 – v0.2.0 — Núcleo Inicial FEA-27",
      v010Items: [
        "FEA TV, Museu de Troféus, faces/relvado nas Táticas e suporte ao pacote de Estádios de ~1,65 GiB.",
      ],
    },
    settings: {
      title: "Definições & Desinstalação",
      foldersCard: "Pastas do FM27",
      gameFolder: "Pasta do Jogo",
      openGameFolder: "Abrir Pasta do Jogo",
      userFolder: "Pasta de Dados do Utilizador",
      openUserFolder: "Abrir Pasta do Utilizador",
      recoveryCard: "Cópias de Segurança & Desinstalação",
      backupFolder: "Pasta de Cópia de Segurança",
      openBackupFolder: "Abrir Pasta de Backup",
      repairActionTitle: "Reparar / Voltar ao Vanilla",
      repairActionBody: "Restaura a interface original do jogo a partir da cópia de segurança sem apagar os temas.",
      repairActionButton: "Voltar ao Vanilla",
      uninstallTitle: "Desinstalar FEA-27 Completamente",
      uninstallBody: "Restaura os ficheiros originais do jogo e remove skins/fea-27. O pacote de estádios é mantido.",
      uninstallButton: "Desinstalar",
      appCard: "Idioma, Atalho & Registos",
      languageTitle: "Idioma da Interface",
      languageBody: "Escolha o idioma do FEA-27 Companion.",
      shortcutTitle: "Atalho na Área de Trabalho",
      shortcutBodyExists: "O atalho na área de trabalho já existe.",
      shortcutBodyCreate: "Cria um atalho rápido na área de trabalho.",
      shortcutRecreate: "Recriar",
      shortcutCreate: "Criar Atalho",
      logsTitle: "Registos de Instalação",
      openLogsButton: "Abrir Registos",
    },
    update: {
      bannerTitle: (version) => `Nova versão disponível: v${version}`,
      download: "Transferir",
      downloading: "A transferir…",
      releasePage: "Página da Versão",
      notNow: "Agora Não",
      progress: (percent) => `A transferir: ${percent}%`,
      downloadedTitle: "Transferência concluída",
      savedTo: (path) => `Ficheiro guardado: ${path}`,
      sha256Match: "SHA-256 MATCH",
      sha256Mismatch: "SHA-256 não corresponde",
      closeGameWarning: "Feche o FM27 antes de instalar.",
      rateLimited: "Limite de pedidos do GitHub atingido. Tente novamente mais tarde ou abra a Página da Versão.",
      networkError: "Não foi possível contactar o servidor de versões. Verifique a ligação e tente novamente.",
      upToDate: (version) => `A aplicação está atualizada (v${version}).`,
      checking: "A verificar atualizações…",
      checkAgain: "Procurar Atualizações",
      settingsCardTitle: "Atualizações & Acerca",
      settingsCardBody: (current) => `Versão atual: v${current}. Se existir uma versão mais recente pode transferi-la aqui; a transferência só começa ao clicar.`,
      latestVersion: (version) => `Versão mais recente: v${version}`,
      downloadError: "A transferência falhou:",
      currentVersion: (version) => `Versão atual: v${version}`,
    },
    progress: {
      cancelling: "A cancelar...",
      preparing: "A preparar...",
      hideDetails: "Ocultar Detalhes",
      showDetails: "Registo de Atividade",
      almostDone: "Quase concluído...",
      noLogsYet: "Ainda sem registos.",
    },
    dialogs: {
      installingTask: "A Instalar FEA-27",
      installedTitle: (ver) => `FEA-27 v${ver} Instalado`,
      installedStatusLabel: "Estado:",
      installedStatusOk: "Concluído (Backup automático e GTA Skin incluídos)",
      installedShortcut: (path) => `Atalho: ${path}`,
      installedReloadHint: "No FM27, abra Preferências → Limpar Cache → Recarregar Skin.",
      pickGameFolder: "Selecionar Pasta do Jogo FM27",
      pickUserFolder: "Selecionar Pasta de Utilizador FM27",
      pickStadiumFolder: "Selecionar Pasta FEA-Stadiums",
      invalidFolderTitle: "Pasta Inválida",
      repairTask: "A Restaurar Ficheiros Originais (Vanilla)",
      repairConfirmTitle: "Reparar / Voltar ao Vanilla?",
      repairConfirmBody: "Os ficheiros de interface do FM27 serão restaurados para o estado original (Vanilla).",
      repairConfirmButton: "Voltar ao Vanilla",
      repairDoneTitle: "Restauro Vanilla Concluído",
      repairDoneBody: (count) => `${count} pacotes originais do jogo foram restaurados com sucesso.`,
      uninstallTask: "A Desinstalar FEA-27",
      uninstallConfirmTitle: "Desinstalar FEA-27?",
      uninstallConfirmBody: "O FM27 volta ao visual original (Vanilla) e a pasta skins/fea-27 é removida. Os estádios são preservados.",
      uninstallConfirmButton: "Desinstalar",
      uninstallDoneTitle: "Desinstalação Concluída",
      uninstallDoneBody: "O FEA-27 foi removido e os ficheiros originais foram restaurados (FEA-Stadiums preservado).",
      shortcutDoneTitle: "Atalho Criado",
    },
  },

  fr: {
    appName: "FEA-27 Companion",
    nav: {
      home: "Accueil",
      themes: "Thèmes",
      extras: "Extras",
      guide: "Guide",
      changelog: "Notes",
      settings: "Paramètres",
    },
    window: {
      minimise: "Réduire",
      maximise: "Agrandir",
      restore: "Restaurer",
      close: "Fermer",
      language: "Langue",
    },
    stores: {
      steam: "Steam",
      epic: "Epic Games",
      gamePass: "Xbox / Game Pass",
      proton: "Steam Proton",
      lutris: "Lutris / Wine",
      manual: "Dossier personnalisé",
    },
    leagues: commonLeagues,
    common: {
      cancel: "Annuler",
      ok: "OK",
      close: "Fermer",
      change: "Modifier",
      notFound: "Introuvable",
      defaultLabel: "Par défaut",
      loading: "Chargement...",
      active: "Actif",
      apply: "Appliquer",
      applying: "Application...",
      applied: "Appliqué",
      recheck: "Vérifier à nouveau",
    },
    home: {
      profilesPill: (count) => `${count} Profils de Thème • Ligues Mondiales & GTA Skin`,
      checkingEnv: "Vérification des dossiers du jeu et de l'installation...",
      statusChecking: "Vérification...",
      statusGameRunning: "FM27 Ouvert (Verrouillé)",
      statusReadyInstalled: "FEA-27 Installé et Actif",
      statusNeedsRepair: "Installation Incomplète (Réparation requise)",
      statusReadyToInstall: "Prêt à installer",
      headlineInstalled: (ver) => `FEA Skin 27 v${ver} est installé et à jour`,
      headlineNeedsRepair: "Réparation requise pour activer les écrans Tactiques, Club et TV",
      headlineInstall: (ver) => `Installation en un clic pour FEA Skin 27 v${ver}`,
      description: (count) =>
        `${count} thèmes Ligues Mondiales & GTA Skin, écrans Charger Partie et Progression améliorés, avec sauvegarde Vanilla automatique.`,
      shortcutToggle: "Créer un raccourci sur le bureau",
      gtaAutoIncluded: "Pack GTA Skin inclus automatiquement",
      ctaRepair: "Réparer l'installation",
      ctaReinstall: "Réinstaller / Mettre à jour",
      ctaInstall: "Installer FEA-27",
      ctaThemes: (count) => `Thèmes (${count})`,
      ctaExtras: "Extras & Stades",
      errorTitle: "Opération interrompue",
      gameRunningTitle: "Football Manager 27 est actuellement ouvert",
      gameRunningBody: "Veuillez fermer FM27 avant d'installer, de réparer ou de revenir en mode Vanilla.",
      sideBySideTitle: "Avertissement de Skins parallèles",
      guardMismatchTitle: "Alerte d'intégrité du paquet",
      guardMismatchBody: "La vérification de sécurité a échoué ; l'opération a été bloquée pour protéger vos fichiers.",
      factActiveProfile: "Thème actif",
      factStatus: "Vérification",
      factStatusOk: "Vérifié",
      factStatusReady: "Prêt",
      factStatusError: "Erreur",
      factThemePack: "Interface du jeu",
      factThemePackInstalled: "Active",
      factThemePackPending: "Vanilla / En attente",
      factGamePath: "Chemin FM27",
    },
    firstRun: {
      title: "Sélectionner les dossiers FM27",
      subtitleMultiGame: "Plusieurs installations de Football Manager 27 ont été détectées. Choisissez celle à utiliser.",
      subtitlePickGame: "Football Manager 27 n'a pas été détecté automatiquement ; veuillez sélectionner le dossier du jeu.",
      subtitlePickUser: "Dernière étape : sélectionnez le dossier utilisateur de Football Manager 27.",
      gameCardTitle: "Dossier du jeu FM27",
      useThis: "Utiliser celui-ci",
      hintMac: "Sélectionnez l'application Football Manager 27.app.",
      hintLinux: "Sélectionnez le dossier Football Manager 27 sous Steam / Proton / Lutris.",
      hintWin: "Sélectionnez le dossier Content ou Football Manager 27 contenant fm.exe.",
      chooseFolder: "Choisir un dossier",
      userCardTitle: "Dossier utilisateur FM27",
      userHint: "Sélectionnez le dossier Sports Interactive / Football Manager 27 contenant skins, graphics et games.",
    },
    themes: {
      title: (count) => `Thèmes de Clubs (${count} Profils)`,
      subtitle: "Le club ou GTA Skin choisi met instantanément à jour les couleurs, fonds d'écran et l'aperçu du Companion.",
      tabAll: (count) => `Tous (${count})`,
      tabSignature: "Signature",
      tabWorldLeagues: "Ligues Mondiales",
      tabGta: (count) => `GTA Skin (${count})`,
      searchPlaceholder: "Rechercher club, ligue, slug ou ID...",
      notInstalledTitle: "FEA-27 n'est pas encore installé",
      notInstalledBody: "Lancez d'abord l'installation de FEA-27 depuis l'Accueil (tous les packs GTA Skin sont installés automatiquement).",
      notInstalledAction: "Installer depuis l'Accueil",
      allWorldLeagues: "Toutes les Ligues Mondiales",
      clubCount: (count) => `${count} clubs`,
      gtaCollectionTitle: "Collection GTA Skin",
      gtaCollectionSubtitle: (count) => `${count} clubs • Installé automatiquement`,
      signatureBadge: "SIGNATURE",
      paletteTooltip: "Palette du club à 10 couleurs",
    },
    extras: {
      title: "Réparation & Pack de Stades",
      subtitle: "Retour en un clic à l'apparence d'origine (Vanilla) et vérification du pack graphique séparé (~1,65 Gio).",
      statusCardTitle: "État de l'installation / Réparer (Retour Vanilla)",
      statusCardBodyInstalled:
        "FEA-27 et la collection GTA Skin sont actifs. Vous pouvez restaurer les fichiers d'origine (Vanilla) à tout moment depuis la sauvegarde protégée.",
      statusCardBodyPending:
        "FEA-27 n'est pas actif ou le jeu est en mode Vanilla. Vous pouvez l'installer en un clic depuis l'onglet Accueil.",
      statusBadgeInstalled: "FEA-27 Actif",
      statusBadgeGameRunning: "FM27 Ouvert",
      statusBadgeNeedsRepair: "Réparation requise",
      statusBadgeVanilla: "Vanilla (Origine)",
      repairTitle: "Réparer / Revenir à Vanilla",
      repairBody: "Restaure les fichiers d'interface originaux de FM27 à partir de votre sauvegarde automatique protégée.",
      repairNoBackupHint: "Une sauvegarde des fichiers d'origine est créée automatiquement lors de la première installation.",
      repairButton: "Réparer / Revenir à Vanilla",
      stadiumCardTitle: "Pack Graphique des Stades FEA-27 (~1,65 Gio)",
      stadiumCardBody:
        "Distribué séparément pour alléger l'installateur ; extrayez l'archive dans le dossier ci-dessous puis vérifiez-le ici.",
      stadiumBadgeReady: (count) => `Prêt (${count} images)`,
      stadiumBadgeCustom: (count) => `Personnalisé (${count} images)`,
      stadiumBadgeNested: "Sous-dossier imbriqué",
      stadiumBadgeMissingConfig: "config.xml manquant",
      stadiumBadgeNotInstalled: "Non installé",
      stadiumFolderRow: "Dossier cible des stades",
      stadiumConfigReady: (mb) => `config.xml prêt (${mb} Mo)`,
      stadiumConfigMissing: "config.xml introuvable",
      stadiumOpenFolder: "Ouvrir le dossier des stades",
      stadiumVerifyButton: "Choisir & vérifier le dossier",
      stadiumNestedTitle: "Sous-dossier imbriqué détecté",
      stadiumNestedBody: "config.xml se trouve dans un sous-dossier ; déplacez son contenu directement à la racine de FEA-Stadiums :",
      stadiumMissingConfigTitle: "config.xml manquant",
      stadiumMissingConfigBody: (count) =>
        `${count} images trouvées sans config.xml. Utilisez l'archive officielle FEA-27-Stadiums-User.`,
    },
    guide: {
      title: "Guide d'installation et d'utilisation",
      subtitle: "Démarrage rapide sur Windows, Linux (Steam Proton / Lutris) et macOS.",
      step1Title: "1. Installation rapide",
      step1Line1: "1. Fermez complètement Football Manager 27 (le Companion verrouille les actions lorsque le jeu tourne).",
      step1Line2: "2. Cliquez sur Installer FEA-27 sur l'Accueil : une sauvegarde originale est créée et FEA-27 + GTA Skins sont installés.",
      step1Line3: "3. Dans FM27, ouvrez Préférences → Vider le cache → Recharger le thème.",
      step2Title: (count) => `2. Ligues Mondiales, GTA Skin (${count} Thèmes) & Stades`,
      step2Line1: "Dans l'onglet Thèmes, choisissez n'importe quel profil Ligues Mondiales, Signature ou GTA Skin et appliquez-le en un clic.",
      step2Line2: "Le pack de stades FEA-27 (~1,65 Gio) se télécharge séparément ; extrayez-le dans le dossier indiqué dans Extras.",
      step3Title: "3. Notes par plateforme",
      step3Win: "Windows : Sauvegardes et journaux sont isolés dans %LOCALAPPDATA%\\FEA-27 Installer.",
      step3Linux: "Linux : Les préfixes Steam Proton et Lutris sont détectés automatiquement (~/.local/share/fea-27-companion).",
      step3Mac: "macOS : Les données utilisateur se trouvent dans ~/Library/Application Support/Sports Interactive/Football Manager 27.",
    },
    changelog: {
      title: "Notes de version",
      subtitle: "Historique des versions de FEA Skin 27 & FEA-27 Companion.",
      v034Title: "v0.3.4 — Ligue 1 France (Top 10 2026-27) & Boutons Sombres aux Couleurs des Clubs",
      v034Items: [
        "Ajout de la Ligue 1 dans les Ligues Mondiales avec le Top 10 de la saison 2026-2027 (PSG, Marseille, Paris FC, Lyon, Monaco, Rennes, Lille, Lorient, Brest et Lens), blasons officiels, écrans d'accueil cinématiques des stades et palettes fidèles aux maillots en jeu (103 profils au total).",
        "Adoption de teintes sombres aux couleurs du club pour tous les boutons en jeu, filtres actifs et le bouton Continuer sur les 103 thèmes.",
        "Assombrissement harmonisé des boutons dans FEA-27 Companion et mise à jour du payload intégré (23 USS).",
      ],
      v033Title: "v0.3.3 - Correction de la barre inférieure Charger/Sauvegarder (Payload intégré mis à jour)",
      v033Items: [
        "Correction de la portée du sélecteur qui pouvait masquer les boutons Sauvegarder, Annuler, Supprimer et Charger dans la barre inférieure du dialogue Charger/Sauvegarder ; la barre est désormais toujours visible.",
        "La liste des sauvegardes est limitée pour laisser de la place à la barre inférieure ; le panneau d'aperçu de droite (#LoadGameDetailsFloatingBlock) reste dans la modale et les textes longs sont tronqués avec des points de suspension.",
        "Reconstruction de l'installateur Windows EXE ainsi que des paquets Linux et macOS avec le nouveau skin ; le save-load-dialog.uss intégré a été mis à jour.",
      ],
      v032Title: "v0.3.2 — Multilingue (TR/EN/DE/PT/FR), Écrans Charger/Progression & Extras Simplifié",
      v032Items: [
        "Fenêtre Charger/Sauvegarder élargie avec affichage net des noms, dates et tailles de fichiers.",
        "Couleurs dynamiques du club sur l'écran Progression et suppression de la ligne noire sur le stade en arrière-plan.",
        "Contraste renforcé sur la bannière FEA SKIN du menu principal et les puces/boutons d'action.",
        "Ajout des traductions complètes en allemand (DE), portugais (PT) et français (FR).",
        "Onglet Extras simplifié autour d'une action unique Réparer / Revenir à Vanilla.",
      ],
      v031Title: "v0.3.1 — Ligues Mondiales, Blasons Officiels & GTA Skin Automatique",
      v031Items: [
        "Blasons et couleurs officielles ajoutés pour Trendyol 1. Lig (20), EFL Championship (13) et SC Internacional.",
        "Onglet Ligues Mondiales + installation automatique obligatoire des 11 packs GTA Skin (93 profils).",
      ],
      v030Title: "v0.3.0 — FEA-27 Companion Multiplateforme",
      v030Items: [
        "Nouvelle application Companion pour Windows, Linux et macOS avec aperçu des couleurs en direct.",
      ],
      v010Title: "v0.1.0 – v0.2.0 — Cœur Initial FEA-27",
      v010Items: [
        "FEA TV, Musée des Trophées, visages/pelouses Tactiques et prise en charge du pack de Stades (~1,65 Gio).",
      ],
    },
    settings: {
      title: "Paramètres & Désinstallation",
      foldersCard: "Dossiers FM27",
      gameFolder: "Dossier du jeu",
      openGameFolder: "Ouvrir le dossier du jeu",
      userFolder: "Dossier de données utilisateur",
      openUserFolder: "Ouvrir le dossier utilisateur",
      recoveryCard: "Sauvegardes & Désinstallation",
      backupFolder: "Dossier de sauvegarde automatique",
      openBackupFolder: "Ouvrir les sauvegardes",
      repairActionTitle: "Réparer / Revenir à Vanilla",
      repairActionBody: "Restaure l'interface d'origine du jeu depuis la sauvegarde protégée sans supprimer vos thèmes.",
      repairActionButton: "Revenir à Vanilla",
      uninstallTitle: "Désinstaller complètement FEA-27",
      uninstallBody: "Restaure les fichiers d'origine et supprime skins/fea-27. Votre pack de stades est conservé.",
      uninstallButton: "Désinstaller",
      appCard: "Langue, Raccourci & Journaux",
      languageTitle: "Langue de l'interface",
      languageBody: "Choisissez la langue de FEA-27 Companion.",
      shortcutTitle: "Raccourci Bureau / Lanceur",
      shortcutBodyExists: "Le raccourci sur le bureau est présent.",
      shortcutBodyCreate: "Crée un raccourci d'accès rapide sur le bureau.",
      shortcutRecreate: "Recréer",
      shortcutCreate: "Créer un raccourci",
      logsTitle: "Journaux d'installation",
      openLogsButton: "Ouvrir les journaux",
    },
    update: {
      bannerTitle: (version) => `Nouvelle version disponible : v${version}`,
      download: "Télécharger",
      downloading: "Téléchargement…",
      releasePage: "Page des versions",
      notNow: "Plus tard",
      progress: (percent) => `Téléchargement : ${percent}%`,
      downloadedTitle: "Téléchargement terminé",
      savedTo: (path) => `Fichier enregistré : ${path}`,
      sha256Match: "SHA-256 MATCH",
      sha256Mismatch: "SHA-256 non concordant",
      closeGameWarning: "Fermez FM27 avant l'installation.",
      rateLimited: "Limite de requêtes GitHub atteinte. Réessayez plus tard ou ouvrez la Page des versions.",
      networkError: "Impossible de joindre le serveur des versions. Vérifiez votre connexion et réessayez.",
      upToDate: (version) => `L'application est à jour (v${version}).`,
      checking: "Recherche de mises à jour…",
      checkAgain: "Rechercher des mises à jour",
      settingsCardTitle: "Mises à jour & À propos",
      settingsCardBody: (current) => `Version actuelle : v${current}. Si une version plus récente existe, vous pouvez la télécharger ici ; le téléchargement ne démarre qu'au clic.`,
      latestVersion: (version) => `Dernière version : v${version}`,
      downloadError: "Échec du téléchargement :",
      currentVersion: (version) => `Version actuelle : v${version}`,
    },
    progress: {
      cancelling: "Annulation...",
      preparing: "Préparation...",
      hideDetails: "Masquer les détails",
      showDetails: "Journal d'activité",
      almostDone: "Presque terminé...",
      noLogsYet: "Aucune entrée pour le moment.",
    },
    dialogs: {
      installingTask: "Installation de FEA-27",
      installedTitle: (ver) => `FEA-27 v${ver} Installé`,
      installedStatusLabel: "État :",
      installedStatusOk: "Terminé (Sauvegarde automatique & GTA Skin inclus)",
      installedShortcut: (path) => `Raccourci : ${path}`,
      installedReloadHint: "Dans FM27, ouvrez Préférences → Vider le cache → Recharger le thème.",
      pickGameFolder: "Sélectionner le dossier du jeu FM27",
      pickUserFolder: "Sélectionner le dossier utilisateur FM27",
      pickStadiumFolder: "Sélectionner le dossier FEA-Stadiums",
      invalidFolderTitle: "Dossier invalide",
      repairTask: "Restauration des fichiers Vanilla d'origine",
      repairConfirmTitle: "Réparer / Revenir à Vanilla ?",
      repairConfirmBody: "Les fichiers d'interface de FM27 seront restaurés à l'état Vanilla d'origine depuis la sauvegarde protégée.",
      repairConfirmButton: "Revenir à Vanilla",
      repairDoneTitle: "Restauration Vanilla terminée",
      repairDoneBody: (count) => `${count} fichiers originaux du jeu ont été restaurés avec succès.`,
      uninstallTask: "Désinstallation de FEA-27",
      uninstallConfirmTitle: "Désinstaller FEA-27 ?",
      uninstallConfirmBody: "FM27 revient à l'apparence Vanilla d'origine et skins/fea-27 est supprimé. Vos stades sont conservés.",
      uninstallConfirmButton: "Désinstaller",
      uninstallDoneTitle: "Désinstallation terminée",
      uninstallDoneBody: "FEA-27 a été supprimé et les fichiers d'origine ont été restaurés (FEA-Stadiums conservé).",
      shortcutDoneTitle: "Raccourci créé",
    },
  },
};

function detectInitialLocale(): Locale {
  try {
    const saved = localStorage.getItem("fea.locale") as Locale | null;
    if (saved && saved in strings) return saved;
    const nav = (navigator.language || "tr").slice(0, 2).toLowerCase();
    if (nav === "de" || nav === "pt" || nav === "fr" || nav === "en" || nav === "tr") {
      return nav;
    }
  } catch {
    // ignore storage errors
  }
  return "tr";
}

interface I18nCtx {
  locale: Locale;
  setLocale: (loc: Locale) => void;
  t: TranslationBundle;
}

const Ctx = createContext<I18nCtx>({
  locale: "tr",
  setLocale: () => {},
  t: strings.tr,
});

export function I18nProvider({ children }: { children: ReactNode }) {
  const [locale, setLocale] = useState<Locale>(detectInitialLocale);
  const update = (next: Locale) => {
    try {
      localStorage.setItem("fea.locale", next);
    } catch {
      // ignore storage errors
    }
    setLocale(next);
  };
  return <Ctx.Provider value={{ locale, setLocale: update, t: strings[locale] }}>{children}</Ctx.Provider>;
}

export function useI18n() {
  return useContext(Ctx);
}
