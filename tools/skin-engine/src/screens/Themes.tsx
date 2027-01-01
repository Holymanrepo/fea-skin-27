import { useEffect, useMemo, useState } from "react";
import { Badge, Button, Card, CheckIcon, FolderIcon, Notice } from "../components/ui";
import { useI18n } from "../i18n";
import { getClubLogo, getLeagueLogo } from "../lib/logos";
import type { ClubPalette, ClubProfile } from "../lib/types";

interface ThemesProps {
  profiles: ClubProfile[];
  activeSlug: string | null;
  skinInstalled: boolean;
  gameRunning: boolean;
  applying: string | null;
  onApply: (profile: ClubProfile) => void;
  onInstallSkin: () => void;
}

const LEAGUE_ORDER: Array<{ id: string; accent: string; code: string }> = [
  { id: "super-lig", accent: "#e30a17", code: "TR" },
  { id: "trendyol-1-lig", accent: "#f97316", code: "TR1" },
  { id: "premier-league", accent: "#8b5cf6", code: "EN" },
  { id: "championship", accent: "#38bdf8", code: "EFL" },
  { id: "bundesliga", accent: "#d20515", code: "DE" },
  { id: "serie-a", accent: "#0284c7", code: "IT" },
  { id: "la-liga", accent: "#ff4b44", code: "ES" },
  { id: "ligue-1", accent: "#0ea5e9", code: "FR" },
  { id: "primeira-liga", accent: "#009c3b", code: "PT" },
  { id: "brasileirao", accent: "#16a34a", code: "BR" },
];

type Filter = "all" | "signature" | "club" | "gta";

function computeMonogram(name: string): string {
  const cleaned = name
    .replace(/—.*$/u, "")
    .replace(/\b(19\d\d|120\.|Yıl|Yil|FK|FC|SC|SK|EC|AFC)\b/giu, " ")
    .trim();
  const words = cleaned.split(/\s+/u).filter(Boolean);
  if (words.length >= 2) {
    return (words[0][0] + words[1][0]).toUpperCase();
  }
  return (cleaned.slice(0, 2) || "FE").toUpperCase();
}

function ClubCrestBadge({
  slug,
  name,
  palette,
}: {
  slug: string;
  name: string;
  palette: ClubPalette;
}) {
  const src = getClubLogo(slug);
  const [broken, setBroken] = useState(false);

  useEffect(() => {
    setBroken(false);
  }, [slug, src]);

  const monogram = useMemo(() => computeMonogram(name), [name]);

  return (
    <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-[8px] bg-black/25 p-1 ring-1 ring-white/10">
      {src && !broken ? (
        <img
          src={src}
          alt=""
          aria-hidden
          draggable={false}
          onError={() => setBroken(true)}
          className="h-full w-full object-contain"
        />
      ) : (
        <svg viewBox="0 0 36 36" aria-hidden className="h-full w-full">
          <path
            d="M18 2.5L30.5 7v10.2c0 8.1-5.3 13.9-12.5 16.3C10.8 31.1 5.5 25.3 5.5 17.2V7L18 2.5z"
            fill={palette.surfaceDark}
            stroke={palette.primary}
            strokeWidth="2"
          />
          <path
            d="M18 5.2L27.8 8.8v8.3c0 6.3-4.1 11-9.8 13.1V5.2z"
            fill={palette.primary}
            fillOpacity="0.22"
          />
          <text
            x="18"
            y="21.5"
            textAnchor="middle"
            fill={palette.secondary}
            fontSize="11"
            fontWeight="700"
            fontFamily="system-ui, -apple-system, Segoe UI, sans-serif"
          >
            {monogram}
          </text>
        </svg>
      )}
    </div>
  );
}

export function Themes({
  profiles,
  activeSlug,
  skinInstalled,
  gameRunning,
  applying,
  onApply,
  onInstallSkin,
}: ThemesProps) {
  const { t } = useI18n();
  const [filter, setFilter] = useState<Filter>("all");
  const [selectedLeague, setSelectedLeague] = useState<string | null>(null);
  const [query, setQuery] = useState("");

  const searching = query.trim().length > 0;

  const gtaProfiles = useMemo(
    () => profiles.filter((p) => p.category === "gta" || p.league === "gta-skin"),
    [profiles],
  );

  const leagueBuckets = useMemo(() => {
    return LEAGUE_ORDER.map((meta) => {
      const clubs = profiles.filter((p) => p.category === "club" && p.league === meta.id);
      return {
        ...meta,
        label: t.leagues[meta.id] ?? meta.id,
        clubs,
      };
    }).filter((b) => b.clubs.length > 0);
  }, [profiles, t.leagues]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return profiles.filter((p) => {
      if (q) {
        const leagueName = p.league ? (t.leagues[p.league] ?? p.league).toLowerCase() : "";
        return (
          p.name.toLowerCase().includes(q) ||
          p.slug.toLowerCase().includes(q) ||
          leagueName.includes(q) ||
          (p.clubId !== null && String(p.clubId).includes(q)) ||
          (p.stadiumId !== null && String(p.stadiumId).includes(q))
        );
      }
      if (filter === "signature") return p.category === "signature";
      if (filter === "gta") return p.category === "gta" || p.league === "gta-skin";
      if (filter === "club") {
        if (p.category !== "club") return false;
        if (selectedLeague && p.league !== selectedLeague) return false;
        return true;
      }
      return true;
    });
  }, [profiles, filter, selectedLeague, query, t.leagues]);

  const showLeagueFolders = filter === "club" && !searching && selectedLeague === null;
  const showLeagueSubTabs = filter === "club" && !searching;

  return (
    <div className="scroll-area min-h-0 flex-1 px-5 py-6 sm:px-8 md:px-10 md:py-8">
      <div className="mx-auto max-w-[1160px]">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div className="min-w-0">
            <h1 className="title">{t.themes.title(profiles.length)}</h1>
            <p className="mt-1 text-text-soft">{t.themes.subtitle}</p>
          </div>

          <div className="flex w-full flex-wrap items-center gap-2 sm:w-auto">
            <div className="flex flex-wrap rounded-button bg-surface p-1" role="tablist">
              {(
                [
                  { id: "all", label: t.themes.tabAll(profiles.length) },
                  { id: "signature", label: t.themes.tabSignature },
                  { id: "club", label: t.themes.tabWorldLeagues },
                  { id: "gta", label: t.themes.tabGta(gtaProfiles.length) },
                ] as Array<{ id: Filter; label: string }>
              ).map((item) => {
                const selected = filter === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    role="tab"
                    aria-selected={selected}
                    onClick={() => {
                      setFilter(item.id);
                      if (item.id !== "club" || filter === "club") setSelectedLeague(null);
                    }}
                    className={`rounded-[7px] border px-2.5 py-1.5 text-[12px] font-medium transition-colors sm:px-3 ${
                      selected
                        ? "border-btn-border bg-btn text-btn-text shadow-sm"
                        : "border-transparent text-text-soft hover:text-text"
                    }`}
                  >
                    {item.label}
                  </button>
                );
              })}
            </div>

            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={t.themes.searchPlaceholder}
              className="h-9 w-full rounded-button border border-line bg-surface px-3 text-[13px] text-text placeholder:text-text-faint focus:border-primary focus:outline-none sm:w-56"
            />
          </div>
        </div>

        {!skinInstalled && (
          <Notice
            tone="info"
            title={t.themes.notInstalledTitle}
            className="mt-5"
            actions={
              <Button size="sm" variant="primary" onClick={onInstallSkin}>
                {t.themes.notInstalledAction}
              </Button>
            }
          >
            {t.themes.notInstalledBody}
          </Notice>
        )}

        {showLeagueSubTabs && (
          <div className="mt-5 flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setSelectedLeague(null)}
              className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-[12px] font-medium transition-colors ${
                selectedLeague === null
                  ? "border-btn-border bg-btn text-btn-text shadow-sm"
                  : "border-line bg-surface text-text-soft hover:border-line-strong hover:text-text"
              }`}
            >
              <FolderIcon />
              <span>{t.themes.allWorldLeagues}</span>
            </button>
            {leagueBuckets.map((league) => {
              const active = selectedLeague === league.id;
              const leagueLogo = getLeagueLogo(league.id);
              return (
                <button
                  key={league.id}
                  type="button"
                  onClick={() => setSelectedLeague(league.id)}
                  className={`inline-flex items-center gap-2 rounded-full border px-3 py-1.5 text-[12px] font-medium transition-colors ${
                    active
                      ? "border-btn-border bg-btn text-btn-text ring-1 ring-primary/40"
                      : "border-line bg-surface text-text-soft hover:border-line-strong hover:text-text"
                  }`}
                >
                  {leagueLogo ? (
                    <img src={leagueLogo} alt="" aria-hidden draggable={false} className="h-4 w-4 shrink-0 object-contain" />
                  ) : (
                    <span className="h-2 w-2 rounded-full" style={{ backgroundColor: league.accent }} aria-hidden />
                  )}
                  <span>{league.label}</span>
                  <span className="rounded-full bg-surface-raised px-1.5 py-0.5 text-[10px] font-semibold text-text-faint">
                    {league.clubs.length}
                  </span>
                </button>
              );
            })}
            {gtaProfiles.length > 0 && (
              <button
                type="button"
                onClick={() => {
                  setSelectedLeague(null);
                  setFilter("gta");
                }}
                className="inline-flex items-center gap-2 rounded-full border border-primary/40 bg-surface px-3 py-1.5 text-[12px] font-medium text-text-soft transition-colors hover:border-primary hover:text-text"
              >
                <span className="h-2 w-2 rounded-full bg-primary" aria-hidden />
                <span>GTA Skin</span>
                <span className="rounded-full bg-surface-raised px-1.5 py-0.5 text-[10px] font-semibold text-primary">
                  {gtaProfiles.length}
                </span>
              </button>
            )}
          </div>
        )}

        {showLeagueFolders ? (
          <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {leagueBuckets.map((league) => {
              const hasActive = league.clubs.some((c) => c.slug === activeSlug);
              const leagueLogo = getLeagueLogo(league.id);
              return (
                <button
                  key={league.id}
                  type="button"
                  onClick={() => setSelectedLeague(league.id)}
                  className={`group flex flex-col justify-between rounded-card border bg-surface p-5 text-left transition-all duration-150 hover:bg-surface-raised ${
                    hasActive ? "border-primary/70 ring-1 ring-primary/30" : "border-line hover:border-primary/60"
                  }`}
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-3">
                        <span
                          className="flex h-11 w-11 shrink-0 items-center justify-center rounded-[10px] border border-white/10 p-1.5"
                          style={{ backgroundColor: `${league.accent}1f`, color: league.accent }}
                        >
                          {leagueLogo ? (
                            <img src={leagueLogo} alt="" draggable={false} className="h-full w-full object-contain" />
                          ) : (
                            <FolderIcon />
                          )}
                        </span>
                        <div>
                          <h2 className="text-[16px] font-semibold leading-tight text-text group-hover:text-primary">{league.label}</h2>
                          <p className="mt-0.5 text-[12px] text-text-soft">{t.themes.clubCount(league.clubs.length)}</p>
                        </div>
                      </div>
                      <span className="rounded-md border border-line bg-surface-raised px-2 py-0.5 text-[11px] font-semibold tracking-wider text-text-faint">
                        {league.code}
                      </span>
                    </div>
                  </div>
                  <div
                    className="mt-4 h-1 w-full rounded-full opacity-75 transition-opacity group-hover:opacity-100"
                    style={{ background: `linear-gradient(90deg, ${league.accent} 0%, transparent 100%)` }}
                  />
                </button>
              );
            })}
            {gtaProfiles.length > 0 && (
              <button
                type="button"
                onClick={() => setFilter("gta")}
                className={`group flex flex-col justify-between rounded-card border bg-surface p-5 text-left transition-all duration-150 hover:bg-surface-raised ${
                  gtaProfiles.some((c) => c.slug === activeSlug)
                    ? "border-primary/70 ring-1 ring-primary/30"
                    : "border-primary/35 hover:border-primary/70"
                }`}
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-3">
                      <span
                        className="flex h-11 w-11 shrink-0 items-center justify-center rounded-[10px] border border-white/10 p-1.5 text-[12px] font-extrabold tracking-tight"
                        style={{ backgroundColor: "rgba(244, 114, 182, 0.16)", color: "#f472b6" }}
                      >
                        VI
                      </span>
                      <div>
                        <h2 className="text-[16px] font-semibold leading-tight text-text group-hover:text-primary">
                          {t.themes.gtaCollectionTitle}
                        </h2>
                        <p className="mt-0.5 text-[12px] text-text-soft">
                          {t.themes.gtaCollectionSubtitle(gtaProfiles.length)}
                        </p>
                      </div>
                    </div>
                    <span className="rounded-md border border-primary/40 bg-primary/15 px-2 py-0.5 text-[11px] font-semibold tracking-wider text-primary">
                      GTA
                    </span>
                  </div>
                </div>
                <div
                  className="mt-4 h-1 w-full rounded-full opacity-80 transition-opacity group-hover:opacity-100"
                  style={{ background: "linear-gradient(90deg, #f472b6 0%, #fbbf24 55%, transparent 100%)" }}
                />
              </button>
            )}
          </div>
        ) : (
          <div className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {filtered.map((profile) => {
              const isActive = profile.slug === activeSlug;
              const isBusy = applying === profile.slug;
              const isGta = profile.category === "gta" || profile.league === "gta-skin";
              const leagueLogo = getLeagueLogo(profile.league);
              const pal = profile.palette;
              const tenColors = [
                pal.bgDark,
                pal.bg,
                pal.surfaceDark,
                pal.surface,
                pal.surfaceRaised,
                pal.surfaceLight,
                pal.surfaceHover,
                pal.primary,
                pal.secondary,
                pal.onPrimary,
              ];

              const badgeText = isGta
                ? profile.clubId
                  ? `GTA • ID ${profile.clubId}`
                  : "GTA VI"
                : profile.clubId
                  ? `ID ${profile.clubId}`
                  : t.themes.signatureBadge;

              return (
                <Card
                  key={profile.slug}
                  className={`flex flex-col justify-between border transition-colors duration-150 ${
                    isActive ? "border-primary/70 ring-1 ring-primary/30" : "border-line hover:border-line-strong"
                  }`}
                >
                  <div>
                    <div
                      className="relative mb-3.5 flex h-16 items-center gap-3 overflow-hidden rounded-[10px] border border-white/10 px-3 py-2.5"
                      style={{
                        background: `linear-gradient(135deg, ${pal.bgDark} 0%, ${pal.surface} 55%, ${pal.surfaceRaised} 100%)`,
                      }}
                    >
                      <ClubCrestBadge slug={profile.slug} name={profile.name} palette={pal} />
                      <div className="flex min-w-0 flex-1 flex-col justify-between self-stretch">
                        <div className="flex items-center justify-between gap-2">
                          <span className="inline-block h-2.5 w-14 rounded-full" style={{ backgroundColor: pal.primary }} />
                          <span
                            className="inline-block h-4 shrink-0 rounded px-1.5 text-[10px] font-bold leading-4"
                            style={{ backgroundColor: pal.primary, color: pal.onPrimary }}
                          >
                            {badgeText}
                          </span>
                        </div>
                        <div className="flex items-center gap-1" title={t.themes.paletteTooltip}>
                          {tenColors.map((hex, i) => (
                            <span
                              key={i}
                              className="h-2.5 flex-1 rounded-sm border border-white/15"
                              style={{ backgroundColor: hex }}
                              title={hex}
                            />
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="flex items-start justify-between gap-2">
                      <h2 className="text-[15px] font-semibold leading-tight text-text">{profile.name}</h2>
                      {isActive && <Badge className="bg-primary/20 text-primary">{t.common.active}</Badge>}
                    </div>
                    <p className="mt-1 font-mono text-[11px] text-text-faint">{profile.slug}</p>
                  </div>

                  <div className="mt-4 flex items-center justify-between gap-2 border-t border-line pt-3">
                    <span className="inline-flex min-w-0 items-center gap-1.5 text-[11px] font-medium uppercase tracking-wide text-text-faint">
                      {leagueLogo && <img src={leagueLogo} alt="" aria-hidden draggable={false} className="h-3.5 w-3.5 shrink-0 object-contain" />}
                      <span className="truncate">
                        {profile.league ? (t.leagues[profile.league] ?? profile.league) : t.themes.tabSignature}
                      </span>
                    </span>
                    <Button
                      size="sm"
                      variant={isActive ? "secondary" : "primary"}
                      disabled={!skinInstalled || gameRunning || isBusy}
                      onClick={() => onApply(profile)}
                    >
                      {isActive ? (
                        <>
                          <CheckIcon />
                          {t.common.applied}
                        </>
                      ) : isBusy ? (
                        t.common.applying
                      ) : (
                        t.common.apply
                      )}
                    </Button>
                  </div>
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
