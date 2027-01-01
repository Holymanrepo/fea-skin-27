using System;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;

namespace FEAInstaller
{
    internal static class Program
    {
        private const int AttachParentProcess = -1;

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool AttachConsole(int dwProcessId);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool AllocConsole();

        private static readonly string[] CliTriggers =
        {
            "--cli", "-c", "--help", "-h", "--version", "-v",
            "--status", "--list-profiles", "--install", "--apply-profile",
            "--snapshot", "--restore", "--uninstall"
        };

        [STAThread]
        static int Main(string[] args)
        {
            if (args.Any(a => a.Equals("--ui-smoke", StringComparison.OrdinalIgnoreCase)))
            {
                EnsureConsoleAttached(allocateIfNoParent: false);
                ApplicationConfiguration.Initialize();
                using var form = new CompanionForm(null);
                form.Opacity = 0;
                form.ShowInTaskbar = false;
                form.Shown += (_, _) =>
                {
                    form.Refresh();
                    form.Close();
                };
                Application.Run(form);
                var prof = form.CurrentSelectedProfile;
                int count = form.LoadedProfileCount;
                string renderedHash = prof != null ? ThemeGenerator.Render(prof).ThemeSha256 : "none";
                Console.WriteLine($"UI_SMOKE_OK profiles={count} selected={prof?.Slug ?? "none"} theme_sha256={renderedHash}");
                return count == 83 ? 0 : 9;
            }

            bool cliMode = args.Any(a => CliTriggers.Any(t => a.Equals(t, StringComparison.OrdinalIgnoreCase)));
            if (cliMode)
            {
                EnsureConsoleAttached(allocateIfNoParent: args.Any(a => a.Equals("--cli", StringComparison.OrdinalIgnoreCase)));
                return CliRunner.Run(args);
            }

            string? initialGameDir = null;
            for (int i = 0; i < args.Length - 1; i++)
            {
                if (args[i].Equals("--game-dir", StringComparison.OrdinalIgnoreCase))
                {
                    initialGameDir = args[i + 1];
                    break;
                }
            }

            ApplicationConfiguration.Initialize();
            Application.Run(new CompanionForm(initialGameDir));
            return 0;
        }

        private static void EnsureConsoleAttached(bool allocateIfNoParent)
        {
            try
            {
                bool redirected = Console.IsOutputRedirected || Console.IsErrorRedirected;
                if (!redirected)
                {
                    bool attached = AttachConsole(AttachParentProcess);
                    if (!attached && allocateIfNoParent)
                        attached = AllocConsole();

                    if (attached)
                    {
                        var utf8 = new UTF8Encoding(false);
                        Console.SetOut(new StreamWriter(Console.OpenStandardOutput(), utf8) { AutoFlush = true });
                        Console.SetError(new StreamWriter(Console.OpenStandardError(), utf8) { AutoFlush = true });
                        if (!Console.IsInputRedirected)
                            Console.SetIn(new StreamReader(Console.OpenStandardInput(), utf8));
                    }
                }
            }
            catch { }
        }
    }
}
