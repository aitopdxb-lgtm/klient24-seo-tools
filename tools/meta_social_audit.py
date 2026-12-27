#!/usr/bin/env python3
"""meta_social_audit.py — audit Open Graph and Twitter Card meta tags.

Social/AI surfaces build previews from og:* and twitter:* tags. Missing
tags mean ugly or empty link cards — and link cards are often the first
touch with a customer.

Checks per URL: og:title, og:description, og:image, og:url,
twitter:card, twitter:title, twitter:description, twitter:image.

Usage: python3 meta_social_audit.py url [url ...]
Exit: 0 if all checked tags present on all pages, 1 otherwise.
"""
import re
import sys
import urllib.request

OG = ["og:title", "og:description", "og:image", "og:url"]
TW = ["twitter:card", "twitter:title", "twitter:description", "twitter:image"]

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    bad_total = 0
    for url in sys.argv[1:]:
        try:
            body = urllib.request.urlopen(urllib.request.Request(
                url, headers={"User-Agent": "meta-social-audit/1.0"}), timeout=20
            ).read().decode("utf-8", "ignore")
        except Exception as e:
            print(f"ERR {url} {e}")
            bad_total += 1
            continue
        missing = [t for t in OG if f'property="{t}"' not in body] + \
                  [t for t in TW if f'name="{t}"' not in body]
        bad_total += len(missing)
        status = "OK " if not missing else "GAP"
        print(f"{status} {url} missing={missing if missing else '[]'}")
    print(f"summary: pages={len(sys.argv)-1} missing_tags={bad_total}")
    sys.exit(0 if bad_total == 0 else 1)

if __name__ == "__main__":
    main()
