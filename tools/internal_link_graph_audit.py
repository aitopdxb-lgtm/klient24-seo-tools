#!/usr/bin/env python3
"""internal_link_graph_audit.py — аудит внутренней перелинковки.

Строит граф внутренних ссылок по URL из sitemap (рекурсия sitemapindex)
и находит:
- страницы-сироты (0 входящих ссылок с других страниц выборки);
- слабые узлы (1 входящая);
- топ-хабы по числу исходящих.

Сироты хуже краулятся и не получают внутренний вес — типовая причина
«страница есть в sitemap, но не в индексе».

Использование:
    python3 internal_link_graph_audit.py https://example.com/sitemap.xml
Коды выхода: 0 — сирот нет, 1 — есть сироты/слабые, 2 — сбой sitemap.
"""
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "internal-link-graph-audit/1.0 (+https://github.com/aitopdxb-lgtm/klient24-seo-tools)"}
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
HREF = re.compile(r'href=["\']([^"\'#]+)', re.I)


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


def norm(url):
    u = urllib.parse.urlsplit(url)
    path = u.path.rstrip("/") or "/"
    return urllib.parse.urlunsplit((u.scheme, u.netloc.lower(), path, "", ""))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    try:
        urls = sitemap_urls(sys.argv[1])
    except Exception as e:
        sys.exit(f"sitemap error: {e}")
    targets = {norm(u): u for u in urls}
    incoming = {n: 0 for n in targets}
    outgoing = {}
    failed = []
    for u in urls:
        n_self = norm(u)
        try:
            html = fetch(u).decode("utf-8", "replace")
        except Exception:
            failed.append(u)
            continue
        links = set()
        for h in HREF.findall(html):
            n = norm(urllib.parse.urljoin(u, h))
            if n in targets and n != n_self:
                links.add(n)
        outgoing[u] = len(links)
        for n in links:
            incoming[n] += 1
    orphans = sorted(targets[n] for n, c in incoming.items() if c == 0)
    weak = sorted(targets[n] for n, c in incoming.items() if c == 1)
    hubs = sorted(outgoing.items(), key=lambda kv: -kv[1])[:5]
    print(json.dumps({
        "urls": len(urls), "fetch_failed": failed,
        "orphans_0_in": orphans, "weak_1_in": weak,
        "top_hubs_out": [{"url": u, "out": c} for u, c in hubs],
        "avg_in": round(sum(incoming.values()) / max(len(incoming), 1), 1),
    }, ensure_ascii=False, indent=1))
    sys.exit(1 if (orphans or weak) else 0)


if __name__ == "__main__":
    main()
