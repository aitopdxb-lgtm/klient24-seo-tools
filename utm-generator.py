#!/usr/bin/env python3
"""utm-generator.py — генератор UTM-меток. Пример:
   python3 utm-generator.py https://site.uz/page --source telegram --medium post --campaign akciya
"""
import argparse, urllib.parse

p = argparse.ArgumentParser(description="Генератор UTM-ссылок")
p.add_argument("url", help="Базовый URL")
p.add_argument("--source", required=True, help="utm_source: telegram, google, 2gis...")
p.add_argument("--medium", required=True, help="utm_medium: post, story, banner, cpc...")
p.add_argument("--campaign", default="", help="utm_campaign: название кампании")
p.add_argument("--content", default="", help="utm_content: вариант объявления")
a = p.parse_args()

params = {"utm_source": a.source, "utm_medium": a.medium}
if a.campaign: params["utm_campaign"] = a.campaign
if a.content:  params["utm_content"] = a.content
sep = "&" if "?" in a.url else "?"
print(a.url + sep + urllib.parse.urlencode(params))
