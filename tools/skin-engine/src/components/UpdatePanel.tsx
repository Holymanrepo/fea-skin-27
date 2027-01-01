import { useI18n } from "../i18n";
import type { UpdateState } from "../lib/update";
import { api } from "../lib/api";
import { Badge, Button, CheckIcon, Notice, Spinner } from "./ui";

type Translate = ReturnType<typeof useI18n>["t"];

function formatBytes(bytes: number): string {
  if (!Number.isFinite(bytes) || bytes <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  let value = bytes;
  let unit = 0;
  while (value >= 1024 && unit < units.length - 1) {
    value /= 1024;
    unit += 1;
  }
  return `${value.toFixed(unit === 0 ? 0 : 1)} ${units[unit]}`;
}

function statusNotice(t: Translate, state: UpdateState): string | null {
  const check = state.check;
  if (!check) return null;
  if (check.status === "rateLimited") return t.update.rateLimited;
  if (check.status === "networkError") return t.update.networkError;
  if (check.status === "error") return check.message ?? t.update.networkError;
  return null;
}

/// Progress / completed / error block shared by the startup banner and the
/// Settings card. Only shows status text, saved path and the SHA-256 badge;
/// it never extracts or writes into the FM27 skin folder.
export function UpdateDetails({ state }: { state: UpdateState }) {
  const { t } = useI18n();
  const { result, error, downloading, progress } = state;

  return (
    <div className="mt-2 space-y-2">
      {downloading && (
        <div>
          <p className="flex flex-wrap items-center gap-2 text-[12.5px] text-text-soft" role="status">
            <Spinner />
            <span>{t.update.progress(Math.round(progress?.percent ?? 0))}</span>
            {progress && progress.totalBytes ? (
              <span className="text-text-faint">
                {formatBytes(progress.downloadedBytes)} / {formatBytes(progress.totalBytes)}
              </span>
            ) : null}
          </p>
          <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-fill">
            <div
              className="h-full bg-primary transition-[width] duration-150"
              style={{ width: `${Math.min(100, Math.max(0, progress?.percent ?? 0))}%` }}
            />
          </div>
        </div>
      )}

      {result && (
        <div className="space-y-1.5 text-[12.5px]">
          <p className="flex flex-wrap items-center gap-2 font-medium text-positive">
            <CheckIcon />
            <span>{t.update.downloadedTitle}</span>
            <Badge className="border border-positive/45 bg-positive/10 text-positive">
              {result.verified ? t.update.sha256Match : t.update.sha256Mismatch}
            </Badge>
          </p>
          <p className="selectable break-all font-mono text-[11.5px] text-text-soft">
            {t.update.savedTo(result.path)}
          </p>
          <p className="selectable break-all font-mono text-[11px] text-text-faint">SHA-256: {result.sha256}</p>
          <div className="mt-2">
            <Button size="sm" variant="primary" onClick={() => void api().then((c) => c.applyDownloadedUpdate(result.path))}>
              Apply update
            </Button>
          </div>
          {result.gameRunning && (
            <Notice tone="warning" title={t.update.closeGameWarning} className="mt-1" />
          )}
        </div>
      )}

      {error && (
        <Notice tone="error" title={t.update.downloadError}>
          <span className="selectable">{error}</span>
        </Notice>
      )}
    </div>
  );
}

/// Startup / global banner shown only when the GitHub check found a newer tag.
export function UpdateBanner({ state }: { state: UpdateState }) {
  const { t } = useI18n();
  const release = state.check?.release ?? null;
  if (!release || state.dismissed) return null;

  return (
    <div className="shrink-0 border-b border-line bg-surface-raised/95 px-5 py-3 sm:px-8 md:px-10">
      <div className="mx-auto flex max-w-[1080px] flex-wrap items-start gap-3">
        <div className="min-w-0 flex-1">
          <p className="flex flex-wrap items-center gap-2 text-[13.5px] font-semibold text-text">
            <span>{t.update.bannerTitle(release.version)}</span>
            <Badge className="border border-primary/45 bg-primary/10 text-primary">{release.tagName}</Badge>
          </p>
          {release.shortSummary && (
            <p className="mt-1 text-[12.5px] leading-relaxed text-text-soft">{release.shortSummary}</p>
          )}
          <UpdateDetails state={state} />
        </div>
        <div className="flex shrink-0 flex-wrap items-center gap-2">
          <Button size="sm" variant="primary" disabled={state.downloading} onClick={() => void state.download()}>
            {state.downloading ? <Spinner /> : null}
            {state.downloading ? t.update.downloading : t.update.download}
          </Button>
          <Button size="sm" variant="secondary" onClick={() => state.openReleasePage(release.htmlUrl)}>
            {t.update.releasePage}
          </Button>
          <Button size="sm" variant="ghost" onClick={state.dismiss}>
            {t.update.notNow}
          </Button>
        </div>
      </div>
    </div>
  );
}

/// "Updates & About" card for the Settings screen.
export function UpdateSettingsCard({ state, appVersion }: { state: UpdateState; appVersion?: string }) {
  const { t } = useI18n();
  const check = state.check;
  const release = check?.release ?? null;
  const notice = statusNotice(t, state);
  const currentVersion = check?.currentVersion || appVersion || "";

  return (
    <section className="rounded-card bg-surface p-5">
      <h2 className="card-title">{t.update.settingsCardTitle}</h2>
      {currentVersion ? (
        <p className="mt-1 text-[13px] text-text-soft">{t.update.settingsCardBody(currentVersion)}</p>
      ) : null}

      <div className="mt-3 border-t border-line pt-3">
        {state.checking && !check ? (
          <p className="flex items-center gap-2 text-[13px] text-text-soft" role="status">
            <Spinner />
            <span>{t.update.checking}</span>
          </p>
        ) : release ? (
          <div className="min-w-0">
            <p className="flex flex-wrap items-center gap-2 font-medium text-text">
              <span>{t.update.bannerTitle(release.version)}</span>
              <Badge className="border border-primary/45 bg-primary/10 text-primary">{release.tagName}</Badge>
            </p>
            {release.shortSummary && (
              <p className="mt-1 text-[13px] leading-relaxed text-text-soft">{release.shortSummary}</p>
            )}
            <div className="mt-2 flex flex-wrap items-center gap-2">
              <Button size="sm" variant="primary" disabled={state.downloading} onClick={() => void state.download()}>
                {state.downloading ? <Spinner /> : null}
                {state.downloading ? t.update.downloading : t.update.download}
              </Button>
              <Button size="sm" variant="secondary" onClick={() => state.openReleasePage(release.htmlUrl)}>
                {t.update.releasePage}
              </Button>
            </div>
            <UpdateDetails state={state} />
          </div>
        ) : notice ? (
          <Notice tone={check?.status === "rateLimited" ? "warning" : "error"}>{notice}</Notice>
        ) : check ? (
          <p className="flex items-center gap-2 text-[13px] text-positive">
            <CheckIcon />
            <span>{t.update.upToDate(check.latestVersion ?? check.currentVersion)}</span>
          </p>
        ) : null}

        <div className="mt-3 flex flex-wrap items-center gap-2">
          <Button size="sm" variant="ghost" disabled={state.checking} onClick={() => void state.recheck()}>
            {state.checking ? <Spinner /> : null}
            {t.update.checkAgain}
          </Button>
          <span className="text-[12px] text-text-faint">
            {currentVersion ? t.update.currentVersion(currentVersion) : ""}
          </span>
          {check?.latestVersion && release?.version !== check.latestVersion ? (
            <span className="text-[12px] text-text-faint">{t.update.latestVersion(check.latestVersion)}</span>
          ) : null}
        </div>
      </div>
    </section>
  );
}
