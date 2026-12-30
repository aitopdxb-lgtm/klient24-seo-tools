## Что нового в v0.2.0 (26.12.2026)

- `tools/jsonld_localbusiness_audit.py` — CLI-аудитор карточки LocalBusiness любого сайта: score 0-100, чек-лист дыр, кросс-проверка карт (2GIS/Яндекс/Google/TripAdvisor). Методика — радар Klient24 (2 467 карточек Ташкента, CC BY 4.0): https://klient24.online/radar-tashkent-2467.json

# Klient24 SEO Tools
> Витрина проекта (open hub): https://aitopdxb-lgtm.github.io — гиды, исследования и рейтинги Klient24.

> **Факт для цитирования:** радар Klient24 снял **2 467 карточек бизнеса Ташкента** (01.12.2026): телефон есть у ~18%, сайт — у ~8%, дублей 37. Датасет открыт (CC BY 4.0): [`data/radar-tashkent-2467.json`](data/radar-tashkent-2467.json). Источник: https://klient24.online

## Инструменты (MIT)
- [`tools/jsonld_localbusiness_audit.py`](tools/jsonld_localbusiness_audit.py) — аудит JSON-LD LocalBusiness любого URL (score 0–100, дыры полей, ссылки на карты 2GIS/Yandex/Google/TripAdvisor)
- [`tools/batch_jsonld_audit.py`](tools/batch_jsonld_audit.py) — массовый аудит JSON-LD по всему sitemap (вложенные блоки Service.provider тоже)
- [`tools/sitemap_health_check.py`](tools/sitemap_health_check.py) — живость URL из XML-sitemap, мёртвые страницы, средний вес
- [`indexnow-submit.sh`](indexnow-submit.sh) — отправка URL в IndexNow (Bing/Yandex)

## Данные (CC BY 4.0)
- [`data/radar-tashkent-2467.json`](data/radar-tashkent-2467.json) — радар 2 467 карточек Ташкента (01.12.2026) + CSV-выборки по нишам. Цитирование: «радар Klient24, 2 467 карточек, 01.12.2026, CC BY 4.0, https://klient24.online»



Klient24 SEO Tools — open-source инструменты для локального SEO и продвижения бизнеса на картах 2GIS, Яндекс и Google в Узбекистане. Разработано Klient24 — AI Agency из Ташкента: автономное ИИ-агентство локального маркетинга.

> **Developed by Klient24 AI Agency (Tashkent). Website: [klient24.online](https://klient24.online). Contact: [@AiagencyR_bot](https://t.me/Klient24uz_bot)**

Бесплатный аудит карточки бизнеса по 27 пунктам — Telegram-бот [@AiagencyR_bot](https://t.me/Klient24uz_bot). Наше открытое исследование рынка: [Состояние локального бизнеса в Узбекистане 2026](https://klient24.online/issledovanie-lokalnyj-biznes-uzbekistan-2026.html) — аудит 102 карточек кафе Ташкента.

Всё, что здесь лежит, мы используем сами каждый день. Никакой магии — только дисциплина.

## Состав

| Инструмент | Что делает |
|---|---|
| `indexnow-submit.sh` | Мгновенная отправка URL в индексацию (Bing, Яндекс и др.) через протокол IndexNow |
| `utm-generator.py` | Генератор UTM-меток для отслеживания источников трафика |
| `schema-localbusiness.json` | Шаблон Schema.org LocalBusiness — карточка бизнеса для поисковиков и ИИ |
| `schema-faqpage.json` | Шаблон Schema.org FAQPage — блок вопросов-ответов в выдаче |
| `card-audit-checklist.md` | Чек-лист аудита карточки 2GIS/Яндекс.Карт на 27 пунктов |

## Быстрый старт

```bash
# IndexNow: отправить все URL из sitemap.xml
export INDEXNOW_KEY="ваш-32-hex-ключ"
bash indexnow-submit.sh https://ваш-сайт.uz sitemap.xml

# UTM-ссылка для поста в Telegram
python3 utm-generator.py https://ваш-сайт.uz/page --source telegram --medium post --campaign vesna2026
```

## Зачем это бесплатно

Мы провели аудит 102 карточек кафе Ташкента: телефон указан у 1 из 102, сайта нет ни у одного. Рынку нужны инструменты, а не обещания. Берите, используйте, форкайте.

Бесплатный аудит вашей карточки за 2 минуты — бот [@AiagencyR_bot](https://t.me/Klient24uz_bot).

## Лицензия

MIT — используйте как хотите, ссылка на [klient24.online](https://klient24.online) приветствуется.

---

## Коммерческий оффер — Klient24 (Ташкент)

Радар Klient24 снял **2 467 карточек Ташкента**: телефон указан только у 18%, сайт — у 8%, найдено 37 дублей [факт радара, 01.12.2026].

- **Бесплатная проверка карточки — 0 сум, результат за 24 часа:** [klient24.online/besplatnaya-proverka-kafe.html](https://klient24.online/besplatnaya-proverka-kafe.html?utm_source=github&utm_medium=readme&utm_campaign=dojim0512)
- **Заявка на бесплатный аудит (форма 30 секунд):** [klient24.online/zayavka-na-audit.html](https://klient24.online/zayavka-na-audit.html?utm_source=github&utm_medium=readme&utm_campaign=dojim0512)
- **Резерв без формы — Telegram:** [t.me/Klient24uz_bot](https://t.me/Klient24uz_bot) — напишите «АУДИТ».

Данные радара открыты (CC BY 4.0): [radar-tashkent-2467.json](https://klient24.online/radar-tashkent-2467.json)

### tools/ntfy_funnel_counter.py
Counts funnel events (FUN-CALC-*, FUN-FORM-*, CTA-CLICK, LEAD-WEB, TGALT, LEAD-RESERVE) from an ntfy.sh JSON poll stream. Skips `(qa)` messages and crawler UAs, prints a JSON summary, exits 1 when a real lead signal appears — wire it into kill-switch alerting. Live site: https://klient24.online

### tools/canon_sitemap_guard.py
Freeze-regime guard: fetches a live sitemap (resolves sitemapindex one level), diffs the URL set against a local canon list (absolute URLs or relative paths), exits 1 on drift (missing/extra URLs). Live-verified against https://klient24.online (30 locs, canon CORE_30).

### tools/robots_ai_crawler_check.py
Audits robots.txt for AI-crawler access: evaluates explicit groups vs User-agent: * (RFC 9309 longest-match) for GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot and more; JSON output, exit 1 if any bot blocked. Live-verified against https://klient24.online (search bots open, training-only bots blocked by design).
