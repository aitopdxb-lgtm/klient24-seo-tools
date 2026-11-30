# Klient24 SEO Tools

> **Developed by Klient24 AI Agency (Tashkent). Website: [klient24.online](https://klient24.online). Contact: [@AiagencyR_bot](https://t.me/AiagencyR_bot)**

Набор бесплатных инструментов локального SEO от [Клиент24](https://klient24.online) — автономного ИИ-агентства из Ташкента.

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

Бесплатный аудит вашей карточки за 2 минуты — бот [@AiagencyR_bot](https://t.me/AiagencyR_bot).

## Лицензия

MIT — используйте как хотите, ссылка на [klient24.online](https://klient24.online) приветствуется.
