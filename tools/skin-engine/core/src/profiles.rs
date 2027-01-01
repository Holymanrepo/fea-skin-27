//! Club profile catalog (103 profiles) and deterministic USS theme generator.

use std::fs;
use std::path::Path;

use serde::{Deserialize, Serialize};

use crate::error::{Error, IoContext, Result};
use crate::guard;
use crate::plan;
use crate::process;
use crate::report::Context;
use crate::state::State;
use crate::util;

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ClubPalette {
    pub bg_dark: String,
    pub bg: String,
    pub surface_dark: String,
    pub surface: String,
    pub surface_raised: String,
    pub surface_light: String,
    pub surface_hover: String,
    pub primary: String,
    pub secondary: String,
    pub on_primary: String,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ClubProfile {
    pub slug: String,
    pub name: String,
    #[serde(default = "default_category")]
    pub category: String,
    #[serde(default)]
    pub club_id: Option<i64>,
    #[serde(default)]
    pub stadium_id: Option<i64>,
    #[serde(default)]
    pub league: Option<String>,
    #[serde(default)]
    pub aliases: Vec<String>,
    pub palette: ClubPalette,
    pub hero_asset: String,
}

fn default_category() -> String {
    "club".to_string()
}

#[derive(Clone, Debug, Deserialize)]
#[serde(rename_all = "camelCase")]
struct ClubProfileCatalog {
    pub profiles: Vec<ClubProfile>,
}

#[derive(Clone, Debug)]
pub struct RenderedTheme {
    pub slug: String,
    pub theme_bytes: Vec<u8>,
    pub theme_sha256: String,
    pub backdrop_bytes: Vec<u8>,
    pub backdrop_sha256: String,
}

const THEME_TEMPLATE: &str = r#"/* Fea Skin 27 - Kulup Paleti & Tema Token Koprusu (Clean Room) */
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

    /* Koyu kulup buton tokenlari (tum 103 profilde goz yormayan koyu yuzey + kulup vurgu kenarligi) */
    --fea-btn-bg: {{BTN_BG}};
    --fea-btn-bg-hover: {{BTN_BG_HOVER}};
    --fea-btn-bg-active: {{BTN_BG_ACTIVE}};
    --fea-btn-border: {{BTN_BORDER}};
    --fea-btn-border-hover: var(--fea-club-primary);
    --fea-btn-text: #f8fafc;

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
    --fea-action-primary: var(--fea-btn-bg);
    --fea-action-text: var(--fea-btn-text);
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

    /* FM27 yerel buton, aktif filtre hapi ve Devam Et butonu koyu kulup eslemesi */
    --buttons-primary-surface-default: var(--fea-btn-bg);
    --buttons-primary-surface-hover: var(--fea-btn-bg-hover);
    --buttons-primary-border-default: var(--fea-btn-border);
    --buttons-global-primary-text: var(--fea-btn-text);
    --buttons-text-default: var(--fea-btn-text);
    --buttons-secondary-border-default: var(--fea-glass-border);
    --buttons-secondary-border-hover: var(--fea-btn-border);
    --buttons-toggle-active-primary-surface: var(--fea-btn-bg);
    --buttons-toggle-active-primary-hover: var(--fea-btn-bg-hover);
    --buttons-toggle-active-primary-border: var(--fea-club-primary);
    --buttons-toggle-active-base-background: var(--fea-btn-bg);
    --buttons-toggle-active-base-surface: var(--fea-btn-bg);
    --buttons-toggle-active-base-hover: var(--fea-btn-bg-hover);
    --buttons-toggle-active-base-border: var(--fea-btn-border);
    --buttons-toggle-notactive-background: var(--fea-club-bg);
    --buttons-toggle-notactive-surface: var(--fea-club-surface-dark);
    --buttons-toggle-notactive-surface-hover: var(--fea-club-surface);
    --buttons-toggle-notactive-border: var(--fea-glass-border);
    --buttons-toggle-notactive-border-hover: var(--fea-btn-border);
    --continue-button-default-background: var(--fea-btn-bg);
    --continue-button-default-background-hover: var(--fea-btn-bg-hover);
    --continue-button-default-border: var(--fea-btn-border);
    --continue-button-default-grad-l: var(--fea-btn-bg);
    --continue-button-default-grad-r: var(--fea-club-surface-raised);
    --continue-button-must-respond-background: var(--fea-btn-bg);
    --continue-button-must-respond-background-hover: var(--fea-btn-bg-hover);
    --continue-button-must-respond-background-secondary: var(--fea-club-surface);

    /* Lig Bazli TV Yayin Skorbord Tokenlari ({{SB_PRESET_LABEL}}) */
    --fea-sb-radius: {{SB_RADIUS}};
    --fea-sb-box-border-w: {{SB_BOX_BORDER_W}};
    --fea-sb-clock-w: {{SB_CLOCK_W}};
    --fea-sb-clock-pad-l: {{SB_CLOCK_PAD_L}};
    --fea-sb-clock-pad-r: {{SB_CLOCK_PAD_R}};
    --fea-sb-added-left: {{SB_ADDED_LEFT}};
    --fea-sb-match-overlap: {{SB_MATCH_OVERLAP}};
    --fea-sb-comp-bg: {{SB_COMP_BG}};
    --fea-sb-comp-border: {{SB_COMP_BORDER}};
    --fea-sb-clock-bg: {{SB_CLOCK_BG}};
    --fea-sb-clock-border: {{SB_CLOCK_BORDER}};
    --fea-sb-clock-text: {{SB_CLOCK_TEXT}};
    --fea-sb-added-bg: {{SB_ADDED_BG}};
    --fea-sb-added-text: {{SB_ADDED_TEXT}};
    --fea-sb-frame-border: {{SB_FRAME_BORDER}};
    --fea-sb-wing-bg: {{SB_WING_BG}};
    --fea-sb-team-text: {{SB_TEAM_TEXT}};
    --fea-sb-score-bg: {{SB_SCORE_BG}};
    --fea-sb-score-border: {{SB_SCORE_BORDER}};
    --fea-sb-score-text: {{SB_SCORE_TEXT}};
    --fea-sb-sep-width: {{SB_SEP_WIDTH}};
    --fea-sb-sep-height: {{SB_SEP_HEIGHT}};
    --fea-sb-sep-bg: {{SB_SEP_BG}};
    --fea-sb-sep-text: {{SB_SEP_TEXT}};
    --fea-sb-sep-font-size: {{SB_SEP_FONT_SIZE}};
}
"#;

const BACKDROP_TEMPLATE: &str = r#"/* Fea Skin 27 - Kok Duzey Ince Kulup Backdrop Katmani (3D Mac ve Stadyum Guvenli) */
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

{{SCOREBOARD_BACKDROP}}
"#;

struct ScoreboardPreset {
    label: &'static str,
    radius: &'static str,
    box_border_w: &'static str,
    clock_w: &'static str,
    clock_pad_l: &'static str,
    clock_pad_r: &'static str,
    added_left: &'static str,
    match_overlap: &'static str,
    comp_bg: &'static str,
    comp_border: &'static str,
    clock_bg: &'static str,
    clock_border: &'static str,
    clock_text: &'static str,
    added_bg: &'static str,
    added_text: &'static str,
    frame_border: &'static str,
    wing_bg: &'static str,
    team_text: &'static str,
    score_bg: &'static str,
    score_border: &'static str,
    score_text: &'static str,
    sep_width: &'static str,
    sep_height: &'static str,
    sep_bg: &'static str,
    sep_text: &'static str,
    sep_font_size: &'static str,
    backdrop_css: &'static str,
}

fn scoreboard_preset_for_profile(profile: &ClubProfile) -> ScoreboardPreset {
    let league = profile.league.as_deref().unwrap_or("");
    if league.eq_ignore_ascii_case("super-lig")
        || profile.slug.eq_ignore_ascii_case("frankenstein-fenerbahce")
    {
        ScoreboardPreset {
            label: "Trendyol Super Lig Angled TV Broadcast",
            radius: "0px",
            box_border_w: "0px",
            clock_w: "160px",
            clock_pad_l: "56px",
            clock_pad_r: "14px",
            added_left: "64px",
            match_overlap: "-6px",
            comp_bg: "rgba(0, 0, 0, 0)",
            comp_border: "rgba(0, 0, 0, 0)",
            clock_bg: "rgba(0, 0, 0, 0)",
            clock_border: "rgba(0, 0, 0, 0)",
            clock_text: "#ffffff",
            added_bg: "rgba(0, 0, 0, 0)",
            added_text: "#ffffff",
            frame_border: "rgba(0, 0, 0, 0)",
            wing_bg: "rgba(0, 0, 0, 0)",
            team_text: "#ffffff",
            score_bg: "rgba(0, 0, 0, 0)",
            score_border: "rgba(0, 0, 0, 0)",
            score_text: "#ffffff",
            sep_width: "2px",
            sep_height: "18px",
            sep_bg: "rgba(255, 255, 255, 0.90)",
            sep_text: "rgba(0, 0, 0, 0)",
            sep_font_size: "1px",
            backdrop_css: r##"/* Lig Yayin Skorbord Plakalari: Trendyol Super Lig + beIN SPORTS 1 CANLI */
#fea-tv-channel-bug.fea-tv-channel-bug {
    display: flex;
    background-image: url("assets/scoreboards/bein-sports-1-live.png");
}

#scorebar .fea-sb-comp-pod {
    display: none;
}

#scorebar .fea-sb-clock-pod {
    background-image: url("assets/scoreboards/superlig-clock-wing.png");
}

#scorebar #AdditionalTime.fea-sb-added-vis {
    background-image: url("assets/scoreboards/superlig-added-tab.png");
}

#scorebar .fea-sb-team-wing--home {
    background-image: url("assets/scoreboards/superlig-wing-home-v2.png");
}

#scorebar #time-bar.fea-sb-score-pod {
    background-image: url("assets/scoreboards/superlig-score-v2.png");
}

#scorebar .fea-sb-team-wing--away {
    background-image: url("assets/scoreboards/superlig-wing-away-v2.png");
}"##,
        }
    } else if league.eq_ignore_ascii_case("trendyol-1-lig") {
        ScoreboardPreset {
            label: "Trendyol 1. Lig Angled TV Broadcast",
            radius: "0px",
            box_border_w: "0px",
            clock_w: "160px",
            clock_pad_l: "56px",
            clock_pad_r: "14px",
            added_left: "64px",
            match_overlap: "-6px",
            comp_bg: "rgba(0, 0, 0, 0)",
            comp_border: "rgba(0, 0, 0, 0)",
            clock_bg: "rgba(0, 0, 0, 0)",
            clock_border: "rgba(0, 0, 0, 0)",
            clock_text: "#ffffff",
            added_bg: "rgba(0, 0, 0, 0)",
            added_text: "#ffffff",
            frame_border: "rgba(0, 0, 0, 0)",
            wing_bg: "rgba(0, 0, 0, 0)",
            team_text: "#ffffff",
            score_bg: "rgba(0, 0, 0, 0)",
            score_border: "rgba(0, 0, 0, 0)",
            score_text: "#ffffff",
            sep_width: "2px",
            sep_height: "18px",
            sep_bg: "rgba(255, 255, 255, 0.90)",
            sep_text: "rgba(0, 0, 0, 0)",
            sep_font_size: "1px",
            backdrop_css: r##"/* Lig Yayin Skorbord Plakalari: Trendyol 1. Lig + beIN SPORTS 1 CANLI */
#fea-tv-channel-bug.fea-tv-channel-bug {
    display: flex;
    background-image: url("assets/scoreboards/bein-sports-1-live.png");
}

#scorebar .fea-sb-comp-pod {
    display: none;
}

#scorebar .fea-sb-clock-pod {
    background-image: url("assets/scoreboards/1lig-clock-wing.png");
}

#scorebar #AdditionalTime.fea-sb-added-vis {
    background-image: url("assets/scoreboards/1lig-added-tab.png");
}

#scorebar .fea-sb-team-wing--home {
    background-image: url("assets/scoreboards/1lig-wing-home-v2.png");
}

#scorebar #time-bar.fea-sb-score-pod {
    background-image: url("assets/scoreboards/1lig-score-v2.png");
}

#scorebar .fea-sb-team-wing--away {
    background-image: url("assets/scoreboards/1lig-wing-away-v2.png");
}"##,
        }
    } else if league.eq_ignore_ascii_case("ligue-1") {
        ScoreboardPreset {
            label: "Ligue 1 Angled TV Broadcast",
            radius: "4px",
            box_border_w: "1px",
            clock_w: "96px",
            clock_pad_l: "10px",
            clock_pad_r: "10px",
            added_left: "14px",
            match_overlap: "4px",
            comp_bg: "var(--fea-club-surface-raised)",
            comp_border: "var(--fea-btn-border)",
            clock_bg: "var(--fea-club-bg-dark)",
            clock_border: "var(--fea-glass-border)",
            clock_text: "#f8fafc",
            added_bg: "var(--fea-btn-bg)",
            added_text: "#f8fafc",
            frame_border: "var(--fea-glass-border)",
            wing_bg: "var(--fea-club-surface)",
            team_text: "#f8fafc",
            score_bg: "var(--fea-club-bg-dark)",
            score_border: "var(--fea-btn-border)",
            score_text: "#ffffff",
            sep_width: "10px",
            sep_height: "20px",
            sep_bg: "rgba(0, 0, 0, 0)",
            sep_text: "#94a3b8",
            sep_font_size: "15px",
            backdrop_css: r##"/* Lig Yayin Skorbord Plakalari: Ligue 1 + beIN SPORTS (LIVE) */
#fea-tv-channel-bug.fea-tv-channel-bug {
    display: flex;
    background-image: url("assets/scoreboards/bein-sports-1-live.png");
}

#scorebar .fea-sb-comp-pod {
    display: flex;
    background-image: none;
}

#scorebar .fea-sb-clock-pod,
#scorebar #AdditionalTime.fea-sb-added-vis,
#scorebar .fea-sb-team-wing--home,
#scorebar #time-bar.fea-sb-score-pod,
#scorebar .fea-sb-team-wing--away {
    background-image: none;
}"##,
        }
    } else {

        ScoreboardPreset {
            label: "FEA Broadcast Default",
            radius: "4px",
            box_border_w: "1px",
            clock_w: "96px",
            clock_pad_l: "10px",
            clock_pad_r: "10px",
            added_left: "14px",
            match_overlap: "4px",
            comp_bg: "var(--fea-club-surface-raised)",
            comp_border: "var(--fea-btn-border)",
            clock_bg: "var(--fea-club-bg-dark)",
            clock_border: "var(--fea-glass-border)",
            clock_text: "#f8fafc",
            added_bg: "var(--fea-btn-bg)",
            added_text: "#f8fafc",
            frame_border: "var(--fea-glass-border)",
            wing_bg: "var(--fea-club-surface)",
            team_text: "#f8fafc",
            score_bg: "var(--fea-club-bg-dark)",
            score_border: "var(--fea-btn-border)",
            score_text: "#ffffff",
            sep_width: "10px",
            sep_height: "20px",
            sep_bg: "rgba(0, 0, 0, 0)",
            sep_text: "#94a3b8",
            sep_font_size: "15px",
            backdrop_css: r##"/* Lig Yayin Skorbord Plakalari: FEA Varsayilan */
#fea-tv-channel-bug.fea-tv-channel-bug {
    display: none;
    background-image: none;
}

#scorebar .fea-sb-comp-pod {
    display: flex;
    background-image: none;
}

#scorebar .fea-sb-clock-pod,
#scorebar #AdditionalTime.fea-sb-added-vis,
#scorebar .fea-sb-team-wing--home,
#scorebar #time-bar.fea-sb-score-pod,
#scorebar .fea-sb-team-wing--away {
    background-image: none;
}"##,
        }
    }
}

pub fn load_profiles(payload_dir: &Path) -> Result<Vec<ClubProfile>> {
    let path = payload_dir.join("club-profiles.json");
    let text = fs::read_to_string(&path).ctx(|| format!("Could not read {}", path.display()))?;
    let cat: ClubProfileCatalog = serde_json::from_str(&text)
        .map_err(|e| Error::other(format!("Invalid club-profiles.json: {e}")))?;
    Ok(cat.profiles)
}

pub fn find_profile<'a>(profiles: &'a [ClubProfile], slug_or_id: &str) -> Option<&'a ClubProfile> {
    let needle = slug_or_id.trim();
    profiles.iter().find(|p| {
        p.slug.eq_ignore_ascii_case(needle)
            || p.club_id
                .map(|id| id.to_string().eq_ignore_ascii_case(needle))
                .unwrap_or(false)
            || p.aliases.iter().any(|a| a.eq_ignore_ascii_case(needle))
    })
}

pub fn render_profile(profile: &ClubProfile) -> Result<RenderedTheme> {
    let p = &profile.palette;
    for (key, val) in [
        ("bgDark", &p.bg_dark),
        ("bg", &p.bg),
        ("surfaceDark", &p.surface_dark),
        ("surface", &p.surface),
        ("surfaceRaised", &p.surface_raised),
        ("surfaceLight", &p.surface_light),
        ("surfaceHover", &p.surface_hover),
        ("primary", &p.primary),
        ("secondary", &p.secondary),
        ("onPrimary", &p.on_primary),
    ] {
        validate_hex(key, val)?;
    }

    let league = profile
        .league
        .as_deref()
        .filter(|s| !s.trim().is_empty())
        .unwrap_or("ozel");

    let replacements = [
        ("{{NAME}}", profile.name.as_str()),
        ("{{SLUG}}", profile.slug.as_str()),
        ("{{LEAGUE}}", league),
        ("{{BG_DARK}}", p.bg_dark.as_str()),
        ("{{BG}}", p.bg.as_str()),
        ("{{SURFACE_DARK}}", p.surface_dark.as_str()),
        ("{{SURFACE}}", p.surface.as_str()),
        ("{{SURFACE_RAISED}}", p.surface_raised.as_str()),
        ("{{SURFACE_LIGHT}}", p.surface_light.as_str()),
        ("{{SURFACE_HOVER}}", p.surface_hover.as_str()),
        ("{{PRIMARY}}", p.primary.as_str()),
        ("{{SECONDARY}}", p.secondary.as_str()),
        ("{{ON_PRIMARY}}", p.on_primary.as_str()),
    ];

    let surface_panel = format_rgba(&p.surface_dark, "0.84")?;
    let surface_card = format_rgba(&p.surface, "0.88")?;
    let primary_a16 = format_rgba(&p.primary, "0.16")?;
    let scrim_primary = format_rgba(&p.bg_dark, "0.24")?;
    let scrim_secondary = format_rgba(&p.surface_dark, "0.58")?;
    let btn_bg = blend_hex(&p.bg_dark, 30, &p.surface_dark, 70)?;
    let btn_border = format_rgba(&p.primary, "0.46")?;
    let sb = scoreboard_preset_for_profile(profile);

    let mut theme = THEME_TEMPLATE.trim_end_matches('\n').to_string();
    let mut backdrop = BACKDROP_TEMPLATE.trim_end_matches('\n').to_string();
    for (k, v) in replacements {
        theme = theme.replace(k, v);
        backdrop = backdrop.replace(k, v);
    }
    for (k, v) in [
        ("{{SURFACE_PANEL}}", surface_panel.as_str()),
        ("{{SURFACE_CARD}}", surface_card.as_str()),
        ("{{PRIMARY_A16}}", primary_a16.as_str()),
        ("{{SCRIM_PRIMARY}}", scrim_primary.as_str()),
        ("{{SCRIM_SECONDARY}}", scrim_secondary.as_str()),
        ("{{BTN_BG}}", btn_bg.as_str()),
        ("{{BTN_BG_HOVER}}", p.surface_raised.as_str()),
        ("{{BTN_BG_ACTIVE}}", p.bg.as_str()),
        ("{{BTN_BORDER}}", btn_border.as_str()),
        ("{{HERO_ASSET}}", profile.hero_asset.as_str()),
        ("{{SB_PRESET_LABEL}}", sb.label),
        ("{{SB_RADIUS}}", sb.radius),
        ("{{SB_BOX_BORDER_W}}", sb.box_border_w),
        ("{{SB_CLOCK_W}}", sb.clock_w),
        ("{{SB_CLOCK_PAD_L}}", sb.clock_pad_l),
        ("{{SB_CLOCK_PAD_R}}", sb.clock_pad_r),
        ("{{SB_ADDED_LEFT}}", sb.added_left),
        ("{{SB_MATCH_OVERLAP}}", sb.match_overlap),
        ("{{SB_COMP_BG}}", sb.comp_bg),
        ("{{SB_COMP_BORDER}}", sb.comp_border),
        ("{{SB_CLOCK_BG}}", sb.clock_bg),
        ("{{SB_CLOCK_BORDER}}", sb.clock_border),
        ("{{SB_CLOCK_TEXT}}", sb.clock_text),
        ("{{SB_ADDED_BG}}", sb.added_bg),
        ("{{SB_ADDED_TEXT}}", sb.added_text),
        ("{{SB_FRAME_BORDER}}", sb.frame_border),
        ("{{SB_WING_BG}}", sb.wing_bg),
        ("{{SB_TEAM_TEXT}}", sb.team_text),
        ("{{SB_SCORE_BG}}", sb.score_bg),
        ("{{SB_SCORE_BORDER}}", sb.score_border),
        ("{{SB_SCORE_TEXT}}", sb.score_text),
        ("{{SB_SEP_WIDTH}}", sb.sep_width),
        ("{{SB_SEP_HEIGHT}}", sb.sep_height),
        ("{{SB_SEP_BG}}", sb.sep_bg),
        ("{{SB_SEP_TEXT}}", sb.sep_text),
        ("{{SB_SEP_FONT_SIZE}}", sb.sep_font_size),
        ("{{SCOREBOARD_BACKDROP}}", sb.backdrop_css),
    ] {
        theme = theme.replace(k, v);
        backdrop = backdrop.replace(k, v);
    }

    theme = theme.replace("\r\n", "\n");
    backdrop = backdrop.replace("\r\n", "\n");

    let forbidden_parent = [".", "./"].concat();
    let forbidden_font_def = ["-unity-font-", "definition"].concat();
    for content in [&theme, &backdrop] {
        if content.contains(&forbidden_parent) || content.contains(&forbidden_font_def) {
            return Err(Error::other("Forbidden USS pattern detected in rendered theme."));
        }
    }

    let theme_bytes = theme.into_bytes();
    let backdrop_bytes = backdrop.into_bytes();
    let theme_sha256 = util::sha256_bytes(&theme_bytes);
    let backdrop_sha256 = util::sha256_bytes(&backdrop_bytes);

    Ok(RenderedTheme {
        slug: profile.slug.clone(),
        theme_bytes,
        theme_sha256,
        backdrop_bytes,
        backdrop_sha256,
    })
}

pub fn detect_active_slug(skin_root: &Path) -> Option<String> {
    let theme_path = skin_root.join("fea-theme.uss");
    let text = fs::read_to_string(theme_path).ok()?;
    for line in text.lines() {
        if let Some(rest) = line.strip_prefix("/* Aktif Profil:") {
            if let Some(open) = rest.rfind('(') {
                if let Some(close) = rest[open + 1..].find(')') {
                    let slug = rest[open + 1..open + 1 + close].trim();
                    if !slug.is_empty() {
                        return Some(slug.to_string());
                    }
                }
            }
        }
        if line.contains(":root") {
            break;
        }
    }
    None
}

pub fn apply_profile_only(
    ctx: &Context<'_>,
    user_dir: &Path,
    game_root: Option<&Path>,
    payload_dir: Option<&Path>,
    profiles: &[ClubProfile],
    slug_or_id: &str,
    state: &mut State,
) -> Result<ClubProfile> {
    let running = game_root
        .map(process::game_running)
        .unwrap_or_else(process::any_game_running);
    if running {
        return Err(Error::GameRunning);
    }

    let skin_dir = plan::skin_dir(user_dir);
    if !skin_dir.is_dir() || !skin_dir.join("skin.json").is_file() {
        return Err(Error::other(
            "FEA-27 skin is not installed yet. Run Install first.",
        ));
    }

    let guard_path = skin_dir.join(guard::GUARD_REL_SKIN);
    if !guard::verify_guard_file(&guard_path) {
        return Err(Error::other(
            "Pre-profile stadium-city.uss guard check failed.",
        ));
    }

    let profile = find_profile(profiles, slug_or_id)
        .ok_or_else(|| Error::other(format!("Club profile not found: {slug_or_id}")))?
        .clone();
    let rendered = render_profile(&profile)?;

    // Sync any newly added club hero assets or updated skin stylesheets from the embedded payload
    // so users who upgrade Companion and click "Apply" directly without running "Reinstall" get
    // every new hero backdrop and USS update immediately (never touching stadium-city.uss).
    let mut synced_files = 0usize;
    if let Some(payload) = payload_dir {
        let payload_skin = payload.join("skin").join(crate::SKIN_FOLDER);
        synced_files = sync_payload_skin_tree(&payload_skin, &skin_dir)?;
    }

    let theme_target = skin_dir.join("fea-theme.uss");
    let backdrop_target = skin_dir.join("fea-backdrop.uss");
    let theme_bak = util::with_suffix(&theme_target, ".fea-bak");
    let backdrop_bak = util::with_suffix(&backdrop_target, ".fea-bak");

    if theme_target.is_file() {
        fs::copy(&theme_target, &theme_bak)
            .ctx(|| format!("Could not back up {}", theme_target.display()))?;
    }
    if backdrop_target.is_file() {
        fs::copy(&backdrop_target, &backdrop_bak)
            .ctx(|| format!("Could not back up {}", backdrop_target.display()))?;
    }

    let write_result = (|| -> Result<()> {
        util::write_atomic(&theme_target, &rendered.theme_bytes)?;
        util::write_atomic(&backdrop_target, &rendered.backdrop_bytes)?;

        if !guard::verify_guard_file(&guard_path) {
            return Err(Error::other(
                "Post-profile stadium-city.uss guard violation!",
            ));
        }
        let actual_theme = util::sha256_file(&theme_target, |_| {})?;
        let actual_backdrop = util::sha256_file(&backdrop_target, |_| {})?;
        if actual_theme != rendered.theme_sha256 || actual_backdrop != rendered.backdrop_sha256 {
            return Err(Error::other("Written theme SHA-256 verification failed."));
        }
        Ok(())
    })();

    if let Err(err) = write_result {
        if theme_bak.is_file() {
            let _ = util::rename_retry(&theme_bak, &theme_target);
        }
        if backdrop_bak.is_file() {
            let _ = util::rename_retry(&backdrop_bak, &backdrop_target);
        }
        return Err(err);
    }

    let _ = util::remove_file_retry(&theme_bak);
    let _ = util::remove_file_retry(&backdrop_bak);

    state.active_variant = Some(profile.slug.clone());
    state.save(&ctx.dirs)?;
    ctx.log(format!(
        "Applied club profile '{}' ({}) [synced={}, guard=MATCH, sha256={}...]",
        profile.name,
        profile.slug,
        synced_files,
        &rendered.theme_sha256[..12]
    ));
    Ok(profile)
}

fn sync_payload_skin_tree(payload_skin: &Path, live_skin: &Path) -> Result<usize> {
    if !payload_skin.is_dir() {
        return Ok(0);
    }
    let payload_guard = payload_skin.join(guard::GUARD_REL_SKIN);
    if !guard::verify_guard_file(&payload_guard) {
        return Err(Error::other(
            "Payload stadium-city.uss guard verification failed before sync.",
        ));
    }
    let mut synced = 0usize;
    sync_dir_recursive(payload_skin, payload_skin, live_skin, &mut synced)?;
    Ok(synced)
}

fn sync_dir_recursive(
    root: &Path,
    src_dir: &Path,
    dst_dir: &Path,
    synced: &mut usize,
) -> Result<()> {
    fs::create_dir_all(dst_dir).ctx(|| format!("Could not create {}", dst_dir.display()))?;
    for entry in fs::read_dir(src_dir).ctx(|| format!("Could not read {}", src_dir.display()))? {
        let entry = entry.ctx(|| format!("Could not inspect {}", src_dir.display()))?;
        let src_path = entry.path();
        let dst_path = dst_dir.join(entry.file_name());
        if src_path.is_dir() {
            sync_dir_recursive(root, &src_path, &dst_path, synced)?;
            continue;
        }
        let rel = src_path
            .strip_prefix(root)
            .unwrap_or(&src_path)
            .to_string_lossy()
            .replace('\\', "/");
        if rel == "fea-theme.uss"
            || rel == "fea-backdrop.uss"
            || rel == guard::GUARD_REL_SKIN
        {
            continue;
        }
        let needs_copy = if !dst_path.is_file() {
            true
        } else {
            let src_len = fs::metadata(&src_path).map(|m| m.len()).unwrap_or(0);
            let dst_len = fs::metadata(&dst_path).map(|m| m.len()).unwrap_or(u64::MAX);
            if src_len != dst_len {
                true
            } else {
                util::sha256_file(&src_path, |_| {}).ok()
                    != util::sha256_file(&dst_path, |_| {}).ok()
            }
        };
        if needs_copy {
            let bytes = fs::read(&src_path)
                .ctx(|| format!("Could not read {}", src_path.display()))?;
            util::write_atomic(&dst_path, &bytes)?;
            *synced += 1;
        }
    }
    Ok(())
}

fn validate_hex(key: &str, value: &str) -> Result<()> {
    let valid = value.len() == 7
        && value.starts_with('#')
        && value[1..].bytes().all(|b| b.is_ascii_hexdigit());
    if !valid {
        return Err(Error::other(format!("Invalid palette hex ({key}): '{value}'")));
    }
    Ok(())
}

fn format_rgba(hex: &str, alpha: &str) -> Result<String> {
    validate_hex("rgba", hex)?;
    let r = u8::from_str_radix(&hex[1..3], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex}")))?;
    let g = u8::from_str_radix(&hex[3..5], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex}")))?;
    let b = u8::from_str_radix(&hex[5..7], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex}")))?;
    Ok(format!("rgba({r}, {g}, {b}, {alpha})"))
}

fn blend_hex(hex_a: &str, weight_a: u32, hex_b: &str, weight_b: u32) -> Result<String> {
    validate_hex("blend_a", hex_a)?;
    validate_hex("blend_b", hex_b)?;
    let ra = u32::from_str_radix(&hex_a[1..3], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex_a}")))?;
    let ga = u32::from_str_radix(&hex_a[3..5], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex_a}")))?;
    let ba = u32::from_str_radix(&hex_a[5..7], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex_a}")))?;
    let rb = u32::from_str_radix(&hex_b[1..3], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex_b}")))?;
    let gb = u32::from_str_radix(&hex_b[3..5], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex_b}")))?;
    let bb = u32::from_str_radix(&hex_b[5..7], 16)
        .map_err(|_| Error::other(format!("Invalid hex: {hex_b}")))?;
    let total = weight_a + weight_b;
    let r = (ra * weight_a + rb * weight_b) / total;
    let g = (ga * weight_a + gb * weight_b) / total;
    let b = (ba * weight_a + bb * weight_b) / total;
    Ok(format!("#{r:02x}{g:02x}{b:02x}"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn renders_83_profiles_and_matches_trabzonspor_hashes() {
        let manifest_dir = Path::new(env!("CARGO_MANIFEST_DIR"));
        let catalog_path = manifest_dir
            .join("..")
            .join("..")
            .join("..")
            .join("src")
            .join("config")
            .join("club-profiles.json");
        if !catalog_path.is_file() {
            return;
        }
        let text = fs::read_to_string(&catalog_path).unwrap();
        let cat: ClubProfileCatalog = serde_json::from_str(&text).unwrap();
        assert_eq!(cat.profiles.len(), 106);

        for profile in &cat.profiles {
            let rendered = render_profile(profile).unwrap();
            assert!(!rendered.theme_bytes.starts_with(&[0xEF, 0xBB, 0xBF]));
            assert!(!rendered.backdrop_bytes.starts_with(&[0xEF, 0xBB, 0xBF]));
        }

        let ts = find_profile(&cat.profiles, "trabzonspor-firtina").unwrap();
        let rendered = render_profile(ts).unwrap();
        assert_eq!(
            rendered.theme_sha256,
            "2684c52d7c7b9c6411f9568d0320a084339125e0892953ef373ad00ae82d4945"
        );
        assert_eq!(
            rendered.backdrop_sha256,
            "4c2baa984c2820bfcf8ccafb23a83746d728bd9888565da2b8e874d9f37cafc9"
        );
    }
}
