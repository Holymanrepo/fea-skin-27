[CmdletBinding(DefaultParameterSetName = 'ByClubId')]
param(
    [Parameter(ParameterSetName = 'ByClubId', Position = 0)]
    [string]$ClubId,

    [Parameter(ParameterSetName = 'BySlug')]
    [string]$Slug,

    [string]$ProjectRoot = 'D:\Fea Skin'
)

$ErrorActionPreference = 'Stop'

$catalogPath = Join-Path $ProjectRoot 'src\config\club-profiles.json'
$themePath = Join-Path $ProjectRoot 'src\styles\fea-theme.uss'
$backdropPath = Join-Path $ProjectRoot 'src\styles\fea-backdrop.uss'

if (-not (Test-Path -LiteralPath $catalogPath)) {
    throw "Kulup katalogu bulunamadi: $catalogPath"
}
if (-not $ClubId -and -not $Slug) {
    throw 'ClubId veya Slug parametresi gerekli.'
}

$catalog = Get-Content -LiteralPath $catalogPath -Raw -Encoding UTF8 | ConvertFrom-Json
if ($Slug) {
    $profile = $catalog.profiles | Where-Object { $_.slug -eq $Slug } | Select-Object -First 1
}
else {
    $profile = $catalog.profiles | Where-Object {
        ([string]$_.clubId -eq [string]$ClubId) -or
        ($_.slug -eq [string]$ClubId) -or
        (@($_.aliases) -contains [string]$ClubId)
    } | Select-Object -First 1
}
if (-not $profile) {
    throw "Kulup profili bulunamadi (ClubId='$ClubId', Slug='$Slug')."
}

$palette = $profile.palette
$requiredColors = @('bgDark', 'bg', 'surfaceDark', 'surface', 'surfaceRaised', 'surfaceLight', 'surfaceHover', 'primary', 'secondary', 'onPrimary')
foreach ($key in $requiredColors) {
    if (-not $palette.$key -or $palette.$key -notmatch '^#[0-9a-fA-F]{6}$') {
        throw "Gecersiz palet rengi: $key"
    }
}

function Convert-HexToRgb {
    param([string]$Hex)
    $h = $Hex.TrimStart('#')
    return @(
        [Convert]::ToInt32($h.Substring(0, 2), 16),
        [Convert]::ToInt32($h.Substring(2, 2), 16),
        [Convert]::ToInt32($h.Substring(4, 2), 16)
    )
}

function Format-Rgba {
    param([string]$Hex, [double]$Alpha)
    $rgb = Convert-HexToRgb $Hex
    $a = $Alpha.ToString([System.Globalization.CultureInfo]::InvariantCulture)
    return ("rgba({0}, {1}, {2}, {3})" -f $rgb[0], $rgb[1], $rgb[2], $a)
}

$tokens = @{
    '{{NAME}}' = [string]$profile.name
    '{{SLUG}}' = [string]$profile.slug
    '{{LEAGUE}}' = if ($profile.league) { [string]$profile.league } else { 'ozel' }
    '{{BG_DARK}}' = [string]$palette.bgDark
    '{{BG}}' = [string]$palette.bg
    '{{SURFACE_DARK}}' = [string]$palette.surfaceDark
    '{{SURFACE}}' = [string]$palette.surface
    '{{SURFACE_RAISED}}' = [string]$palette.surfaceRaised
    '{{SURFACE_LIGHT}}' = [string]$palette.surfaceLight
    '{{SURFACE_HOVER}}' = [string]$palette.surfaceHover
    '{{PRIMARY}}' = [string]$palette.primary
    '{{SECONDARY}}' = [string]$palette.secondary
    '{{ON_PRIMARY}}' = [string]$palette.onPrimary
    '{{SURFACE_PANEL}}' = Format-Rgba ([string]$palette.surfaceDark) 0.84
    '{{SURFACE_CARD}}' = Format-Rgba ([string]$palette.surface) 0.88
    '{{PRIMARY_A16}}' = Format-Rgba ([string]$palette.primary) 0.16
    '{{SCRIM_PRIMARY}}' = Format-Rgba ([string]$palette.bgDark) 0.24
    '{{SCRIM_SECONDARY}}' = Format-Rgba ([string]$palette.surfaceDark) 0.58
    '{{HERO_ASSET}}' = [string]$profile.heroAsset
}

$themeTemplate = @'
/* Fea Skin 27 - Kulup Paleti & Tema Token Koprusu (Clean Room) */
/* Aktif Profil: {{NAME}} ({{SLUG}}) | Lig: {{LEAGUE}} */
:root {
    /* Aktif Kulup / Varyant Palet Cekirdegi */
    --fea-club-bg-dark: {{BG_DARK}};
    --fea-club-bg: {{BG}};
    --fea-club-surface-dark: {{SURFACE_DARK}};
    --fea-club-surface: {{SURFACE}};
    --fea-club-surface-raised: {{SURFACE_RAISED}};
    --fea-club-surface-light: {{SURFACE_LIGHT}};
    --fea-club-surface-hover: {{SURFACE_HOVER}};
    --fea-club-surface-panel: {{SURFACE_PANEL}};
    --fea-club-surface-card: {{SURFACE_CARD}};
    --fea-club-primary: {{PRIMARY}};
    --fea-club-secondary: {{SECONDARY}};
    --fea-club-on-primary: {{ON_PRIMARY}};
    --fea-club-primary-a16: {{PRIMARY_A16}};
    --fea-club-scrim-primary: {{SCRIM_PRIMARY}};
    --fea-club-scrim-secondary: {{SCRIM_SECONDARY}};

    /* Navigasyon canli kulup gradyani gecirgenlik & kontrast katmanlari (0.24 / 0.58 bandi) */
    --fea-nav-primary-scrim: var(--fea-club-scrim-primary);
    --fea-nav-secondary-scrim: var(--fea-club-scrim-secondary);
    --fea-nav-divider: rgba(255, 255, 255, 0.16);
    --fea-nav-text-strong: #f5f7fa;
    --fea-nav-text-muted: #cbd5e1;

    /* FEA cekirdek zemin ve metin tokenlari (kulup paletine bagli) */
    --fea-bg-0: var(--fea-club-bg-dark);
    --fea-bg-1: var(--fea-club-bg);
    --fea-bg-2: var(--fea-club-surface);
    --fea-fg-0: #f2f5f7;
    --fea-fg-1: #b9c4cc;
    --fea-accent: var(--fea-club-primary);
    --fea-accent-2: #2f7d6d;
    --fea-danger: #b92743;

    /* Modul uyumluluk yuzeyleri (kulup paletine bagli) */
    --fea-surface: var(--fea-club-surface);
    --fea-surface-dark: var(--fea-club-surface-dark);
    --fea-surface-raised: var(--fea-club-surface-raised);
    --fea-surface-light: var(--fea-club-surface-light);
    --fea-surface-hover: var(--fea-club-surface-hover);
    --fea-glass-border: rgba(255, 255, 255, 0.14);
    --fea-on-accent: var(--fea-club-on-primary);
    --fea-secondary: var(--fea-club-secondary);
    --fea-accent-muted: var(--fea-club-secondary);
    --fea-radius-s: 4px;
    --fea-radius-m: 8px;
    --fea-radius-l: 12px;
    --fea-space-1: 4px;
    --fea-space-2: 8px;
    --fea-space-3: 12px;
    --fea-space-4: 16px;
    --fea-space-5: 20px;

    /* FEA media/profil/portal yerlesim + kontrast tokenlari */
    --fea-radius-card: 10px;
    --fea-border-subtle: rgba(148, 163, 184, 0.18);
    --fea-surface-panel: var(--fea-club-surface-panel);
    --fea-surface-card: var(--fea-club-surface-card);
    --fea-row-hover: var(--fea-club-surface-raised);
    --fea-tab-accent: var(--fea-club-primary);
    --fea-action-primary: #d63649;
    --fea-action-text: #ffffff;
    --fea-tier-gold: var(--fea-club-primary);
    --fea-tier-emerald: #2ecc71;
    --fea-tier-slate: #cbd5e1;
    --fea-tier-muted: #94a3b8;
    --fea-highlight-gold: var(--fea-club-primary-a16);
    --fea-highlight-danger: rgba(214, 54, 73, 0.16);
    --fea-highlight-muted: rgba(100, 116, 139, 0.16);
    --fea-bar-track: rgba(148, 163, 184, 0.18);
    --fea-bar-fill: var(--fea-club-primary);
    --fea-bar-height: 6px;
    --fea-pp-portrait-gap: 10px;
    --fea-pp-summary-row-gap: 6px;
    --fea-pp-strip-gap: 8px;
    --fea-pp-panel-left-width: 42%;
    --fea-pp-panel-right-width: 58%;
    --fea-table-row-min-height: 26px;
    --fea-table-cell-padding-y: 4px;
    --fea-strip-min-height: 20px;

    /* FM27 yerel tema degiskenleri (mor/pembe sizintisiz kulup eslemesi) */
    --colours-ui-deep: var(--fea-club-bg-dark);
    --colours-ui-base: var(--fea-club-bg);
    --colours-ui-soft: var(--fea-club-surface);
    --colours-ui-strong: var(--fea-club-surface-raised);
    --colours-ui-text-soft: #b8c0cc;
    --colours-ui-text-strong: #f5f7fa;

    --colours-brand-fm-purple-dark: var(--fea-club-surface-dark);
    --colours-brand-fm-purple: var(--fea-club-surface-light);
    --colours-brand-fm-purple-light: var(--fea-club-primary);
    --colours-brand-fm-ultra-violet: var(--fea-club-primary);
    --colours-brand-foundation-midnight: var(--fea-club-bg-dark);
    --colours-brand-foundation-midnight-100: var(--fea-club-surface);
    --colours-brand-foundation-twinight: var(--fea-club-bg);
    --colours-brand-foundation-twinight-120: var(--fea-club-surface-dark);
    --colours-brand-foundation-horizon: var(--fea-club-primary);
    --colours-brand-foundation-twilight: var(--fea-club-primary);

    --layout-surfaces-cards-surface: var(--fea-club-surface);
    --layout-surfaces-modal-surface: var(--fea-club-surface-raised);
    --layout-surfaces-modules-modal: var(--fea-club-surface-raised);
    --layout-surfaces-tools-surface: var(--fea-club-bg);
    --cards-background: var(--fea-club-surface-dark);

    /* Marka / Vurgu */
    --brand-theme-primary: var(--fea-club-primary);
    --brand-theme-primary-soft: var(--fea-club-primary);
    --brand-theme-primary-accent: var(--fea-club-secondary);
    --brand-theme-primary-accent-soft: var(--fea-club-secondary);
    --brand-theme-light: var(--fea-club-primary);
    --brand-theme-accent: var(--fea-club-secondary);

    /* Taktik ve Bento Ekrani (duz sira korundu; ters dizi kopyalanmadi) */
    --colours-tactics-base-00: var(--fea-club-primary);
    --colours-tactics-base-20: var(--fea-club-primary);
    --colours-tactics-base-40: var(--fea-club-surface-raised);
    --colours-tactics-base-50: var(--fea-club-surface);
    --colours-tactics-base-60: var(--fea-club-surface-dark);
    --colours-tactics-base-80: var(--fea-club-bg-dark);
    --colours-feature-tactics-base-20: var(--fea-club-primary);
    --colours-feature-tactics-base-20-a16: var(--fea-club-primary-a16);
    --colours-feature-tactics-base-40: var(--fea-club-surface-raised);
    --colours-feature-tactics-base-50: var(--fea-club-surface);
    --colours-feature-tactics-base-60: var(--fea-club-surface-dark);
    --colours-feature-tactics-base-80: var(--fea-club-bg-dark);
    --colours-base-teal-60: var(--fea-club-surface-raised);
    --pitch-tile-default-background: var(--fea-club-surface-dark);
}
'@

$backdropTemplate = @'
/* Fea Skin 27 - Kok Duzey Ince Kulup Backdrop Katmani (3D Mac ve Stadyum Guvenli) */
/* Aktif Profil: {{NAME}} ({{SLUG}}) | Hero: {{HERO_ASSET}} */

/* Kademe 1 - Tam Gorsel Gecis & Mac Girisi */
#intro-panel,
.startScreen_background_texuture,
.panel-fade #Background.modal-sheet-background,
#fullscreen-center.panel-fade,
BindingRoot.panel-fade > .row-direction-normal {
    background-color: var(--fea-bg-0);
    background-image: url("{{HERO_ASSET}}");
    -unity-background-scale-mode: scale-and-crop;
    -unity-background-image-tint-color: rgba(225, 232, 245, 0.72);
}

.panel-fade #Background.modal-sheet-background > .menu-tile-background,
BindingRoot.panel-fade > .row-direction-normal > .menu-tile-background {
    opacity: 0;
    visibility: hidden;
}

#ProcessingPanel.panel-load-game-style-bar,
.report-states-card-states-save-load-generic {
    background-color: var(--fea-surface-panel);
    border-width: 1px;
    border-color: var(--fea-border-subtle);
    border-top-width: 2px;
    border-top-color: var(--fea-accent);
}

/* Kademe 2 - Tunel Roportaji & Mac Gunu Simulasyonu */
#BindingRoot_TunnelInterview #SIVisible_NotShowPhonePanels.midnight-background-colour,
#BindingRoot_PostMatchTunnelInterview,
.match-processing-overlay-phone-background {
    background-color: var(--fea-bg-0);
    background-image: url("{{HERO_ASSET}}");
    -unity-background-scale-mode: scale-and-crop;
    -unity-background-image-tint-color: rgba(180, 195, 215, 0.25);
}

/* Kademe 3 - GameWorld Koku (3D Mac / FEA TV / Muzo izolasyonu) */
#GameWorldBackground {
    background-color: var(--fea-bg-1);
    background-image: url("{{HERO_ASSET}}");
    -unity-background-scale-mode: scale-and-crop;
    -unity-background-image-tint-color: var(--fea-surface-dark);
}

#Card-frame {
    background-color: var(--fea-bg-1);
}

#Card-frame > #Border.figma-base-tool-template-border {
    border-top-width: 1px;
    border-top-color: var(--fea-border-subtle);
}

.navigation-header-gradient {
    opacity: 1;
}

/* Kulup Genel Bakis - 3. (Alternatif) Forma mini kurallari */
.fea-kit-unit #ThirdTextBackground {
    min-width: 96px;
    height: 22px;
    border-radius: 4px;
    padding: 0 10px;
    align-items: center;
    justify-content: center;
}

.fea-kit-unit #ThirdText {
    font-size: 11px;
    -unity-font-style: bold;
    -unity-text-align: middle-center;
}

.fea-kit-unit .kits-t-shirt,
.fea-kit-unit SIImage,
.fea-kits-row .fea-kit-unit .kits-t-shirt,
.fea-kits-row .fea-kit-unit SIImage {
    width: 76px;
    height: 76px;
}

.fea-kits-row .fea-kits-divider {
    width: 1px;
    min-width: 1px;
    flex-shrink: 0;
}

.fea-kits-row #ThirdKitVisible.fea-kit-unit {
    border-left-width: 1px;
    border-left-color: var(--fea-glass-border);
}
'@

function Expand-Template {
    param([string]$Template, [hashtable]$Map)
    $result = $Template
    foreach ($key in $Map.Keys) {
        $result = $result.Replace($key, [string]$Map[$key])
    }
    return ($result -replace "`r`n", "`n")
}

$themeContent = Expand-Template -Template $themeTemplate -Map $tokens
$backdropContent = Expand-Template -Template $backdropTemplate -Map $tokens

$forbiddenParent = '.' + './'
$forbiddenFontDef = '-unity-font-' + 'definition'
foreach ($pair in @(@('fea-theme.uss', $themeContent), @('fea-backdrop.uss', $backdropContent))) {
    $name = $pair[0]
    $content = $pair[1]
    if ($content.Contains($forbiddenParent) -or $content.Contains($forbiddenFontDef)) {
        throw "Yasakli desen bulundu: $name"
    }
}

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($themePath, $themeContent, $utf8NoBom)
[System.IO.File]::WriteAllText($backdropPath, $backdropContent, $utf8NoBom)

if (([System.IO.File]::ReadAllBytes($themePath))[0] -eq 0xEF -or ([System.IO.File]::ReadAllBytes($backdropPath))[0] -eq 0xEF) {
    throw 'BOM tespit edildi.'
}

$themeHash = (Get-FileHash -LiteralPath $themePath -Algorithm SHA256).Hash
$backdropHash = (Get-FileHash -LiteralPath $backdropPath -Algorithm SHA256).Hash
Write-Host ("SET-CLUB-PROFILE slug={0} clubId={1} stadiumId={2} league={3}" -f $profile.slug, $profile.clubId, $profile.stadiumId, $profile.league)
Write-Host ("OK fea-theme.uss sha256={0}" -f $themeHash)
Write-Host ("OK fea-backdrop.uss sha256={0}" -f $backdropHash)
