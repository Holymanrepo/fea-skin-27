import urllib.request, urllib.parse, json, time
import candidates

BATCH = 15
results = {}
allc = candidates.candidates
# de-dupe
seen = set()
uniq = []
for c in allc:
    if c not in seen:
        seen.add(c); uniq.append(c)

i = 0
while i < len(uniq):
    batch = uniq[i:i+BATCH]
    t = "|".join(batch)
    url = 'https://commons.wikimedia.org/w/api.php?action=query&titles='+urllib.parse.quote(t, safe='|')+'&prop=imageinfo&iiprop=url|mime&iiurlwidth=512&format=json'
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        data = json.loads(urllib.request.urlopen(req, timeout=30).read())
        pages = data['query']['pages']
        for pid,info in pages.items():
            title = info.get('title')
            if 'imageinfo' in info and pid != '-1':
                tu = info['imageinfo'][0].get('thumburl')
                results[title] = tu
                print('FOUND', title)
            else:
                print('miss ', title)
    except Exception as e:
        print('ERR batch', i, e)
        time.sleep(10)
        continue
    i += BATCH
    time.sleep(4)

with open('found_logos.json','w',encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print('TOTAL FOUND:', len(results))