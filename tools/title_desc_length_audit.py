#!/usr/bin/env python3
"""title_desc_length_audit.py — audit <title> and meta description lengths.

For every URL in a sitemap (or sitemap index), fetch the page and check:
  - <title> present and length <= TITLE_MAX (default 70 chars)
  - <meta name="description"> present and length <= DESC_MAX (default 170)

Usage:
  python3 tools/title_desc_length_audit.py <sitemap_url> [--title-max 70] [--desc-max 170] [--delay 0.3]

Exit code 0 when all pages pass, 1 when any violation is found.
"""

import argparse
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "klient24-seo-tools/1.0"}
LOC_RE = re.compile(r"<loc>([^<]+)</loc>")
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
DESC_RE = re.compile(
    r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)["\']', re.I
)
DESC_RE2 = re.compile(
    r'<meta[^>]+content=["\']([^"\']*)["\'][^>]+name=["\']description["\']', re.I
)


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "ignore")


def sitemap_urls(url):
    body = fetch(url)
    urls = []
    try:
        root = ET.fromstring(body)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        if root.tag.endswith("sitemapindex"):
            for loc in root.findall(".//s:sitemap/s:loc", ns):
                urls.extend(sitemap_urls(loc.text.strip()))
        else:
            for loc in root.findall(".//s:url/s:loc", ns):
                urls.append(loc.text.strip())
    except ET.ParseError:
        urls = [m.group(1).strip() for m in LOC_RE.finditer(body)]
    return urls


def audit(url, title_max, desc_max):
    body = fetch(url)
    t = TITLE_RE.search(body)
    title = re.sub(r"\s+", " ", t.group(1)).strip() if t else None
    d = DESC_RE.search(body) or DESC_RE2.search(body)
    desc = d.group(1).strip() if d else None
    problems = []
    if title is None:
        problems.append("title:missing")
    elif len(title) > title_max:
        problems.append(f"title:{len(title)}>{title_max}")
    if desc is None:
        problems.append("desc:missing")
    elif len(desc) > desc_max:
        problems.append(f"desc:{len(desc)}>{desc_max}")
    return title, desc, problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sitemap")
    ap.add_argument("--title-max", type=int, default=70)
    ap.add_argument("--desc-max", type=int, default=170)
    ap.add_argument("--delay", type=float, default=0.3)
    a = ap.parse_args()

    urls = sitemap_urls(a.sitemap)
    bad = 0
    print(f"urls: {len(urls)}")
    for u in urls:
        try:
            title, desc, problems = audit(u, a.title_max, a.desc_max)
        except Exception as e:
            problems = [f"fetch-error:{e.__class__.__name__}"]
            title = desc = None
        if problems:
            bad += 1
            print(f"BAD  {u}  {','.join(problems)}")
        else:
            print(f"OK   {u}  title={len(title)} desc={len(desc)}")
        time.sleep(a.delay)
    print(f"total: {len(urls)}, ok: {len(urls) - bad}, bad: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
