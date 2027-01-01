using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.Win32;

namespace FEAInstaller
{
    internal static class InstallerEngine
    {
        public static readonly UTF8Encoding Utf8NoBom = new(false);
        public static readonly JsonSerializerOptions JsonOpts = new()
        {
            PropertyNameCaseInsensitive = true,
            WriteIndented = true
        };

        private static readonly Regex VdfPathRegex = new(@"""path""\s+""([^""]+)""", RegexOptions.Compiled | RegexOptions.IgnoreCase);

        public static AppPaths BuildPaths(string? manualGameDir = null)
        {
            string exePath = !string.IsNullOrEmpty(Environment.ProcessPath)
                ? Environment.ProcessPath!
                : Path.Combine(AppContext.BaseDirectory, "FEA-27-Setup.exe");
            string exeDir = Path.GetDirectoryName(exePath) ?? AppContext.BaseDirectory;

            string stateDir = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "FEA-27 Installer");
            string stateFile = Path.Combine(stateDir, "state.json");

            string payloadDir = Path.Combine(exeDir, "payload");
            if (!Directory.Exists(payloadDir))
            {
                string? savedPayload = TryReadStateString(stateFile, "payloadDir");
                if (!string.IsNullOrWhiteSpace(savedPayload) && Directory.Exists(savedPayload))
                    payloadDir = savedPayload!;
            }

            string userProfile = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
            string userDir = Path.Combine(userProfile, "Documents", "Sports Interactive", "Football Manager 27");
            string skinsDir = Path.Combine(userDir, "skins");
            string desktopDir = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);

            var paths = new AppPaths
            {
                ExePath = exePath,
                ExeDir = exeDir,
                PayloadDir = payloadDir,
                UserDir = userDir,
                SkinsDir = skinsDir,
                FeaSkinDir = Path.Combine(skinsDir, "fea-27"),
                HollymanSkinDir = Path.Combine(skinsDir, "hollyman-27"),
                GtaTargetDir = Path.Combine(userDir, "graphics", "gta-skin"),
                StateDir = stateDir,
                BackupDir = Path.Combine(stateDir, "backups"),
                OriginalsDir = Path.Combine(stateDir, "backups", "originals"),
                LogFile = Path.Combine(stateDir, "logs", "install.log"),
                StateFile = stateFile,
                JournalFile = Path.Combine(stateDir, "journal.json"),
                DesktopShortcutPath = Path.Combine(desktopDir, "FEA-27 Companion.lnk")
            };

            EnsureStateFolders(paths);
            ApplyGameDir(paths, string.IsNullOrWhiteSpace(manualGameDir)
                ? ResolveGameDir(null, stateFile)
                : (NormalizeGameDir(manualGameDir) ?? manualGameDir.Trim()));
            return paths;
        }

        public static void EnsureStateFolders(AppPaths p)
        {
            Directory.CreateDirectory(p.StateDir);
            Directory.CreateDirectory(p.BackupDir);
            Directory.CreateDirectory(Path.GetDirectoryName(p.LogFile)!);
        }

        public static void ApplyGameDir(AppPaths p, string? candidate)
        {
            string? normalized = NormalizeGameDir(candidate);
            if (!string.IsNullOrEmpty(normalized))
            {
                p.GameDir = normalized!;
                p.BundleDir = Path.Combine(normalized!, "fm_Data", "StreamingAssets", "aa", "StandaloneWindows64");
            }
            else
            {
                p.GameDir = candidate?.Trim() ?? "";
                p.BundleDir = "";
            }
        }

        public static string? NormalizeGameDir(string? candidate)
        {
            if (string.IsNullOrWhiteSpace(candidate)) return null;
            try
            {
                string trimmed = candidate.Trim().Trim('"');
                if (File.Exists(trimmed) && Path.GetFileName(trimmed).Equals("fm.exe", StringComparison.OrdinalIgnoreCase))
                    trimmed = Path.GetDirectoryName(trimmed) ?? trimmed;

                trimmed = trimmed.TrimEnd('\\', '/');
                string content = Directory.Exists(Path.Combine(trimmed, "fm_Data"))
                    ? trimmed
                    : Path.Combine(trimmed, "Content");

                if (File.Exists(Path.Combine(content, "fm.exe")) &&
                    Directory.Exists(Path.Combine(content, "fm_Data", "StreamingAssets", "aa", "StandaloneWindows64")))
                {
                    return content;
                }
            }
            catch { }
            return null;
        }

        public static string ResolveGameDir(string? manualOverride, string stateFile)
        {
            var candidates = new List<string>();
            if (!string.IsNullOrWhiteSpace(manualOverride))
                candidates.Add(manualOverride!);

            string? envDir = Environment.GetEnvironmentVariable("FEA27_GAME_DIR");
            if (!string.IsNullOrWhiteSpace(envDir))
                candidates.Add(envDir!);

            string? savedGameDir = TryReadStateString(stateFile, "gameDir");
            if (!string.IsNullOrWhiteSpace(savedGameDir))
                candidates.Add(savedGameDir!);

            // Steam registry + libraryfolders.vdf discovery
            foreach (string steamRoot in DiscoverSteamRoots())
            {
                candidates.Add(Path.Combine(steamRoot, "steamapps", "common", "Football Manager 27"));
                string vdf = Path.Combine(steamRoot, "steamapps", "libraryfolders.vdf");
                if (File.Exists(vdf))
                {
                    try
                    {
                        foreach (Match m in VdfPathRegex.Matches(File.ReadAllText(vdf, Utf8NoBom)))
                        {
                            string libPath = m.Groups[1].Value.Replace(@"\\", @"\");
                            candidates.Add(Path.Combine(libPath, "steamapps", "common", "Football Manager 27"));
                        }
                    }
                    catch { }
                }
            }

            // Fixed drives standard locations (no hardcoded username or machine drive)
            try
            {
                foreach (var drive in DriveInfo.GetDrives().Where(d => d.IsReady && d.DriveType == DriveType.Fixed))
                {
                    string root = drive.RootDirectory.FullName;
                    candidates.Add(Path.Combine(root, "XboxGames", "Football Manager 27", "Content"));
                    candidates.Add(Path.Combine(root, "Program Files", "XboxGames", "Football Manager 27", "Content"));
                    candidates.Add(Path.Combine(root, "SteamLibrary", "steamapps", "common", "Football Manager 27"));
                    candidates.Add(Path.Combine(root, "Program Files (x86)", "Steam", "steamapps", "common", "Football Manager 27"));
                    candidates.Add(Path.Combine(root, "Program Files", "Steam", "steamapps", "common", "Football Manager 27"));
                }
            }
            catch { }

            // Windows Uninstall registry
            foreach (var root in new[] { Registry.CurrentUser, Registry.LocalMachine })
            {
                foreach (string regPath in new[]
                {
                    @"Software\Microsoft\Windows\CurrentVersion\Uninstall",
                    @"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
                })
                {
                    try
                    {
                        using var uninstallBase = root.OpenSubKey(regPath);
                        if (uninstallBase == null) continue;
                        foreach (string subName in uninstallBase.GetSubKeyNames())
                        {
                            using var sub = uninstallBase.OpenSubKey(subName);
                            string? display = sub?.GetValue("DisplayName") as string;
                            string? location = sub?.GetValue("InstallLocation") as string;
                            if (display != null &&
                                display.Contains("Football Manager 27", StringComparison.OrdinalIgnoreCase) &&
                                !string.IsNullOrWhiteSpace(location))
                            {
                                candidates.Add(location!);
                            }
                        }
                    }
                    catch { }
                }
            }

            foreach (string c in candidates.Distinct(StringComparer.OrdinalIgnoreCase))
            {
                string? normalized = NormalizeGameDir(c);
                if (!string.IsNullOrEmpty(normalized))
                    return normalized!;
            }
            return "";
        }

        private static IEnumerable<string> DiscoverSteamRoots()
        {
            var roots = new List<string>();
            try
            {
                using var hkcu = Registry.CurrentUser.OpenSubKey(@"Software\Valve\Steam");
                if (hkcu?.GetValue("SteamPath") is string sp && !string.IsNullOrWhiteSpace(sp))
                    roots.Add(sp.Replace('/', '\\'));
            }
            catch { }
            try
            {
                using var hklm = Registry.LocalMachine.OpenSubKey(@"SOFTWARE\WOW6432Node\Valve\Steam");
                if (hklm?.GetValue("InstallPath") is string ip && !string.IsNullOrWhiteSpace(ip))
                    roots.Add(ip.Replace('/', '\\'));
            }
            catch { }
            return roots.Distinct(StringComparer.OrdinalIgnoreCase);
        }

        public static bool IsGameRunning()
        {
            try
            {
                return Process.GetProcessesByName("fm").Length > 0 ||
                       Process.GetProcessesByName("Football Manager 27").Length > 0;
            }
            catch { return false; }
        }

        public static bool ProbeWritable(string path, bool createIfMissing = false)
        {
            try
            {
                if (!Directory.Exists(path))
                {
                    if (!createIfMissing)
                    {
                        string? parent = Path.GetDirectoryName(path);
                        while (!string.IsNullOrEmpty(parent) && !Directory.Exists(parent))
                            parent = Path.GetDirectoryName(parent);
                        return !string.IsNullOrEmpty(parent) && ProbeWritable(parent, false);
                    }
                    Directory.CreateDirectory(path);
                }
                string tmp = Path.Combine(path, ".fea-probe-" + Guid.NewGuid().ToString("N"));
                File.WriteAllText(tmp, "probe", Utf8NoBom);
                File.Delete(tmp);
                return true;
            }
            catch { return false; }
        }

        public static PayloadManifest? LoadManifest(string payloadDir)
        {
            try
            {
                string path = Path.Combine(payloadDir, "manifest.json");
                if (!File.Exists(path)) return null;
                return JsonSerializer.Deserialize<PayloadManifest>(File.ReadAllText(path, Utf8NoBom), JsonOpts);
            }
            catch { return null; }
        }

        public static List<ClubProfile> LoadProfiles(string payloadDir)
        {
            try
            {
                string path = Path.Combine(payloadDir, "club-profiles.json");
                if (!File.Exists(path)) return new List<ClubProfile>();
                var cat = JsonSerializer.Deserialize<ClubProfileCatalog>(File.ReadAllText(path, Utf8NoBom), JsonOpts);
                return cat?.Profiles ?? new List<ClubProfile>();
            }
            catch
            {
                return new List<ClubProfile>();
            }
        }

        public static string GetConflictNote(bool hollymanInstalled) =>
            hollymanInstalled
                ? "UYARI: hollyman-27 klasoru mevcut. Bundle duzeyinde son yazan kazanir; FEA ve Hollyman ayni bundle'i patch'liyorsa cakisma riski var."
                : "hollyman-27 bulunamadi; yan yana kurulum cakismasi yok.";

        public static EnvironmentStatus Inspect(AppPaths p, bool deepHashPayload = false)
        {
            var st = new EnvironmentStatus
            {
                FmRunning = IsGameRunning(),
                GameDir = p.GameDir,
                GameDirValid = !string.IsNullOrEmpty(p.BundleDir) && Directory.Exists(p.BundleDir),
                PayloadFound = Directory.Exists(p.PayloadDir),
                FeaInstalled = Directory.Exists(p.FeaSkinDir),
                GtaPayloadAvailable = Directory.Exists(Path.Combine(p.PayloadDir, "gta-skin")),
                GtaInstalled = Directory.Exists(p.GtaTargetDir),
                HollymanInstalled = Directory.Exists(p.HollymanSkinDir),
                DesktopShortcutExists = File.Exists(p.DesktopShortcutPath)
            };
            st.ConflictNote = GetConflictNote(st.HollymanInstalled);

            if (st.GameDirValid)
                st.BundleDirWritable = ProbeWritable(p.BundleDir, false);
            st.SkinsDirWritable = ProbeWritable(p.SkinsDir, false);

            var profiles = LoadProfiles(p.PayloadDir);
            st.ProfileCount = profiles.Count;

            st.ActiveProfileSlug = st.FeaInstalled
                ? ThemeGenerator.DetectActiveSlug(p.FeaSkinDir)
                : ThemeGenerator.DetectActiveSlug(Path.Combine(p.PayloadDir, "skin", "fea-27"));
            if (string.IsNullOrEmpty(st.ActiveProfileSlug))
                st.ActiveProfileSlug = TryReadStateString(p.StateFile, "activeProfile");

            if (st.FeaInstalled)
                st.LiveGuardMatch = VerifyGuard(Path.Combine(p.FeaSkinDir, "modules", "stadium-city.uss"));

            if (Directory.Exists(p.OriginalsDir))
            {
                int count = InstallerConstants.PlanBundles.Count(b => File.Exists(Path.Combine(p.OriginalsDir, b)));
                st.SnapshotBundleCount = count;
                st.SnapshotAvailable = count > 0;
            }

            if (st.PayloadFound)
            {
                var manifest = LoadManifest(p.PayloadDir);
                if (manifest != null)
                {
                    st.ManifestFileCount = manifest.Files.Count;
                    bool headerOk =
                        manifest.Version == InstallerConstants.Version &&
                        manifest.Guard.Path == InstallerConstants.GuardRelative &&
                        manifest.Guard.Sha256.Equals(InstallerConstants.GuardExpectedHash, StringComparison.OrdinalIgnoreCase);

                    st.PayloadGuardMatch = VerifyGuard(ToLocal(p.PayloadDir, InstallerConstants.GuardRelative));
                    if (deepHashPayload && headerOk && st.PayloadGuardMatch)
                    {
                        var errs = VerifyTree(p.PayloadDir, manifest.Files, "", null);
                        st.ManifestValid = errs.Count == 0;
                        st.Issues.AddRange(errs.Take(10));
                    }
                    else
                    {
                        st.ManifestValid = headerOk && st.PayloadGuardMatch && manifest.Files.Count > 0;
                    }
                }
            }

            if (st.FmRunning) st.Issues.Add("fm.exe acik - kurulum/restore islemleri kilitli.");
            if (!st.GameDirValid) st.Issues.Add("FM27 kurulum dizini (fm.exe / StandaloneWindows64) secilmedi.");
            if (!st.PayloadFound) st.Issues.Add("payload/ klasoru bulunamadi.");
            return st;
        }

        public static bool VerifyPayloadFull(AppPaths p, out PayloadManifest? manifest, out List<string> errors)
        {
            errors = new List<string>();
            manifest = LoadManifest(p.PayloadDir);
            if (manifest == null)
            {
                errors.Add("payload/manifest.json okunamadi veya gecersiz.");
                return false;
            }
            if (manifest.Version != InstallerConstants.Version)
            {
                errors.Add($"Manifest surumu ({manifest.Version}) uygulama surumu ({InstallerConstants.Version}) ile uyusmuyor.");
                return false;
            }
            if (manifest.Guard.Path != InstallerConstants.GuardRelative ||
                !manifest.Guard.Sha256.Equals(InstallerConstants.GuardExpectedHash, StringComparison.OrdinalIgnoreCase))
            {
                errors.Add("Manifest guard tanimi beklenen stadium-city.uss SHA-256 ile uyusmuyor.");
                return false;
            }
            var guardEntry = manifest.Files.FirstOrDefault(f => f.Path == InstallerConstants.GuardRelative);
            if (guardEntry == null || !guardEntry.Sha256.Equals(InstallerConstants.GuardExpectedHash, StringComparison.OrdinalIgnoreCase))
            {
                errors.Add("Manifest icindeki stadium-city.uss dosya kaydi beklenen hash ile uyusmuyor.");
                return false;
            }
            if (!VerifyGuard(ToLocal(p.PayloadDir, InstallerConstants.GuardRelative)))
            {
                errors.Add("Payload stadium-city.uss guard SHA-256 kontrolu basarisiz.");
                return false;
            }

            errors = VerifyTree(p.PayloadDir, manifest.Files, "", null);
            return errors.Count == 0;
        }

        public static int Install(AppPaths p, InstallOptions opts, ClubProfile? selectedProfile, Action<string> report)
        {
            EnsureStateFolders(p);

            void Emit(string msg)
            {
                report(msg);
                Log(p.LogFile, msg);
            }

            Emit($"=== FEA-27 Companion v{InstallerConstants.Version} Kurulum Baslatildi ===");

            // 1. fm.exe gate
            if (IsGameRunning())
            {
                Emit("ENGEL: fm.exe (Football Manager 27) su anda acik! Lutfen once oyunu kapatin.");
                return 2;
            }
            Emit("[1/7] fm.exe kapali dogrulandi.");

            // 2. GameDir + Writability
            if (string.IsNullOrEmpty(p.BundleDir) || !Directory.Exists(p.BundleDir))
            {
                Emit("ENGEL: Gecerli bir FM27 Content dizini secilmedi.");
                return 5;
            }
            Directory.CreateDirectory(p.SkinsDir);
            if (!ProbeWritable(p.BundleDir, false) || !ProbeWritable(p.SkinsDir, true))
            {
                Emit("ENGEL: Hedef klasorlere yazma izni yok. Uygulamayi Yonetici olarak calistirin.");
                return 4;
            }
            Emit($"[2/7] Hedef yollar yazilabilir (FM27: {p.GameDir}).");

            // 3. Hollyman side-by-side warning log
            bool hollymanInstalled = Directory.Exists(p.HollymanSkinDir);
            string conflictNote = GetConflictNote(hollymanInstalled);
            Emit($"[3/7] Yan yana kontrol: {conflictNote}");

            // 4. Payload manifest SHA-256 + pre-install guard
            Emit("[4/7] Payload manifest.json SHA-256 ve stadium-city.uss on-guard kontrol ediliyor...");
            if (!VerifyPayloadFull(p, out var manifest, out var payloadErrors) || manifest == null)
            {
                foreach (string err in payloadErrors.Take(12))
                    Emit("  HATA: " + err);
                return 3;
            }

            string existingLiveGuard = Path.Combine(p.FeaSkinDir, "modules", "stadium-city.uss");
            if (File.Exists(existingLiveGuard))
            {
                bool livePreGuard = VerifyGuard(existingLiveGuard);
                Emit($"  Mevcut kurulu stadium-city.uss on-guard: {(livePreGuard ? "MATCH" : "MISMATCH (yenilenecek)")}");
            }
            Emit($"  OK: {manifest.Files.Count} payload dosyasi SHA-256 dogrulandi; on-guard MATCH.");

            // Pre-render selected club profile deterministically before touching target dirs
            RenderedTheme? renderedTheme = null;
            Dictionary<string, string>? hashOverrides = null;
            if (selectedProfile != null)
            {
                renderedTheme = ThemeGenerator.Render(selectedProfile);
                hashOverrides = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
                {
                    ["skin/fea-27/fea-theme.uss"] = renderedTheme.ThemeSha256,
                    ["skin/fea-27/fea-backdrop.uss"] = renderedTheme.BackdropSha256
                };
                Emit($"  Secili tema hazirlandi: {selectedProfile.Name} ({selectedProfile.Slug})");
            }

            string feaSrc = Path.Combine(p.PayloadDir, "skin", "fea-27");
            if (!Directory.Exists(feaSrc))
            {
                Emit("ENGEL: payload/skin/fea-27 dizini bulunamadi.");
                return 3;
            }

            string gtaSrc = Path.Combine(p.PayloadDir, "gta-skin");
            bool gtaSelected = Directory.Exists(gtaSrc);

            // 5. Optional bundle snapshot
            if (opts.TakeBundleSnapshot && !HasSnapshot(p))
            {
                Emit("[5/7] Orijinal 5 bundle snapshot yedegi aliniyor...");
                int snapRc = TakeSnapshot(p, false, report);
                if (snapRc != 0) return snapRc;
            }
            else
            {
                Emit($"[5/7] Bundle snapshot durumu: {(HasSnapshot(p) ? "Mevcut yedek korundu" : "Atlandi")}.");
            }

            // 6. Journal + Atomic Staging + Swap + Post-Guard + Rollback
            WriteJournal(p, committed: false, gtaSelected, selectedProfile?.Slug, rolledBack: false);

            string newDir = Path.Combine(p.SkinsDir, "fea-27.fea-new");
            string oldDir = Path.Combine(p.SkinsDir, "fea-27.fea-old");
            string? gtaNewDir = gtaSelected ? Path.Combine(p.UserDir, "graphics", "gta-skin.fea-new") : null;
            string? gtaOldDir = gtaSelected ? Path.Combine(p.UserDir, "graphics", "gta-skin.fea-old") : null;

            bool feaSwapped = false;
            bool gtaSwapped = false;

            try
            {
                Emit("[6/7] Atomik staging ve dogrulama yurutuluyor...");
                CleanupDir(newDir);
                CleanupDir(oldDir);
                CopyDirectory(feaSrc, newDir);

                if (renderedTheme != null)
                {
                    File.WriteAllBytes(Path.Combine(newDir, "fea-theme.uss"), renderedTheme.ThemeBytes);
                    File.WriteAllBytes(Path.Combine(newDir, "fea-backdrop.uss"), renderedTheme.BackdropBytes);
                }

                // Pre-swap verification on staged directory
                if (!VerifyGuard(Path.Combine(newDir, "modules", "stadium-city.uss")))
                    throw new InvalidOperationException("Staging stadium-city.uss guard ihlali!");

                var stagedErrors = VerifySubtree(newDir, manifest.Files, "skin/fea-27", hashOverrides);
                if (stagedErrors.Count > 0)
                    throw new InvalidOperationException("Staging SHA-256 hatasi: " + string.Join("; ", stagedErrors.Take(5)));

                if (gtaSelected && gtaNewDir != null && gtaOldDir != null)
                {
                    Directory.CreateDirectory(Path.Combine(p.UserDir, "graphics"));
                    CleanupDir(gtaNewDir);
                    CleanupDir(gtaOldDir);
                    CopyDirectory(gtaSrc, gtaNewDir);
                    var gtaStagedErrors = VerifySubtree(gtaNewDir, manifest.Files, "gta-skin", null);
                    if (gtaStagedErrors.Count > 0)
                        throw new InvalidOperationException("GTA Skin staging SHA-256 hatasi: " + string.Join("; ", gtaStagedErrors.Take(5)));
                }

                // Atomic Swap FEA-27
                if (Directory.Exists(p.FeaSkinDir))
                    Directory.Move(p.FeaSkinDir, oldDir);
                Directory.Move(newDir, p.FeaSkinDir);
                feaSwapped = true;

                // Post-swap guard + SHA-256 verification
                if (!VerifyGuard(Path.Combine(p.FeaSkinDir, "modules", "stadium-city.uss")))
                    throw new InvalidOperationException("Kurulum sonrasi stadium-city.uss guard ihlali!");

                var postErrors = VerifySubtree(p.FeaSkinDir, manifest.Files, "skin/fea-27", hashOverrides);
                if (postErrors.Count > 0)
                    throw new InvalidOperationException("Kurulum sonrasi SHA-256 hatasi: " + string.Join("; ", postErrors.Take(5)));

                // Atomic Swap GTA Skin
                if (gtaSelected && gtaNewDir != null && gtaOldDir != null)
                {
                    if (Directory.Exists(p.GtaTargetDir))
                        Directory.Move(p.GtaTargetDir, gtaOldDir);
                    Directory.Move(gtaNewDir, p.GtaTargetDir);
                    gtaSwapped = true;

                    var gtaPostErrors = VerifySubtree(p.GtaTargetDir, manifest.Files, "gta-skin", null);
                    if (gtaPostErrors.Count > 0)
                        throw new InvalidOperationException("GTA Skin kurulum sonrasi SHA-256 hatasi: " + string.Join("; ", gtaPostErrors.Take(5)));
                }

                // Commit cleanup
                CleanupDir(oldDir);
                CleanupDir(gtaOldDir);

                if (opts.CreateDesktopShortcut)
                    CreateDesktopShortcut(p, Emit);

                string? activeSlug = selectedProfile?.Slug ?? ThemeGenerator.DetectActiveSlug(p.FeaSkinDir);
                WriteState(p, InstallerConstants.Version, hollymanInstalled, conflictNote, gtaSelected, activeSlug);
                WriteJournal(p, committed: true, gtaSelected, activeSlug, rolledBack: false);

                Emit($"[7/7] Kurulum TAMAMLANDI! (FEA-27: OK, Guard: MATCH, Profil: {activeSlug ?? "varsayilan"}, GTA: {(gtaSelected ? "Kuruldu" : "Yok")})");
                return 0;
            }
            catch (Exception ex)
            {
                Emit("KRITIK HATA - Atomik rollback baslatiliyor: " + ex.Message);
                try
                {
                    if (feaSwapped || Directory.Exists(oldDir))
                    {
                        CleanupDir(p.FeaSkinDir);
                        if (Directory.Exists(oldDir)) Directory.Move(oldDir, p.FeaSkinDir);
                    }
                    CleanupDir(newDir);

                    if (gtaSelected && gtaOldDir != null)
                    {
                        if (gtaSwapped || Directory.Exists(gtaOldDir))
                        {
                            CleanupDir(p.GtaTargetDir);
                            if (Directory.Exists(gtaOldDir)) Directory.Move(gtaOldDir, p.GtaTargetDir);
                        }
                        CleanupDir(gtaNewDir);
                    }
                }
                catch (Exception rbEx)
                {
                    Log(p.LogFile, "Rollback warning: " + rbEx.Message);
                }

                WriteJournal(p, committed: false, gtaSelected, selectedProfile?.Slug, rolledBack: true);
                Emit("Rollback tamamlandi; onceki kurulum durumu geri yuklendi.");
                return 6;
            }
        }

        public static int ApplyProfileOnly(AppPaths p, ClubProfile profile, Action<string> report)
        {
            EnsureStateFolders(p);
            void Emit(string msg) { report(msg); Log(p.LogFile, msg); }

            if (IsGameRunning())
            {
                Emit("ENGEL: fm.exe acik! Tema degistirmeden once oyunu kapatin.");
                return 2;
            }
            if (!Directory.Exists(p.FeaSkinDir))
            {
                Emit("ENGEL: Kurulu fea-27 skin bulunamadi. Once 'FEA-27 Kur / Guncelle' calistirin.");
                return 5;
            }

            string guardFile = Path.Combine(p.FeaSkinDir, "modules", "stadium-city.uss");
            if (!VerifyGuard(guardFile))
            {
                Emit("ENGEL: Tema oncesi stadium-city.uss guard kontrolu basarisiz!");
                return 3;
            }

            var rendered = ThemeGenerator.Render(profile);
            string themeTarget = Path.Combine(p.FeaSkinDir, "fea-theme.uss");
            string backdropTarget = Path.Combine(p.FeaSkinDir, "fea-backdrop.uss");
            string themeBak = themeTarget + ".fea-bak";
            string backdropBak = backdropTarget + ".fea-bak";

            try
            {
                if (File.Exists(themeTarget)) File.Copy(themeTarget, themeBak, true);
                if (File.Exists(backdropTarget)) File.Copy(backdropTarget, backdropBak, true);

                File.WriteAllBytes(themeTarget + ".fea-new", rendered.ThemeBytes);
                File.WriteAllBytes(backdropTarget + ".fea-new", rendered.BackdropBytes);

                File.Move(themeTarget + ".fea-new", themeTarget, true);
                File.Move(backdropTarget + ".fea-new", backdropTarget, true);

                if (!VerifyGuard(guardFile))
                    throw new InvalidOperationException("Tema sonrasi stadium-city.uss guard ihlali!");

                if (!HashFile(themeTarget).Equals(rendered.ThemeSha256, StringComparison.OrdinalIgnoreCase) ||
                    !HashFile(backdropTarget).Equals(rendered.BackdropSha256, StringComparison.OrdinalIgnoreCase))
                {
                    throw new InvalidOperationException("Yazilan tema dosyalari SHA-256 dogrulamasindan gecemedi.");
                }

                TryDeleteFile(themeBak);
                TryDeleteFile(backdropBak);

                bool hollymanInstalled = Directory.Exists(p.HollymanSkinDir);
                WriteState(p, InstallerConstants.Version, hollymanInstalled, GetConflictNote(hollymanInstalled), Directory.Exists(p.GtaTargetDir), profile.Slug);
                Emit($"OK: '{profile.Name}' ({profile.Slug}) temasi uygulandi (Guard: MATCH, SHA-256: {rendered.ThemeSha256[..12]}...).");
                return 0;
            }
            catch (Exception ex)
            {
                try
                {
                    if (File.Exists(themeBak)) File.Move(themeBak, themeTarget, true);
                    if (File.Exists(backdropBak)) File.Move(backdropBak, backdropTarget, true);
                    TryDeleteFile(themeTarget + ".fea-new");
                    TryDeleteFile(backdropTarget + ".fea-new");
                }
                catch { }
                Emit("HATA: Tema uygulanamadi, geri alindi: " + ex.Message);
                return 6;
            }
        }

        public static bool HasSnapshot(AppPaths p) =>
            Directory.Exists(p.OriginalsDir) &&
            InstallerConstants.PlanBundles.Any(b => File.Exists(Path.Combine(p.OriginalsDir, b)));

        public static int TakeSnapshot(AppPaths p, bool overwriteExisting, Action<string> report)
        {
            EnsureStateFolders(p);
            void Emit(string msg) { report(msg); Log(p.LogFile, msg); }

            if (IsGameRunning())
            {
                Emit("ENGEL: fm.exe acik! Snapshot almadan once oyunu kapatin.");
                return 2;
            }
            if (string.IsNullOrEmpty(p.BundleDir) || !Directory.Exists(p.BundleDir))
            {
                Emit("ENGEL: Gecerli bir FM27 bundle klasoru bulunamadi.");
                return 5;
            }
            if (HasSnapshot(p) && !overwriteExisting)
            {
                Emit("Bilgi: Mevcut bundle snapshot zaten var; uzerine yazilmadi.");
                return 0;
            }

            Directory.CreateDirectory(p.OriginalsDir);
            var entries = new List<object>();
            int copied = 0;

            foreach (string bn in InstallerConstants.PlanBundles)
            {
                string src = Path.Combine(p.BundleDir, bn);
                if (!File.Exists(src)) continue;
                string dst = Path.Combine(p.OriginalsDir, bn);
                string srcHash = HashFile(src);
                File.Copy(src, dst, true);
                string dstHash = HashFile(dst);
                if (!srcHash.Equals(dstHash, StringComparison.OrdinalIgnoreCase))
                {
                    Emit($"HATA: Snapshot hash uyusmazligi ({bn}).");
                    return 7;
                }
                entries.Add(new { bundle = bn, sha256 = dstHash, size = new FileInfo(dst).Length });
                copied++;
            }

            var meta = new
            {
                schema = 1,
                version = InstallerConstants.Version,
                takenAt = DateTime.Now.ToString("O"),
                gameDir = p.GameDir,
                bundleCount = copied,
                bundles = entries
            };
            File.WriteAllText(
                Path.Combine(p.OriginalsDir, "snapshot.json"),
                JsonSerializer.Serialize(meta, JsonOpts) + Environment.NewLine,
                Utf8NoBom);

            Emit($"OK: {copied} bundle snapshot yedegi alindi ({p.OriginalsDir}).");
            return 0;
        }

        public static int RestoreSnapshot(AppPaths p, Action<string> report)
        {
            EnsureStateFolders(p);
            void Emit(string msg) { report(msg); Log(p.LogFile, msg); }

            if (IsGameRunning())
            {
                Emit("ENGEL: fm.exe acik! Bundle geri yuklemeden once oyunu kapatin.");
                return 2;
            }
            if (string.IsNullOrEmpty(p.BundleDir) || !Directory.Exists(p.BundleDir))
            {
                Emit("ENGEL: Gecerli bir FM27 bundle klasoru secilmedi.");
                return 5;
            }
            if (!HasSnapshot(p))
            {
                Emit("ENGEL: Kayitli bundle snapshot bulunamadi (%LOCALAPPDATA%\\FEA-27 Installer\\backups\\originals). Steam dosya dogrulamasi kullanin.");
                return 7;
            }
            if (!ProbeWritable(p.BundleDir, false))
            {
                Emit("ENGEL: FM27 bundle klasoru yazilabilir degil. Yonetici olarak calistirin.");
                return 4;
            }

            int restored = 0;
            foreach (string bn in InstallerConstants.PlanBundles)
            {
                string src = Path.Combine(p.OriginalsDir, bn);
                if (!File.Exists(src)) continue;
                string dst = Path.Combine(p.BundleDir, bn);
                string tmp = dst + ".fea-restore-tmp";
                string expected = HashFile(src);

                File.Copy(src, tmp, true);
                if (!HashFile(tmp).Equals(expected, StringComparison.OrdinalIgnoreCase))
                {
                    TryDeleteFile(tmp);
                    Emit($"HATA: Gecici restore hash dogrulamasi basarisiz ({bn}).");
                    return 7;
                }
                File.Move(tmp, dst, true);
                if (!HashFile(dst).Equals(expected, StringComparison.OrdinalIgnoreCase))
                {
                    Emit($"HATA: Hedef restore hash dogrulamasi basarisiz ({bn}).");
                    return 7;
                }
                Emit($"  Geri yuklendi: {bn}");
                restored++;
            }

            Emit($"OK: {restored} bundle snapshot'tan basariyla geri yuklendi.");
            return 0;
        }

        public static int Uninstall(AppPaths p, bool removeGtaSkin, Action<string> report)
        {
            EnsureStateFolders(p);
            void Emit(string msg) { report(msg); Log(p.LogFile, msg); }

            if (IsGameRunning())
            {
                Emit("ENGEL: fm.exe acik! Kaldirmadan once oyunu kapatin.");
                return 2;
            }

            if (Directory.Exists(p.FeaSkinDir))
            {
                Directory.Delete(p.FeaSkinDir, true);
                Emit("  skins\\fea-27 klasoru kaldirildi.");
            }
            else
            {
                Emit("  skins\\fea-27 zaten kurulu degil.");
            }

            if (removeGtaSkin && Directory.Exists(p.GtaTargetDir))
            {
                Directory.Delete(p.GtaTargetDir, true);
                Emit("  graphics\\gta-skin klasoru kaldirildi.");
            }
            else if (Directory.Exists(p.GtaTargetDir))
            {
                Emit("  Not: graphics\\gta-skin korundu.");
            }

            Emit("OK: Kaldirma islemi tamamlandi.");
            return 0;
        }

        public static bool CreateDesktopShortcut(AppPaths p, Action<string> report)
        {
            try
            {
                Type? shellType = Type.GetTypeFromProgID("WScript.Shell");
                if (shellType == null)
                {
                    report("UYARI: WScript.Shell bulunamadi; masaustu kisayolu olusturulamadi.");
                    return false;
                }
                object? shell = Activator.CreateInstance(shellType);
                if (shell == null) return false;

                object? shortcut = shellType.InvokeMember(
                    "CreateShortcut",
                    BindingFlags.InvokeMethod,
                    null,
                    shell,
                    new object[] { p.DesktopShortcutPath });
                if (shortcut == null) return false;

                Type scType = shortcut.GetType();
                scType.InvokeMember("TargetPath", BindingFlags.SetProperty, null, shortcut, new object[] { p.ExePath });
                scType.InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, shortcut, new object[] { p.ExeDir });
                scType.InvokeMember("Description", BindingFlags.SetProperty, null, shortcut, new object[] { $"FEA-27 Companion v{InstallerConstants.Version} ({InstallerConstants.Contact})" });
                scType.InvokeMember("IconLocation", BindingFlags.SetProperty, null, shortcut, new object[] { $"{p.ExePath},0" });
                scType.InvokeMember("Save", BindingFlags.InvokeMethod, null, shortcut, Array.Empty<object>());

                report($"  Masaustu kisayolu olusturuldu: {p.DesktopShortcutPath}");
                return true;
            }
            catch (Exception ex)
            {
                report("UYARI: Masaustu kisayolu olusturulamadi: " + ex.Message);
                return false;
            }
        }

        public static string ToLocal(string root, string relative) =>
            Path.Combine(root, relative.Replace('/', Path.DirectorySeparatorChar));

        public static string HashFile(string path)
        {
            using var sha = SHA256.Create();
            using var fs = File.OpenRead(path);
            return Convert.ToHexString(sha.ComputeHash(fs)).ToLowerInvariant();
        }

        public static bool VerifyGuard(string localPath)
        {
            try
            {
                return File.Exists(localPath) &&
                       HashFile(localPath).Equals(InstallerConstants.GuardExpectedHash, StringComparison.OrdinalIgnoreCase);
            }
            catch { return false; }
        }

        public static List<string> VerifyTree(
            string root,
            IEnumerable<ManifestFile> entries,
            string prefix,
            Dictionary<string, string>? hashOverrides)
        {
            var errors = new List<string>();
            foreach (var e in entries)
            {
                if (prefix.Length > 0 && !e.Path.StartsWith(prefix + "/", StringComparison.OrdinalIgnoreCase))
                    continue;
                string local = ToLocal(root, e.Path);
                if (!File.Exists(local))
                {
                    errors.Add($"{e.Path}: eksik");
                    continue;
                }
                string expected = (hashOverrides != null && hashOverrides.TryGetValue(e.Path, out string? ov))
                    ? ov
                    : e.Sha256;
                string actual = HashFile(local);
                if (!actual.Equals(expected, StringComparison.OrdinalIgnoreCase))
                    errors.Add($"{e.Path}: SHA-256 uyusmuyor");
            }
            return errors;
        }

        public static List<string> VerifySubtree(
            string subtreeRoot,
            IEnumerable<ManifestFile> entries,
            string prefix,
            Dictionary<string, string>? hashOverrides)
        {
            var errors = new List<string>();
            string prefixSlash = prefix.TrimEnd('/') + "/";
            foreach (var e in entries)
            {
                if (!e.Path.StartsWith(prefixSlash, StringComparison.OrdinalIgnoreCase))
                    continue;
                string relInsideSubtree = e.Path.Substring(prefixSlash.Length);
                string local = ToLocal(subtreeRoot, relInsideSubtree);
                if (!File.Exists(local))
                {
                    errors.Add($"{e.Path}: eksik");
                    continue;
                }
                string expected = (hashOverrides != null && hashOverrides.TryGetValue(e.Path, out string? ov))
                    ? ov
                    : e.Sha256;
                string actual = HashFile(local);
                if (!actual.Equals(expected, StringComparison.OrdinalIgnoreCase))
                    errors.Add($"{e.Path}: SHA-256 uyusmuyor");
            }
            return errors;
        }

        public static void Log(string logFile, string message)
        {
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(logFile)!);
                File.AppendAllText(logFile, $"[{DateTime.Now:O}] {message}{Environment.NewLine}", Utf8NoBom);
            }
            catch { }
        }

        public static void WriteState(
            AppPaths p,
            string version,
            bool hollymanInstalled,
            string conflictNote,
            bool gtaInstalled,
            string? activeProfile)
        {
            var state = new
            {
                schema = 2,
                version,
                installedAt = DateTime.Now.ToString("O"),
                contact = InstallerConstants.Contact,
                gameDir = p.GameDir,
                bundleDir = p.BundleDir,
                skinsDir = p.SkinsDir,
                feaSkinDir = p.FeaSkinDir,
                payloadDir = p.PayloadDir,
                activeProfile,
                gtaInstalled,
                hollymanInstalled,
                conflictNote
            };
            File.WriteAllText(p.StateFile, JsonSerializer.Serialize(state, JsonOpts) + Environment.NewLine, Utf8NoBom);
        }

        public static void WriteJournal(
            AppPaths p,
            bool committed,
            bool gtaSelected,
            string? clubProfile,
            bool rolledBack)
        {
            var journal = new
            {
                schema = 2,
                version = InstallerConstants.Version,
                updatedAt = DateTime.Now.ToString("O"),
                bundleDir = p.BundleDir,
                bundles = InstallerConstants.PlanBundles,
                skin = new
                {
                    skinsDir = p.SkinsDir,
                    feaSkinDir = p.FeaSkinDir,
                    gtaSelected,
                    clubProfile
                },
                committed,
                rolledBack
            };
            File.WriteAllText(p.JournalFile, JsonSerializer.Serialize(journal, JsonOpts) + Environment.NewLine, Utf8NoBom);
        }

        private static string? TryReadStateString(string stateFile, string propName)
        {
            try
            {
                if (!File.Exists(stateFile)) return null;
                using var doc = JsonDocument.Parse(File.ReadAllText(stateFile, Utf8NoBom));
                if (doc.RootElement.TryGetProperty(propName, out var el) && el.ValueKind == JsonValueKind.String)
                    return el.GetString();
            }
            catch { }
            return null;
        }

        private static void CleanupDir(string? path)
        {
            try { if (!string.IsNullOrEmpty(path) && Directory.Exists(path)) Directory.Delete(path, true); }
            catch { }
        }

        private static void TryDeleteFile(string? path)
        {
            try { if (!string.IsNullOrEmpty(path) && File.Exists(path)) File.Delete(path); }
            catch { }
        }

        private static void CopyDirectory(string source, string destination)
        {
            Directory.CreateDirectory(destination);
            foreach (string file in Directory.GetFiles(source, "*", SearchOption.AllDirectories))
            {
                string relative = file.Substring(source.Length + 1);
                string destFile = Path.Combine(destination, relative);
                Directory.CreateDirectory(Path.GetDirectoryName(destFile)!);
                File.Copy(file, destFile, true);
            }
        }
    }
}
