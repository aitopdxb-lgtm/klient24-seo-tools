#!/usr/bin/env python3
"""robots_ai_crawler_check.py — audit robots.txt for AI-crawler access.

Fetches a site's robots.txt and evaluates whether major AI crawlers
(training and search bots) are allowed, disallowed, or unspecified.
Explicit groups win over User-agent: * per RFC 9309 longest-match rule.

Default bot list (edit with --bots):
  GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-Web,
  PerplexityBot, Perplexity-User, Google-Extended, Applebot-Extended,
  CCBot, meta-externalagent

Usage:
  python3 robots_ai_crawler_check.py https://klient24.online
  python3 robots_ai_crawler_check.py https://example.com --json

Exit codes: 0 = all bots allowed, 1 = at least one blocked, 2 = fetch error.

License: MIT. Part of klient24-seo-tools: https://klient24.online
"""
import argparse
import json
import sys
import urllib.request

DEFAULT_BOTS = [
    "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-Web",
    "PerplexityBot", "Perplexity-User", "Google-Extended",
    "Applebot-Extended", "CCBot", "meta-externalagent",
]


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "robots-ai-check/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def parse_groups(robots_txt):
    """Return list of (agents, rules) groups; rules = [(type, path)]."""
    groups, agents, rules = [], [], []
    for raw in robots_txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        field, value = line.split(":", 1)
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if agents and rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(value.lower())
        elif field in ("allow", "disallow"):
            rules.append((field, value))
    if agents:
        groups.append((agents, rules))
    return groups


def allowed_path(groups, bot):
    """Longest-match path rule for bot ('/' tested). None = unspecified."""
    best, best_len = None, -1
    for agents, rules in groups:
        if not any(a == "*" or a == bot.lower() for a in agents):
            continue
        # most specific agent group wins
        specificity = any(a == bot.lower() for a in agents)
        for kind, path in rules:
            if "/" == path or (path and "/".startswith(path)):
                score = (specificity, len(path))
                if score > (best_len if best else (-1, -1)):
                    best, best_len = kind, score
    if best is None:
        return None
    return best == "allow"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", help="site origin or full robots.txt URL")
    ap.add_argument("--bots", nargs="*", default=DEFAULT_BOTS)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    url = args.site if args.site.endswith("robots.txt") else args.site.rstrip("/") + "/robots.txt"
    try:
        txt = fetch(url)
    except Exception as e:
        out = {"status": "error", "error": str(e), "url": url}
        print(json.dumps(out, indent=2) if args.json else f"ERROR {url}: {e}")
        sys.exit(2)

    groups = parse_groups(txt)
    results, blocked = {}, 0
    for bot in args.bots:
        v = allowed_path(groups, bot)
        results[bot] = "allowed" if v else ("unspecified" if v is None else "blocked")
        if v is False:
            blocked += 1

    report = {"status": "ok" if blocked == 0 else "blocked_present",
              "robots": url, "bots": results, "blocked_count": blocked}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for b, s in results.items():
            print(f"{b:22s} {s}")
        print(f"\n{blocked} blocked of {len(results)} — {url}")
    sys.exit(0 if blocked == 0 else 1)


if __name__ == "__main__":
    main()
