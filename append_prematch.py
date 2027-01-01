block = '''

/* ============================================================================
   FEA-owned scoped pre-match lineup overrides (clean room)
   Mapped to --fea-pm-* tokens. No ASF classes/bundles.
   Hide form row, align Set For row & subs list, dark FEA surface.
   ============================================================================ */

/* Hide form row (team-lineup-sitv-form) */
.team-lineup-sitv-form,
.team-lineup-sitv-form-text {
    display: none;
}

/* Set For row alignment */
.team-lineup-sitv-contents {
    flex-direction: column;
    align-items: stretch;
    justify-content: flex-start;
    padding: 0;
    margin: 0;
    background-color: var(--fea-pm-surface-muted);
}

.team-lineup-sitv-header,
.team-lineup-sitv-header-text,
.team-lineup-sitv-header-subtext {
    color: var(--fea-pm-text);
    margin: 0;
    padding: 0 8px;
}

/* Subs list alignment */
.team-lineup-sitv-subs-container,
.team-lineup-sitv-subs-list {
    flex-direction: column;
    align-items: stretch;
    justify-content: flex-start;
    padding: 0 8px;
    margin: 0;
    background-color: var(--fea-pm-surface);
}

.team-lineup-sitv-subs-title {
    color: var(--fea-pm-text-muted);
    font-size: 11px;
    -unity-font-style: bold;
    margin: 4px 0 2px 0;
    padding: 0;
}

.team-lineup-sitv-sub-item-body,
.team-lineup-sitv-sub-item-name,
.team-lineup-sitv-sub-item-number {
    color: var(--fea-pm-text);
    margin: 0;
    padding: 2px 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

/* Dark FEA surface instead of TNT image (no background-image) */
.prematch-lineup-premier-league,
.prematch-lineup-bundesliga,
.prematch-lineup-champions-league,
.prematch-lineup-default {
    background-color: var(--fea-pm-surface-muted);
    background-image: none;
    -unity-background-scale-mode: stretch-to-fill;
}

/* Pitch tactics container dark surface */
.team-lineup-epl-tactics,
.team-lineup-sitv-pitchplacement {
    background-color: var(--fea-pm-surface);
    border-color: var(--fea-pm-border-subtle);
}
'''

p = 'src/styles/modules/prematch-tactical-telemetry.uss'
with open(p, 'a', encoding='utf-8', newline='\n') as f:
    f.write(block)
print("appended")