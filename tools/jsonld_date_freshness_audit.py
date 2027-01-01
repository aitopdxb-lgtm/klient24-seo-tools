#!/usr/bin/env python3
"""jsonld_date_freshness_audit.py — аудит свежести dateModified в JSON-LD.

Проверяет все URL из sitemap (с рекурсией sitemapindex):
1) есть ли в JSON-LD поле dateModified (Article/WebPage/похожие типы);
2) парсится ли оно как дата (ISO 8601 или «DD месяц YYYY»);
3) не старше ли оно MAX_AGE_DAYS (по умолчанию 45).

Свежий dateModified — сигнал для поисковых и ИИ-краулеров (переобход,
ценность «живого» источника). Устаревшая или отсутствующая дата —
частая причина просадки видимости.

Использование:
    python3 jsonld_date_freshness_audit.py https://example.com/sitemap.xml [--days 45]
Коды выхода: 0 — все страницы свежие, 1 — есть проблемные, 2 — сбой sitemap.
"""
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

UA = {"User-Agent": "jsonld-date-freshness-audit/1.0 (+https://github.com/aitopdxb-lgtm/klient24-seo-tools)"}
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
LD_RE = re.compile(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)
MONTHS_RU = {"января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6,
             "июля": 7, "августа": 8, "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def sitemap_urls(url, depth=0):
    if depth > 3:
        return []
    root = ET.fromstring(fetch(url))
    urls = [e.text.strip() for e in root.findall(".//s:url/s:loc", NS) if e.text]
    for sm in root.findall(".//s:sitemap/s:loc", NS):
        if sm.text:
            urls.extend(sitemap_urls(sm.text.strip(), depth + 1))
    return urls


def parse_date(raw):
    raw = raw.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d"):
        try:
            return datetime.strptime(raw[:25], fmt)
        except ValueError:
            pass
    m = re.match(r"(\d{1,2})\s+([а-яА-Я]+)\s+(\d{4})", raw)
    if m and m.group(2).lower() in MONTHS_RU:
        return datetime(int(m.group(3)), MONTHS_RU[m.group(2).lower()], int(m.group(1)))
    return None


def walk_dates(node, acc):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "dateModified" and isinstance(v, str):
                acc.append(v)
            else:
                walk_dates(v, acc)
    elif isinstance(node, list):
        for item in node:
            walk_dates(item, acc)


def audit(url, max_age):
    try:
        html = fetch(url).decode("utf-8", "replace")
    except Exception as e:
        return url, None, f"fetch: {type(e).__name__}"
    dates = []
    for m in LD_RE.finditer(html):
        try:
            walk_dates(json.loads(m.group(1)), dates)
        except json.JSONDecodeError:
            continue
    if not dates:
        return url, None, "нет dateModified в JSON-LD"
    parsed = parse_date(dates[0])
    if not parsed:
        return url, None, f"непарсибельная дата: {dates[0][:30]}"
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    age = datetime.now(timezone.utc) - parsed
    if age > max_age:
        return url, age.days, f"устарела: {age.days} дн. (> {max_age.days})"
    return url, age.days, None


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sm = sys.argv[1]
    days = 45
    if "--days" in sys.argv:
        days = int(sys.argv[sys.argv.index("--days") + 1])
    try:
        urls = sitemap_urls(sm)
    except Exception as e:
        sys.exit(f"sitemap error: {e}")
    max_age = timedelta(days=days)
    ok, bad = 0, []
    for u in urls:
        url, age, err = audit(u, max_age)
        if err:
            bad.append((url, err))
        else:
            ok += 1
    print(json.dumps({"sitemap": sm, "urls": len(urls), "fresh_ok": ok,
                      "fresh_bad": len(bad), "max_age_days": days,
                      "problems": bad[:20]}, ensure_ascii=False, indent=1))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
