#!/usr/bin/env python3
"""llms_sitemap_parity_check.py — verify that every URL referenced in /llms.txt
also exists in the XML sitemap, and vice versa.

Why: llms.txt is the AI-crawler entry point. Drift between llms.txt and the
canonical sitemap silently hides pages from AI assistants or advertises URLs
that are not in the crawl set. This check diffs both lists and fails loudly.

Usage:
    python3 llms_sitemap_parity_check.py \
        --llms https://example.com/llms.txt \
        --sitemap https://example.com/sitemap.xml

Exit code: 0 = parity, 1 = drift or fetch error.
"""
import argparse, re, sys, urllib.request
from xml.etree import ElementTree as ET

URL_RE = re.compile(r'https?://[^\s)\]">]+')

def fetch(u):
    req = urllib.request.Request(u, headers={"User-Agent": "llms-parity-check/1.0"})
    return urllib.request.urlopen(req, timeout=30).read()

def sitemap_urls(u):
    root = ET.fromstring(fetch(u))
    return {loc.text.strip() for loc in root.iter() if loc.tag.endswith("loc") and loc.text}

def llms_urls(u):
    text = fetch(u).decode("utf-8", "ignore")
    urls = set()
    for m in URL_RE.finditer(text):
        url = m.group(0).rstrip(".,;")
        if any(url.lower().endswith(ext) for ext in (".html", ".htm")) or url.rstrip("/").count("/") == 2:
            urls.add(url)
    return urls

def norm(u):
    return u.rstrip("/")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llms", required=True)
    ap.add_argument("--sitemap", required=True)
    a = ap.parse_args()
    try:
        sm = {norm(u) for u in sitemap_urls(a.sitemap)}
        ll = {norm(u) for u in llms_urls(a.llms)}
    except Exception as e:
        print(f"ERROR: fetch/parse failed: {e}")
        return 1
    only_llms = sorted(ll - sm)
    only_sitemap = sorted(sm - ll)
    print(f"sitemap URLs: {len(sm)} | llms.txt URLs: {len(ll)}")
    if only_llms:
        print(f"IN LLMS ONLY ({len(only_llms)}):")
        for u in only_llms: print("  " + u)
    if only_sitemap:
        print(f"IN SITEMAP ONLY ({len(only_sitemap)}):")
        for u in only_sitemap: print("  " + u)
    if not only_llms and not only_sitemap:
        print("PARITY OK")
        return 0
    print("DRIFT DETECTED")
    return 1

if __name__ == "__main__":
    sys.exit(main())
