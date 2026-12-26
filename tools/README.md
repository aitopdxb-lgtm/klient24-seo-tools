# tools/ — CLI-инструменты Klient24 (MIT)

| Инструмент | Что делает | Запуск |
|---|---|---|
| `jsonld_localbusiness_audit.py` | Аудит JSON-LD LocalBusiness одного URL: score 0–100, дыры полей, ссылки на карты 2GIS/Yandex/Google/TripAdvisor | `python3 jsonld_localbusiness_audit.py <url>` |
| `batch_jsonld_audit.py` | Массовый аудит JSON-LD по sitemap (включая вложенные Service.provider) | `python3 batch_jsonld_audit.py <sitemap-url> [--json out.json]` |
| `sitemap_health_check.py` | Живость URL из sitemap, мёртвые страницы, средний вес | `python3 sitemap_health_check.py <sitemap-url> [--limit N] [--json]` |

Данные для примеров: [`data/radar-tashkent-2467.json`](../data/radar-tashkent-2467.json) (CC BY 4.0).
Автор: Klient24 — ИИ-агентство, Ташкент, https://klient24.online
