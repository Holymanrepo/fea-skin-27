import json, os, urllib.request, re

d = json.load(open('found_logos.json', encoding='utf-8'))

# country -> list of (channel_name, title_key)
mapping = {
 "Turkey": [
   ("beIN Sports", "File:BeIN Sports logo.svg"),
   ("TRT Spor", "File:TRT Spor logo (2022).svg"),
   ("Tivibu Spor", "Dosya:TivibuSporLogo1.PNG"),
   ("S Sport", "File:S Sport logo1.png"),
   ("Exxen", "File:Exxen.png"),
   ("tabii", "File:Tabii logo.svg"),
 ],
 "England": [
   ("Sky Sports", "File:Sky Sports Logo 2025.png"),
   ("TNT Sports", "File:TNT Sports logo.svg"),
   ("BBC Sport", "File:BBC Sport.svg"),
   ("ITV", "File:ITV logo.svg"),
   ("Amazon Prime Video", "File:Amazon Prime Video logo.svg"),
   ("Premier Sports", "File:Premier sports logo 2018.svg"),
 ],
 "Germany": [
   ("Sky Sport", "File:Sky Sport - Logo 2026.svg"),
   ("DAZN", "File:DAZN logo.svg"),
   ("Sat.1", "File:Sat. 1 Logo transparent.png"),
   ("RTL", "File:RTL.svg"),
   ("ARD", "File:Das Erste-Logo.svg"),
   ("ZDF", "File:ZDF logo.svg"),
   ("Sport1", "File:SPORT1-Logo-2025.png"),
 ],
 "Spain": [
   ("Movistar Plus+", "File:Movistar+.svg"),
   ("DAZN", "File:DAZN logo.svg"),
   ("TVE", "File:TVE.svg"),
 ],
 "France": [
   ("Canal+", "File:Canal+.svg"),
   ("beIN Sports", "File:BeIN Sports logo.svg"),
   ("Amazon Prime Video", "File:Amazon Prime Video logo.svg"),
   ("Ligue 1+", "Fichier:Logo Ligue 1+ (Icône).svg"),
   ("France TV", "File:France.tv - logo 2022.svg"),
 ],
 "Italy": [
   ("DAZN", "File:DAZN logo.svg"),
   ("Sky Sport", "File:Sky Sport - Logo 2026.svg"),
   ("RAI", "File:Rai 1 - Logo 2016.svg"),
   ("NOW", "File:Now logo.svg"),
 ],
 "Portugal": [
   ("Sport TV", "File:Logo SportTV.svg"),
   ("BTV", "File:Logo Benfica TV.png"),
   ("DAZN", "File:DAZN logo.svg"),
   ("RTP", "File:RTP.svg"),
 ],
 "Brazil": [
   ("TV Globo", "File:Tv Globo logo 2021.png"),
   ("SporTV", "File:SporTV logo 2016.png"),
   ("Premiere", "File:Premiere.svg"),
   ("ESPN Brasil", "File:ESPN Brasil logo.svg"),
   ("CazeTV", "File:CazéTV wordmark.svg"),
   ("Record", "Fichier:RecordTV logo 2016.png"),
   ("BandSports", "File:BandSports logo.svg"),
   ("Amazon Prime Video", "File:Amazon Prime Video logo.svg"),
 ],
}

base_dir = "D:/Fea Skin/broadcast-logos"
os.makedirs(base_dir, exist_ok=True)

def safe(s):
    return re.sub(r'[^\w\-\.]+', '_', s, flags=re.UNICODE).strip('_')

for country, items in mapping.items():
    cdir = os.path.join(base_dir, safe(country))
    os.makedirs(cdir, exist_ok=True)
    for name, key in items:
        url = d.get(key)
        if not url:
            print('NO URL', country, name, key)
            continue
        out = os.path.join(cdir, safe(name)+'.png')
        try:
            req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
            with urllib.request.urlopen(req, timeout=30) as r, open(out,'wb') as f:
                f.write(r.read())
            print('OK', country, name, '->', out)
        except Exception as e:
            print('ERR', country, name, e)
        time.sleep(0.5) if False else None

# small delay not needed
import time
PYEOF
PYEOF