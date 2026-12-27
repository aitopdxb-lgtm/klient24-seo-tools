#!/usr/bin/env python3
"""robots_txt_ai_crawlers.py — is robots.txt open to AI search crawlers?

AI answers cite pages their crawlers can read. If robots.txt blocks
OAI-SearchBot / PerplexityBot / ClaudeBot / GPTBot, the site is invisible
to AI citations no matter how good the content is. This tool fetches
robots.txt and reports allow/disallow per well-known AI crawler, plus
whether a blanket Disallow: / would catch them.

Usage: python3 tools/robots_txt_ai_crawlers.py https://example.com
Exit 0 if all listed AI crawlers are allowed, 1 if any is blocked.
"""
import sys, urllib.request, urllib.robotparser as rp

BOTS = ["OAI-SearchBot", "GPTBot", "PerplexityBot", "ClaudeBot",
        "Google-Extended", "Bingbot", "Yandex"]

def main(base):
    url = base.rstrip("/") + "/robots.txt"
    body = urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "robots-ai-check/1.0"}),
        timeout=30).read().decode("utf-8", "replace")
    p = rp.RobotFileParser()
    p.parse(body.splitlines())
    blocked = []
    for b in BOTS:
        allowed = p.can_fetch(b, base.rstrip("/") + "/")
        print(f"{b}: {'ALLOW' if allowed else 'BLOCK'}")
        if not allowed:
            blocked.append(b)
    print(f"BLOCKED_COUNT {len(blocked)}")
    sys.exit(1 if blocked else 0)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://klient24.online")
