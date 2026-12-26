#!/usr/bin/env python3
"""indexnow_preflight.py — check an IndexNow setup before you burn retries.

Honest checks, no retries hidden:
1. key file reachable on the SAME host (keyLocation must be 200)
2. key file content matches the key you pass
3. submit a URL batch, report the raw status code

Why: Bing/Yandex cache a past 404 of the key file, so you can get 403
for hours even after the file is live (we hit this on klient24.online,
Dec 2026 — key live 200, API still 403). Re-checking keyLocation first
tells you whether retrying is pointless right now.

Usage:
  python3 indexnow_preflight.py HOST KEY [url ...]
Exit codes: 0 = key file ok (submission result printed), 2 = key file problem.
"""
import json
import sys
import urllib.request
import urllib.error

def get(url):
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            return r.status, r.read().decode(errors="replace").strip()
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return str(e), ""

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    host, key = sys.argv[1], sys.argv[2]
    urls = sys.argv[3:] or [f"https://{host}/"]
    key_url = f"https://{host}/{key}.txt"
    code, body = get(key_url)
    print(f"keyLocation {key_url} -> {code}")
    if code != 200:
        print("FAIL: key file not live. If it was 404 recently, engines cache that — retry later, do not hammer.")
        sys.exit(2)
    if body != key:
        print(f"FAIL: key file content mismatch (got {body[:20]!r}...)")
        sys.exit(2)
    print("key file OK, content matches")
    payload = json.dumps({
        "host": host, "key": key,
        "keyLocation": key_url, "urlList": urls,
    }).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                 data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"submit {len(urls)} url(s) -> {r.status} (200=accepted, 202=accepted-pending)")
    except urllib.error.HTTPError as e:
        print(f"submit -> {e.code} (403 usually means the engine cached an old 404 of your key file — wait and retry)")

if __name__ == "__main__":
    main()
