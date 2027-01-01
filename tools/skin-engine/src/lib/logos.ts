const clubModules = import.meta.glob<string>("../assets/clubs/*.png", {
  eager: true,
  import: "default",
});

const leagueModules = import.meta.glob<string>("../assets/leagues/*.png", {
  eager: true,
  import: "default",
});

function buildLookup(modules: Record<string, string>): Record<string, string> {
  const map: Record<string, string> = {};
  for (const [path, url] of Object.entries(modules)) {
    const file = path.split("/").pop() ?? "";
    const stem = file.replace(/\.png$/i, "");
    if (stem) map[stem] = url;
  }
  return map;
}

const clubLookup = buildLookup(clubModules);
const leagueLookup = buildLookup(leagueModules);

const CLUB_LOGO_ALIASES: Record<string, string> = {
  "fenerbahce-120": "fenerbahce-kadikoy",
  "fenerbahce-120-yil": "fenerbahce-kadikoy",
  "arsenal-gta-vi": "arsenal-emirates",
  "aston-villa-gta-vi": "astonvilla-claret",
  "benfica-gta-vi": "sl-benfica",
  "brighton-gta-vi": "brighton-albion",
  "chelsea-gta-vi": "chelsea-stamford",
  "hull-city-gta-vi": "hull-city",
  "leeds-united-gta-vi": "leeds-united",
  "manchester-city-gta-vi": "mancity-etihad",
  "manchester-united-gta-vi": "manutd-oldtrafford",
  "newcastle-gta-vi": "newcastle-magpies",
  "tottenham-hotspur-gta-vi": "tottenham-lilywhite",
};

export function getClubLogo(slug: string): string | undefined {
  return clubLookup[slug] ?? (CLUB_LOGO_ALIASES[slug] ? clubLookup[CLUB_LOGO_ALIASES[slug]] : undefined);
}

export function getLeagueLogo(league: string | null): string | undefined {
  if (!league) return undefined;
  return leagueLookup[league];
}
