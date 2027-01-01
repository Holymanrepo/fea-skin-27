block = '''

/* ============================================================================
   FEA-owned scoped Ligue 1 variant (gated; no native league selector exists)
   Activated by adding class 'fea-sb-ligue1' to the scoreboard root (VTA/companion).
   Preserves fea-sb-* defaults and --fea-ft-* tokens.
   ============================================================================ */

.fea-sb-ligue1 .fea-sb-comp-pod {
    background-image: url("assets/scoreboards/ligue1-comp-badge.png");
    background-color: var(--fea-ft-surface);
    -unity-background-scale-mode: scale-to-fit;
}

/* Stacked team rows: small crest slot beside club abbreviation */
.fea-sb-ligue1 .fea-sb-team-wing {
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 2px 6px;
}

.fea-sb-ligue1 .fea-sb-crest-slot {
    width: 20px;
    height: 20px;
    min-width: 20px;
    min-height: 20px;
    max-width: 20px;
    max-height: 20px;
    margin: 0 0 2px 0;
}

.fea-sb-ligue1 .fea-sb-crest-img {
    width: 18px;
    height: 18px;
    min-width: 18px;
    min-height: 18px;
    max-width: 18px;
    max-height: 18px;
}

.fea-sb-ligue1 .fea-sb-team-code {
    font-size: 13px;
    -unity-text-align: middle-center;
}

/* Right-edge accent strips (where native selectors allow) */
.fea-sb-ligue1 .fea-sb-team-wing--home {
    border-right-width: 3px;
    border-right-color: var(--fea-ft-team-primary);
}

.fea-sb-ligue1 .fea-sb-team-wing--away {
    border-left-width: 3px;
    border-left-color: var(--fea-ft-team-secondary);
}
'''

p = 'src/styles/modules/match-scoreboard.uss'
with open(p, 'a', encoding='utf-8', newline='\n') as f:
    f.write(block)
print("appended")