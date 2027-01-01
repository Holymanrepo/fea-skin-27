import type {
  ClubProfile,
  DownloadProgress,
  DownloadResult,
  EngineError,
  FolderKind,
  FullInstallReport,
  Progress,
  ReleaseCheck,
  RestoreReport,
  Snapshot,
  StadiumPackStatus,
  UninstallReport,
} from "./types";

export interface Api {
  snapshot(): Promise<Snapshot>;
  listProfiles(): Promise<ClubProfile[]>;
  install(opts: {
    profileSlug: string | null;
    installGtaSkin: boolean;
    createShortcut: boolean;
    skinOnly: boolean;
  }): Promise<FullInstallReport>;
  applyProfile(slug: string): Promise<ClubProfile>;
  takeSnapshot(force: boolean): Promise<number>;
  restoreBundles(): Promise<RestoreReport>;
  uninstall(removeGtaSkin: boolean): Promise<UninstallReport>;
  setGameDir(path: string): Promise<void>;
  setUserDir(path: string): Promise<void>;
  inspectStadiums(path?: string | null): Promise<StadiumPackStatus>;
  downloadStadiumPack(): Promise<StadiumPackStatus>;
  createShortcut(): Promise<string>;
  openFolder(which: FolderKind): Promise<void>;
  openLink(url: string): Promise<void>;
  cancel(): Promise<void>;
  checkLatestRelease(): Promise<ReleaseCheck>;
  downloadReleaseAsset(
    assetName: string,
    downloadUrl: string,
    sha256sumsUrl: string,
  ): Promise<DownloadResult>;
  applyDownloadedUpdate(path: string): Promise<void>;
  onDownloadProgress(handler: (progress: DownloadProgress) => void): Promise<() => void>;
  pickFolder(title: string, startAt?: string | null): Promise<string | null>;
  onProgress(handler: (progress: Progress) => void): Promise<() => void>;
  onLog(handler: (line: string) => void): Promise<() => void>;
  minimise(): Promise<void>;
  toggleMaximise(): Promise<void>;
  onMaximised(handler: (maximised: boolean) => void): Promise<() => void>;
  close(): Promise<void>;
}

export function toEngineError(error: unknown): EngineError {
  if (error && typeof error === "object" && "code" in error && "message" in error) {
    const known = error as Partial<EngineError>;
    return {
      code: known.code ?? "other",
      message: String(known.message),
      names: Array.isArray(known.names) ? known.names : [],
    };
  }
  return { code: "other", message: error instanceof Error ? error.message : String(error), names: [] };
}

async function tauriApi(): Promise<Api> {
  const [{ invoke }, { listen }, { getCurrentWindow }, dialog] = await Promise.all([
    import("@tauri-apps/api/core"),
    import("@tauri-apps/api/event"),
    import("@tauri-apps/api/window"),
    import("@tauri-apps/plugin-dialog"),
  ]);
  const appWindow = getCurrentWindow();

  return {
    snapshot: () => invoke<Snapshot>("snapshot"),
    listProfiles: () => invoke<ClubProfile[]>("list_profiles"),
    install: (opts) => invoke<FullInstallReport>("install", opts),
    applyProfile: (slug) => invoke<ClubProfile>("apply_profile", { slug }),
    takeSnapshot: (force) => invoke<number>("take_snapshot", { force }),
    restoreBundles: () => invoke<RestoreReport>("restore_bundles"),
    uninstall: (removeGtaSkin) => invoke<UninstallReport>("uninstall", { removeGtaSkin }),
    setGameDir: (path) => invoke("set_game_dir", { path }),
    setUserDir: (path) => invoke("set_user_dir", { path }),
    inspectStadiums: (path) => invoke<StadiumPackStatus>("inspect_stadiums", { path: path ?? null }),
    downloadStadiumPack: () => invoke<StadiumPackStatus>("download_stadium_pack"),
    createShortcut: () => invoke<string>("create_shortcut"),
    openFolder: (which) => invoke("open_folder", { which }),
    openLink: (url) => invoke("open_link", { url }),
    cancel: () => invoke("cancel"),
    checkLatestRelease: () => invoke<ReleaseCheck>("check_latest_release"),
    downloadReleaseAsset: (assetName, downloadUrl, sha256sumsUrl) =>
      invoke<DownloadResult>("download_release_asset", { assetName, downloadUrl, sha256sumsUrl }),
    applyDownloadedUpdate: (path) => invoke("apply_downloaded_update", { path }),
    onDownloadProgress: (handler) =>
      listen<DownloadProgress>("update://download-progress", (e) => handler(e.payload)),
    pickFolder: async (title, startAt) => {
      const picked = await dialog.open({
        directory: true,
        multiple: false,
        title,
        defaultPath: startAt ?? undefined,
      });
      return typeof picked === "string" ? picked : null;
    },
    onProgress: (handler) => listen<Progress>("engine://progress", (e) => handler(e.payload)),
    onLog: (handler) => listen<string>("engine://log", (e) => handler(e.payload)),
    minimise: () => appWindow.minimize(),
    toggleMaximise: () => appWindow.toggleMaximize(),
    onMaximised: async (handler) => {
      handler(await appWindow.isMaximized());
      return appWindow.onResized(async () => handler(await appWindow.isMaximized()));
    },
    close: () => appWindow.close(),
  };
}

let cached: Promise<Api> | null = null;
export function api(): Promise<Api> {
  if (!cached) cached = tauriApi();
  return cached;
}
