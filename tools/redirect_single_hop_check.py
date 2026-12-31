#!/usr/bin/env python3
"""redirect_single_hop_check.py — verify legacy URLs redirect to canonical targets in exactly one hop.

Redirect chains waste crawl budget and leak link equity. For each expected
pair (source -> target) this tool follows redirects manually (never
auto-following) and fails if the source does not reach the target in exactly
one 301 hop.

Input file format (one pair per line, whitespace-separated):
    https://example.com/index.html https://example.com/

Usage:
    python3 redirect_single_hop_check.py pairs.txt
    python3 redirect_single_hop_check.py pairs.txt --json out.json

Exit code: 0 if every pair is a single-hop 301 to the expected target, 1 otherwise.
"""
import argparse
import json
import sys
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def fetch_status(url: str, timeout: int = 30) -> tuple[int, str | None]:
    req = urllib.request.Request(
        url, headers={"User-Agent": "redirect-single-hop-check/1.0"}
    )
    try:
        with OPENER.open(req, timeout=timeout) as r:
            return r.status, None
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location")
    except Exception:
        return 0, None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pairs", help="file with source->target pairs")
    ap.add_argument("--json", help="write JSON report to this path")
    args = ap.parse_args()

    results = []
    for line in open(args.pairs):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        src, expected = line.split()[:2]
        code, location = fetch_status(src)
        # Normalize scheme-relative Location (//host/path) against the source scheme.
        if location and location.startswith("//"):
            location = src.split("://", 1)[0] + ":" + location
        ok = code == 301 and location is not None and location.rstrip("/") == expected.rstrip("/")
        results.append(
            {"source": src, "expected": expected, "code": code, "location": location, "ok": ok}
        )

    bad = [r for r in results if not r["ok"]]
    report = {"pairs": len(results), "ok": len(results) - len(bad), "bad": bad}
    if args.json:
        with open(args.json, "w") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"pairs: {len(results)}, ok: {report['ok']}, bad: {len(bad)}")
    for r in bad:
        print(f"  {r['code']} {r['source']} -> {r['location']} (expected {r['expected']})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
