#!/usr/bin/env python3
"""sitemap_noindex_intersect.py — the sitemap must never list a noindex URL.

Born from production P1 (lesson 44): 3 pages sat in the sitemap with
meta robots "noindex,follow" — a direct self-inflicted index killer.
This tool resolves the sitemap (urlset or sitemapindex), fetches every
URL, and reports any intersection with noindex (meta robots or
X-Robots-Tag header). Intersection must be EMPTY.

Usage: python3 tools/sitemap_noindex_intersect.py https://example.com/sitemap.xml
Exit 0 if intersection empty, 1 if any noindex URL is listed.
"""
import sys, urllib.request, re

UA = {"User-Agent": "sitemap-noindex-intersect/1.0"}

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace"), r.headers

def urls_from_sitemap(url, depth=0):
    body, _ = fetch(url)
    locs = re.findall(r"<loc>\s*([^<]+?)\s*</loc>", body)
    if "<sitemapindex" in body and depth < 2:
        out = []
        for c in locs:
            out.extend(urls_from_sitemap(c, depth + 1))
        return out
    return locs

def main(root):
    urls = urls_from_sitemap(root)
    bad = []
    for u in urls:
        try:
            body, headers = fetch(u)
            meta = re.search(r'<meta[^>]+name="robots"[^>]+content="([^"]*)"', body, re.I)
            xrt = headers.get("X-Robots-Tag", "")
            if (meta and "noindex" in meta.group(1).lower()) or "noindex" in xrt.lower():
                bad.append((u, (meta.group(1) if meta else xrt)))
        except Exception as e:
            print(f"WARN fetch failed {u}: {e}")
    print(f"SITEMAP_URLS {len(urls)}")
    print(f"NOINDEX_INTERSECT {len(bad)}")
    for u, c in bad:
        print(" BAD:", u, "|", c)
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://klient24.online/sitemap.xml")
