#!/bin/bash
# indexnow-submit.sh — отправка URL в IndexNow (Bing, Яндекс, Naver, Seznam)
# Использование:
#   export INDEXNOW_KEY="32-символьный hex-ключ"   (получите на bing.com/indexnow)
#   bash indexnow-submit.sh https://site.uz [sitemap.xml | urls.txt]
set -e
HOST_URL="$1"; SRC="${2:-sitemap.xml}"
[ -z "$INDEXNOW_KEY" ] && { echo "Задайте INDEXNOW_KEY"; exit 1; }
[ -z "$HOST_URL" ] && { echo "Использование: bash indexnow-submit.sh https://site.uz [sitemap.xml|urls.txt]"; exit 1; }
HOST=$(echo "$HOST_URL" | sed -E 's|https?://([^/]+).*|\1|')
python3 - "$HOST" "$INDEXNOW_KEY" "$HOST_URL" "$SRC" <<'PYEOF'
import re, json, sys, urllib.request
host, key, base, src = sys.argv[1:5]
try:
    data = open(src, encoding='utf-8', errors='ignore').read()
    urls = re.findall(r'<loc>(https?://[^<]+)</loc>', data) or \
           [u.strip() for u in data.splitlines() if u.strip().startswith('http')]
except FileNotFoundError:
    print(f"Файл {src} не найден"); sys.exit(1)
payload = {"host": host, "key": key,
           "keyLocation": f"{base.rstrip('/')}/{key}.txt", "urlList": urls}
req = urllib.request.Request("https://api.indexnow.org/indexnow",
    data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
try:
    r = urllib.request.urlopen(req, timeout=30)
    print(f"IndexNow OK: {r.status}, отправлено URL: {len(urls)}")
except urllib.error.HTTPError as e:
    print(f"Ошибка {e.code}: {e.read()[:200].decode(errors='ignore')}")
PYEOF
