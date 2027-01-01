block = '''

/* FEA-owned override: LIVE badge (clean room, original bein-sports-1-canli.png untouched) */
#fea-tv-channel-bug.fea-tv-channel-bug {
    background-image: url("assets/scoreboards/bein-sports-1-live.png");
    margin-top: 6px;
    margin-right: 6px;
    padding: 4px;
    -unity-background-scale-mode: scale-to-fit;
}
'''

p = 'src/styles/fea-backdrop.uss'
with open(p, 'a', encoding='utf-8', newline='\n') as f:
    f.write(block)
print("appended")