export type Platform = "win" | "linux" | "mac";

export type Store = "steam" | "epic" | "gamePass" | "proton" | "lutris" | "manual";

export interface GameInstall {
  root: string;
  bundleDir: string;
  store: Store;
  protected: boolean;
  steamAppId: string | null;
  version: string | null;
}

export type BundleSlot = "game-world" | "tiles" | "global" | "match" | "intro";

export interface BundleState {
  bundle: string;
  slot: BundleSlot;
  exists: boolean;
  onDiskSha256: string | null;
  patched: boolean;
  backupAvailable: boolean;
}

export type StadiumPackKind =
  | "ready"
  | "customReady"
  | "missingConfig"
  | "nestedFolder"
  | "notInstalled";

export interface StadiumPackStatus {
  kind: StadiumPackKind;
  path: string;
  expectedPath: string;
  exists: boolean;
  hasConfigXml: boolean;
  configBytes: number;
  imageCount: number;
  nestedPath: string | null;
}

export interface Snapshot {
  appVersion: string;
  platform: Platform;
  stateDir: string;
  backupDir: string;
  logDir: string;
  gameRunning: boolean;
  game: GameInstall | null;
  gameCandidates: GameInstall[];
  gameDir: string | null;
  bundleDir: string | null;
  userDir: string | null;
  userCandidates: string[];
  bundleDirWritable: boolean;
  skinsDirWritable: boolean;
  payloadFound: boolean;
  payloadDir: string | null;
  manifestValid: boolean;
  manifestFileCount: number;
  payloadGuardMatch: boolean;
  skinInstalled: boolean;
  liveGuardMatch: boolean;
  activeProfileSlug: string | null;
  profileCount: number;
  gtaPayloadAvailable: boolean;
  gtaInstalled: boolean;
  hollymanInstalled: boolean;
  conflictNote: string;
  shortcutExists: boolean;
  bundles: BundleState[];
  allRequiredBundlesPatched: boolean;
  canRestore: boolean;
  stadiumPack: StadiumPackStatus;
}

export interface ClubPalette {
  bgDark: string;
  bg: string;
  surfaceDark: string;
  surface: string;
  surfaceRaised: string;
  surfaceLight: string;
  surfaceHover: string;
  primary: string;
  secondary: string;
  onPrimary: string;
}

export interface ClubProfile {
  slug: string;
  name: string;
  category: string;
  clubId: number | null;
  stadiumId: number | null;
  league: string | null;
  aliases: string[];
  palette: ClubPalette;
  heroAsset: string;
}

export type Step =
  | "checking"
  | "downloading"
  | "backingUp"
  | "staging"
  | "swapping"
  | "finishing"
  | "restoring"
  | "copying"
  | "configuring";

export interface Progress {
  step: Step;
  label: string;
  detail: string;
  percent: number;
  cancellable: boolean;
}

export interface FullInstallReport {
  version: string;
  skinDir: string;
  activeProfileSlug: string | null;
  patchedBundles: string[];
  bundlePatchSkippedReason: string | null;
  gtaInstalled: boolean;
  hollymanInstalled: boolean;
  conflictNote: string;
  shortcutPath: string | null;
  guardMatch: boolean;
}

export interface RestoreReport {
  restored: string[];
  missingBackup: string[];
}

export interface UninstallReport {
  restoredBundles: string[];
  missingBackup: string[];
  skinRemoved: boolean;
  gtaRemoved: boolean;
}

export interface EngineError {
  code: string;
  message: string;
  names: string[];
}

export type FolderKind = "logs" | "backups" | "game" | "user" | "skin" | "stadiums";

export interface ReleaseInfo {
  tagName: string;
  version: string;
  title: string;
  shortSummary: string;
  htmlUrl: string;
  assetName: string;
  downloadUrl: string;
  sha256sumsUrl: string;
}

export interface ReleaseCheck {
  currentVersion: string;
  latestVersion: string | null;
  status: "update" | "upToDate" | "rateLimited" | "networkError" | "error" | string;
  message: string | null;
  release: ReleaseInfo | null;
}

export interface DownloadProgress {
  assetName: string;
  downloadedBytes: number;
  totalBytes: number | null;
  percent: number;
}

export interface DownloadResult {
  assetName: string;
  path: string;
  bytes: number;
  sha256: string;
  expectedSha256: string;
  verified: boolean;
  gameRunning: boolean;
}
