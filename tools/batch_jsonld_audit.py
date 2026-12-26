#!/usr/bin/env python3
"""batch_jsonld_audit — audit JSON-LD LocalBusiness/Organization across a whole sitemap.
MIT License. Part of klient24-seo-tools: https://github.com/aitopdxb-lgtm/klient24-seo-tools
Built by Klient24 — AI agency, Tashkent: https://klient24.online
Usage: python3 batch_jsonld_audit.py https://example.com/sitemap.xml [--json report.json]
"""
import sys, re, json, urllib.request

FIELDS = ["name","address","telephone","openingHours","geo","sameAs","aggregateRating","image","url","priceRange"]

def audit(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"batch-jsonld-audit/0.1"})
        html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8","ignore")
    except Exception as e:
        return {"url": url, "error": str(e)[:80]}
    blocks = re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', html, re.S)
    found = []
    def walk(node):
        if isinstance(node, dict):
            t = node.get("@type", "")
            types = t if isinstance(t, list) else [t]
            if any(x in ("Organization", "LocalBusiness", "ProfessionalService") for x in types):
                found.append(node)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    for b in blocks:
        try: data = json.loads(b)
        except Exception: continue
        walk(data)
    best = None
    for it in found:
        t = it.get("@type", "")
        t = t[0] if isinstance(t, list) else t
        score = sum(10 for f in FIELDS if f in it)
        rec = {"url": url, "type": t, "score": score,
               "holes": [f for f in FIELDS if f not in it],
               "sameAs": it.get("sameAs", []), "nested": True}
        if best is None or score > best["score"]:
            best = rec
    return best or {"url": url, "type": None, "score": 0, "holes": FIELDS}

def main():
    sm_url = sys.argv[1]
    out = sys.argv[sys.argv.index("--json")+1] if "--json" in sys.argv else None
    body = urllib.request.urlopen(sm_url, timeout=20).read().decode("utf-8","ignore")
    urls = re.findall(r"<loc>(.*?)</loc>", body)
    results = [audit(u) for u in urls]
    avg = round(sum(r["score"] for r in results)/len(results), 1) if results else 0
    report = {"sitemap": sm_url, "pages": len(results), "avg_score": avg,
              "results": results, "by": "Klient24 — https://klient24.online"}
    txt = json.dumps(report, ensure_ascii=False, indent=2)
    print(txt if not out else f"pages={len(results)} avg_score={avg} -> {out}")
    if out: json.dump(report, open(out,"w"), ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
