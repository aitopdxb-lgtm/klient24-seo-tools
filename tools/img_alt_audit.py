#!/usr/bin/env python3
"""img_alt_audit.py — find <img> tags missing alt text.

Alt text is accessibility + image search + a hint for AI assistants
describing your page. Empty alt on decorative images is fine; missing
alt entirely is a defect.

Usage: python3 img_alt_audit.py url [url ...]
Exit: 0 if every img has an alt attribute, 1 otherwise.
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
                url, headers={"User-Agent": "img-alt-audit/1.0"}), timeout=20
            ).read().decode("utf-8", "ignore")
        except Exception as e:
            print(f"ERR {url} {e}")
            bad += 1
            continue
        imgs = re.findall(r"<img\b[^>]*>", body, re.I)
        missing = [i for i in imgs if " alt=" not in i.lower()]
        empty = [i for i in imgs if re.search(r'alt="\s*"', i, re.I)]
        bad += len(missing)
        print(f"{'OK ' if not missing else 'GAP'} {url} imgs={len(imgs)} no_alt={len(missing)} empty_alt={len(empty)}")
    sys.exit(0 if bad == 0 else 1)

if __name__ == "__main__":
    main()
