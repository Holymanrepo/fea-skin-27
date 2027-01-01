using System;
using System.Collections.Generic;
using System.Reflection;
using Il2CppInterop.Runtime;
using UnityEngine;
using UnityEngine.UIElements;

namespace FEA.Broadcast
{
    internal static class PlayerProfileEnhancer
    {
        private const string OverlayName = "fea-polygon-overlay";
        private const string DrawnClass = "wts-polygon-drawn";
        private static bool _attachedLogged;

        private static readonly Color BandOuter = new Color(0.086f, 0.525f, 0.255f, 0.92f); // #168641 green
        private static readonly Color BandMidHi = new Color(0.765f, 0.678f, 0.133f, 0.94f); // #c3ad22 yellow-gold
        private static readonly Color BandMidLo = new Color(0.878f, 0.420f, 0.082f, 0.95f); // #e06b15 orange
        private static readonly Color BandInner = new Color(0.580f, 0.106f, 0.106f, 0.96f); // #941b1b dark red
        private static readonly Color AxisColor = new Color(1f, 1f, 1f, 0.14f);
        private static readonly Color PlayerFill = new Color(1f, 1f, 1f, 0.22f);
        private static readonly Color PlayerStroke = new Color(0.95f, 0.96f, 0.98f, 0.96f);

        private static readonly Dictionary<int, float[]> _cachedValues = new Dictionary<int, float[]>();
        private static Type? _spiderType;
        private static PropertyInfo? _propDataSeries;
        private static PropertyInfo? _propAxisDirs;
        private static PropertyInfo? _propDataPoints;
        private static PropertyInfo? _propValue;
        private static bool _reflectionInit;

        public static void TickAllPanels()
        {
            try
            {
                var docs = Resources.FindObjectsOfTypeAll<UIDocument>();
                if (docs == null) return;
                for (int i = 0; i < docs.Length; i++)
                {
                    var doc = docs[i];
                    if (doc == null) continue;
                    var root = doc.rootVisualElement;
                    if (root == null) continue;
                    if (root.Q("PlayerReport") != null)
                        Tick(root);
                }
            }
            catch (Exception ex)
            {
                Plugin.LogSource?.LogDebug($"[PlayerProfileEnhancer] TickAllPanels skip: {ex.Message}");
            }
        }

        public static void Tick(VisualElement? root)
        {
            if (root == null) return;
            try
            {
                var playerReport = root.Q("PlayerReport");
                if (playerReport == null) return;

                EnhancePolygonRadar(playerReport);
                EnhanceShirtHeader(playerReport);
                EnhanceProsConsFit(playerReport);
            }
            catch (Exception ex)
            {
                Plugin.LogSource?.LogDebug($"[PlayerProfileEnhancer] skip: {ex.Message}");
            }
        }

        private static void EnsureReflection()
        {
            if (_reflectionInit) return;
            _reflectionInit = true;
            try
            {
                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    if ((asm.GetName().Name ?? "").Equals("FM.UI", StringComparison.OrdinalIgnoreCase))
                    {
                        _spiderType = asm.GetType("FM.UI.FMSpiderChart");
                        break;
                    }
                }
                if (_spiderType != null)
                {
                    _propDataSeries = _spiderType.GetProperty("m_dataSeriesList", BindingFlags.Public | BindingFlags.Instance);
                    _propAxisDirs = _spiderType.GetProperty("m_axisDirections", BindingFlags.Public | BindingFlags.Instance);
                }
            }
            catch { }
        }

        private static void EnhancePolygonRadar(VisualElement playerReport)
        {
            var expanded = playerReport.Q("AttributeSpiderChartExpanded");
            if (expanded == null) return;

            var spider = expanded.Q(className: "attributespiderchartplayerreport");
            if (spider == null) return;

            if (!spider.ClassListContains(DrawnClass))
                spider.AddToClassList(DrawnClass);

            var valueEls = new List<VisualElement>();
            CollectByName(spider, "Value", valueEls);
            foreach (var v in valueEls)
                v.style.display = DisplayStyle.None;

            var values = ReadSpiderValues(spider);
            var key = spider.GetHashCode();
            _cachedValues[key] = values;

            var overlay = spider.Q(OverlayName);
            if (overlay == null)
            {
                if (!_attachedLogged)
                {
                    _attachedLogged = true;
                    Plugin.LogSource?.LogInfo("[PlayerProfileEnhancer] Attached 4-band octagon radar overlay to #PlayerReport.");
                }
                overlay = new VisualElement { name = OverlayName };
                overlay.pickingMode = PickingMode.Ignore;
                overlay.style.position = Position.Absolute;
                overlay.style.left = 0;
                overlay.style.top = 0;
                overlay.style.right = 0;
                overlay.style.bottom = 0;
                overlay.generateVisualContent += new Action<MeshGenerationContext>(mgc =>
                {
                    DrawOctagonRadar(mgc, spider);
                });
                spider.Insert(0, overlay);
            }

            PositionLabels(spider);
            overlay.MarkDirtyRepaint();
        }

        private static float[] ReadSpiderValues(VisualElement spider)
        {
            const int count = 8;
            var result = new float[count];
            for (int i = 0; i < count; i++) result[i] = 0.5f;

            try
            {
                EnsureReflection();
                if (_spiderType != null && _propDataSeries != null && _spiderType.IsInstanceOfType(spider))
                {
                    var seriesList = _propDataSeries.GetValue(spider);
                    if (seriesList != null)
                    {
                        var indexer = seriesList.GetType().GetProperty("Item");
                        var countProp = seriesList.GetType().GetProperty("Count");
                        int sc = countProp != null ? Convert.ToInt32(countProp.GetValue(seriesList)) : 0;
                        if (sc > 0 && indexer != null)
                        {
                            var series0 = indexer.GetValue(seriesList, new object[] { 0 });
                            if (series0 != null)
                            {
                                _propDataPoints ??= series0.GetType().GetProperty("DataPoints", BindingFlags.Public | BindingFlags.Instance)
                                    ?? series0.GetType().GetProperty("m_dataPoints", BindingFlags.Public | BindingFlags.Instance)
                                    ?? series0.GetType().GetProperty("Points", BindingFlags.Public | BindingFlags.Instance);
                                var pts = _propDataPoints?.GetValue(series0);
                                if (pts != null)
                                {
                                    var pIndexer = pts.GetType().GetProperty("Item");
                                    var pCountProp = pts.GetType().GetProperty("Count");
                                    int pc = pCountProp != null ? Convert.ToInt32(pCountProp.GetValue(pts)) : 0;
                                    if (pc >= count && pIndexer != null)
                                    {
                                        for (int i = 0; i < count; i++)
                                        {
                                            var pt = pIndexer.GetValue(pts, new object[] { i });
                                            if (pt == null) continue;
                                            _propValue ??= pt.GetType().GetProperty("Value", BindingFlags.Public | BindingFlags.Instance)
                                                ?? pt.GetType().GetProperty("NormalizedValue", BindingFlags.Public | BindingFlags.Instance)
                                                ?? pt.GetType().GetProperty("m_value", BindingFlags.Public | BindingFlags.Instance);
                                            if (_propValue != null)
                                            {
                                                float v = Convert.ToSingle(_propValue.GetValue(pt));
                                                if (v > 1.0f) v /= 20.0f;
                                                result[i] = Mathf.Clamp(v, 0.05f, 1.0f);
                                            }
                                        }
                                        return result;
                                    }
                                }
                            }
                        }
                    }
                }
            }
            catch { }

            // Fallback: measure native #Value / point elements relative to center if present
            try
            {
                var rect = spider.contentRect;
                if (rect.width > 20f && rect.height > 20f)
                {
                    var cx = rect.width * 0.5f;
                    var cy = rect.height * 0.5f;
                    var maxR = Mathf.Min(rect.width, rect.height) * 0.34f;
                    var pts = new List<VisualElement>();
                    CollectByName(spider, "Value", pts);
                    if (pts.Count == count && maxR > 1f)
                    {
                        for (int i = 0; i < count; i++)
                        {
                            var b = pts[i].localBound;
                            var dx = (b.x + b.width * 0.5f) - cx;
                            var dy = (b.y + b.height * 0.5f) - cy;
                            var dist = Mathf.Sqrt(dx * dx + dy * dy);
                            result[i] = Mathf.Clamp(dist / maxR, 0.08f, 1.0f);
                        }
                    }
                }
            }
            catch { }

            return result;
        }

        private static void DrawOctagonRadar(MeshGenerationContext mgc, VisualElement spider)
        {
            var rect = spider.contentRect;
            if (rect.width < 40f || rect.height < 40f) return;

            var cx = rect.width * 0.5f;
            var cy = rect.height * 0.5f;
            var maxR = Mathf.Min(rect.width, rect.height) * 0.34f;
            const int sides = 8;

            var values = _cachedValues.TryGetValue(spider.GetHashCode(), out var cached) ? cached : new float[] { 0.6f, 0.6f, 0.6f, 0.6f, 0.6f, 0.6f, 0.6f, 0.6f };

            // 4 concentric octagons + 1 player polygon = 5 fans * (1 center + 8 rim = 9 verts, 24 indices)
            // + 8 axis lines + 8 player outline edges (each 4 verts, 6 indices)
            const int fanCount = 5;
            int totalVerts = fanCount * (sides + 1) + sides * 8;
            int totalIndices = fanCount * sides * 3 + sides * 12;
            var mwd = mgc.Allocate(totalVerts, totalIndices, null);
            if (mwd.vertexCount == 0) return;

            var verts = new Vertex[totalVerts];
            var indices = new ushort[totalIndices];
            int vi = 0;
            int ii = 0;

            void AddFan(float[] radii, Color col)
            {
                int centerIdx = vi;
                verts[vi++] = new Vertex { position = new Vector3(cx, cy, Vertex.nearZ), tint = col };
                for (int i = 0; i < sides; i++)
                {
                    float ang = -Mathf.PI * 0.5f + i * (2f * Mathf.PI / sides);
                    float r = radii[i];
                    verts[vi++] = new Vertex
                    {
                        position = new Vector3(cx + Mathf.Cos(ang) * r, cy + Mathf.Sin(ang) * r, Vertex.nearZ),
                        tint = col
                    };
                }
                for (int i = 0; i < sides; i++)
                {
                    int next = (i + 1) % sides;
                    indices[ii++] = (ushort)centerIdx;
                    indices[ii++] = (ushort)(centerIdx + 1 + i);
                    indices[ii++] = (ushort)(centerIdx + 1 + next);
                }
            }

            void AddLine(float x0, float y0, float x1, float y1, float halfW, Color col)
            {
                float dx = x1 - x0;
                float dy = y1 - y0;
                float len = Mathf.Sqrt(dx * dx + dy * dy);
                if (len < 0.001f) return;
                float nx = (-dy / len) * halfW;
                float ny = (dx / len) * halfW;
                int baseV = vi;
                verts[vi++] = new Vertex { position = new Vector3(x0 - nx, y0 - ny, Vertex.nearZ), tint = col };
                verts[vi++] = new Vertex { position = new Vector3(x0 + nx, y0 + ny, Vertex.nearZ), tint = col };
                verts[vi++] = new Vertex { position = new Vector3(x1 + nx, y1 + ny, Vertex.nearZ), tint = col };
                verts[vi++] = new Vertex { position = new Vector3(x1 - nx, y1 - ny, Vertex.nearZ), tint = col };
                indices[ii++] = (ushort)baseV;
                indices[ii++] = (ushort)(baseV + 1);
                indices[ii++] = (ushort)(baseV + 2);
                indices[ii++] = (ushort)baseV;
                indices[ii++] = (ushort)(baseV + 2);
                indices[ii++] = (ushort)(baseV + 3);
            }

            float[] Uniform(float ratio)
            {
                var arr = new float[sides];
                for (int i = 0; i < sides; i++) arr[i] = maxR * ratio;
                return arr;
            }

            AddFan(Uniform(1.00f), BandOuter);
            AddFan(Uniform(0.75f), BandMidHi);
            AddFan(Uniform(0.50f), BandMidLo);
            AddFan(Uniform(0.25f), BandInner);

            var playerRadii = new float[sides];
            for (int i = 0; i < sides; i++)
                playerRadii[i] = maxR * Mathf.Clamp(values[i], 0.06f, 1.0f);
            AddFan(playerRadii, PlayerFill);

            for (int i = 0; i < sides; i++)
            {
                float ang = -Mathf.PI * 0.5f + i * (2f * Mathf.PI / sides);
                AddLine(cx, cy, cx + Mathf.Cos(ang) * maxR, cy + Mathf.Sin(ang) * maxR, 0.6f, AxisColor);
            }

            for (int i = 0; i < sides; i++)
            {
                int next = (i + 1) % sides;
                float a0 = -Mathf.PI * 0.5f + i * (2f * Mathf.PI / sides);
                float a1 = -Mathf.PI * 0.5f + next * (2f * Mathf.PI / sides);
                AddLine(
                    cx + Mathf.Cos(a0) * playerRadii[i],
                    cy + Mathf.Sin(a0) * playerRadii[i],
                    cx + Mathf.Cos(a1) * playerRadii[next],
                    cy + Mathf.Sin(a1) * playerRadii[next],
                    1.0f,
                    PlayerStroke
                );
            }

            mwd.SetAllVertices(verts);
            mwd.SetAllIndices(indices);
        }

        private static void PositionLabels(VisualElement spider)
        {
            var rect = spider.contentRect;
            if (rect.width < 40f || rect.height < 40f) return;

            var labels = new List<VisualElement>();
            CollectByName(spider, "Label", labels);
            if (labels.Count != 8) return;

            var cx = rect.width * 0.5f;
            var cy = rect.height * 0.5f;
            var labelR = Mathf.Min(rect.width, rect.height) * 0.34f + 18f;
            for (int i = 0; i < 8; i++)
            {
                float ang = -Mathf.PI * 0.5f + i * (2f * Mathf.PI / 8f);
                labels[i].style.left = cx + Mathf.Cos(ang) * labelR;
                labels[i].style.top = cy + Mathf.Sin(ang) * labelR;
            }
        }

        private static void EnhanceShirtHeader(VisualElement playerReport)
        {
            var banner = playerReport.Q("report-player-banner-max");
            if (banner == null) return;

            var nameEl = banner.Q(className: "wtss-player-header__name") as TextElement;
            if (nameEl == null || string.IsNullOrWhiteSpace(nameEl.text)) return;

            var parts = nameEl.text.Trim().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            if (parts.Length == 0) return;
            var surname = parts[parts.Length - 1].ToUpperInvariant();

            var portrait = banner.Q(className: "wtss-player-profile-header__portrait");
            if (portrait == null) return;

            var shirtName = portrait.Q(className: "wtss-player-profile-header__shirt-name") as TextElement;
            if (shirtName != null && string.IsNullOrWhiteSpace(shirtName.text))
            {
                shirtName.text = surname;
            }
        }

        private static void EnhanceProsConsFit(VisualElement playerReport)
        {
            var banner = playerReport.Q("report-player-banner-max");
            if (banner == null) return;

            var prosCons = banner.Q(className: "wtss-player-header__pros-cons");
            if (prosCons == null) return;

            var iconsList = new List<VisualElement>();
            CollectByClass(prosCons, "wtss-player-header__native-report-icons", iconsList);
            foreach (var ic in iconsList)
            {
                ic.style.flexWrap = Wrap.Wrap;
                ic.style.overflow = Overflow.Hidden;
            }
        }

        private static void CollectByName(VisualElement root, string name, List<VisualElement> results)
        {
            if (root.name == name) results.Add(root);
            int c = root.childCount;
            for (int i = 0; i < c; i++)
                CollectByName(root[i], name, results);
        }

        private static void CollectByClass(VisualElement root, string cls, List<VisualElement> results)
        {
            if (root.ClassListContains(cls)) results.Add(root);
            int c = root.childCount;
            for (int i = 0; i < c; i++)
                CollectByClass(root[i], cls, results);
        }
    }
}
