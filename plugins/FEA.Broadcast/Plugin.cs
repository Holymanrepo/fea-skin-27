using BepInEx;
using BepInEx.Configuration;
using BepInEx.Unity.IL2CPP;
using BepInEx.Unity.IL2CPP.Utils;
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.Injection;
using UnityEngine;
using UnityEngine.UIElements;
using System;
using System.Collections;
using System.Linq;
using System.Reflection;

namespace FEA.Broadcast
{
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    public class Plugin : BasePlugin
    {
        public const string PluginGuid = "fea.broadcast";
        public const string PluginName = "FEA Broadcast";
        public const string PluginVersion = "0.5.15";

        public static ConfigEntry<bool> EnableBroadcast = null!;
        public static ConfigEntry<bool> EnableCaPaBadge = null!;
        public static ConfigEntry<bool> EnableSquadValue = null!;
        public static ConfigEntry<bool> EnableTrendIcons = null!;

        internal static BepInEx.Logging.ManualLogSource? LogSource;
        private static bool _discoveryLogged;
        private static bool _playerReportLogged;
        private static bool _clubLogged;
        private static bool _veHintLogged;
        private static bool _scanErrorLogged;
        private static bool _focusedHookLogged;
        private static bool _uiRootDiscoveryLogged;
        private static bool _uiRootFound;
        private static int _uiRootProbeAttempts;
        private static bool _panelProbeLogged;
        private static string _panelProbeSummary = "(not-run)";
        private static bool _scoutedAbilityLogged;
        internal static bool VeHintLogged => _veHintLogged;

        public override void Load()
        {
            LogSource = Log;
            EnableBroadcast = Config.Bind("FEA.Broadcast", "EnableBroadcast", true, "Master switch for FEA Broadcast overlays.");
            EnableCaPaBadge = Config.Bind("FEA.Broadcast", "EnableCaPaBadge", true, "Show CA/PA badge on player profile when data is available.");
            EnableSquadValue = Config.Bind("FEA.Broadcast", "EnableSquadValue", true, "Show squad value row on club detail when data is available.");
            EnableTrendIcons = Config.Bind("FEA.Broadcast", "EnableTrendIcons", true, "Show trend icons on player profile.");

            Log.LogInfo($"{PluginName} {PluginVersion} loaded (broadcast={EnableBroadcast.Value}).");

            if (!EnableBroadcast.Value)
            {
                Log.LogInfo("Broadcast disabled by config; keeping FM vanilla view.");
                return;
            }

            TryDiscoverCandidatesOnce();
            TryDiscoveryFocusedHookOnce();
            TryRegisterTicker();
        }

        private void TryDiscoverCandidatesOnce()
        {
            if (_discoveryLogged) return;
            _discoveryLogged = true;
            try
            {
                var baseTokens = new[] { "Ability", "Potential", "CurrentAbility", "Development", "Attribute", "Player", "Squad", "Club" };
                var suffixTokens = new[] { "Model", "Data", "ViewModel", "Record", "Summary", "Detail" };
                var excludedAssemblies = new[] { "System", "UnityEngine", "TerraFX" };
                var excludedEnums = new[] { "ActionID", "InteropEventIDs", "UiRecordID" };
                var allowedAssemblies = new[] { "FM.UI", "FM.GamePlugin" };
                var found = 0;
                const int cap = 80;
                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    var asmName = asm.GetName().Name ?? string.Empty;
                    if (excludedAssemblies.Any(e => asmName.StartsWith(e, StringComparison.OrdinalIgnoreCase))) continue;
                    if (!allowedAssemblies.Any(a => asmName.Equals(a, StringComparison.OrdinalIgnoreCase) || asmName.StartsWith(a + ".", StringComparison.OrdinalIgnoreCase))) continue;

                    Type[] types;
                    try { types = asm.GetTypes(); }
                    catch (ReflectionTypeLoadException ex) { types = ex.Types.Where(t => t != null).ToArray()!; }
                    catch { continue; }

                    foreach (var t in types)
                    {
                        if (t == null) continue;
                        if (t.IsEnum && excludedEnums.Contains(t.Name)) continue;
                        if (!t.IsClass && !t.IsValueType && !t.IsInterface) continue;
                        var name = t.Name;
                        if (excludedEnums.Contains(name)) continue;
                        if (!baseTokens.Any(b => name.IndexOf(b, StringComparison.OrdinalIgnoreCase) >= 0)) continue;
                        if (!suffixTokens.Any(s => name.IndexOf(s, StringComparison.OrdinalIgnoreCase) >= 0)) continue;
                        if (found < cap)
                        {
                            Log.LogInfo($"[Discovery] {asmName}: {t.FullName}");
                            found++;
                        }
                    }
                }
                if (found == 0)
                    Log.LogInfo("[Discovery] No candidate types found in FM.UI/FM.GamePlugin; safe fallback active.");
                else
                    Log.LogInfo($"[Discovery] done ({found} types).");
            }
            catch (Exception ex)
            {
                Log.LogWarning($"[Discovery] skipped: {ex.Message}");
            }
        }

        private void TryRegisterTicker()
        {
            try
            {
                ClassInjector.RegisterTypeInIl2Cpp<FeaBroadcastTicker>();
                var go = new GameObject("FEA.Broadcast.Ticker");
                UnityEngine.Object.DontDestroyOnLoad(go);
                go.hideFlags = HideFlags.HideAndDontSave;
                go.AddComponent<FeaBroadcastTicker>();
                Log.LogInfo("Ticker registered (safe UI scan mode).");
            }
            catch (Exception ex)
            {
                Log.LogWarning($"Ticker not registered; fallback to no-op: {ex.Message}");
            }
        }

        internal static void TryUiRootDiscoveryOnce()
        {
            if (_uiRootFound) return;
            if (_uiRootProbeAttempts >= 5) return;
            _uiRootProbeAttempts++;
            try
            {
                var uiAsm = AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(a => (a.GetName().Name ?? "").IndexOf("UIElements", StringComparison.OrdinalIgnoreCase) >= 0);
                var typeNames = new[] { "UnityEngine.UIElements.UIDocument", "UnityEngine.UIElements.BaseVisualElementPanel", "UnityEngine.UIElements.Panel", "UnityEngine.UIElements.PanelSettings" };
                var types = new System.Collections.Generic.List<Type>();
                foreach (var tn in typeNames)
                {
                    Type t = null!;
                    try { t = uiAsm != null ? uiAsm.GetType(tn) : Type.GetType(tn); }
                    catch { t = null!; }
                    if (t != null) types.Add(t);
                }
                LogSource?.LogInfo($"[UiRootDiscovery] UIElements asm={(uiAsm != null ? uiAsm.GetName().Name : "(none)")} types={types.Count}/{typeNames.Length}");

                // Null-safe reflection steps for active root/panel.
                var nullSteps = new System.Collections.Generic.List<string>();
                var foundNames = new System.Collections.Generic.List<string>();
                var memberNames = new[] { "s_Panels", "GetPanels", "panel", "visualTree", "rootVisualElement" };
                foreach (var t in types)
                {
                    foreach (var mn in memberNames)
                    {
                        try
                        {
                            var f = t.GetField(mn, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.Instance);
                            if (f != null)
                            {
                                object val = null!;
                                try
                                {
                                    if (f.IsStatic) val = f.GetValue(null);
                                    else
                                    {
                                        // Need instance; try default/first via Activator (may fail) - skip instance fields without instance.
                                        val = null!;
                                    }
                                }
                                catch { val = null!; }
                                if (val == null) nullSteps.Add($"{t.Name}.{mn}(field)=null");
                                else
                                {
                                    try
                                    {
                                        var arr = val as Array;
                                        if (arr != null)
                                        {
                                            foreach (var o in arr)
                                            {
                                                if (o == null) continue;
                                                var name = o.GetType().Name;
                                                try
                                                {
                                                    var nameProp = o.GetType().GetProperty("name");
                                                    if (nameProp != null)
                                                    {
                                                        var n = nameProp.GetValue(o) as string;
                                                        if (!string.IsNullOrEmpty(n)) name = n!;
                                                    }
                                                }
                                                catch { }
                                                if (!foundNames.Contains(name)) foundNames.Add(name);
                                                if (foundNames.Count >= 20) break;
                                            }
                                        }
                                        else
                                        {
                                            var name = val.GetType().Name;
                                            try
                                            {
                                                var nameProp = val.GetType().GetProperty("name");
                                                if (nameProp != null)
                                                {
                                                    var n = nameProp.GetValue(val) as string;
                                                    if (!string.IsNullOrEmpty(n)) name = n!;
                                                }
                                            }
                                            catch { }
                                            if (!foundNames.Contains(name)) foundNames.Add(name);
                                        }
                                    }
                                    catch { }
                                }
                            }
                            var m = t.GetMethod(mn, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.Instance);
                            if (m != null && m.GetParameters().Length == 0)
                            {
                                try
                                {
                                    object target = m.IsStatic ? null : null;
                                    var res = m.IsStatic ? m.Invoke(null, null) : null;
                                    if (res == null) nullSteps.Add($"{t.Name}.{mn}(method)=null");
                                    else
                                    {
                                        // handle array or single
                                        var arr = res as Array;
                                        if (arr != null)
                                        {
                                            foreach (var o in arr)
                                            {
                                                if (o == null) continue;
                                                var name = o.GetType().Name;
                                                try
                                                {
                                                    var nameProp = o.GetType().GetProperty("name");
                                                    if (nameProp != null)
                                                    {
                                                        var n = nameProp.GetValue(o) as string;
                                                        if (!string.IsNullOrEmpty(n)) name = n!;
                                                    }
                                                }
                                                catch { }
                                                if (!foundNames.Contains(name)) foundNames.Add(name);
                                                if (foundNames.Count >= 20) break;
                                            }
                                        }
                                        else
                                        {
                                            var name = res.GetType().Name;
                                            try
                                            {
                                                var nameProp = res.GetType().GetProperty("name");
                                                if (nameProp != null)
                                                {
                                                    var n = nameProp.GetValue(res) as string;
                                                    if (!string.IsNullOrEmpty(n)) name = n!;
                                                }
                                            }
                                            catch { }
                                            if (!foundNames.Contains(name)) foundNames.Add(name);
                                        }
                                    }
                                }
                                catch (Exception ex)
                                {
                                    nullSteps.Add($"{t.Name}.{mn}(method)=ex:{ex.GetType().Name}");
                                }
                            }
                        }
                        catch { }
                    }
                }

                // Safe GameObject.Find candidates and null-safe rootVisualElement inspection.
                var altCandidate = "(none)";
                var triedCandidates = "(none)";
                var rootVeStatus = "(none)";
                var altNames = new[] { "MainUIDocument", "MainUIDocument-container", "#MainUIDocument-container", "FloatingElement", "UIDocument", "PlayerReport", "ClubDetail" };
                var tried = new System.Collections.Generic.List<string>();
                foreach (var an in altNames)
                {
                    tried.Add(an);
                    GameObject go = null!;
                    try { go = GameObject.Find(an); }
                    catch (Exception ex) { LogScanErrorOnce(ex); go = null!; }
                    if (go == null) continue;

                    UIDocument uiDoc = null!;
                    try { uiDoc = go.GetComponent<UIDocument>(); }
                    catch (Exception ex) { LogScanErrorOnce(ex); uiDoc = null!; }
                    if (uiDoc == null)
                    {
                        try { uiDoc = go.GetComponentInChildren<UIDocument>(true); }
                        catch (Exception ex) { LogScanErrorOnce(ex); uiDoc = null!; }
                    }

                    var hasRootVe = false;
                    var rootVeName = "(null)";
                    if (uiDoc != null)
                    {
                        try
                        {
                            var rootVe = uiDoc.rootVisualElement;
                            if (rootVe != null)
                            {
                                hasRootVe = true;
                                rootVeName = string.IsNullOrEmpty(rootVe.name) ? rootVe.GetType().Name : rootVe.name;
                            }
                        }
                        catch (Exception ex) { LogScanErrorOnce(ex); }
                    }

                    var compName = uiDoc != null ? $"{go.name}:UIDocument" : go.name;
                    var label = $"{an}->{compName}:hasRootVE={hasRootVe}:rootVE={rootVeName}";
                    if (!foundNames.Contains(label)) foundNames.Add(label);
                    if (altCandidate == "(none)") altCandidate = $"{an}->{compName}";
                    if (rootVeStatus == "(none)") rootVeStatus = $"hasRootVE={hasRootVe} rootVE={rootVeName}";
                    if (foundNames.Count >= 20) break;
                }
                triedCandidates = string.Join("|", tried);

                var reason = "(none)";
                if (foundNames.Count == 0)
                {
                    if (types.Count == 0) reason = "no-panel-type";
                    else if (nullSteps.Count == 0) reason = "empty-list";
                    else reason = "no-active-doc";
                }

                var panelProbe = _panelProbeSummary;
                if (reason == "empty-list" && !_panelProbeLogged)
                {
                    _panelProbeLogged = true;
                    _panelProbeSummary = BuildPanelProbe(uiAsm);
                    panelProbe = _panelProbeSummary;
                }

                if (foundNames.Count == 0)
                {
                    LogSource?.LogInfo($"[RootProbe] attempt={_uiRootProbeAttempts}/5 root count=0 names=(none) rootVisualElement=(none) altCandidate={altCandidate} tried={triedCandidates} reason={reason} panelProbe={panelProbe} nullSteps={(nullSteps.Count == 0 ? "(none)" : string.Join("; ", nullSteps))}");
                }
                else
                {
                    _uiRootFound = true;
                    LogSource?.LogInfo($"[RootProbe] attempt={_uiRootProbeAttempts}/5 root count={foundNames.Count} names={string.Join(", ", foundNames)} rootVisualElement={rootVeStatus} altCandidate={altCandidate} tried={triedCandidates} reason={reason} panelProbe={panelProbe} nullSteps={(nullSteps.Count == 0 ? "(none)" : string.Join("; ", nullSteps))}");
                }
            }
            catch (Exception ex)
            {
                LogScanErrorOnce(ex);
            }
        }

        private static string BuildPanelProbe(Assembly? uiAsm)
        {
            try
            {
                var wantedTypes = new[] { "UnityEngine.UIElements.Panel", "UnityEngine.UIElements.BaseVisualElementPanel", "UnityEngine.UIElements.VisualElement", "UnityEngine.UIElements.UIDocument" };
                var wantedFields = new System.Collections.Generic.HashSet<string>(StringComparer.Ordinal)
                {
                    "s_Panels", "m_Panels", "current", "active", "rootVisualElement", "panel"
                };
                var hits = new System.Collections.Generic.List<string>();
                foreach (var tn in wantedTypes)
                {
                    Type t = null!;
                    try { t = uiAsm != null ? uiAsm.GetType(tn) : Type.GetType(tn); }
                    catch { t = null!; }
                    var shortName = tn.Substring(tn.LastIndexOf('.') + 1);
                    if (t == null)
                    {
                        hits.Add($"{shortName}=(missing)");
                        continue;
                    }
                    var found = new System.Collections.Generic.List<string>();
                    try
                    {
                        foreach (var f in t.GetFields(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.Instance))
                        {
                            if (wantedFields.Contains(f.Name))
                                found.Add($"{f.Name}:{(f.IsStatic ? "s" : "i")}");
                        }
                    }
                    catch { }
                    hits.Add($"{shortName}=[{(found.Count == 0 ? "-" : string.Join(",", found))}]");
                }
                return string.Join(";", hits);
            }
            catch (Exception ex)
            {
                return "err:" + ex.GetType().Name;
            }
        }

        internal static void TryDiscoveryFocusedHookOnce()
        {
            if (_focusedHookLogged) return;
            _focusedHookLogged = true;
            try
            {
                var targets = new[] { "PlayerHistoryDataHandler", "PlayerInterestLevelData", "ClubAffiliateDetails", "DbSummaryClubReference" };
                var found = false;
                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    Type[] types;
                    try { types = asm.GetTypes(); }
                    catch (ReflectionTypeLoadException ex) { types = ex.Types.Where(t => t != null).ToArray()!; }
                    catch { continue; }
                    foreach (var t in types)
                    {
                        if (t == null || !targets.Contains(t.Name)) continue;
                        found = true;
                        var members = new System.Collections.Generic.List<string>();
                        foreach (var f in t.GetFields(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static))
                            members.Add($"field:{f.Name}({f.FieldType.Name})");
                        foreach (var p in t.GetProperties(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static))
                            members.Add($"prop:{p.Name}({p.PropertyType.Name})");
                        LogSource?.LogInfo($"[FocusedHook] {t.FullName}: {(members.Count == 0 ? "no members; fallback '-' / hidden." : string.Join(", ", members))}");
                    }
                }
                if (!found)
                    LogSource?.LogInfo("[FocusedHook] target types not present; fallback '-' / hidden (no DOM mutation).");
            }
            catch (Exception ex)
            {
                LogSource?.LogWarning($"[FocusedHook] skipped: {ex.Message}");
            }
        }

        internal static void TryScoutedAbilityOnce()
        {
            if (_scoutedAbilityLogged) return;
            _scoutedAbilityLogged = true;
            try
            {
                Type target = null!;
                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    try { target = asm.GetType("FM.UI.PlayerReportScoutedAbilityReference"); }
                    catch { target = null!; }
                    if (target != null) break;
                }
                if (target == null)
                {
                    LogSource?.LogInfo("[ScoutedAbility] type not present; fallback '-' / hidden.");
                    return;
                }
                var getInstance = target.GetMethod("GetInstance", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static, null, Type.EmptyTypes, null);
                if (getInstance == null)
                {
                    LogSource?.LogInfo("[ScoutedAbility] GetInstance() not found; fallback '-' / hidden.");
                    return;
                }
                object instance = null!;
                try { instance = getInstance.Invoke(null, null); }
                catch (Exception ex) { LogSource?.LogInfo($"[ScoutedAbility] GetInstance() threw {ex.GetType().Name}; fallback '-' / hidden."); return; }
                LogSource?.LogInfo($"[ScoutedAbility] GetInstance()={(instance == null ? "null" : instance.GetType().Name)}; no DOM mutation.");
            }
            catch (Exception ex)
            {
                LogSource?.LogWarning($"[ScoutedAbility] skipped: {ex.Message}");
            }
        }

        internal static void TryPlayerReportReflectionOnce()
        {
            if (_playerReportLogged) return;
            _playerReportLogged = true;
            try
            {
                var targetNames = new[] { "FM.UI.PlayerReportScoutedAbilityReference", "FM.UI.PlayerReportBasicInfoReference", "FM.UI.PlayerReportGradingInfo" };
                var signalTokens = new[] { "ca", "pa", "ability", "potential", "trend", "development", "growth", "progress", "rating" };
                var foundType = false;
                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    Type[] types;
                    try { types = asm.GetTypes(); }
                    catch (ReflectionTypeLoadException ex) { types = ex.Types.Where(t => t != null).ToArray()!; }
                    catch { continue; }

                    foreach (var t in types)
                    {
                        if (t == null || !targetNames.Contains(t.FullName)) continue;
                        foundType = true;
                        var members = new System.Collections.Generic.List<string>();
                        foreach (var f in t.GetFields(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static))
                        {
                            var ln = f.Name.ToLowerInvariant();
                            if (signalTokens.Any(tok => ln.Contains(tok)))
                                members.Add($"field:{f.Name}({f.FieldType.Name})");
                        }
                        foreach (var p in t.GetProperties(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static))
                        {
                            var ln = p.Name.ToLowerInvariant();
                            if (signalTokens.Any(tok => ln.Contains(tok)))
                                members.Add($"prop:{p.Name}({p.PropertyType.Name})");
                        }
                        if (members.Count == 0)
                            LogSource?.LogInfo($"[PlayerReport] {t.FullName}: no CA/PA/trend/development signals found; fallback '-' / hidden.");
                        else
                            LogSource?.LogInfo($"[PlayerReport] {t.FullName}: {string.Join(", ", members)}");
                    }
                }
                if (!foundType)
                    LogSource?.LogInfo("[PlayerReport] target types not present in loaded assemblies; fallback '-' / hidden (no DOM mutation).");
            }
            catch (Exception ex)
            {
                LogSource?.LogWarning($"[PlayerReport] reflection skipped: {ex.Message}");
            }
        }

        internal static void TryClubDiscoveryOnce()
        {
            if (_clubLogged) return;
            _clubLogged = true;
            try
            {
                var tokens = new[] { "Club", "Squad", "Roster", "Finance", "Valuation", "TransferValue" };
                var matchedTypes = new System.Collections.Generic.List<string>();
                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    var asmName = asm.GetName().Name ?? string.Empty;
                    if (asmName.IndexOf("Reflection.Emit", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                    if (asmName.IndexOf("TerraFX", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                    if (asmName.IndexOf("Playables", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                    if (!(asmName.Equals("FM.UI", StringComparison.OrdinalIgnoreCase) ||
                          asmName.Equals("FM.GamePlugin", StringComparison.OrdinalIgnoreCase) ||
                          asmName.Equals("FM.Match", StringComparison.OrdinalIgnoreCase) ||
                          asmName.StartsWith("FM.UI.", StringComparison.OrdinalIgnoreCase) ||
                          asmName.StartsWith("FM.GamePlugin.", StringComparison.OrdinalIgnoreCase) ||
                          asmName.StartsWith("FM.Match.", StringComparison.OrdinalIgnoreCase)))
                        continue;

                    Type[] types;
                    try { types = asm.GetTypes(); }
                    catch (ReflectionTypeLoadException ex) { types = ex.Types.Where(t => t != null).ToArray()!; }
                    catch { continue; }

                    var orderedTypes = types.OrderBy(t => {
                        var n = t == null ? string.Empty : t.Name;
                        if (n.IndexOf("ClubFinances", StringComparison.OrdinalIgnoreCase) >= 0) return 0;
                        if (n.IndexOf("ClubSquad", StringComparison.OrdinalIgnoreCase) >= 0) return 0;
                        if (n.IndexOf("SquadValue", StringComparison.OrdinalIgnoreCase) >= 0) return 0;
                        if (n.IndexOf("PlayerReport", StringComparison.OrdinalIgnoreCase) >= 0) return 0;
                        return 1;
                    }).ToArray();
                    foreach (var t in orderedTypes)
                    {
                        if (t == null) continue;
                        if (t.Name.IndexOf("Debug", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                        if (t.IsEnum && (t.Name == "ActionID" || t.Name == "InteropEventIDs" || t.Name == "UiRecordID")) continue;
                        if (t.Name == "ActionID" || t.Name == "InteropEventIDs" || t.Name == "UiRecordID") continue;
                        var fullName = t.FullName ?? t.Name;
                        if (tokens.Any(tok => fullName.IndexOf(tok, StringComparison.OrdinalIgnoreCase) >= 0))
                        {
                            if (!matchedTypes.Contains(fullName))
                                matchedTypes.Add(fullName);
                        }
                    }
                }
                if (matchedTypes.Count == 0)
                    LogSource?.LogInfo("[ClubDiscovery] no candidate types found in loaded assemblies.");
                else
                {
                    foreach (var mt in matchedTypes.Take(40))
                        LogSource?.LogInfo($"[ClubDiscovery] Type: {mt}");
                    LogSource?.LogInfo($"[ClubDiscovery] done ({matchedTypes.Count} types).");
                }
            }
            catch (Exception ex)
            {
                LogSource?.LogWarning($"[ClubDiscovery] skipped: {ex.Message}");
            }
        }

        internal static void LogVisualElementHintsOnce(UIDocument doc)
        {
            if (_veHintLogged) return;
            _veHintLogged = true;
            try
            {
                var root = doc != null ? doc.rootVisualElement : null;
                if (root == null)
                {
                    LogSource?.LogInfo("[VEHint] no rootVisualElement; fallback '-' / hidden.");
                    return;
                }
                var seen = new System.Collections.Generic.HashSet<string>(StringComparer.OrdinalIgnoreCase);
                var keywordHits = new System.Collections.Generic.List<string>();
                var others = new System.Collections.Generic.List<string>();
                var stack = new System.Collections.Generic.Stack<VisualElement>();
                stack.Push(root);
                var priority = new[] { "ability", "star", "report", "club", "value", "header" };
                while (stack.Count > 0 && (keywordHits.Count + others.Count) < 40)
                {
                    var ve = stack.Pop();
                    if (ve == null) continue;
                    var n = ve.name;
                    if (!string.IsNullOrEmpty(n) && seen.Add(n))
                    {
                        if (priority.Any(p => n.IndexOf(p, StringComparison.OrdinalIgnoreCase) >= 0))
                            keywordHits.Add(n);
                        else
                            others.Add(n);
                    }
                    foreach (var c in ve.Children())
                        stack.Push(c);
                }
                var collected = new System.Collections.Generic.List<string>();
                collected.AddRange(keywordHits);
                foreach (var o in others)
                {
                    if (collected.Count >= 40) break;
                    collected.Add(o);
                }
                if (collected.Count == 0)
                    LogSource?.LogInfo("[VEHint] no named VisualElements found; fallback '-' / hidden.");
                else
                    LogSource?.LogInfo($"[VEHint] {string.Join(", ", collected)}");
            }
            catch (Exception ex)
            {
                LogSource?.LogWarning($"[VEHint] skipped: {ex.Message}");
            }
        }

        internal static T TryFindUIDocument<T>() where T : UnityEngine.Object
        {
            try
            {
                if (typeof(T) != typeof(UIDocument))
                    return null!;

                var candidateNames = new[] { "MainUIDocument", "MainUIDocument-container", "#MainUIDocument-container", "FloatingElement", "UIDocument", "PlayerReport", "ClubDetail" };
                foreach (var name in candidateNames)
                {
                    GameObject go = null!;
                    try { go = GameObject.Find(name); }
                    catch (Exception ex) { LogScanErrorOnce(ex); go = null!; }
                    if (go == null) continue;
                    T comp = null!;
                    try { comp = go.GetComponent<T>(); }
                    catch (Exception ex) { LogScanErrorOnce(ex); comp = null!; }
                    if (comp != null) return comp;
                    try { comp = go.GetComponentInChildren<T>(true); }
                    catch (Exception ex) { LogScanErrorOnce(ex); comp = null!; }
                    if (comp != null) return comp;
                }
                return null!;
            }
            catch (Exception ex)
            {
                LogScanErrorOnce(ex);
                return null!;
            }
        }

        internal static string GetActiveUidRoot()
        {
            try
            {
                var d = TryFindUIDocument<UIDocument>();
                if (d != null)
                {
                    var root = d.rootVisualElement;
                    var rootName = root != null ? (string.IsNullOrEmpty(root.name) ? root.GetType().Name : root.name) : "(null)";
                    return $"{d.gameObject.name}:{rootName}";
                }
                return "(none)";
            }
            catch
            {
                return "(err)";
            }
        }

        internal static void LogScanErrorOnce(Exception ex)
        {
            if (_scanErrorLogged) return;
            _scanErrorLogged = true;
            try { LogSource?.LogWarning($"[Scan] safe fallback: {ex.GetType().Name}: {ex.Message}"); }
            catch { }
        }
    }

    public class FeaBroadcastTicker : MonoBehaviour
    {
        private float _next;
        private float _nextPlayerUi;
        private string _lastScreen = string.Empty;

        private void Update()
        {
            try
            {
                if (!Plugin.EnableBroadcast.Value) return;
                Plugin.TryPlayerReportReflectionOnce();
                Plugin.TryClubDiscoveryOnce();
                Plugin.TryDiscoveryFocusedHookOnce();

                if (Time.unscaledTime >= _nextPlayerUi)
                {
                    _nextPlayerUi = Time.unscaledTime + 0.25f;
                    PlayerProfileEnhancer.TickAllPanels();
                }

                if (Time.unscaledTime < _next) return;
                _next = Time.unscaledTime + 3.0f;
                Plugin.TryUiRootDiscoveryOnce();

                var screen = DetectScreen();
                if (screen != _lastScreen)
                {
                    _lastScreen = screen;
                    var uidRoot = Plugin.GetActiveUidRoot();
                    Plugin.LogSource?.LogInfo($"[Ticker] screen={screen} uidRoot={uidRoot} badge=- hidden trend=hidden column=-");
                    if ((screen == "player" || screen == "club") && !Plugin.VeHintLogged)
                    {
                        try
                        {
                            var doc = Plugin.TryFindUIDocument<UIDocument>();
                            if (doc != null)
                                Plugin.LogVisualElementHintsOnce(doc);
                        }
                        catch { }
                    }
                }

                // Hooks are prepared; actual injection is no-op until verified binding points exist.
                if (screen == "player")
                {
                    Plugin.TryScoutedAbilityOnce();
                    PlayerProfileModule.EnsureBadge("-", "hidden");
                }
                else if (screen == "club")
                {
                    ClubDetailModule.EnsureRow("-");
                }
            }
            catch (Exception ex)
            {
                // Never throw into Unity loop.
                Plugin.LogSource?.LogDebug($"[Ticker] safe skip: {ex.Message}");
            }
        }

        private static string DetectScreen()
        {
            try
            {
                var hasPlayer = false;
                var hasClub = false;
                try
                {
                    var names = new[] { "PlayerReport", "PlayerProfile", "PlayerHistory" };
                    foreach (var n in names)
                    {
                        var go = GameObject.Find(n);
                        if (go != null) { hasPlayer = true; break; }
                    }
                    var cnames = new[] { "ClubDetail", "ClubOverview", "ClubAffiliate" };
                    foreach (var n in cnames)
                    {
                        var go = GameObject.Find(n);
                        if (go != null) { hasClub = true; break; }
                    }
                }
                catch (Exception ex) { Plugin.LogScanErrorOnce(ex); }
                if (hasPlayer) return "player";
                if (hasClub) return "club";
                return "other";
            }
            catch
            {
                return "unknown";
            }
        }
    }

    public static class PlayerProfileModule
    {
        public static void EnsureBadge(string capaText, string trendClass)
        {
            try
            {
                if (!Plugin.EnableCaPaBadge.Value && !Plugin.EnableTrendIcons.Value) return;
                // Safe placeholder: no DOM mutation until a verified VisualElement anchor is found.
                // When data is unavailable, fallback is "-" / hidden trend (no NRE, no broken vanilla UI).
                _ = capaText;
                _ = trendClass;
            }
            catch (Exception ex)
            {
                Plugin.LogSource?.LogWarning($"[PlayerProfile] fallback: {ex.Message}");
            }
        }
    }

    public static class ClubDetailModule
    {
        public static void EnsureRow(string squadValueText)
        {
            try
            {
                if (!Plugin.EnableSquadValue.Value) return;
                // Safe placeholder: no DOM mutation until verified anchor exists.
                _ = squadValueText;
            }
            catch (Exception ex)
            {
                Plugin.LogSource?.LogWarning($"[ClubDetail] fallback: {ex.Message}");
            }
        }
    }
}