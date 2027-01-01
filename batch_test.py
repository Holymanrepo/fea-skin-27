import urllib.request, urllib.parse, json, time

titles = [
 "File:DAZN.svg",
 "File:BeIN Sports logo.svg",
 "File:TRT Spor logo (2022).svg",
 "File:Sky Sports.svg",
 "File:Canal+.svg",
 "File:RAI.svg",
 "File:ZDF.svg",
]
t = "|".join(titles)
url = 'https://commons.wikimedia.org/w/api.php?action=query&titles='+urllib.parse.quote(t, safe='|')+'&prop=imageinfo&iiprop=url|mime&iiurlwidth=512&format=json'
req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
data = json.loads(urllib.request.urlopen(req, timeout=20).read())
pages = data['query']['pages']
for pid,info in pages.items():
    title = info.get('title')
    if 'imageinfo' in info:
        print('FOUND', title, '->', info['imageinfo'][0].get('thumburl'))
    else:
        print('miss ', title)