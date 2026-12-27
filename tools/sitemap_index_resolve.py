#!/usr/bin/env python3
"""sitemap_index_resolve.py — resolve a sitemap (urlset or sitemapindex) to a flat URL count.

Born from a production measurement: klient24.online/sitemap.xml is a
sitemapindex with one child (sitemap-articles.xml, 30 loc). A naive
`grep -c <loc>` on the index file reports 1 and looks like a canon
breach. This tool follows sitemapindex children (depth <= 2) and
reports per-file and total <loc> counts, so monitoring compares
apples to apples.

Usage: python3 tools/sitemap_index_resolve.py https://example.com/sitemap.xml
Exit 0 if total > 0, 1 otherwise.
"""
import sys, urllib.request, re

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "sitemap-index-resolve/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def main(root):
    seen, queue, total = set(), [root], 0
    details = []
    while queue:
        url = queue.pop(0)
        if url in seen or len(seen) > 8:
            continue
        seen.add(url)
        try:
            body = fetch(url)
        except Exception as e:
            details.append((url, f"ERROR {e}"))
            continue
        locs = re.findall(r"<loc>\s*([^<]+?)\s*</loc>", body)
        if "<sitemapindex" in body:
            queue.extend(locs)  # children are sitemaps
            details.append((url, f"index -> {len(locs)} child sitemap(s)"))
        else:
            total += len(locs)
            details.append((url, f"urlset {len(locs)} loc"))
    for u, d in details:
        print(f"{u}: {d}")
    print(f"TOTAL_URLS {total}")
    sys.exit(0 if total > 0 else 1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://klient24.online/sitemap.xml")
