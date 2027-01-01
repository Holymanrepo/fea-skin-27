import urllib.request, urllib.parse, json, time

tests = [
 "File:DAZN.svg",
 "File:DAZN logo.svg",
 "File:BeIN Sports logo.svg",
 "File:TRT Spor logo (2022).svg",
 "File:Sky Sports.svg",
 "File:Canal+.svg",
 "File:RAI.svg",
 "File:ZDF.svg",
 "File:RTL.svg",
 "File:ARD.svg",
 "File:Sat.1.svg",
 "File:Sport1.svg",
 "File:SporTV.svg",
 "File:Globo.svg",
 "File:ESPN Brasil.svg",
 "File:RecordTV.svg",
 "File:BandSports.svg",
 "File:Sport TV.svg",
 "File:BTV.svg",
 "File:RTP.svg",
 "File:Movistar Plus+.svg",
 "File:France Televisions.svg",
 "File:TVE.svg",
 "File:ITV.svg",
 "File:BBC Sport.svg",
 "File:Premier Sports.svg",
 "File:Exxen.svg",
 "File:tabii.svg",
 "File:Tivibu Spor.svg",
 "File:S Sport.svg",
]
for t in tests:
    url='https://commons.wikimedia.org/w/api.php?action=query&titles='+urllib.parse.quote(t)+'&prop=imageinfo&iiprop=url|mime&iiurlwidth=512&format=json'
    req=urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        data=json.loads(urllib.request.urlopen(req, timeout=15).read())
        pages=data['query']['pages']
        for pid,info in pages.items():
            if pid!='-1' and 'imageinfo' in info:
                print('FOUND', t, '->', info['imageinfo'][0].get('thumburl'))
            else:
                print('miss ', t)
    except Exception as e:
        print('ERR  ', t, e)
    time.sleep(0.6)
PYEOF