using System;
using System.IO;
using System.Linq;
using System.Text;

namespace FEAInstaller
{
    internal static class CliRunner
    {
        private static readonly string FeaLogo = @"
  ███████╗███████╗ █████╗     ███████╗██╗  ██╗██╗███╗   ██╗
  ██╔════╝██╔════╝██╔══██╗    ██╔════╝██║ ██╔╝██║████╗  ██║
  █████╗  █████╗  ███████║    ███████╗█████╔╝ ██║██╔██╗ ██║
  ██╔══╝  ██╔══╝  ██╔══██║         ██║██╔═██╗ ██║██║╚██╗██║
  ██║     ███████╗██║  ██║    ███████║██║  ██╗██║██║ ╚████║
  ╚═╝     ╚══════╝╚═╝  ╚═╝    ╚══════╝╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝";

        public static int Run(string[] args)
        {
            try { Console.OutputEncoding = Encoding.UTF8; } catch { }

            if (HasFlag(args, "--version", "-v"))
            {
                Console.WriteLine(InstallerConstants.Version);
                return 0;
            }

            if (HasFlag(args, "--help", "-h"))
            {
                PrintHelp();
                return 0;
            }

            string? cliGameDir = GetArgValue(args, "--game-dir");
            string? profileSlug = GetArgValue(args, "--profile") ?? GetArgValue(args, "--apply-profile");
            bool installGta = HasFlag(args, "--gta");
            bool createShortcut = HasFlag(args, "--shortcut");

            Console.WriteLine(FeaLogo);
            Console.WriteLine($"  {InstallerConstants.AppTitle} v{InstallerConstants.Version} | {InstallerConstants.Contact}");
            Console.WriteLine();

            var p = InstallerEngine.BuildPaths(cliGameDir);
            var profiles = InstallerEngine.LoadProfiles(p.PayloadDir);

            ClubProfile? ResolveSelectedProfile(string? slugOrId)
            {
                if (string.IsNullOrWhiteSpace(slugOrId)) return null;
                return profiles.FirstOrDefault(pr =>
                    pr.Slug.Equals(slugOrId, StringComparison.OrdinalIgnoreCase) ||
                    (pr.ClubId.HasValue && pr.ClubId.Value.ToString().Equals(slugOrId, StringComparison.OrdinalIgnoreCase)) ||
                    pr.Aliases.Any(a => a.Equals(slugOrId, StringComparison.OrdinalIgnoreCase)));
            }

            // Non-interactive status / preflight check
            if (HasFlag(args, "--status"))
            {
                if (InstallerEngine.IsGameRunning())
                {
                    Console.WriteLine("BLOCKED: fm.exe running");
                    InstallerEngine.Log(p.LogFile, "CLI --status BLOCKED: fm.exe running");
                    return 2;
                }
                bool payloadOk = InstallerEngine.VerifyPayloadFull(p, out var manifest, out var errs);
                var env = InstallerEngine.Inspect(p, deepHashPayload: false);
                InstallerEngine.Log(p.LogFile, $"CLI --status check: payload={payloadOk}, guard={env.PayloadGuardMatch}, profiles={profiles.Count}, conflict={env.ConflictNote}");

                Console.WriteLine($"VERSION: {InstallerConstants.Version}");
                Console.WriteLine($"CONTACT: {InstallerConstants.Contact}");
                Console.WriteLine($"FM_RUNNING: {env.FmRunning}");
                Console.WriteLine($"GAME_DIR: {(string.IsNullOrEmpty(p.GameDir) ? "(not found)" : p.GameDir)}");
                Console.WriteLine($"STATE_DIR: {p.StateDir}");
                Console.WriteLine($"PROFILES: {profiles.Count}");
                Console.WriteLine($"MANIFEST_FILES: {manifest?.Files.Count ?? 0}");
                Console.WriteLine($"PAYLOAD_SHA256_OK: {payloadOk}");
                Console.WriteLine($"GUARD_MATCH: {env.PayloadGuardMatch}");
                Console.WriteLine($"CONFLICT: {env.ConflictNote}");
                if (!payloadOk)
                {
                    foreach (string e in errs.Take(10)) Console.WriteLine("  ERROR: " + e);
                    return 3;
                }
                return 0;
            }

            if (HasFlag(args, "--list-profiles"))
            {
                foreach (var pr in profiles)
                    Console.WriteLine($"{pr.Slug,-30} | {pr.LeagueDisplay,-16} | ClubId={(pr.ClubId?.ToString() ?? "-"),-8} | {pr.Name}");
                Console.WriteLine($"Toplam: {profiles.Count} profil");
                return 0;
            }

            // Direct non-interactive actions
            if (HasFlag(args, "--install"))
            {
                ClubProfile? sel = null;
                if (!string.IsNullOrWhiteSpace(profileSlug))
                {
                    sel = ResolveSelectedProfile(profileSlug);
                    if (sel == null)
                    {
                        Console.WriteLine($"HATA: Kulup profili bulunamadi: {profileSlug}");
                        return 5;
                    }
                }
                return InstallerEngine.Install(
                    p,
                    new InstallOptions
                    {
                        InstallGtaSkin = true,
                        ClubSlug = sel?.Slug,
                        CreateDesktopShortcut = createShortcut,
                        TakeBundleSnapshot = true
                    },
                    sel,
                    Console.WriteLine);
            }

            if (GetArgValue(args, "--apply-profile") is string onlySlug)
            {
                var sel = ResolveSelectedProfile(onlySlug);
                if (sel == null)
                {
                    Console.WriteLine($"HATA: Kulup profili bulunamadi: {onlySlug}");
                    return 5;
                }
                return InstallerEngine.ApplyProfileOnly(p, sel, Console.WriteLine);
            }

            if (HasFlag(args, "--snapshot"))
                return InstallerEngine.TakeSnapshot(p, overwriteExisting: HasFlag(args, "--force"), Console.WriteLine);

            if (HasFlag(args, "--restore"))
                return InstallerEngine.RestoreSnapshot(p, Console.WriteLine);

            if (HasFlag(args, "--uninstall"))
                return InstallerEngine.Uninstall(p, removeGtaSkin: installGta, Console.WriteLine);

            // Interactive CLI fallback (--cli with no subcommand)
            if (InstallerEngine.IsGameRunning())
            {
                Console.WriteLine("HATA: FM27 (fm.exe) acik! Lutfen once oyunu kapatin.");
                InstallerEngine.Log(p.LogFile, "CLI BLOCKED: fm.exe running");
                return 2;
            }

            if (!InstallerEngine.VerifyPayloadFull(p, out var mf, out var verifyErrors) || mf == null)
            {
                Console.WriteLine("HATA: Payload SHA-256 / guard on kontrolu basarisiz:");
                foreach (string e in verifyErrors.Take(10)) Console.WriteLine("  - " + e);
                return 3;
            }

            bool hollyman = Directory.Exists(p.HollymanSkinDir);
            string conflict = InstallerEngine.GetConflictNote(hollyman);
            Console.WriteLine($"  FM27 Yolu : {(string.IsNullOrEmpty(p.GameDir) ? "(Bulunamadi)" : p.GameDir)}");
            Console.WriteLine($"  Payload   : {mf.Files.Count} dosya SHA-256 OK | Guard MATCH");
            Console.WriteLine($"  Profiller : {profiles.Count} kulup/imza profili hazir");
            Console.WriteLine($"  Yan Yana  : {conflict}");
            Console.WriteLine();
            Console.WriteLine("Secim:");
            Console.WriteLine("  1. Install (FEA-27 Core + Kulup Temasi + Otomatik GTA Skin)");
            Console.WriteLine($"  2. Sadece Kulup Temasi Degistir ({profiles.Count} profil — Dunya Ligleri & GTA Skin)");
            Console.WriteLine("  3. Snapshot Al / Bundle Restore");
            Console.WriteLine("  4. Uninstall (skin dosyalarini kaldir)");
            Console.WriteLine("  0. Cikis");
            Console.Write("Secim: ");
            string choice = Console.ReadLine()?.Trim() ?? "0";

            switch (choice)
            {
                case "1":
                {
                    Console.Write($"  Kulup slug veya ID (bos = varsayilan, toplam {profiles.Count}): ");
                    string? rawProf = Console.ReadLine()?.Trim();
                    ClubProfile? chosen = string.IsNullOrEmpty(rawProf) ? null : ResolveSelectedProfile(rawProf);
                    if (!string.IsNullOrEmpty(rawProf) && chosen == null)
                    {
                        Console.WriteLine($"  HATA: Profil bulunamadi: {rawProf}");
                        return 5;
                    }
                    Console.Write("  Masaustu kisayolu (.lnk) olusturulsun mu? (e/h): ");
                    bool lnk = Console.ReadLine()?.Trim().Equals("e", StringComparison.OrdinalIgnoreCase) == true;

                    return InstallerEngine.Install(
                        p,
                        new InstallOptions
                        {
                            InstallGtaSkin = true,
                            ClubSlug = chosen?.Slug,
                            CreateDesktopShortcut = lnk,
                            TakeBundleSnapshot = true
                        },
                        chosen,
                        Console.WriteLine);
                }
                case "2":
                {
                    Console.Write("  Kulup slug veya ClubId girin: ");
                    string? rawProf = Console.ReadLine()?.Trim();
                    var chosen = ResolveSelectedProfile(rawProf);
                    if (chosen == null)
                    {
                        Console.WriteLine("  HATA: Gecerli bir kulup profili bulunamadi.");
                        return 5;
                    }
                    return InstallerEngine.ApplyProfileOnly(p, chosen, Console.WriteLine);
                }
                case "3":
                {
                    Console.Write("  [S]napshot Al / [R]estore Geri Yukle? (s/r): ");
                    string sr = Console.ReadLine()?.Trim().ToLowerInvariant() ?? "";
                    return sr == "s"
                        ? InstallerEngine.TakeSnapshot(p, false, Console.WriteLine)
                        : InstallerEngine.RestoreSnapshot(p, Console.WriteLine);
                }
                case "4":
                    return InstallerEngine.Uninstall(p, removeGtaSkin: false, Console.WriteLine);
                default:
                    Console.WriteLine("Cikis.");
                    return 0;
            }
        }

        private static void PrintHelp()
        {
            Console.WriteLine($"{InstallerConstants.AppTitle} v{InstallerConstants.Version} | {InstallerConstants.Contact}");
            Console.WriteLine("Kullanim:");
            Console.WriteLine("  FEA-27-Setup.exe                         Pencere tabanli Companion arayuzunu acar");
            Console.WriteLine("  FEA-27-Setup.exe --cli [secenekler]      Konsol (CLI) modunda calistirir");
            Console.WriteLine();
            Console.WriteLine("CLI Secenekleri:");
            Console.WriteLine("  --game-dir <FM27 Content yolu>           FM27 kurulum dizinini manuel belirtir (veya FEA27_GAME_DIR)");
            Console.WriteLine("  --status                                 fm.exe, payload SHA-256, guard ve profil durumunu dogrular");
            Console.WriteLine($"  --list-profiles                          club-profiles.json icindeki {InstallerConstants.AppTitle} profillerini listeler");
            Console.WriteLine("  --install [--profile <slug>] [--gta] [--shortcut]");
            Console.WriteLine("  --apply-profile <slug|clubId>            Kurulu fea-27 uzerinde secili temayi atomik uygular");
            Console.WriteLine("  --snapshot [--force]                     5 oyun bundle snapshot yedegini alir");
            Console.WriteLine("  --restore                                Snapshot bundle yedegini geri yukler");
            Console.WriteLine("  --uninstall [--gta]                      FEA-27 skin (ve opsiyonel GTA Skin) kaldirir");
            Console.WriteLine("  --version | --help");
        }

        private static bool HasFlag(string[] args, params string[] names) =>
            args.Any(a => names.Any(n => a.Equals(n, StringComparison.OrdinalIgnoreCase)));

        private static string? GetArgValue(string[] args, string flag)
        {
            for (int i = 0; i < args.Length - 1; i++)
            {
                if (args[i].Equals(flag, StringComparison.OrdinalIgnoreCase))
                    return args[i + 1];
            }
            return null;
        }
    }
}
