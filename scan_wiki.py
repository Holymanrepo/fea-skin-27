import urllib.request, urllib.parse, json, time

channels = [
 ("Turkey","beIN Sports","beIN Sports Turkey logo"),
 ("Turkey","TRT Spor","TRT Spor logo"),
 ("Turkey","Tivibu Spor","Tivibu Spor logo"),
 ("Turkey","S Sport","S Sport logo"),
 ("Turkey","Exxen","Exxen logo"),
 ("Turkey","tabii","tabii logo"),
 ("England","Sky Sports","Sky Sports logo"),
 ("England","TNT Sports","TNT Sports UK logo"),
 ("England","BBC Sport","BBC Sport logo"),
 ("England","ITV Sport","ITV Sport logo"),
 ("England","Amazon Prime Video","Amazon Prime Video logo"),
 ("England","Premier Sports","Premier Sports logo"),
 ("Germany","Sky Sport","Sky Deutschland logo"),
 ("Germany","DAZN","DAZN logo"),
 ("Germany","Sat.1","Sat.1 logo"),
 ("Germany","RTL","RTL logo"),
 ("Germany","ARD","ARD logo"),
 ("Germany","ZDF","ZDF logo"),
 ("Germany","Sport1","Sport1 logo"),
 ("Spain","Movistar Plus+","Movistar Plus logo"),
 ("Spain","DAZN","DAZN logo"),
 ("Spain","TVE","TVE logo"),
 ("France","Canal+","Canal+ logo"),
 ("France","beIN Sports","beIN Sports logo"),
 ("France","Amazon Prime Video","Amazon Prime Video logo"),
 ("France","Ligue 1+","Ligue 1+ logo"),
 ("France","France TV","France Televisions logo"),
 ("Italy","DAZN","DAZN logo"),
 ("Italy","Sky Sport","Sky Sport Italia logo"),
 ("Italy","RAI","RAI logo"),
 ("Italy","NOW","NOW TV Italy logo"),
 ("Portugal","Sport TV","Sport TV logo"),
 ("Portugal","BTV","Benfica TV logo"),
 ("Portugal","DAZN","DAZN logo"),
 ("Portugal","RTP","RTP logo"),
 ("Brazil","TV Globo","Globo logo"),
 ("Brazil","SporTV","SporTV logo"),
 ("Brazil","Premiere","Premiere sports channel logo"),
 ("Brazil","ESPN Brasil","ESPN Brasil logo"),
 ("Brazil","CazeTV","CazeTV logo"),
 ("Brazil","Record","Record TV logo"),
 ("Brazil","BandSports","BandSports logo"),
 ("Brazil","Amazon Prime Video","Amazon Prime Video logo"),
]

def search(q):
    url = 'https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch='+urllib.parse.quote(q)+'&srnamespace=6&format=json&srlimit=4'
    for attempt in range(3):
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        try:
            data = json.loads(urllib.request.urlopen(req).read())
            return [r['title'] for r in data['query']['search']]
        except Exception as e:
            time.sleep(2*(attempt+1))
    return []

for country,name,q in channels:
    titles = search(q)
    print(f"[{country}] {name}: {titles}")
    time.sleep(1.2)
PYEOF