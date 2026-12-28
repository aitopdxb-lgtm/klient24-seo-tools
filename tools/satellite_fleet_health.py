#!/usr/bin/env python3
"""satellite_fleet_health.py — check a fleet of satellite pages for liveness
and for a required content block.

Built for the Klient24 satellite fleet (50 free static satellites on surge.sh).
On 2026-12-28 a weekly audit found one legacy satellite serving a page that
was alive (HTTP 200) but had silently lost its cross-link block — a pure
"200 but wrong content" failure that status-code monitoring cannot catch.

Usage:
    python3 satellite_fleet_health.py --domain-fmt "klient24-{}.surge.sh" \
        --names moda zima boevye --marker "Полезные гайды"

Exit codes: 0 = all OK, 1 = at least one DEAD or MISSING_MARKER.

License: MIT. Data: none. No tracking.
"""
import argparse
import sys
import urllib.request


def check(url: str, marker: str, timeout: int = 15) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "fleet-health/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            if r.status != 200:
                return f"DEAD(http={r.status})"
            body = r.read().decode("utf-8", "ignore")
    except Exception as e:  # noqa: BLE001
        return f"DEAD({type(e).__name__})"
    if marker and marker not in body:
        return "MISSING_MARKER"
    return "OK"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain-fmt", required=True,
                    help="format string with {} for the satellite name, e.g. 'klient24-{}.surge.sh'")
    ap.add_argument("--names", nargs="+", required=True, help="satellite names")
    ap.add_argument("--marker", default="", help="required text block in the page body")
    ap.add_argument("--timeout", type=int, default=15)
    args = ap.parse_args()

    bad = 0
    for name in args.names:
        url = "https://" + args.domain_fmt.format(name)
        status = check(url, args.marker, args.timeout)
        if status != "OK":
            bad += 1
        print(f"{name}\t{status}\t{url}")
    print(f"--\n{len(args.names) - bad}/{len(args.names)} OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
