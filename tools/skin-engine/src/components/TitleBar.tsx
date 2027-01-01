import logo from "../assets/home/logo.png";
import { LOCALE_OPTIONS, useI18n, type Locale } from "../i18n";

export type Tab = "home" | "themes" | "extras" | "guide" | "changelog" | "settings";

const tabs: Tab[] = ["home", "themes", "extras", "guide", "changelog", "settings"];

export function TitleBar({
  tab,
  onTab,
  mac,
  tabsDisabled,
  maximised,
  onMinimise,
  onToggleMaximise,
  onClose,
}: {
  tab: Tab;
  onTab: (tab: Tab) => void;
  mac: boolean;
  tabsDisabled: boolean;
  maximised: boolean;
  onMinimise: () => void;
  onToggleMaximise: () => void;
  onClose: () => void;
}) {
  const { locale, setLocale, t } = useI18n();
  return (
    <header className="relative z-30 shrink-0 border-b border-line bg-bg-dark">
      <span
        aria-hidden
        className="pointer-events-none absolute inset-x-0 bottom-0 h-px bg-gradient-to-r from-transparent via-primary/45 to-transparent"
      />
      <div data-tauri-drag-region className={`flex h-12 items-stretch ${mac ? "pl-[78px] sm:pl-[84px]" : "pl-3 sm:pl-4"}`}>
        <div data-tauri-drag-region className="flex shrink-0 items-center gap-2 pr-3 sm:gap-2.5 sm:pr-5">
          <img src={logo} alt="" width={24} height={24} className="pointer-events-none object-contain" draggable={false} />
          <span data-tauri-drag-region className="whitespace-nowrap text-[13px] font-semibold text-text max-[860px]:sr-only">
            {t.appName}
          </span>
        </div>

        <nav className="flex min-w-0 items-stretch overflow-x-auto">
          {tabs.map((id) => {
            const active = id === tab;
            return (
              <button
                key={id}
                type="button"
                disabled={tabsDisabled}
                aria-current={active ? "page" : undefined}
                onClick={() => onTab(id)}
                className={`relative shrink-0 whitespace-nowrap px-2.5 text-[12.5px] font-medium transition-colors duration-150 sm:px-3.5 sm:text-[13px] disabled:text-text-faint ${
                  active ? "text-text" : "text-text-faint hover:text-text"
                }`}
              >
                {t.nav[id]}
                <span
                  aria-hidden
                  className={`absolute inset-x-2.5 bottom-0 h-0.5 bg-primary transition-opacity duration-150 sm:inset-x-3.5 ${
                    active ? "opacity-100" : "opacity-0"
                  }`}
                />
              </button>
            );
          })}
        </nav>

        <div data-tauri-drag-region className="flex-1" />

        <div className="flex items-center px-2">
          <select
            aria-label={t.window.language}
            disabled={tabsDisabled}
            value={locale}
            onChange={(e) => setLocale(e.target.value as Locale)}
            className="h-7 cursor-pointer rounded-md border border-line bg-surface px-1.5 text-[11.5px] font-semibold text-text-soft transition-colors hover:border-line-strong hover:text-text focus:border-primary focus:outline-none"
          >
            {LOCALE_OPTIONS.map((opt) => (
              <option key={opt.id} value={opt.id} className="bg-surface text-text">
                {opt.code} • {opt.label}
              </option>
            ))}
          </select>
        </div>

        {!mac && (
          <div className="flex items-stretch">
            <button
              type="button"
              aria-label={t.window.minimise}
              onClick={onMinimise}
              className="flex w-11 items-center justify-center text-text-soft transition-colors hover:bg-fill hover:text-text"
            >
              <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden>
                <path d="M1.5 6h9" stroke="currentColor" strokeWidth="1.2" />
              </svg>
            </button>
            <button
              type="button"
              aria-label={maximised ? t.window.restore : t.window.maximise}
              onClick={onToggleMaximise}
              className="flex w-11 items-center justify-center text-text-soft transition-colors hover:bg-fill hover:text-text"
            >
              <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden>
                {maximised ? (
                  <path d="M3.5 3.5v-2h7v7h-2M1.5 3.5h7v7h-7z" stroke="currentColor" strokeWidth="1.2" />
                ) : (
                  <path d="M1.5 1.5h9v9h-9z" stroke="currentColor" strokeWidth="1.2" />
                )}
              </svg>
            </button>
            <button
              type="button"
              aria-label={t.window.close}
              onClick={onClose}
              className="flex w-11 items-center justify-center text-text-soft transition-colors hover:bg-negative hover:text-bg"
            >
              <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden>
                <path d="m2 2 8 8M10 2l-8 8" stroke="currentColor" strokeWidth="1.2" />
              </svg>
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
