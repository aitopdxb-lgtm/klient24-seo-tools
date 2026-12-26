#!/usr/bin/env python3
"""beacon_presence_check.py — verify analytics beacons exist on pages.

Silent analytics death is the worst failure mode: traffic looks like zero
because the beacon JS was lost in a deploy, not because there are no users.
This tool fetches each page and checks for your beacon marker string.

Usage: python3 beacon_presence_check.py MARKER url [url ...]
Example: python3 beacon_presence_check.py ntfy.sh/ia-rbt-stats https://example.com/
Exit: 0 if marker found on ALL pages, 1 otherwise.
"""
import sys
import urllib.request

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    marker, urls = sys.argv[1], sys.argv[2:]
    bad = 0
    for u in urls:
        try:
            body = urllib.request.urlopen(urllib.request.Request(
                u, headers={"User-Agent": "beacon-check/1.0"}), timeout=20
            ).read().decode("utf-8", "ignore")
            ok = marker in body
        except Exception:
            ok = False
        if not ok:
            bad += 1
        print(f"{'OK ' if ok else 'BAD'} {u}")
    print(f"summary: total={len(urls)} missing_beacon={bad}")
    sys.exit(0 if bad == 0 else 1)

if __name__ == "__main__":
    main()
