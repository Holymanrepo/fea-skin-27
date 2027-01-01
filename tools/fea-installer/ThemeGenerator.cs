using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace FEAInstaller
{
    internal sealed class RenderedTheme
    {
        public string Slug { get; init; } = "";
        public byte[] ThemeBytes { get; init; } = Array.Empty<byte>();
        public string ThemeSha256 { get; init; } = "";
        public byte[] BackdropBytes { get; init; } = Array.Empty<byte>();
        public string BackdropSha256 { get; init; } = "";
    }

    internal static class ThemeGenerator
    {
        private static readonly UTF8Encoding Utf8NoBom = new(false);
        private static readonly Regex HexColorRegex = new(@"^#[0-9a-fA-F]{6}$", RegexOptions.Compiled);
        private static readonly Regex ActiveSlugRegex = new(@"Aktif Profil:.*?\(([a-z0-9-]+)\)", RegexOptions.Compiled | RegexOptions.IgnoreCase);

        private const string ThemeTemplate =
@"/* Fea Skin 27 - Kulup Paleti & Tema Token Koprusu (Clean Room) */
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
}";

        private const string BackdropTemplate =
@"/* Fea Skin 27 - Kok Duzey Ince Kulup Backdrop Katmani (3D Mac ve Stadyum Guvenli) */
/* Aktif Profil: {{NAME}} ({{SLUG}}) | Hero: {{HERO_ASSET}} */

/* Kademe 1 - Tam Gorsel Gecis & Mac Girisi */
#intro-panel,
.startScreen_background_texuture,
.panel-fade #Background.modal-sheet-background,
#fullscreen-center.panel-fade,
BindingRoot.panel-fade > .row-direction-normal {
    background-color: var(--fea-bg-0);
    background-image: url(""{{HERO_ASSET}}"");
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
    background-image: url(""{{HERO_ASSET}}"");
    -unity-background-scale-mode: scale-and-crop;
    -unity-background-image-tint-color: rgba(180, 195, 215, 0.25);
}

/* Kademe 3 - GameWorld Koku (3D Mac / FEA TV / Muzo izolasyonu) */
#GameWorldBackground {
    background-color: var(--fea-bg-1);
    background-image: url(""{{HERO_ASSET}}"");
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
}";

        public static RenderedTheme Render(ClubProfile profile)
        {
            if (profile == null) throw new ArgumentNullException(nameof(profile));
            var p = profile.Palette ?? throw new InvalidOperationException("Profil paleti eksik.");

            ValidateHex("bgDark", p.BgDark);
            ValidateHex("bg", p.Bg);
            ValidateHex("surfaceDark", p.SurfaceDark);
            ValidateHex("surface", p.Surface);
            ValidateHex("surfaceRaised", p.SurfaceRaised);
            ValidateHex("surfaceLight", p.SurfaceLight);
            ValidateHex("surfaceHover", p.SurfaceHover);
            ValidateHex("primary", p.Primary);
            ValidateHex("secondary", p.Secondary);
            ValidateHex("onPrimary", p.OnPrimary);

            var tokens = new Dictionary<string, string>(StringComparer.Ordinal)
            {
                ["{{NAME}}"] = profile.Name,
                ["{{SLUG}}"] = profile.Slug,
                ["{{LEAGUE}}"] = string.IsNullOrWhiteSpace(profile.League) ? "ozel" : profile.League!,
                ["{{BG_DARK}}"] = p.BgDark,
                ["{{BG}}"] = p.Bg,
                ["{{SURFACE_DARK}}"] = p.SurfaceDark,
                ["{{SURFACE}}"] = p.Surface,
                ["{{SURFACE_RAISED}}"] = p.SurfaceRaised,
                ["{{SURFACE_LIGHT}}"] = p.SurfaceLight,
                ["{{SURFACE_HOVER}}"] = p.SurfaceHover,
                ["{{PRIMARY}}"] = p.Primary,
                ["{{SECONDARY}}"] = p.Secondary,
                ["{{ON_PRIMARY}}"] = p.OnPrimary,
                ["{{SURFACE_PANEL}}"] = FormatRgba(p.SurfaceDark, 0.84),
                ["{{SURFACE_CARD}}"] = FormatRgba(p.Surface, 0.88),
                ["{{PRIMARY_A16}}"] = FormatRgba(p.Primary, 0.16),
                ["{{SCRIM_PRIMARY}}"] = FormatRgba(p.BgDark, 0.24),
                ["{{SCRIM_SECONDARY}}"] = FormatRgba(p.SurfaceDark, 0.58),
                ["{{HERO_ASSET}}"] = profile.HeroAsset
            };

            string themeContent = ExpandTemplate(ThemeTemplate, tokens);
            string backdropContent = ExpandTemplate(BackdropTemplate, tokens);

            string forbiddenParent = "." + "./";
            string forbiddenFontDef = "-unity-font-" + "definition";
            if (themeContent.Contains(forbiddenParent, StringComparison.Ordinal) ||
                themeContent.Contains(forbiddenFontDef, StringComparison.Ordinal) ||
                backdropContent.Contains(forbiddenParent, StringComparison.Ordinal) ||
                backdropContent.Contains(forbiddenFontDef, StringComparison.Ordinal))
            {
                throw new InvalidOperationException("Yasakli USS deseni tespit edildi.");
            }

            byte[] themeBytes = Utf8NoBom.GetBytes(themeContent);
            byte[] backdropBytes = Utf8NoBom.GetBytes(backdropContent);
            if ((themeBytes.Length > 0 && themeBytes[0] == 0xEF) || (backdropBytes.Length > 0 && backdropBytes[0] == 0xEF))
                throw new InvalidOperationException("UTF-8 BOM tespit edildi.");

            return new RenderedTheme
            {
                Slug = profile.Slug,
                ThemeBytes = themeBytes,
                ThemeSha256 = HashBytes(themeBytes),
                BackdropBytes = backdropBytes,
                BackdropSha256 = HashBytes(backdropBytes)
            };
        }

        public static string? DetectActiveSlug(string skinRootDir)
        {
            try
            {
                string themePath = Path.Combine(skinRootDir, "fea-theme.uss");
                if (!File.Exists(themePath)) return null;
                foreach (string line in File.ReadLines(themePath, Utf8NoBom))
                {
                    var m = ActiveSlugRegex.Match(line);
                    if (m.Success) return m.Groups[1].Value;
                    if (line.Contains(":root", StringComparison.Ordinal)) break;
                }
            }
            catch { }
            return null;
        }

        private static void ValidateHex(string key, string? value)
        {
            if (string.IsNullOrWhiteSpace(value) || !HexColorRegex.IsMatch(value))
                throw new InvalidOperationException($"Gecersiz palet rengi ({key}): '{value}'");
        }

        private static string FormatRgba(string hex, double alpha)
        {
            string h = hex.TrimStart('#');
            int r = Convert.ToInt32(h.Substring(0, 2), 16);
            int g = Convert.ToInt32(h.Substring(2, 2), 16);
            int b = Convert.ToInt32(h.Substring(4, 2), 16);
            string a = alpha.ToString(CultureInfo.InvariantCulture);
            return $"rgba({r}, {g}, {b}, {a})";
        }

        private static string ExpandTemplate(string template, Dictionary<string, string> tokens)
        {
            string result = template;
            foreach (var kv in tokens)
                result = result.Replace(kv.Key, kv.Value, StringComparison.Ordinal);
            return result.Replace("\r\n", "\n", StringComparison.Ordinal).Replace("\r", "\n", StringComparison.Ordinal);
        }

        private static string HashBytes(byte[] bytes)
        {
            byte[] hash = SHA256.HashData(bytes);
            return Convert.ToHexString(hash).ToLowerInvariant();
        }
    }
}
