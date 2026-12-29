#!/usr/bin/env python3
"""ntfy_funnel_counter.py — count funnel events from ntfy.sh JSON poll output.

Reads ntfy JSON-lines (from https://ntfy.sh/<topic>/json?poll=1&since=<epoch>)
on stdin or from a file, skips QA-tagged messages ("(qa)") and common
crawler user agents, and prints a JSON summary of funnel counters.

Event names recognised (Klient24 funnel, but any NAME:value prefix works):
  FUN-CALC-VIEW, FUN-CALC-INPUT, FUN-CALC-RESULT,
  FUN-FORM-OPEN, FUN-FORM-SUBMIT, CTA-CLICK, LEAD-WEB, TGALT, LEAD-RESERVE

Usage:
  curl -s "https://ntfy.sh/TOPIC/json?poll=1&since=$SINCE" | python3 ntfy_funnel_counter.py
  python3 ntfy_funnel_counter.py dump.json --window-hours 2

License: MIT. Data samples: CC BY 4.0 (Klient24 radar datasets).
"""
import argparse
import json
import re
import sys

EVENTS = [
    "FUN-CALC-VIEW", "FUN-CALC-INPUT", "FUN-CALC-RESULT",
    "FUN-FORM-OPEN", "FUN-FORM-SUBMIT", "CTA-CLICK",
    "LEAD-WEB", "TGALT", "LEAD-RESERVE",
]

CRAWLER_UA = re.compile(
    r"bot|crawler|spider|slurp|curl|wget|python-requests|headless", re.I)


def iter_messages(stream):
    for line in stream:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("event") != "message":
            continue
        yield obj


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="JSON-lines dump (default: stdin)")
    ap.add_argument("--window-hours", type=float, default=None,
                    help="only count messages within the last N hours")
    args = ap.parse_args()

    stream = open(args.file, encoding="utf-8") if args.file else sys.stdin
    counts = {e: 0 for e in EVENTS}
    skipped_qa = skipped_crawler = total = 0
    earliest = latest = None

    import time
    cutoff = time.time() - args.window_hours * 3600 if args.window_hours else None

    for obj in iter_messages(stream):
        msg = obj.get("message", "") or ""
        title = obj.get("title", "") or ""
        text = f"{title} {msg}"
        if "(qa)" in text.lower():
            skipped_qa += 1
            continue
        # ntfy puts the publisher UA nowhere in poll JSON; if you inject UA
        # into the message body as "UA: ..." it is filtered here.
        m = re.search(r"UA:\s*(.+)", msg)
        if m and CRAWLER_UA.search(m.group(1)):
            skipped_crawler += 1
            continue
        ts = obj.get("time")
        if cutoff and ts and ts < cutoff:
            continue
        total += 1
        earliest = ts if earliest is None or (ts and ts < earliest) else earliest
        latest = ts if latest is None or (ts and ts > latest) else latest
        for e in EVENTS:
            if e in text:
                counts[e] += 1
                break

    out = {
        "total_messages": total,
        "skipped_qa": skipped_qa,
        "skipped_crawler_ua": skipped_crawler,
        "first_ts": earliest,
        "last_ts": latest,
        "counts": counts,
        "lead_signal": counts["LEAD-WEB"] + counts["TGALT"] + counts["LEAD-RESERVE"],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    # Exit 1 if any real lead signal — wire into alerting pipelines.
    sys.exit(1 if out["lead_signal"] > 0 else 0)


if __name__ == "__main__":
    main()
