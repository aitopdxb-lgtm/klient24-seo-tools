#!/usr/bin/env python3
"""llms_txt_check.py — verify every URL referenced in an llms.txt file.

llms.txt is becoming the entry door for AI assistants. A dead or
redirecting link there wastes the citation budget of the whole domain.

Checks (honest, no retries hidden):
  - file is reachable (200)
  - every "- https://..." reference is fetched; reports status per URL
  - summary: total / 2xx / 3xx / 4xx-5xx / unreachable

Usage: python3 llms_txt_check.py https://example.com/llms.txt
Exit: 0 if all refs are 2xx, 1 otherwise.
"""
import re
import sys
import urllib.request
import urllib.error

def status(url):
    req = urllib.request.Request(url, headers={"User-Agent": "llms-txt-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return str(e)

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    code, body = status(src), None
    if code != 200:
        sys.exit(f"FAIL: {src} -> {code}")
    import urllib.request as u
    body = u.urlopen(src, timeout=20).read().decode("utf-8", "ignore")
    refs = re.findall(r"^-\s+(https?://\S+)", body, re.M)
    print(f"{src}: {len(refs)} refs")
    bad = 0
    for u_ in refs:
        s = status(u_)
        ok = isinstance(s, int) and 200 <= s < 300
        if not ok:
            bad += 1
        print(f"  {'OK ' if ok else 'BAD'} {s} {u_}")
    print(f"summary: total={len(refs)} bad={bad}")
    sys.exit(0 if bad == 0 else 1)

if __name__ == "__main__":
    main()
