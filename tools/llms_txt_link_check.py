#!/usr/bin/env python3
"""llms_txt_link_check.py — verify that every URL referenced by an llms.txt file is alive.

llms.txt (https://llmstxt.org) lists curated links for LLM consumption. A dead
link in llms.txt wastes crawler budget and signals neglect. This tool fetches
an llms.txt file, extracts every Markdown link, checks each target with a GET
request, and reports non-200 targets.

Usage:
    python3 llms_txt_link_check.py https://example.com/llms.txt
    python3 llms_txt_link_check.py https://example.com/llms.txt --json out.json

Exit code: 0 if all links return HTTP 200, 1 otherwise.
"""
import argparse
import json
import re
import sys
import urllib.request

# Markdown links [text](url) and bare URLs (both are common in llms.txt files).
LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")
BARE_RE = re.compile(r"(?<![\"'(=])(https?://[^\s)\]]+)")


def fetch(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(
        url, headers={"User-Agent": "llms-txt-link-check/1.0"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def check(url: str, timeout: int = 30) -> int:
    req = urllib.request.Request(
        url, headers={"User-Agent": "llms-txt-link-check/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("llms", help="URL of the llms.txt file")
    ap.add_argument("--json", help="write JSON report to this path")
    args = ap.parse_args()

    body = fetch(args.llms)
    links = sorted(set(LINK_RE.findall(body)) | set(BARE_RE.findall(body)))
    results = [{"url": u, "status": check(u)} for u in links]
    bad = [r for r in results if r["status"] != 200]

    report = {
        "llms": args.llms,
        "total": len(results),
        "ok": len(results) - len(bad),
        "bad": bad,
    }
    if args.json:
        with open(args.json, "w") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"links: {len(results)}, ok: {report['ok']}, bad: {len(bad)}")
    for r in bad:
        print(f"  {r['status']} {r['url']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
