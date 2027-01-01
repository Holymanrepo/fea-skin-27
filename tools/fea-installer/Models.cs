using System;
using System.Collections.Generic;

namespace FEAInstaller
{
    internal static class InstallerConstants
    {
        public const string Version = "0.2.0";
        public const string AppTitle = "FEA-27 Companion";
        public const string Contact = "X: @femrealbayrak";
        public const string GuardRelative = "skin/fea-27/modules/stadium-city.uss";
        public const string GuardExpectedHash = "65962528C19937BFE28886E691E85C68DD180DE603DCCE71DBBA79F31C4529E6";

        public static readonly string[] PlanBundles =
        {
            "ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle",
            "ui-tileslayouts_assets_all.bundle",
            "ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle",
            "ui-visualtreeassets_assets_introvisualtreeassetpreload.bundle",
            "ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
        };
    }

    internal sealed class ManifestGuard
    {
        public string Path { get; set; } = "";
        public string Sha256 { get; set; } = "";
    }

    internal sealed class ManifestFile
    {
        public string Path { get; set; } = "";
        public long Size { get; set; }
        public string Sha256 { get; set; } = "";
    }

    internal sealed class PayloadManifest
    {
        public int Schema { get; set; }
        public string Version { get; set; } = "";
        public string Contact { get; set; } = "";
        public ManifestGuard Guard { get; set; } = new();
        public List<ManifestFile> Files { get; set; } = new();
    }

    internal sealed class ClubPalette
    {
        public string BgDark { get; set; } = "#040814";
        public string Bg { get; set; } = "#070f26";
        public string SurfaceDark { get; set; } = "#0b1638";
        public string Surface { get; set; } = "#11214f";
        public string SurfaceRaised { get; set; } = "#182e6b";
        public string SurfaceLight { get; set; } = "#213e8c";
        public string SurfaceHover { get; set; } = "#2c50b0";
        public string Primary { get; set; } = "#ffd100";
        public string Secondary { get; set; } = "#3b82f6";
        public string OnPrimary { get; set; } = "#060c1f";
    }

    internal sealed class ClubProfile
    {
        public string Slug { get; set; } = "";
        public string Name { get; set; } = "";
        public string Category { get; set; } = "club";
        public int? ClubId { get; set; }
        public int? StadiumId { get; set; }
        public string? League { get; set; }
        public List<string> Aliases { get; set; } = new();
        public ClubPalette Palette { get; set; } = new();
        public string HeroAsset { get; set; } = "";

        public string LeagueDisplay =>
            string.IsNullOrWhiteSpace(League)
                ? (Category.Equals("signature", StringComparison.OrdinalIgnoreCase) ? "imza" : "ozel")
                : League!;
    }

    internal sealed class ClubProfileCatalog
    {
        public int SchemaVersion { get; set; }
        public List<string> PaletteKeys { get; set; } = new();
        public List<ClubProfile> Profiles { get; set; } = new();
    }

    internal sealed class AppPaths
    {
        public string ExePath { get; set; } = "";
        public string ExeDir { get; set; } = "";
        public string PayloadDir { get; set; } = "";
        public string GameDir { get; set; } = "";
        public string BundleDir { get; set; } = "";
        public string UserDir { get; set; } = "";
        public string SkinsDir { get; set; } = "";
        public string FeaSkinDir { get; set; } = "";
        public string HollymanSkinDir { get; set; } = "";
        public string GtaTargetDir { get; set; } = "";
        public string StateDir { get; set; } = "";
        public string BackupDir { get; set; } = "";
        public string OriginalsDir { get; set; } = "";
        public string LogFile { get; set; } = "";
        public string StateFile { get; set; } = "";
        public string JournalFile { get; set; } = "";
        public string DesktopShortcutPath { get; set; } = "";
    }

    internal sealed class InstallOptions
    {
        public bool InstallGtaSkin { get; set; } = true;
        public string? ClubSlug { get; set; }
        public bool CreateDesktopShortcut { get; set; }
        public bool TakeBundleSnapshot { get; set; } = true;
    }

    internal sealed class EnvironmentStatus
    {
        public bool FmRunning { get; set; }
        public string GameDir { get; set; } = "";
        public bool GameDirValid { get; set; }
        public bool BundleDirWritable { get; set; }
        public bool SkinsDirWritable { get; set; }
        public bool PayloadFound { get; set; }
        public bool ManifestValid { get; set; }
        public int ManifestFileCount { get; set; }
        public bool PayloadGuardMatch { get; set; }
        public bool FeaInstalled { get; set; }
        public bool LiveGuardMatch { get; set; }
        public bool GtaPayloadAvailable { get; set; }
        public bool GtaInstalled { get; set; }
        public bool HollymanInstalled { get; set; }
        public string ConflictNote { get; set; } = "";
        public bool SnapshotAvailable { get; set; }
        public int SnapshotBundleCount { get; set; }
        public int ProfileCount { get; set; }
        public string? ActiveProfileSlug { get; set; }
        public bool DesktopShortcutExists { get; set; }
        public List<string> Issues { get; set; } = new();
    }
}
