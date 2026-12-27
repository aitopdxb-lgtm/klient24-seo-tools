#!/usr/bin/env python3
"""noindex_guard.py — catch stray noindex on pages that must be indexed.

A single forgotten <meta name="robots" content="noindex"> quietly removes
a page from search. This tool fails loudly if any given URL carries
noindex (or nofollow) in meta robots or X-Robots-Tag header.

Usage: python3 noindex_guard.py url [url ...]
Exit: 0 if all pages are indexable, 1 otherwise.
"""
import re
import sys
import urllib.request

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    bad = 0
    for url in sys.argv[1:]:
        try:
            r = urllib.request.urlopen(urllib.request.Request(
                url, headers={"User-Agent": "noindex-guard/1.0"}), timeout=20)
            body = r.read().decode("utf-8", "ignore")
            header = r.headers.get("X-Robots-Tag", "")
        except Exception as e:
            print(f"ERR {url} {e}")
            bad += 1
            continue
        meta = re.findall(r'<meta[^>]+name="robots"[^>]*>', body, re.I)
        flags = " ".join(meta) + " " + header
        has_noindex = "noindex" in flags.lower()
        has_nofollow = "nofollow" in flags.lower()
        ok = not has_noindex and not has_nofollow
        if not ok:
            bad += 1
        print(f"{'OK ' if ok else 'BAD'} {url} noindex={has_noindex} nofollow={has_nofollow}")
    sys.exit(0 if bad == 0 else 1)

if __name__ == "__main__":
    main()
