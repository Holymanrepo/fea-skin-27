block = '''

/* ============================================================================
   Pre-match lineup polish (clean room) - contrast + breathing room
   ============================================================================ */

/* Sub-item numbers (12-17) readable against dark panel */
.team-lineup-sitv-sub-item-number {
    color: var(--fea-pm-text);
    font-size: 14px;
    -unity-font-style: bold;
    margin: 0 4px 0 0;
    padding: 0;
    white-space: nowrap;
}

.team-lineup-sitv-subs-list .team-lineup-sitv-sub-item-number {
    color: var(--fea-pm-text);
}

/* Captain badge / portrait top breathing room */
.team-lineup-sitv-item-player-picture,
.team-lineup-sitv-item-captain-container,
.team-lineup-sitv-item-captain-image-phone {
    margin-top: 4px;
}
'''

p = 'src/styles/modules/prematch-tactical-telemetry.uss'
with open(p, 'a', encoding='utf-8', newline='\n') as f:
    f.write(block)
print("appended")