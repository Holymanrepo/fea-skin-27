import urllib.request, urllib.parse, json, time

queries = [
 "Tivibu Spor",
 "S Sport television",
 "Premier Sports logo",
 "Sky Deutschland logo",
 "Sat.1 logo",
 "ARD logo",
 "France Televisions logo",
 "Ligue 1+ logo",
 "RAI logo",
 "Sport TV Portugal logo",
 "BTV Portugal logo",
 "ESPN Brasil logo",
 "CazeTV logo",
 "RecordTV logo",
]
for q in queries:
    url = 'https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch='+urllib.parse.quote(q)+'&srnamespace=6&format=json&srlimit=5'
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        data = json.loads(urllib.request.urlopen(req, timeout=20).read())
        titles = [r['title'] for r in data['query']['search']]
        print(f"{q}: {titles}")
    except Exception as e:
        print(f"{q}: ERR {e}")
    time.sleep(5)
PYEOF