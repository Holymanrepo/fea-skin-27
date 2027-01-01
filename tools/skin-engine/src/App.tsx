import { useCallback, useEffect, useState, type ReactNode } from "react";
import { ProgressOverlay } from "./components/ProgressOverlay";
import { TitleBar, type Tab } from "./components/TitleBar";
import { Button, Dialog } from "./components/ui";
import { UpdateBanner } from "./components/UpdatePanel";
import { useI18n } from "./i18n";
import { api, toEngineError } from "./lib/api";
import type { ClubProfile, EngineError, FolderKind, Progress, Snapshot, StadiumPackStatus } from "./lib/types";
import { useUpdate } from "./lib/update";
import { Changelog } from "./screens/Changelog";
import { Extras } from "./screens/Extras";
import { FirstRun } from "./screens/FirstRun";
import { Guide } from "./screens/Guide";
import { Home } from "./screens/Home";
import { Settings } from "./screens/Settings";
import { Themes } from "./screens/Themes";

interface Task {
  title: string;
  progress: Progress | null;
  log: string[];
  cancelling: boolean;
}

interface Prompt {
  title: string;
  body: ReactNode;
  confirm?: { label: string; danger?: boolean; run: () => void };
}

function parseHexRgb(hex: string): [number, number, number] {
  const clean = hex.replace(/^#/, "");
  if (clean.length !== 6) return [8, 17, 45];
  return [
    Number.parseInt(clean.slice(0, 2), 16) || 0,
    Number.parseInt(clean.slice(2, 4), 16) || 0,
    Number.parseInt(clean.slice(4, 6), 16) || 0,
  ];
}

function blendHex(hexA: string, weightA: number, hexB: string, weightB: number): string {
  const [ra, ga, ba] = parseHexRgb(hexA);
  const [rb, gb, bb] = parseHexRgb(hexB);
  const total = weightA + weightB || 1;
  const r = Math.floor((ra * weightA + rb * weightB) / total);
  const g = Math.floor((ga * weightA + gb * weightB) / total);
  const b = Math.floor((ba * weightA + bb * weightB) / total);
  return `#${r.toString(16).padStart(2, "0")}${g.toString(16).padStart(2, "0")}${b.toString(16).padStart(2, "0")}`;
}

function hexToRgba(hex: string, alpha: number): string {
  const [r, g, b] = parseHexRgb(hex);
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

export function App() {
  const { t } = useI18n();
  const [tab, setTab] = useState<Tab>("home");
  const update = useUpdate();
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  const [profiles, setProfiles] = useState<ClubProfile[]>([]);
  const [stadiumPack, setStadiumPack] = useState<StadiumPackStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<EngineError | null>(null);
  const [task, setTask] = useState<Task | null>(null);
  const [prompt, setPrompt] = useState<Prompt | null>(null);
  const [maximised, setMaximised] = useState(false);
  const [applying, setApplying] = useState<string | null>(null);
  const [createShortcut, setCreateShortcut] = useState(true);

  const syncUiTheme = useCallback((profile: ClubProfile | undefined) => {
    if (!profile) return;
    const p = profile.palette;
    const root = document.documentElement.style;
    root.setProperty("--fea-ui-background-dark", p.bgDark);
    root.setProperty("--fea-ui-background", p.bg);
    root.setProperty("--fea-ui-surface-dark", p.surfaceDark);
    root.setProperty("--fea-ui-surface", p.surface);
    root.setProperty("--fea-ui-surface-raised", p.surfaceRaised);
    root.setProperty("--fea-ui-surface-light", p.surfaceLight);
    root.setProperty("--fea-ui-surface-hover", p.surfaceHover);
    root.setProperty("--fea-ui-primary", p.primary);
    root.setProperty("--fea-ui-secondary", p.secondary);
    root.setProperty("--fea-ui-on-primary", p.onPrimary);
    root.setProperty("--fea-ui-btn-bg", blendHex(p.bgDark, 30, p.surfaceDark, 70));
    root.setProperty("--fea-ui-btn-hover", p.surfaceRaised);
    root.setProperty("--fea-ui-btn-active", p.bg);
    root.setProperty("--fea-ui-btn-border", hexToRgba(p.primary, 0.48));
    root.setProperty("--fea-ui-btn-text", "#f8fafc");
  }, []);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const client = await api();
      const [snap, profs] = await Promise.all([
        client.snapshot(),
        client.listProfiles().catch(() => [] as ClubProfile[]),
      ]);
      setSnapshot(snap);
      setProfiles(profs);
      setStadiumPack(snap.stadiumPack);
      const active = profs.find((p) => p.slug === snap.activeProfileSlug);
      syncUiTheme(active);
    } catch (failure) {
      setError(toEngineError(failure));
    } finally {
      setLoading(false);
    }
  }, [syncUiTheme]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useEffect(() => {
    let stop: Array<() => void> = [];
    let cancelled = false;
    void (async () => {
      const client = await api();
      const off = await Promise.all([
        client.onProgress((progress) =>
          setTask((current) => (current ? { ...current, progress } : current)),
        ),
        client.onLog((line) =>
          setTask((current) => (current ? { ...current, log: [...current.log.slice(-400), line] } : current)),
        ),
        client.onMaximised(setMaximised),
      ]);
      if (cancelled) off.forEach((u) => u());
      else stop = off;
    })();
    return () => {
      cancelled = true;
      stop.forEach((u) => u());
    };
  }, []);

  const runInstall = async (skinOnly: boolean) => {
    setError(null);
    setPrompt(null);
    setTask({ title: t.dialogs.installingTask, progress: null, log: [], cancelling: false });
    try {
      const report = await (await api()).install({
        profileSlug: snapshot?.activeProfileSlug ?? null,
        installGtaSkin: true,
        createShortcut,
        skinOnly,
      });
      setTask(null);
      await refresh();
      setPrompt({
        title: t.dialogs.installedTitle(report.version),
        body: (
          <>
            <p>
              <strong>{t.dialogs.installedStatusLabel}</strong> {t.dialogs.installedStatusOk}
            </p>
            {report.bundlePatchSkippedReason && <p className="text-warning">{report.bundlePatchSkippedReason}</p>}
            {report.shortcutPath && <p>{t.dialogs.installedShortcut(report.shortcutPath)}</p>}
            <p>{t.dialogs.installedReloadHint}</p>
          </>
        ),
      });
    } catch (failure) {
      setTask(null);
      const err = toEngineError(failure);
      if (err.code !== "cancelled") setError(err);
    }
  };

  const applyProfile = async (profile: ClubProfile) => {
    setApplying(profile.slug);
    syncUiTheme(profile);
    try {
      await (await api()).applyProfile(profile.slug);
      await refresh();
    } catch (failure) {
      setError(toEngineError(failure));
    } finally {
      setApplying(null);
    }
  };

  const chooseFolder = async (kind: "game" | "user", preset?: string) => {
    try {
      const client = await api();
      const picked =
        preset ??
        (await client.pickFolder(
          kind === "game" ? t.dialogs.pickGameFolder : t.dialogs.pickUserFolder,
          kind === "game" ? snapshot?.game?.root : snapshot?.userDir,
        ));
      if (!picked) return;
      setError(null);
      if (kind === "game") await client.setGameDir(picked);
      else await client.setUserDir(picked);
      await refresh();
    } catch (failure) {
      setPrompt({
        title: t.dialogs.invalidFolderTitle,
        body: <p className="selectable">{toEngineError(failure).message}</p>,
      });
    }
  };

  const runRestore = async () => {
    setPrompt(null);
    setTask({ title: t.dialogs.repairTask, progress: null, log: [], cancelling: false });
    try {
      const report = await (await api()).restoreBundles();
      setTask(null);
      await refresh();
      setPrompt({
        title: t.dialogs.repairDoneTitle,
        body: <p>{t.dialogs.repairDoneBody(report.restored.length)}</p>,
      });
    } catch (failure) {
      setTask(null);
      setError(toEngineError(failure));
    }
  };

  const confirmRepairToVanilla = () => {
    setPrompt({
      title: t.dialogs.repairConfirmTitle,
      body: <p>{t.dialogs.repairConfirmBody}</p>,
      confirm: { label: t.dialogs.repairConfirmButton, run: () => void runRestore() },
    });
  };

  const runUninstall = async () => {
    setPrompt(null);
    setTask({ title: t.dialogs.uninstallTask, progress: null, log: [], cancelling: false });
    try {
      await (await api()).uninstall(false);
      setTask(null);
      await refresh();
      setPrompt({
        title: t.dialogs.uninstallDoneTitle,
        body: <p>{t.dialogs.uninstallDoneBody}</p>,
      });
    } catch (failure) {
      setTask(null);
      setError(toEngineError(failure));
    }
  };

  const runDownloadStadiumPack = async () => {
    setTask({ title: "Downloading stadium pack", progress: null, log: [], cancelling: false });
    try {
      const client = await api();
      const status = await client.downloadStadiumPack();
      setStadiumPack(status);
      setTask(null);
      await refresh();
    } catch (failure) {
      setTask(null);
      setError(toEngineError(failure));
    }
  };

  const inspectCustomStadiums = async () => {
    try {
      const client = await api();
      const picked = await client.pickFolder(t.dialogs.pickStadiumFolder, snapshot?.userDir);
      if (!picked) return;
      setStadiumPack(await client.inspectStadiums(picked));
    } catch (failure) {
      setError(toEngineError(failure));
    }
  };

  const createDesktopShortcut = async () => {
    try {
      const path = await (await api()).createShortcut();
      await refresh();
      setPrompt({ title: t.dialogs.shortcutDoneTitle, body: <p className="selectable font-mono text-[12px]">{path}</p> });
    } catch (failure) {
      setError(toEngineError(failure));
    }
  };

  const mac = snapshot ? snapshot.platform === "mac" : /Mac/i.test(navigator.userAgent);
  const needsFolders = !!snapshot && (!snapshot.game || !snapshot.userDir);

  return (
    <div className="relative flex h-full flex-col overflow-hidden bg-bg">
      <TitleBar
        tab={tab}
        onTab={setTab}
        mac={mac}
        tabsDisabled={task !== null}
        maximised={maximised}
        onMinimise={() => void api().then((c) => c.minimise())}
        onToggleMaximise={() => void api().then((c) => c.toggleMaximise())}
        onClose={() => void api().then((c) => c.close())}
      />

      <main className="relative flex min-h-0 flex-1 flex-col">
        <UpdateBanner state={update} />
        {tab === "home" &&
          (needsFolders && snapshot ? (
            <FirstRun
              snapshot={snapshot}
              error={error}
              onPickGame={(p) => void chooseFolder("game", p)}
              onBrowseGame={() => void chooseFolder("game")}
              onBrowseUser={() => void chooseFolder("user")}
            />
          ) : (
            <Home
              snapshot={snapshot}
              loading={loading}
              error={error}
              createShortcut={createShortcut}
              onToggleShortcut={setCreateShortcut}
              onInstall={(skinOnly) => void runInstall(skinOnly)}
              onRefresh={() => void refresh()}
              onThemes={() => setTab("themes")}
              onExtras={() => setTab("extras")}
              onOpenLink={(url) => void api().then((c) => c.openLink(url))}
              onDismissError={() => setError(null)}
            />
          ))}

        {tab === "themes" && (
          <Themes
            profiles={profiles}
            activeSlug={snapshot?.activeProfileSlug ?? null}
            skinInstalled={snapshot?.skinInstalled ?? false}
            gameRunning={snapshot?.gameRunning ?? false}
            applying={applying}
            onApply={(p) => void applyProfile(p)}
            onInstallSkin={() => setTab("home")}
          />
        )}

        {tab === "extras" && (
          <Extras
            snapshot={snapshot}
            stadiumPack={stadiumPack}
            onDownloadStadiumPack={() => void runDownloadStadiumPack()}
            onInspectCustomStadiums={() => void inspectCustomStadiums()}
            onOpenFolder={(which) => void api().then((c) => c.openFolder(which))}
            onRepairToVanilla={confirmRepairToVanilla}
          />
        )}

        {tab === "guide" && <Guide profileCount={profiles.length || snapshot?.profileCount || 103} />}
        {tab === "changelog" && <Changelog />}
        {tab === "settings" && (
          <Settings
            snapshot={snapshot}
            update={update}
            onChangeGame={() => void chooseFolder("game")}
            onChangeUser={() => void chooseFolder("user")}
            onOpenFolder={(which: FolderKind) => void api().then((c) => c.openFolder(which))}
            onRestore={confirmRepairToVanilla}
            onCreateShortcut={() => void createDesktopShortcut()}
            onUninstall={() =>
              setPrompt({
                title: t.dialogs.uninstallConfirmTitle,
                body: <p>{t.dialogs.uninstallConfirmBody}</p>,
                confirm: { label: t.dialogs.uninstallConfirmButton, danger: true, run: () => void runUninstall() },
              })
            }
          />
        )}

        {task && (
          <ProgressOverlay
            title={task.title}
            progress={task.progress}
            log={task.log}
            cancelling={task.cancelling}
            onCancel={() => {
              setTask((c) => (c ? { ...c, cancelling: true } : c));
              void api().then((c) => c.cancel());
            }}
          />
        )}
      </main>

      {prompt && !task && (
        <Dialog
          title={prompt.title}
          onClose={() => setPrompt(null)}
          actions={
            prompt.confirm ? (
              <>
                <Button onClick={() => setPrompt(null)}>{t.common.cancel}</Button>
                <Button variant={prompt.confirm.danger ? "danger" : "primary"} onClick={prompt.confirm.run}>
                  {prompt.confirm.label}
                </Button>
              </>
            ) : (
              <Button variant="primary" onClick={() => setPrompt(null)}>
                {t.common.ok}
              </Button>
            )
          }
        >
          {prompt.body}
        </Dialog>
      )}
    </div>
  );
}
