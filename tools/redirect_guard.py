#!/usr/bin/env python3
"""redirect_guard.py — verify that URL variants 301 to the canonical URL.

Duplicate entry points (/index.html, /home.html, trailing-slash variants)
split ranking signals. They must 301 to the canonical URL, not serve 200.

Usage: python3 redirect_guard.py https://example.com/ index.html home.html
Exit: 0 if every variant 301s to the canonical URL, 1 otherwise.
"""
import sys
import urllib.request
import urllib.error

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None

opener = urllib.request.build_opener(NoRedirect)

def check(base, variant):
    url = base.rstrip("/") + "/" + variant
    try:
        opener.open(urllib.request.Request(url, method="HEAD"), timeout=15)
        return url, 200, None  # no redirect happened
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307, 308):
            return url, e.code, e.headers.get("Location")
        return url, e.code, None
    except Exception as e:
        return url, str(e), None

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    base = sys.argv[1]
    bad = 0
    for v in sys.argv[2:]:
        url, code, loc = check(base, v)
        norm = loc
        if norm and norm.startswith("//"):
            norm = "https:" + norm  # protocol-relative Location is valid (RFC 7231)
        ok = code in (301, 308) and norm and norm.rstrip("/") == base.rstrip("/")
        if not ok:
            bad += 1
        print(f"{'OK ' if ok else 'BAD'} {url} -> {code} {loc or ''}")
    sys.exit(0 if bad == 0 else 1)

if __name__ == "__main__":
    main()
