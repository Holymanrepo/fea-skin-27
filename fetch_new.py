import urllib.request, urllib.parse, json, time

items = [
 ("tr","Dosya:TivibuSporLogo1.PNG"),
 ("commons","File:S Sport logo1.png"),
 ("commons","File:Premier sports logo 2018.svg"),
 ("commons","File:Sat. 1 Logo transparent.png"),
 ("commons","File:Das Erste-Logo.svg"),
 ("commons","File:France.tv - logo 2022.svg"),
 ("fr","Fichier:Logo Ligue 1+ (Icône).svg"),
 ("commons","File:Sporttv logo.png"),
 ("commons","File:Logo SportTV.svg"),
 ("commons","File:Logo Benfica TV.png"),
 ("commons","File:ESPN Brasil logo.svg"),
 ("commons","File:CazéTV wordmark.svg"),
 ("commons","File:RecordTV Rio logo.png"),
 ("commons","File:ITV logo.svg"),
 ("commons","File:Tivibu logo.svg"),
]

def base(site):
    if site=='commons': return 'https://commons.wikimedia.org/w/api.php'
    if site=='tr': return 'https://tr.wikipedia.org/w/api.php'
    if site=='fr': return 'https://fr.wikipedia.org/w/api.php'
    return None

res = {}
for site,title in items:
    url = base(site)+'?action=query&titles='+urllib.parse.quote(title)+'&prop=imageinfo&iiprop=url|mime&iiurlwidth=512&format=json'
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        data = json.loads(urllib.request.urlopen(req, timeout=20).read())
        pages = data['query']['pages']
        for pid,info in pages.items():
            if 'imageinfo' in info:
                tu = info['imageinfo'][0].get('thumburl') or info['imageinfo'][0].get('url')
                res[title] = tu
                print('FOUND', site, title, '->', tu)
            else:
                print('MISS ', site, title)
    except Exception as e:
        print('ERR  ', site, title, e)
    time.sleep(3)

# merge into found_logos.json
try:
    old = json.load(open('found_logos.json',encoding='utf-8'))
except Exception:
    old = {}
old.update(res)
with open('found_logos.json','w',encoding='utf-8') as f:
    json.dump(old, f, indent=2, ensure_ascii=False)
print('NEW FOUND:', len(res), 'TOTAL:', len(old))