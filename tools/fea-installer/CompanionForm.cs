using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace FEAInstaller
{
    internal sealed class PalettePreviewPanel : Panel
    {
        private ClubProfile? _profile;
        private Image? _heroThumb;
        private string _payloadDir = "";

        private static readonly (string Label, Func<ClubPalette, string> Getter)[] Swatches =
        {
            ("bgDark", p => p.BgDark),
            ("bg", p => p.Bg),
            ("surfDark", p => p.SurfaceDark),
            ("surface", p => p.Surface),
            ("raised", p => p.SurfaceRaised),
            ("light", p => p.SurfaceLight),
            ("hover", p => p.SurfaceHover),
            ("primary", p => p.Primary),
            ("second", p => p.Secondary),
            ("onPrim", p => p.OnPrimary)
        };

        public PalettePreviewPanel()
        {
            DoubleBuffered = true;
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            BackColor = Color.FromArgb(15, 21, 33);
        }

        public void SetProfile(ClubProfile? profile, string payloadDir)
        {
            _profile = profile;
            _payloadDir = payloadDir;
            _heroThumb?.Dispose();
            _heroThumb = null;

            if (profile != null && !string.IsNullOrWhiteSpace(profile.HeroAsset) && !string.IsNullOrWhiteSpace(payloadDir))
            {
                try
                {
                    string heroPath = Path.Combine(payloadDir, "skin", "fea-27", profile.HeroAsset.Replace('/', Path.DirectorySeparatorChar));
                    if (File.Exists(heroPath))
                    {
                        using var fs = File.OpenRead(heroPath);
                        using var src = Image.FromStream(fs);
                        _heroThumb = new Bitmap(src, new Size(160, 90));
                    }
                }
                catch { _heroThumb = null; }
            }
            Invalidate();
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                _heroThumb?.Dispose();
                _heroThumb = null;
            }
            base.Dispose(disposing);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            base.OnPaint(e);
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;

            var rect = ClientRectangle;
            if (rect.Width < 20 || rect.Height < 20) return;

            using var borderPen = new Pen(Color.FromArgb(36, 49, 71), 1f);
            g.DrawRectangle(borderPen, 0, 0, rect.Width - 1, rect.Height - 1);

            if (_profile == null)
            {
                using var f = new Font("Segoe UI", 9.5f);
                using var br = new SolidBrush(Color.FromArgb(148, 163, 184));
                g.DrawString("Listeden bir kulup veya imza profili secin.", f, br, 14, 14);
                return;
            }

            var pal = _profile.Palette;
            Color cBgDark = CompanionForm.ParseHexColor(pal.BgDark, Color.FromArgb(8, 12, 24));
            Color cBg = CompanionForm.ParseHexColor(pal.Bg, Color.FromArgb(14, 20, 38));
            Color cSurface = CompanionForm.ParseHexColor(pal.Surface, Color.FromArgb(22, 34, 64));
            Color cRaised = CompanionForm.ParseHexColor(pal.SurfaceRaised, Color.FromArgb(30, 46, 88));
            Color cPrimary = CompanionForm.ParseHexColor(pal.Primary, Color.FromArgb(245, 197, 24));
            Color cSecondary = CompanionForm.ParseHexColor(pal.Secondary, Color.FromArgb(59, 130, 246));
            Color cOnPrimary = CompanionForm.ParseHexColor(pal.OnPrimary, Color.FromArgb(10, 14, 26));

            // Top simulated FM27 header card
            var cardRect = new Rectangle(10, 10, rect.Width - 20, 82);
            using (var grad = new LinearGradientBrush(cardRect, cBgDark, cSurface, LinearGradientMode.Horizontal))
                g.FillRectangle(grad, cardRect);

            if (_heroThumb != null)
            {
                var thumbRect = new Rectangle(cardRect.Right - 134, cardRect.Top + 4, 128, cardRect.Height - 8);
                g.DrawImage(_heroThumb, thumbRect);
                using var scrim = new SolidBrush(Color.FromArgb(95, cBgDark));
                g.FillRectangle(scrim, thumbRect);
            }

            using (var accentPen = new Pen(cPrimary, 2f))
                g.DrawLine(accentPen, cardRect.Left, cardRect.Top, cardRect.Right, cardRect.Top);
            using (var cardBorder = new Pen(Color.FromArgb(70, 255, 255, 255), 1f))
                g.DrawRectangle(cardBorder, cardRect);

            using var titleFont = new Font("Segoe UI Semibold", 11f, FontStyle.Bold);
            using var metaFont = new Font("Segoe UI", 8.25f);
            using var pillFont = new Font("Segoe UI Semibold", 8f, FontStyle.Bold);
            using var whiteBrush = new SolidBrush(Color.FromArgb(245, 247, 250));
            using var mutedBrush = new SolidBrush(Color.FromArgb(203, 213, 225));

            g.DrawString(_profile.Name, titleFont, whiteBrush, cardRect.Left + 12, cardRect.Top + 10);
            string metaLine = $"Slug: {_profile.Slug}   |   Lig: {_profile.LeagueDisplay}   |   ClubID: {(_profile.ClubId?.ToString() ?? "-")}   |   StadID: {(_profile.StadiumId?.ToString() ?? "-")}";
            g.DrawString(metaLine, metaFont, mutedBrush, cardRect.Left + 12, cardRect.Top + 34);

            // Simulated Primary & Secondary pills inside mockup
            var pill1 = new Rectangle(cardRect.Left + 12, cardRect.Top + 55, 96, 20);
            using (var p1Br = new SolidBrush(cPrimary))
                g.FillRectangle(p1Br, pill1);
            using (var onPBr = new SolidBrush(cOnPrimary))
                g.DrawString("PRIMARY CTA", pillFont, onPBr, pill1.Left + 10, pill1.Top + 3);

            var pill2 = new Rectangle(pill1.Right + 8, cardRect.Top + 55, 92, 20);
            using (var p2Br = new SolidBrush(cRaised))
                g.FillRectangle(p2Br, pill2);
            using (var p2Pen = new Pen(cSecondary, 1.5f))
                g.DrawRectangle(p2Pen, pill2);
            g.DrawString("SECONDARY", pillFont, whiteBrush, pill2.Left + 11, pill2.Top + 3);

            string heroStatus = _heroThumb != null ? "Hero JPG: Hazir" : "Hero: Token zemin";
            g.DrawString(heroStatus, metaFont, mutedBrush, pill2.Right + 12, cardRect.Top + 57);

            // 10 palette swatches (2 rows x 5 columns)
            int gridTop = cardRect.Bottom + 10;
            int availW = rect.Width - 20;
            int cols = 5;
            int gap = 6;
            int cellW = Math.Max(48, (availW - (cols - 1) * gap) / cols);
            int cellH = Math.Max(34, (rect.Height - gridTop - 14 - gap) / 2);

            using var swLabelFont = new Font("Consolas", 7.5f, FontStyle.Bold);
            using var swHexFont = new Font("Consolas", 7.25f);

            for (int i = 0; i < Swatches.Length; i++)
            {
                int r = i / cols;
                int c = i % cols;
                int x = 10 + c * (cellW + gap);
                int y = gridTop + r * (cellH + gap);
                var cell = new Rectangle(x, y, cellW, cellH);

                string hex = Swatches[i].Getter(pal);
                Color swColor = CompanionForm.ParseHexColor(hex, cBg);
                using (var swBrush = new SolidBrush(swColor))
                    g.FillRectangle(swBrush, cell);

                using (var swPen = new Pen(Color.FromArgb(65, 255, 255, 255), 1f))
                    g.DrawRectangle(swPen, cell);

                double lum = (0.299 * swColor.R + 0.587 * swColor.G + 0.114 * swColor.B) / 255.0;
                Color fg = lum > 0.56 ? Color.FromArgb(12, 18, 30) : Color.FromArgb(242, 245, 250);
                using var fgBr = new SolidBrush(fg);
                g.DrawString(Swatches[i].Label, swLabelFont, fgBr, cell.Left + 5, cell.Top + 3);
                g.DrawString(hex.ToUpperInvariant(), swHexFont, fgBr, cell.Left + 5, cell.Top + 17);
            }
        }
    }

    internal sealed class CompanionForm : Form
    {
        private static readonly Color CanvasBg = Color.FromArgb(11, 15, 23);
        private static readonly Color CardBg = Color.FromArgb(18, 25, 38);
        private static readonly Color InputBg = Color.FromArgb(12, 18, 29);
        private static readonly Color BorderSubtle = Color.FromArgb(35, 48, 70);
        private static readonly Color AccentGold = Color.FromArgb(245, 197, 24);
        private static readonly Color AccentGoldText = Color.FromArgb(12, 17, 28);
        private static readonly Color TextPrimary = Color.FromArgb(238, 242, 247);
        private static readonly Color TextMuted = Color.FromArgb(148, 163, 184);
        private static readonly Color BadgeGreenBg = Color.FromArgb(18, 68, 48);
        private static readonly Color BadgeGreenFg = Color.FromArgb(110, 231, 183);
        private static readonly Color BadgeRedBg = Color.FromArgb(88, 24, 34);
        private static readonly Color BadgeRedFg = Color.FromArgb(252, 165, 165);
        private static readonly Color BadgeAmberBg = Color.FromArgb(78, 54, 16);
        private static readonly Color BadgeAmberFg = Color.FromArgb(253, 224, 71);

        private AppPaths _paths;
        private List<ClubProfile> _allProfiles = new();
        private List<ClubProfile> _filteredProfiles = new();
        private bool _busy;

        private readonly Label _fmBadge = new();
        private readonly Label _guardBadge = new();
        private readonly Label _snapshotBadge = new();
        private readonly TextBox _gameDirBox = new();
        private readonly Label _pathInfoLabel = new();
        private readonly Label _conflictBanner = new();

        private readonly CheckBox _chkCore = new();
        private readonly CheckBox _chkGta = new();
        private readonly CheckBox _chkSnapshot = new();
        private readonly CheckBox _chkShortcut = new();

        private readonly TextBox _searchBox = new();
        private readonly ComboBox _leagueFilter = new();
        private readonly Label _profileCountLabel = new();
        private readonly ListBox _profileList = new();
        private readonly PalettePreviewPanel _palettePreview = new();

        private readonly Button _btnInstall = new();
        private readonly Button _btnApplyTheme = new();
        private readonly Button _btnSnapshot = new();
        private readonly Button _btnRestore = new();
        private readonly Button _btnUninstall = new();
        private readonly Button _btnAutoDetect = new();
        private readonly Button _btnBrowse = new();

        private readonly TextBox _logBox = new();
        private readonly System.Windows.Forms.Timer _pollTimer = new();

        public CompanionForm(string? initialGameDir)
        {
            _paths = InstallerEngine.BuildPaths(initialGameDir);

            Text = $"{InstallerConstants.AppTitle} v{InstallerConstants.Version} — {InstallerConstants.Contact}";
            StartPosition = FormStartPosition.CenterScreen;
            Size = new Size(1160, 790);
            MinimumSize = new Size(1020, 700);
            BackColor = CanvasBg;
            ForeColor = TextPrimary;
            Font = new Font("Segoe UI", 9.25f);

            try
            {
                Icon? appIcon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
                if (appIcon != null) Icon = appIcon;
            }
            catch { }

            BuildLayout();
            LoadCatalogAndState();

            _pollTimer.Interval = 2000;
            _pollTimer.Tick += (_, _) => RefreshLiveBadgesOnly();
            _pollTimer.Start();
        }

        public int LoadedProfileCount => _allProfiles.Count;
        public ClubProfile? CurrentSelectedProfile => SelectedProfile;

        public static Color ParseHexColor(string? hex, Color fallback)
        {
            if (string.IsNullOrWhiteSpace(hex)) return fallback;
            try
            {
                string h = hex.Trim().TrimStart('#');
                if (h.Length == 6)
                {
                    int r = Convert.ToInt32(h.Substring(0, 2), 16);
                    int g = Convert.ToInt32(h.Substring(2, 2), 16);
                    int b = Convert.ToInt32(h.Substring(4, 2), 16);
                    return Color.FromArgb(r, g, b);
                }
            }
            catch { }
            return fallback;
        }

        private void BuildLayout()
        {
            var root = new TableLayoutPanel
            {
                Dock = DockStyle.Fill,
                ColumnCount = 1,
                RowCount = 3,
                Padding = new Padding(14, 12, 14, 12),
                BackColor = CanvasBg
            };
            root.RowStyles.Add(new RowStyle(SizeType.Absolute, 62f));
            root.RowStyles.Add(new RowStyle(SizeType.Percent, 100f));
            root.RowStyles.Add(new RowStyle(SizeType.Absolute, 185f));

            root.Controls.Add(BuildHeaderBar(), 0, 0);
            root.Controls.Add(BuildWorkspaceSplit(), 0, 1);
            root.Controls.Add(BuildLogCard(), 0, 2);

            Controls.Add(root);
        }

        private Control BuildHeaderBar()
        {
            var header = CreateCardPanel(new Padding(16, 10, 16, 10));
            header.Dock = DockStyle.Fill;
            header.Margin = new Padding(0, 0, 0, 10);

            var grid = new TableLayoutPanel
            {
                Dock = DockStyle.Fill,
                ColumnCount = 2,
                RowCount = 1
            };
            grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 50f));
            grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 50f));

            var titleFlow = new FlowLayoutPanel
            {
                Dock = DockStyle.Fill,
                FlowDirection = FlowDirection.LeftToRight,
                WrapContents = false,
                AutoSize = true
            };

            var lblTitle = new Label
            {
                Text = "FEA-27 COMPANION",
                Font = new Font("Segoe UI Semibold", 14.5f, FontStyle.Bold),
                ForeColor = TextPrimary,
                AutoSize = true,
                Margin = new Padding(0, 2, 10, 0)
            };

            var lblVer = CreateBadgeLabel($"v{InstallerConstants.Version}", Color.FromArgb(32, 46, 74), AccentGold);
            lblVer.Margin = new Padding(0, 5, 10, 0);

            var lblContact = new Label
            {
                Text = InstallerConstants.Contact,
                Font = new Font("Segoe UI Semibold", 9f, FontStyle.Bold),
                ForeColor = AccentGold,
                AutoSize = true,
                Margin = new Padding(0, 8, 0, 0)
            };

            titleFlow.Controls.Add(lblTitle);
            titleFlow.Controls.Add(lblVer);
            titleFlow.Controls.Add(lblContact);

            var badgeFlow = new FlowLayoutPanel
            {
                Dock = DockStyle.Fill,
                FlowDirection = FlowDirection.RightToLeft,
                WrapContents = false,
                AutoSize = true
            };

            StyleBadge(_fmBadge, "● FM27 KONTROL EDILIYOR", BadgeAmberBg, BadgeAmberFg);
            StyleBadge(_guardBadge, "Guard: Kontrol", BadgeAmberBg, BadgeAmberFg);
            StyleBadge(_snapshotBadge, "Snapshot: Kontrol", BadgeAmberBg, BadgeAmberFg);

            _fmBadge.Margin = new Padding(8, 4, 0, 0);
            _guardBadge.Margin = new Padding(8, 4, 0, 0);
            _snapshotBadge.Margin = new Padding(8, 4, 0, 0);

            badgeFlow.Controls.Add(_fmBadge);
            badgeFlow.Controls.Add(_guardBadge);
            badgeFlow.Controls.Add(_snapshotBadge);

            grid.Controls.Add(titleFlow, 0, 0);
            grid.Controls.Add(badgeFlow, 1, 0);
            header.Controls.Add(grid);
            return header;
        }

        private Control BuildWorkspaceSplit()
        {
            var split = new TableLayoutPanel
            {
                Dock = DockStyle.Fill,
                ColumnCount = 2,
                RowCount = 1,
                Margin = new Padding(0, 0, 0, 10)
            };
            split.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 45f));
            split.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 55f));

            split.Controls.Add(BuildLeftColumn(), 0, 0);
            split.Controls.Add(BuildRightColumn(), 1, 0);
            return split;
        }

        private Control BuildLeftColumn()
        {
            var col = new TableLayoutPanel
            {
                Dock = DockStyle.Fill,
                ColumnCount = 1,
                RowCount = 3,
                Margin = new Padding(0, 0, 6, 0)
            };
            col.RowStyles.Add(new RowStyle(SizeType.Absolute, 168f));
            col.RowStyles.Add(new RowStyle(SizeType.Percent, 100f));
            col.RowStyles.Add(new RowStyle(SizeType.Absolute, 118f));

            // 1. FM27 Path Detection Card
            var pathCard = CreateCardPanel(new Padding(14, 10, 14, 10));
            pathCard.Dock = DockStyle.Fill;
            pathCard.Margin = new Padding(0, 0, 0, 8);

            var pathHeader = CreateSectionHeader("1. FM27 KURULUM YOLU & YAN YANA KONTROL");
            pathHeader.Dock = DockStyle.Top;

            var pathRow = new TableLayoutPanel
            {
                Dock = DockStyle.Top,
                Height = 34,
                ColumnCount = 3,
                RowCount = 1,
                Margin = new Padding(0, 4, 0, 4)
            };
            pathRow.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100f));
            pathRow.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 102f));
            pathRow.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 84f));

            _gameDirBox.Dock = DockStyle.Fill;
            _gameDirBox.BackColor = InputBg;
            _gameDirBox.ForeColor = TextPrimary;
            _gameDirBox.BorderStyle = BorderStyle.FixedSingle;
            _gameDirBox.Font = new Font("Consolas", 9f);
            _gameDirBox.TextChanged += (_, _) =>
            {
                InstallerEngine.ApplyGameDir(_paths, _gameDirBox.Text);
                UpdateEnvironmentUi(logSummary: false);
            };

            StyleSecondaryButton(_btnAutoDetect, "Otomatik Bul");
            _btnAutoDetect.Dock = DockStyle.Fill;
            _btnAutoDetect.Margin = new Padding(6, 0, 0, 0);
            _btnAutoDetect.Click += (_, _) =>
            {
                string detected = InstallerEngine.ResolveGameDir(null, _paths.StateFile);
                if (!string.IsNullOrEmpty(detected))
                {
                    _gameDirBox.Text = detected;
                    AppendUiLog($"Otomatik FM27 yolu bulundu: {detected}");
                }
                else
                {
                    AppendUiLog("UYARI: FM27 kurulum yolu otomatik bulunamadi; 'Gozat...' ile fm.exe veya Content secin.");
                }
                UpdateEnvironmentUi(logSummary: false);
            };

            StyleSecondaryButton(_btnBrowse, "Gozat...");
            _btnBrowse.Dock = DockStyle.Fill;
            _btnBrowse.Margin = new Padding(6, 0, 0, 0);
            _btnBrowse.Click += (_, _) => BrowseGameDir();

            pathRow.Controls.Add(_gameDirBox, 0, 0);
            pathRow.Controls.Add(_btnAutoDetect, 1, 0);
            pathRow.Controls.Add(_btnBrowse, 2, 0);

            _pathInfoLabel.Dock = DockStyle.Top;
            _pathInfoLabel.Height = 36;
            _pathInfoLabel.ForeColor = TextMuted;
            _pathInfoLabel.Font = new Font("Segoe UI", 8.25f);
            _pathInfoLabel.Padding = new Padding(0, 4, 0, 0);

            _conflictBanner.Dock = DockStyle.Bottom;
            _conflictBanner.Height = 36;
            _conflictBanner.Font = new Font("Segoe UI", 8.25f, FontStyle.Bold);
            _conflictBanner.Padding = new Padding(8, 4, 8, 4);
            _conflictBanner.TextAlign = ContentAlignment.MiddleLeft;

            pathCard.Controls.Add(_pathInfoLabel);
            pathCard.Controls.Add(pathRow);
            pathCard.Controls.Add(pathHeader);
            pathCard.Controls.Add(_conflictBanner);

            // 2. Packages & Options Card
            var optCard = CreateCardPanel(new Padding(14, 10, 14, 10));
            optCard.Dock = DockStyle.Fill;
            optCard.Margin = new Padding(0, 0, 0, 8);

            var optHeader = CreateSectionHeader("2. PAKET BILESENLERI & KURULUM SECENEKLERI");
            optHeader.Dock = DockStyle.Top;

            var optFlow = new FlowLayoutPanel
            {
                Dock = DockStyle.Fill,
                FlowDirection = FlowDirection.TopDown,
                WrapContents = false,
                Padding = new Padding(2, 6, 2, 2)
            };

            _chkCore.Text = "FEA-27 Core Skin (skins\\fea-27 — 22 USS modulu + Guard dogrulamali)";
            _chkCore.Checked = true;
            _chkCore.Enabled = false;
            _chkCore.AutoSize = true;
            _chkCore.ForeColor = TextPrimary;
            _chkCore.Margin = new Padding(0, 2, 0, 6);

            _chkGta.Text = "Dahil: GTA Skin Koleksiyonu (Otomatik Kurulur — Dünya Ligleri & GTA Skin)";
            _chkGta.Checked = true;
            _chkGta.Enabled = false;
            _chkGta.AutoSize = true;
            _chkGta.ForeColor = TextPrimary;
            _chkGta.Margin = new Padding(0, 0, 0, 6);

            _chkSnapshot.Text = "Kurulum oncesi 5 oyun bundle snapshot yedegini al (%LOCALAPPDATA%)";
            _chkSnapshot.Checked = true;
            _chkSnapshot.AutoSize = true;
            _chkSnapshot.ForeColor = TextPrimary;
            _chkSnapshot.Margin = new Padding(0, 0, 0, 6);

            _chkShortcut.Text = "Masaustune 'FEA-27 Companion.lnk' kisayolu olustur";
            _chkShortcut.Checked = false;
            _chkShortcut.AutoSize = true;
            _chkShortcut.ForeColor = TextPrimary;
            _chkShortcut.Margin = new Padding(0, 0, 0, 4);

            optFlow.Controls.Add(_chkCore);
            optFlow.Controls.Add(_chkGta);
            optFlow.Controls.Add(_chkSnapshot);
            optFlow.Controls.Add(_chkShortcut);

            optCard.Controls.Add(optFlow);
            optCard.Controls.Add(optHeader);

            // 3. Actions Card
            var actCard = CreateCardPanel(new Padding(14, 10, 14, 10));
            actCard.Dock = DockStyle.Fill;

            var actGrid = new TableLayoutPanel
            {
                Dock = DockStyle.Fill,
                ColumnCount = 4,
                RowCount = 2
            };
            for (int i = 0; i < 4; i++)
                actGrid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 25f));
            actGrid.RowStyles.Add(new RowStyle(SizeType.Absolute, 44f));
            actGrid.RowStyles.Add(new RowStyle(SizeType.Absolute, 36f));

            _btnInstall.Text = "FEA-27 KUR / GUNCELLE (ATOMIK)";
            _btnInstall.Dock = DockStyle.Fill;
            _btnInstall.FlatStyle = FlatStyle.Flat;
            _btnInstall.FlatAppearance.BorderSize = 0;
            _btnInstall.BackColor = AccentGold;
            _btnInstall.ForeColor = AccentGoldText;
            _btnInstall.Font = new Font("Segoe UI", 10f, FontStyle.Bold);
            _btnInstall.Cursor = Cursors.Hand;
            _btnInstall.Margin = new Padding(0, 0, 0, 8);
            _btnInstall.Click += async (_, _) => await RunInstallAsync();
            actGrid.Controls.Add(_btnInstall, 0, 0);
            actGrid.SetColumnSpan(_btnInstall, 4);

            StyleSecondaryButton(_btnApplyTheme, "Temayi Uygula");
            _btnApplyTheme.Dock = DockStyle.Fill;
            _btnApplyTheme.Margin = new Padding(0, 0, 4, 0);
            _btnApplyTheme.Click += async (_, _) => await RunApplyThemeOnlyAsync();

            StyleSecondaryButton(_btnSnapshot, "Snapshot Al");
            _btnSnapshot.Dock = DockStyle.Fill;
            _btnSnapshot.Margin = new Padding(4, 0, 4, 0);
            _btnSnapshot.Click += async (_, _) => await RunSnapshotAsync();

            StyleSecondaryButton(_btnRestore, "Bundle Restore");
            _btnRestore.Dock = DockStyle.Fill;
            _btnRestore.Margin = new Padding(4, 0, 4, 0);
            _btnRestore.Click += async (_, _) => await RunRestoreAsync();

            StyleDangerButton(_btnUninstall, "Kaldir");
            _btnUninstall.Dock = DockStyle.Fill;
            _btnUninstall.Margin = new Padding(4, 0, 0, 0);
            _btnUninstall.Click += async (_, _) => await RunUninstallAsync();

            actGrid.Controls.Add(_btnApplyTheme, 0, 1);
            actGrid.Controls.Add(_btnSnapshot, 1, 1);
            actGrid.Controls.Add(_btnRestore, 2, 1);
            actGrid.Controls.Add(_btnUninstall, 3, 1);

            actCard.Controls.Add(actGrid);

            col.Controls.Add(pathCard, 0, 0);
            col.Controls.Add(optCard, 0, 1);
            col.Controls.Add(actCard, 0, 2);
            return col;
        }

        private Control BuildRightColumn()
        {
            var card = CreateCardPanel(new Padding(14, 10, 14, 10));
            card.Dock = DockStyle.Fill;
            card.Margin = new Padding(6, 0, 0, 0);

            var grid = new TableLayoutPanel
            {
                Dock = DockStyle.Fill,
                ColumnCount = 1,
                RowCount = 4
            };
            grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 24f));
            grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 36f));
            grid.RowStyles.Add(new RowStyle(SizeType.Percent, 100f));
            grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 192f));

            var header = CreateSectionHeader("3. DUNYA LIGLERI, IMZA & GTA SKIN TEMA SECICI (CANLI PALET ONIZLEME)");
            header.Dock = DockStyle.Fill;

            var filterBar = new TableLayoutPanel
            {
                Dock = DockStyle.Fill,
                ColumnCount = 3,
                RowCount = 1,
                Margin = new Padding(0, 2, 0, 6)
            };
            filterBar.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100f));
            filterBar.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 175f));
            filterBar.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 78f));

            _searchBox.Dock = DockStyle.Fill;
            _searchBox.BackColor = InputBg;
            _searchBox.ForeColor = TextPrimary;
            _searchBox.BorderStyle = BorderStyle.FixedSingle;
            _searchBox.PlaceholderText = "Kulup adi, slug veya Club ID ara...";
            _searchBox.TextChanged += (_, _) => ApplyProfileFilter();

            _leagueFilter.Dock = DockStyle.Fill;
            _leagueFilter.DropDownStyle = ComboBoxStyle.DropDownList;
            _leagueFilter.BackColor = InputBg;
            _leagueFilter.ForeColor = TextPrimary;
            _leagueFilter.FlatStyle = FlatStyle.Flat;
            _leagueFilter.Margin = new Padding(6, 0, 6, 0);
            _leagueFilter.SelectedIndexChanged += (_, _) => ApplyProfileFilter();

            _profileCountLabel.Dock = DockStyle.Fill;
            _profileCountLabel.TextAlign = ContentAlignment.MiddleCenter;
            _profileCountLabel.BackColor = Color.FromArgb(26, 36, 54);
            _profileCountLabel.ForeColor = AccentGold;
            _profileCountLabel.Font = new Font("Segoe UI Semibold", 8.5f, FontStyle.Bold);
            _profileCountLabel.Text = "0 / 0";

            filterBar.Controls.Add(_searchBox, 0, 0);
            filterBar.Controls.Add(_leagueFilter, 1, 0);
            filterBar.Controls.Add(_profileCountLabel, 2, 0);

            _profileList.Dock = DockStyle.Fill;
            _profileList.BackColor = InputBg;
            _profileList.ForeColor = TextPrimary;
            _profileList.BorderStyle = BorderStyle.FixedSingle;
            _profileList.DrawMode = DrawMode.OwnerDrawFixed;
            _profileList.ItemHeight = 28;
            _profileList.IntegralHeight = false;
            _profileList.Margin = new Padding(0, 0, 0, 8);
            _profileList.DrawItem += DrawProfileListItem;
            _profileList.SelectedIndexChanged += (_, _) =>
            {
                var sel = SelectedProfile;
                _palettePreview.SetProfile(sel, _paths.PayloadDir);
            };

            _palettePreview.Dock = DockStyle.Fill;

            grid.Controls.Add(header, 0, 0);
            grid.Controls.Add(filterBar, 0, 1);
            grid.Controls.Add(_profileList, 0, 2);
            grid.Controls.Add(_palettePreview, 0, 3);

            card.Controls.Add(grid);
            return card;
        }

        private Control BuildLogCard()
        {
            var card = CreateCardPanel(new Padding(14, 8, 14, 10));
            card.Dock = DockStyle.Fill;

            var topBar = new TableLayoutPanel
            {
                Dock = DockStyle.Top,
                Height = 28,
                ColumnCount = 4,
                RowCount = 1
            };
            topBar.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100f));
            topBar.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 110f));
            topBar.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 130f));
            topBar.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 80f));

            var lbl = CreateSectionHeader("4. CANLI ISLEM GUNLUGU (%LOCALAPPDATA%\\FEA-27 Installer\\logs\\install.log)");
            lbl.Dock = DockStyle.Fill;
            lbl.TextAlign = ContentAlignment.MiddleLeft;

            var btnRefresh = new Button();
            StyleSecondaryButton(btnRefresh, "Durumu Yenile");
            btnRefresh.Dock = DockStyle.Fill;
            btnRefresh.Font = new Font("Segoe UI", 8f);
            btnRefresh.Margin = new Padding(4, 0, 0, 2);
            btnRefresh.Click += (_, _) => UpdateEnvironmentUi(logSummary: true);

            var btnOpenState = new Button();
            StyleSecondaryButton(btnOpenState, "Log Klasorunu Ac");
            btnOpenState.Dock = DockStyle.Fill;
            btnOpenState.Font = new Font("Segoe UI", 8f);
            btnOpenState.Margin = new Padding(4, 0, 0, 2);
            btnOpenState.Click += (_, _) =>
            {
                try
                {
                    InstallerEngine.EnsureStateFolders(_paths);
                    Process.Start(new ProcessStartInfo("explorer.exe", $"\"{_paths.StateDir}\"") { UseShellExecute = true });
                }
                catch { }
            };

            var btnClear = new Button();
            StyleSecondaryButton(btnClear, "Temizle");
            btnClear.Dock = DockStyle.Fill;
            btnClear.Font = new Font("Segoe UI", 8f);
            btnClear.Margin = new Padding(4, 0, 0, 2);
            btnClear.Click += (_, _) => _logBox.Clear();

            topBar.Controls.Add(lbl, 0, 0);
            topBar.Controls.Add(btnRefresh, 1, 0);
            topBar.Controls.Add(btnOpenState, 2, 0);
            topBar.Controls.Add(btnClear, 3, 0);

            _logBox.Dock = DockStyle.Fill;
            _logBox.Multiline = true;
            _logBox.ReadOnly = true;
            _logBox.ScrollBars = ScrollBars.Vertical;
            _logBox.BackColor = InputBg;
            _logBox.ForeColor = Color.FromArgb(203, 213, 225);
            _logBox.BorderStyle = BorderStyle.FixedSingle;
            _logBox.Font = new Font("Consolas", 8.75f);

            card.Controls.Add(_logBox);
            card.Controls.Add(topBar);
            return card;
        }

        private ClubProfile? SelectedProfile =>
            _profileList.SelectedIndex >= 0 && _profileList.SelectedIndex < _filteredProfiles.Count
                ? _filteredProfiles[_profileList.SelectedIndex]
                : null;

        private void LoadCatalogAndState()
        {
            _gameDirBox.Text = _paths.GameDir;
            _allProfiles = InstallerEngine.LoadProfiles(_paths.PayloadDir);

            _leagueFilter.Items.Clear();
            _leagueFilter.Items.Add($"Dünya Ligleri & Tümü ({_allProfiles.Count})");
            foreach (var grp in _allProfiles
                .GroupBy(p => p.LeagueDisplay, StringComparer.OrdinalIgnoreCase)
                .OrderByDescending(g => g.Key.Equals("imza", StringComparison.OrdinalIgnoreCase))
                .ThenByDescending(g => g.Key.Equals("super-lig", StringComparison.OrdinalIgnoreCase))
                .ThenBy(g => g.Key))
            {
                _leagueFilter.Items.Add($"{grp.Key} ({grp.Count()})");
            }
            _leagueFilter.SelectedIndex = 0;

            var env = InstallerEngine.Inspect(_paths, deepHashPayload: false);
            _chkGta.Enabled = false;
            _chkGta.Checked = true;
            _chkShortcut.Checked = env.DesktopShortcutExists;

            SelectProfileBySlug(env.ActiveProfileSlug);
            AppendUiLog($"FEA-27 Companion v{InstallerConstants.Version} hazir ({InstallerConstants.Contact}).");
            AppendUiLog($"State dizini: {_paths.StateDir}");
            UpdateEnvironmentUi(logSummary: true);
        }

        private void SelectProfileBySlug(string? slug)
        {
            if (_filteredProfiles.Count == 0) return;
            if (!string.IsNullOrWhiteSpace(slug))
            {
                int idx = _filteredProfiles.FindIndex(p => p.Slug.Equals(slug, StringComparison.OrdinalIgnoreCase));
                if (idx >= 0)
                {
                    _profileList.SelectedIndex = idx;
                    return;
                }
            }
            if (_profileList.SelectedIndex < 0)
                _profileList.SelectedIndex = 0;
        }

        private void ApplyProfileFilter()
        {
            string? previousSlug = SelectedProfile?.Slug;
            string q = (_searchBox.Text ?? "").Trim();
            string? selectedLeague = null;
            if (_leagueFilter.SelectedIndex > 0 && _leagueFilter.SelectedItem is string raw)
            {
                int paren = raw.LastIndexOf(" (", StringComparison.Ordinal);
                selectedLeague = paren > 0 ? raw.Substring(0, paren) : raw;
            }

            _filteredProfiles = _allProfiles.Where(p =>
            {
                if (!string.IsNullOrEmpty(selectedLeague) &&
                    !p.LeagueDisplay.Equals(selectedLeague, StringComparison.OrdinalIgnoreCase))
                    return false;

                if (string.IsNullOrEmpty(q)) return true;

                return p.Name.Contains(q, StringComparison.OrdinalIgnoreCase) ||
                       p.Slug.Contains(q, StringComparison.OrdinalIgnoreCase) ||
                       p.LeagueDisplay.Contains(q, StringComparison.OrdinalIgnoreCase) ||
                       (p.ClubId.HasValue && p.ClubId.Value.ToString().Contains(q, StringComparison.Ordinal)) ||
                       (p.StadiumId.HasValue && p.StadiumId.Value.ToString().Contains(q, StringComparison.Ordinal)) ||
                       p.Aliases.Any(a => a.Contains(q, StringComparison.OrdinalIgnoreCase));
            }).ToList();

            _profileList.BeginUpdate();
            _profileList.Items.Clear();
            foreach (var p in _filteredProfiles)
                _profileList.Items.Add(p.Name);
            _profileList.EndUpdate();

            _profileCountLabel.Text = $"{_filteredProfiles.Count} / {_allProfiles.Count}";
            if (_filteredProfiles.Count > 0)
                SelectProfileBySlug(previousSlug);
            else
                _palettePreview.SetProfile(null, _paths.PayloadDir);
        }

        private void DrawProfileListItem(object? sender, DrawItemEventArgs e)
        {
            if (e.Index < 0 || e.Index >= _filteredProfiles.Count) return;
            var prof = _filteredProfiles[e.Index];
            bool selected = (e.State & DrawItemState.Selected) == DrawItemState.Selected;

            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;

            Color rowBg = selected ? Color.FromArgb(30, 44, 70) : (e.Index % 2 == 0 ? InputBg : Color.FromArgb(15, 22, 35));
            using (var bgBr = new SolidBrush(rowBg))
                g.FillRectangle(bgBr, e.Bounds);

            Color cPrim = ParseHexColor(prof.Palette.Primary, AccentGold);
            Color cBg = ParseHexColor(prof.Palette.BgDark, CanvasBg);

            if (selected)
            {
                using var selBar = new SolidBrush(cPrim);
                g.FillRectangle(selBar, e.Bounds.Left, e.Bounds.Top, 4, e.Bounds.Height);
            }

            // Dual color chip
            var chipOuter = new Rectangle(e.Bounds.Left + 10, e.Bounds.Top + 6, 16, 16);
            using (var b1 = new SolidBrush(cBg))
                g.FillEllipse(b1, chipOuter);
            using (var p1 = new Pen(cPrim, 2.2f))
                g.DrawEllipse(p1, chipOuter);

            var dotInner = new Rectangle(e.Bounds.Left + 14, e.Bounds.Top + 10, 8, 8);
            using (var b2 = new SolidBrush(cPrim))
                g.FillEllipse(b2, dotInner);

            using var nameFont = new Font("Segoe UI Semibold", 9f, selected ? FontStyle.Bold : FontStyle.Regular);
            using var tagFont = new Font("Consolas", 8f);
            using var fgBr = new SolidBrush(selected ? Color.White : TextPrimary);
            using var mutedBr = new SolidBrush(TextMuted);

            g.DrawString(prof.Name, nameFont, fgBr, e.Bounds.Left + 34, e.Bounds.Top + 5);

            string rightTag = prof.ClubId.HasValue
                ? $"{prof.LeagueDisplay} · #{prof.ClubId.Value}"
                : $"{prof.LeagueDisplay}";
            SizeF tagSize = g.MeasureString(rightTag, tagFont);
            g.DrawString(rightTag, tagFont, mutedBr, e.Bounds.Right - tagSize.Width - 10, e.Bounds.Top + 6);
        }

        private void BrowseGameDir()
        {
            using var dlg = new FolderBrowserDialog
            {
                Description = "Football Manager 27 kurulum klasorunu (fm.exe iceren Content dizini) secin",
                UseDescriptionForTitle = true,
                ShowNewFolderButton = false
            };
            if (Directory.Exists(_paths.GameDir))
                dlg.InitialDirectory = _paths.GameDir;

            if (dlg.ShowDialog(this) == DialogResult.OK && !string.IsNullOrWhiteSpace(dlg.SelectedPath))
            {
                string? norm = InstallerEngine.NormalizeGameDir(dlg.SelectedPath);
                _gameDirBox.Text = norm ?? dlg.SelectedPath;
                if (norm != null)
                    AppendUiLog($"FM27 yolu manuel secildi: {norm}");
                else
                    AppendUiLog($"UYARI: Secilen klasorde fm.exe veya StandaloneWindows64 bulunamadi: {dlg.SelectedPath}");
                UpdateEnvironmentUi(logSummary: false);
            }
        }

        private void RefreshLiveBadgesOnly()
        {
            if (IsDisposed) return;
            bool running = InstallerEngine.IsGameRunning();
            if (running)
                StyleBadge(_fmBadge, "● FM27 ACIK (Kilitli)", BadgeRedBg, BadgeRedFg);
            else
                StyleBadge(_fmBadge, "● FM27 KAPALI (Hazir)", BadgeGreenBg, BadgeGreenFg);

            UpdateActionButtonsEnabled(running);
        }

        private void UpdateEnvironmentUi(bool logSummary)
        {
            var env = InstallerEngine.Inspect(_paths, deepHashPayload: false);

            if (env.FmRunning)
                StyleBadge(_fmBadge, "● FM27 ACIK (Kilitli)", BadgeRedBg, BadgeRedFg);
            else
                StyleBadge(_fmBadge, "● FM27 KAPALI (Hazir)", BadgeGreenBg, BadgeGreenFg);

            if (env.PayloadGuardMatch && (!env.FeaInstalled || env.LiveGuardMatch))
                StyleBadge(_guardBadge, "Guard: stadium-city.uss MATCH", BadgeGreenBg, BadgeGreenFg);
            else if (!env.PayloadFound)
                StyleBadge(_guardBadge, "Guard: Payload Yok", BadgeRedBg, BadgeRedFg);
            else
                StyleBadge(_guardBadge, "Guard: MISMATCH", BadgeRedBg, BadgeRedFg);

            if (env.SnapshotAvailable)
                StyleBadge(_snapshotBadge, $"Snapshot: Hazir ({env.SnapshotBundleCount} bundle)", BadgeGreenBg, BadgeGreenFg);
            else
                StyleBadge(_snapshotBadge, "Snapshot: Henuz Yok", BadgeAmberBg, BadgeAmberFg);

            string gameStatus = env.GameDirValid
                ? $"Bundle yolu: OK ({(env.BundleDirWritable ? "Yazilabilir" : " Salt-okunur / Yonetici gerekli")})"
                : "Bundle yolu: Bulunamadi (fm.exe iceren Content klasorunu secin)";
            string skinStatus = $"Hedef skin: {_paths.FeaSkinDir} ({(env.FeaInstalled ? "Kurulu" : "Kurulu degil")})";
            _pathInfoLabel.Text = $"{gameStatus}\n{skinStatus}";

            if (env.HollymanInstalled)
            {
                _conflictBanner.BackColor = BadgeAmberBg;
                _conflictBanner.ForeColor = BadgeAmberFg;
                _conflictBanner.Text = "⚠ " + env.ConflictNote;
            }
            else
            {
                _conflictBanner.BackColor = Color.FromArgb(16, 40, 34);
                _conflictBanner.ForeColor = BadgeGreenFg;
                _conflictBanner.Text = "✓ " + env.ConflictNote;
            }

            UpdateActionButtonsEnabled(env.FmRunning);

            if (logSummary)
            {
                AppendUiLog($"Durum -> FM27: {(env.FmRunning ? "ACIK" : "KAPALI")} | Payload: {env.ManifestFileCount} dosya | Profiller: {env.ProfileCount} | Guard: {(env.PayloadGuardMatch ? "MATCH" : "FAIL")} | Snapshot: {(env.SnapshotAvailable ? "Var" : "Yok")}");
                if (env.HollymanInstalled)
                    AppendUiLog(env.ConflictNote);
            }
        }

        private void UpdateActionButtonsEnabled(bool fmRunning)
        {
            bool validDir = !string.IsNullOrEmpty(_paths.BundleDir) && Directory.Exists(_paths.BundleDir);
            bool feaInstalled = Directory.Exists(_paths.FeaSkinDir);

            _btnInstall.Enabled = !_busy && !fmRunning && validDir && Directory.Exists(_paths.PayloadDir);
            _btnApplyTheme.Enabled = !_busy && !fmRunning && feaInstalled && SelectedProfile != null;
            _btnSnapshot.Enabled = !_busy && !fmRunning && validDir;
            _btnRestore.Enabled = !_busy && !fmRunning && validDir && InstallerEngine.HasSnapshot(_paths);
            _btnUninstall.Enabled = !_busy && !fmRunning && (feaInstalled || Directory.Exists(_paths.GtaTargetDir));
        }

        private void SetBusy(bool busy)
        {
            _busy = busy;
            UseWaitCursor = busy;
            _gameDirBox.Enabled = !busy;
            _btnAutoDetect.Enabled = !busy;
            _btnBrowse.Enabled = !busy;
            _chkGta.Enabled = false;
            _chkSnapshot.Enabled = !busy;
            _chkShortcut.Enabled = !busy;
            RefreshLiveBadgesOnly();
        }

        private async Task RunInstallAsync()
        {
            var profile = SelectedProfile;
            var opts = new InstallOptions
            {
                InstallGtaSkin = true,
                ClubSlug = profile?.Slug,
                TakeBundleSnapshot = _chkSnapshot.Checked,
                CreateDesktopShortcut = _chkShortcut.Checked
            };

            SetBusy(true);
            try
            {
                int rc = await Task.Run(() => InstallerEngine.Install(_paths, opts, profile, AppendUiLogThreadSafe));
                UpdateEnvironmentUi(logSummary: false);
                if (rc == 0)
                {
                    MessageBox.Show(
                        this,
                        $"FEA-27 v{InstallerConstants.Version} basariyla kuruldu!\n\nAktif Tema: {profile?.Name ?? "Varsayilan"}\nGuard: stadium-city.uss MATCH",
                        InstallerConstants.AppTitle,
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Information);
                }
                else
                {
                    MessageBox.Show(
                        this,
                        $"Kurulum tamamlanamadi (Kod: {rc}). Ayrintilar canli log panelinde yer aliyor.",
                        InstallerConstants.AppTitle,
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Warning);
                }
            }
            finally
            {
                SetBusy(false);
            }
        }

        private async Task RunApplyThemeOnlyAsync()
        {
            var profile = SelectedProfile;
            if (profile == null) return;

            SetBusy(true);
            try
            {
                int rc = await Task.Run(() => InstallerEngine.ApplyProfileOnly(_paths, profile, AppendUiLogThreadSafe));
                UpdateEnvironmentUi(logSummary: false);
                if (rc != 0)
                {
                    MessageBox.Show(
                        this,
                        $"Tema uygulanamadi (Kod: {rc}).",
                        InstallerConstants.AppTitle,
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Warning);
                }
            }
            finally
            {
                SetBusy(false);
            }
        }

        private async Task RunSnapshotAsync()
        {
            bool overwrite = false;
            if (InstallerEngine.HasSnapshot(_paths))
            {
                var confirm = MessageBox.Show(
                    this,
                    "Mevcut bir bundle snapshot zaten kayitli.\nMevcut canli bundle'lar ile snapshot uzerine yazilsin mi?",
                    "Snapshot Onayi",
                    MessageBoxButtons.YesNo,
                    MessageBoxIcon.Question);
                if (confirm != DialogResult.Yes) return;
                overwrite = true;
            }

            SetBusy(true);
            try
            {
                await Task.Run(() => InstallerEngine.TakeSnapshot(_paths, overwrite, AppendUiLogThreadSafe));
                UpdateEnvironmentUi(logSummary: false);
            }
            finally
            {
                SetBusy(false);
            }
        }

        private async Task RunRestoreAsync()
        {
            var confirm = MessageBox.Show(
                this,
                "Kayitli snapshot bundle'lari FM27 kurulum dizinine geri yuklenecek.\nDevam edilsin mi?",
                "Bundle Restore Onayi",
                MessageBoxButtons.YesNo,
                MessageBoxIcon.Question);
            if (confirm != DialogResult.Yes) return;

            SetBusy(true);
            try
            {
                int rc = await Task.Run(() => InstallerEngine.RestoreSnapshot(_paths, AppendUiLogThreadSafe));
                UpdateEnvironmentUi(logSummary: false);
                if (rc == 0)
                {
                    MessageBox.Show(this, "Bundle snapshot basariyla geri yuklendi.", InstallerConstants.AppTitle, MessageBoxButtons.OK, MessageBoxIcon.Information);
                }
            }
            finally
            {
                SetBusy(false);
            }
        }

        private async Task RunUninstallAsync()
        {
            bool hasGta = Directory.Exists(_paths.GtaTargetDir);
            var res = MessageBox.Show(
                this,
                hasGta
                    ? "skins\\fea-27 kaldirilacak.\nOpsiyonel graphics\\gta-skin klasoru de kaldirilsin mi? (Evet = ikisi de, Hayir = yalnizca fea-27, Iptal = vazgec)"
                    : "skins\\fea-27 klasoru kaldirilacak. Devam edilsin mi?",
                "FEA-27 Kaldir",
                hasGta ? MessageBoxButtons.YesNoCancel : MessageBoxButtons.YesNo,
                MessageBoxIcon.Warning);

            if (res == DialogResult.Cancel || (!hasGta && res == DialogResult.No)) return;
            bool removeGta = hasGta && res == DialogResult.Yes;

            SetBusy(true);
            try
            {
                await Task.Run(() => InstallerEngine.Uninstall(_paths, removeGta, AppendUiLogThreadSafe));
                UpdateEnvironmentUi(logSummary: false);
            }
            finally
            {
                SetBusy(false);
            }
        }

        private void AppendUiLogThreadSafe(string msg)
        {
            if (IsDisposed) return;
            if (InvokeRequired)
            {
                BeginInvoke(new Action<string>(AppendUiLog), msg);
                return;
            }
            AppendUiLog(msg);
        }

        private void AppendUiLog(string msg)
        {
            if (_logBox.IsDisposed) return;
            string line = $"[{DateTime.Now:HH:mm:ss}] {msg}{Environment.NewLine}";
            _logBox.AppendText(line);
        }

        private static Panel CreateCardPanel(Padding padding)
        {
            var p = new Panel
            {
                BackColor = CardBg,
                Padding = padding
            };
            p.Paint += (_, e) =>
            {
                using var pen = new Pen(BorderSubtle, 1f);
                e.Graphics.DrawRectangle(pen, 0, 0, p.Width - 1, p.Height - 1);
            };
            return p;
        }

        private static Label CreateSectionHeader(string text) =>
            new()
            {
                Text = text,
                Font = new Font("Segoe UI Semibold", 8.25f, FontStyle.Bold),
                ForeColor = AccentGold,
                Height = 20,
                AutoSize = false
            };

        private static Label CreateBadgeLabel(string text, Color bg, Color fg)
        {
            var l = new Label
            {
                AutoSize = true,
                Padding = new Padding(8, 3, 8, 3),
                Font = new Font("Segoe UI Semibold", 8.25f, FontStyle.Bold)
            };
            StyleBadge(l, text, bg, fg);
            return l;
        }

        private static void StyleBadge(Label lbl, string text, Color bg, Color fg)
        {
            lbl.Text = text;
            lbl.BackColor = bg;
            lbl.ForeColor = fg;
            lbl.AutoSize = true;
            lbl.Padding = new Padding(9, 4, 9, 4);
            lbl.Font = new Font("Segoe UI Semibold", 8.25f, FontStyle.Bold);
        }

        private static void StyleSecondaryButton(Button btn, string text)
        {
            btn.Text = text;
            btn.FlatStyle = FlatStyle.Flat;
            btn.FlatAppearance.BorderColor = BorderSubtle;
            btn.FlatAppearance.BorderSize = 1;
            btn.BackColor = Color.FromArgb(24, 34, 52);
            btn.ForeColor = TextPrimary;
            btn.Font = new Font("Segoe UI Semibold", 8.75f, FontStyle.Bold);
            btn.Cursor = Cursors.Hand;
        }

        private static void StyleDangerButton(Button btn, string text)
        {
            btn.Text = text;
            btn.FlatStyle = FlatStyle.Flat;
            btn.FlatAppearance.BorderColor = Color.FromArgb(127, 29, 29);
            btn.FlatAppearance.BorderSize = 1;
            btn.BackColor = Color.FromArgb(62, 20, 28);
            btn.ForeColor = BadgeRedFg;
            btn.Font = new Font("Segoe UI Semibold", 8.75f, FontStyle.Bold);
            btn.Cursor = Cursors.Hand;
        }
    }
}
