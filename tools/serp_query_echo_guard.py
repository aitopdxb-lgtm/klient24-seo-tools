#!/usr/bin/env python3
"""serp_query_echo_guard.py — strict brand-citation check for SERP HTML.

Born from a production incident (lesson 46): a naive regex for the brand
matched the *query echo* in Bing page chrome (title, og:url, search box)
and reported fake "citations" (4/20 that were actually 0/20).

Strict rule: a citation is an <a href="..."> whose host matches the brand
domain AND whose URL is NOT a bing.com/google.com search URL. Text
mentions without links are reported separately.

Usage:
    python3 tools/serp_query_echo_guard.py serp.html klient24.online
Exit 0 if at least one real citation link found, 1 otherwise.
"""
import sys, re
from urllib.parse import urlparse

SEARCH_HOSTS = re.compile(r'(bing\.com|google\.|duckduckgo\.com|yandex\.|baidu\.com)', re.I)

def main(path, domain):
    body = open(path, encoding="utf-8", errors="replace").read()
    hrefs = re.findall(r'href="(https?://[^"]+)"', body, re.I)
    real, seen = [], set()
    dom = domain.lower().lstrip("www.")
    for h in hrefs:
        try:
            host = (urlparse(h).hostname or "").lower()
        except Exception:
            continue
        if host.endswith(dom) and not SEARCH_HOSTS.search(host) and h not in seen:
            seen.add(h)
            real.append(h)
    text_mentions = len(re.findall(re.escape(domain), body, re.I))
    print(f"REAL_CITATIONS {len(real)}")
    for u in real[:10]:
        print(" ", u)
    print(f"TEXT_MENTIONS_TOTAL {text_mentions} (includes query echo — never count as citations)")
    sys.exit(0 if real else 1)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
