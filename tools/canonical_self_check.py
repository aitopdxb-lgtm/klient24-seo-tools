#!/usr/bin/env python3
"""canonical_self_check.py — every indexable page must canonicalize to itself.

A cross-canonical (page A pointing to page B) tells search engines to drop
A in favour of B. That is correct for true duplicates, but a stray or
stale cross-canonical silently removes a good page from the index. This
tool fetches each URL and verifies its <link rel="canonical"> equals the
page's own final URL (after redirects, ignoring trailing slash).

Usage: python3 tools/canonical_self_check.py url [url ...]
Exit 0 if all pages are self-canonical (or have no canonical), 1 otherwise.
"""
import sys, urllib.request, re

def norm(u):
    return u.rstrip("/").lower().replace("://www.", "://")

def main(urls):
    bad = 0
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "canonical-check/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read().decode("utf-8", "replace")
                final = r.geturl()
            m = re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', body, re.I)
            if not m:
                print(f"NO_CANONICAL {u}")
                continue
            can = m.group(1)
            if norm(can) in (norm(u), norm(final)):
                print(f"OK {u}")
            else:
                print(f"CROSS {u} -> {can}")
                bad += 1
        except Exception as e:
            print(f"ERROR {u}: {e}")
            bad += 1
    print(f"CROSS_CANONICAL_COUNT {bad}")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main(sys.argv[1:])
