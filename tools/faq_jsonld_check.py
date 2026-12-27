#!/usr/bin/env python3
"""faq_jsonld_check.py — validate FAQPage JSON-LD blocks on live pages.

FAQPage markup earns rich results, but a broken block (invalid JSON, no
mainEntity, empty answers) is ignored silently. This tool parses every
FAQPage block on the given URLs and checks: valid JSON, @type=FAQPage,
mainEntity non-empty, each Question has name + acceptedAnswer.text.

Usage: python3 tools/faq_jsonld_check.py url [url ...]
Exit 0 if every page has at least one valid FAQPage block, 1 otherwise.
"""
import sys, urllib.request, re, json

def main(urls):
    bad_total = 0
    for u in urls:
        body = urllib.request.urlopen(
            urllib.request.Request(u, headers={"User-Agent": "faq-check/1.0"}),
            timeout=30).read().decode("utf-8", "replace")
        blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', body, re.S)
        faqs, errors = [], []
        for b in blocks:
            try:
                d = json.loads(b)
            except Exception as e:
                errors.append(f"invalid JSON: {e}")
                continue
            items = d if isinstance(d, list) else [d]
            for it in items:
                if isinstance(it, dict) and it.get("@type") == "FAQPage":
                    faqs.append(it)
        if not faqs:
            print(f"NO_FAQ {u}" + (f" ({errors[0]})" if errors else ""))
            bad_total += 1
            continue
        for f in faqs:
            ent = f.get("mainEntity") or []
            if not ent:
                print(f"EMPTY_FAQ {u}")
                bad_total += 1
                continue
            for q in ent:
                ok = q.get("name") and (q.get("acceptedAnswer") or {}).get("text")
                if not ok:
                    print(f"BROKEN_Q {u}: {str(q)[:80]}")
                    bad_total += 1
        else:
            print(f"OK {u} ({sum(len(f.get('mainEntity') or []) for f in faqs)} questions)")
    print(f"BAD {bad_total}")
    sys.exit(1 if bad_total else 0)

if __name__ == "__main__":
    main(sys.argv[1:])
