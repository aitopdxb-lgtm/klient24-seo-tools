#!/usr/bin/env python3
"""jsonld-localbusiness-audit — бесплатный аудитор карточки LocalBusiness любого сайта.
Проверяет JSON-LD LocalBusiness: name/address/telephone/openingHours/geo/sameAs/aggregateRating,
кросс-проверяет ссылки на 2GIS/Яндекс/Google Maps/TripAdvisor, выдаёт 0-100 score и чек-лист дыр.
Данные методики: радар Klient24, 2 467 карточек Ташкента (CC BY 4.0) — https://klient24.online/radar-tashkent-2467.json
MIT License, (c) Klient24 — https://klient24.online
Usage: python3 jsonld_localbusiness_audit.py https://example.com"""
import sys,json,re,urllib.request

FIELDS=["name","address","telephone","openingHours","geo","sameAs","aggregateRating","image","url","priceRange"]
MAPS=["2gis","yandex","google","tripadvisor"]

def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; card-audit/1.0)"})
    return urllib.request.urlopen(req,timeout=25).read().decode("utf-8","ignore")

def audit(url):
    html=fetch(url)
    blocks=re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',html,re.S|re.I)
    found=[]
    for b in blocks:
        try:
            d=json.loads(b.strip())
            items=d if isinstance(d,list) else [d]
            for it in items:
                t=it.get("@type","")
                if isinstance(t,list): t=" ".join(t)
                if re.search(r'LocalBusiness|Organization|Store|Restaurant|CafeOrCoffeeShop|Hotel|Dentist|MedicalBusiness',t,re.I):
                    found.append(it)
        except Exception: pass
    if not found:
        return {"url":url,"score":0,"status":"NO_LOCALBUSINESS_JSONLD","holes":FIELDS+["jsonld_missing"],"maps_links":maps_links(html)}
    ent=found[0]
    have=[f for f in FIELDS if ent.get(f)]
    holes=[f for f in FIELDS if not ent.get(f)]
    score=round(100*len(have)/len(FIELDS))
    return {"url":url,"type":ent.get("@type"),"score":score,"have":have,"holes":holes,"maps_links":maps_links(html)}

def maps_links(html):
    out={}
    for m in MAPS:
        out[m]=bool(re.search(m+r'\.(com|ru|uz)',html,re.I))
    return out

if __name__=="__main__":
    if len(sys.argv)<2:
        print(__doc__); sys.exit(1)
    print(json.dumps(audit(sys.argv[1]),ensure_ascii=False,indent=2))
