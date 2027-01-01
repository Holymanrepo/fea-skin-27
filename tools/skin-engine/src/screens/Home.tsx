import feaSkinMask from "../assets/home/fea-skin-mask.png";
import heroEmblem from "../assets/home/hero-emblem.png";
import heroPlate from "../assets/home/hero-plate.png";
import { Button, CheckIcon, InfoIcon, Notice, Spinner, WarningIcon } from "../components/ui";
import { useI18n } from "../i18n";
import type { EngineError, Snapshot } from "../lib/types";

interface HomeProps {
  snapshot: Snapshot | null;
  loading: boolean;
  error: EngineError | null;
  createShortcut: boolean;
  onToggleShortcut: (next: boolean) => void;
  onInstall: (skinOnly: boolean) => void;
  onRefresh: () => void;
  onThemes: () => void;
  onExtras: () => void;
  onOpenLink: (url: string) => void;
  onDismissError: () => void;
}

export function Home(props: HomeProps) {
  const { t } = useI18n();
  const { snapshot, loading, error } = props;

  const isFullyInstalled =
    !!snapshot &&
    snapshot.skinInstalled &&
    snapshot.liveGuardMatch &&
    (snapshot.allRequiredBundlesPatched || snapshot.platform === "mac");
  const needsRepair =
    !!snapshot &&
    snapshot.skinInstalled &&
    snapshot.platform !== "mac" &&
    !snapshot.allRequiredBundlesPatched;

  const tone = snapshot?.gameRunning
    ? "warning"
    : isFullyInstalled
      ? "positive"
      : needsRepair
        ? "warning"
        : "primary";

  const statusText = !snapshot
    ? t.home.statusChecking
    : snapshot.gameRunning
      ? t.home.statusGameRunning
      : isFullyInstalled
        ? t.home.statusReadyInstalled
        : needsRepair
          ? t.home.statusNeedsRepair
          : t.home.statusReadyToInstall;

  const tonePill: Record<"positive" | "primary" | "warning", string> = {
    positive: "border-positive/40 bg-positive/10 text-positive",
    primary: "border-primary/45 bg-primary/10 text-primary",
    warning: "border-warning/45 bg-warning/10 text-warning",
  };

  return (
    <div className="relative flex min-h-0 flex-1 overflow-hidden">
      <img src={heroPlate} alt="" aria-hidden draggable={false} className="pointer-events-none absolute inset-0 h-full w-full object-cover" />
      <div className="pointer-events-none absolute inset-y-0 right-0 flex w-[46%] items-center justify-center pr-4 opacity-30 transition-opacity duration-200 sm:opacity-70 lg:w-[52%] lg:pr-6 lg:opacity-100 [animation:fade_450ms_ease-out]">
        <img
          src={heroEmblem}
          alt=""
          aria-hidden
          draggable={false}
          className="max-h-[78%] max-w-[90%] object-contain drop-shadow-[0_24px_50px_rgba(0,0,0,0.65)] lg:max-h-[82%]"
        />
      </div>
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 opacity-75"
        style={{
          background:
            "linear-gradient(90deg, var(--fea-ui-background) 0%, color-mix(in srgb, var(--fea-ui-background) 90%, transparent) 38%, transparent 72%), linear-gradient(0deg, var(--fea-ui-background-dark) 0%, transparent 24%)",
        }}
      />

      <div className="relative z-10 flex min-h-0 w-full flex-col justify-between px-5 pb-4 pt-4 sm:px-8 md:px-10 md:pb-5 md:pt-5">
        <div className="scroll-area my-auto min-h-0 max-w-[540px] pr-2">
          <h1 className="display text-[42px] leading-none text-white sm:text-[52px] md:text-[60px]">
            FEA <span className="text-primary">SKIN 27</span>
          </h1>
          <div className="mt-2 flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => props.onOpenLink("https://x.com/femrealbayrak")}
              className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-primary/45 bg-surface-raised/90 px-3 py-1 text-[12px] font-semibold tracking-wide text-text transition-colors hover:border-primary hover:bg-surface-light"
            >
              <svg viewBox="0 0 24 24" aria-hidden className="h-3.5 w-3.5 fill-primary">
                <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
              </svg>
              <span>X: @femrealbayrak</span>
            </button>
            <span className="rounded-full border border-line bg-surface-raised/80 px-3 py-1 text-[11.5px] font-medium text-text-soft">
              {snapshot ? t.home.profilesPill(snapshot.profileCount) : t.common.loading}
            </span>
          </div>

          {!snapshot ? (
            <div className="mt-4 flex items-center gap-3 text-text-soft" role="status">
              <Spinner />
              <span>{t.home.checkingEnv}</span>
            </div>
          ) : (
            <div className="mt-3.5 [animation:rise_220ms_ease-out]">
              <p className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-[12px] font-semibold tracking-wide ${tonePill[tone]}`}>
                {tone === "positive" ? <CheckIcon /> : tone === "warning" ? <WarningIcon /> : <InfoIcon />}
                {statusText}
              </p>

              <h2 className="mt-1.5 text-[20px] font-semibold leading-tight text-text">
                {isFullyInstalled
                  ? t.home.headlineInstalled(snapshot.appVersion)
                  : needsRepair
                    ? t.home.headlineNeedsRepair
                    : t.home.headlineInstall(snapshot.appVersion)}
              </h2>
              <p className="mt-1.5 text-[13.5px] text-text-soft">{t.home.description(snapshot.profileCount)}</p>

              <div className="mt-3 flex flex-wrap items-center gap-4 text-[12.5px] text-text-soft">
                <label className="flex cursor-pointer items-center gap-2">
                  <input
                    type="checkbox"
                    checked={props.createShortcut}
                    onChange={(e) => props.onToggleShortcut(e.target.checked)}
                  />
                  <span>{t.home.shortcutToggle}</span>
                </label>
                <span className="inline-flex items-center gap-1.5 rounded-full border border-primary/35 bg-primary/10 px-2.5 py-0.5 text-[11.5px] font-medium text-primary">
                  <CheckIcon />
                  <span>{t.home.gtaAutoIncluded}</span>
                </span>
              </div>

              <div className="mt-3.5 flex flex-wrap items-center gap-2">
                <Button
                  variant="primary"
                  className="min-w-[180px]"
                  disabled={loading || snapshot.gameRunning || !snapshot.manifestValid}
                  onClick={() => props.onInstall(false)}
                >
                  {loading ? <Spinner /> : isFullyInstalled ? <CheckIcon /> : null}
                  {needsRepair ? t.home.ctaRepair : isFullyInstalled ? t.home.ctaReinstall : t.home.ctaInstall}
                </Button>
                <Button variant="secondary" onClick={props.onThemes}>
                  {t.home.ctaThemes(snapshot.profileCount)}
                </Button>
                <Button variant="secondary" onClick={props.onExtras}>
                  {t.home.ctaExtras}
                </Button>
              </div>
            </div>
          )}

          <div className="mt-3.5 space-y-2">
            {error && (
              <Notice
                tone="error"
                title={t.home.errorTitle}
                actions={
                  <Button size="sm" variant="ghost" onClick={props.onDismissError}>
                    {t.common.close}
                  </Button>
                }
              >
                <span className="selectable">{error.message}</span>
              </Notice>
            )}
            {snapshot?.gameRunning && (
              <Notice
                tone="warning"
                title={t.home.gameRunningTitle}
                actions={
                  <Button size="sm" onClick={props.onRefresh}>
                    {t.common.recheck}
                  </Button>
                }
              >
                {t.home.gameRunningBody}
              </Notice>
            )}
            {snapshot?.hollymanInstalled && (
              <Notice tone="warning" title={t.home.sideBySideTitle}>
                {snapshot.conflictNote}
              </Notice>
            )}
            {snapshot && !snapshot.payloadGuardMatch && (
              <Notice tone="error" title={t.home.guardMismatchTitle}>
                {t.home.guardMismatchBody}
              </Notice>
            )}
          </div>
        </div>

        <div className="mt-4 flex shrink-0 flex-col gap-3">
          <div className="flex items-center">
            <div
              role="img"
              aria-label="FEA SKIN"
              className="h-7 w-[140px] shrink-0 sm:h-8 sm:w-[160px]"
              style={{
                background:
                  "linear-gradient(100deg, var(--fea-ui-primary) 0%, var(--fea-ui-primary) 62%, color-mix(in srgb, var(--fea-ui-secondary) 78%, white) 100%)",
                WebkitMaskImage: `url(${feaSkinMask})`,
                maskImage: `url(${feaSkinMask})`,
                WebkitMaskRepeat: "no-repeat",
                maskRepeat: "no-repeat",
                WebkitMaskPosition: "left center",
                maskPosition: "left center",
                WebkitMaskSize: "contain",
                maskSize: "contain",
              }}
            />
          </div>

          {snapshot && (
            <dl className="grid shrink-0 grid-cols-2 gap-x-6 gap-y-2 rounded-card border border-line bg-bg-dark/55 px-4 py-3 text-[12.5px] backdrop-blur-sm md:grid-cols-[auto_auto_auto_1fr] md:gap-x-8">
              <Fact label={t.home.factActiveProfile} value={snapshot.activeProfileSlug ?? t.common.defaultLabel} />
              <Fact
                label={t.home.factStatus}
                value={
                  snapshot.liveGuardMatch
                    ? t.home.factStatusOk
                    : snapshot.payloadGuardMatch
                      ? t.home.factStatusReady
                      : t.home.factStatusError
                }
              />
              <Fact
                label={t.home.factThemePack}
                value={
                  isFullyInstalled
                    ? t.home.factThemePackInstalled
                    : t.home.factThemePackPending
                }
              />
              <Fact
                label={snapshot.game ? `FM27 (${t.stores[snapshot.game.store]})` : t.home.factGamePath}
                value={snapshot.game?.root ?? t.common.notFound}
                path
              />
            </dl>
          )}
        </div>
      </div>
    </div>
  );
}

function Fact({ label, value, path = false }: { label: string; value: string; path?: boolean }) {
  return (
    <div className="min-w-0">
      <dt className="label truncate">{label}</dt>
      <dd className={`mt-0.5 text-text ${path ? "selectable truncate" : "whitespace-nowrap"}`} title={path ? value : undefined}>
        {value}
      </dd>
    </div>
  );
}
