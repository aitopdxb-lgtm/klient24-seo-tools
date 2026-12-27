#!/usr/bin/env python3
"""h1_audit.py — check each page has exactly one non-empty <h1>.

Zero h1 = the page's main topic is invisible to crawlers.
Multiple h1s = diluted topic signal. Both are cheap to check and fix.

Usage: python3 h1_audit.py url [url ...]
Exit: 0 if every page has exactly one non-empty h1, 1 otherwise.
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
            body = urllib.request.urlopen(urllib.request.Request(
                url, headers={"User-Agent": "h1-audit/1.0"}), timeout=20
            ).read().decode("utf-8", "ignore")
        except Exception as e:
            print(f"ERR {url} {e}")
            bad += 1
            continue
        h1s = [re.sub(r"<[^>]+>", "", m).strip()
               for m in re.findall(r"<h1[^>]*>(.*?)</h1>", body, re.S | re.I)]
        h1s = [h for h in h1s if h]
        ok = len(h1s) == 1
        if not ok:
            bad += 1
        print(f"{'OK ' if ok else 'BAD'} {url} h1_count={len(h1s)} {h1s[0][:60] if h1s else ''}")
    sys.exit(0 if bad == 0 else 1)

if __name__ == "__main__":
    main()
