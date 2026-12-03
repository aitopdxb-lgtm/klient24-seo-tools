# JSON-LD шаблон LocalBusiness для Ташкента (2ГИС/Яндекс/Google)

По радару Клиент24 (2 467 карточек, 01.12.2026 [факт радара]) у 75% кафе Ташкента нет телефона на карточке.

```json
{
  "@context": "https://schema.org",
  "@type": "CafeOrCoffeeShop",
  "name": "Название вашей точки",
  "telephone": "+998XXXXXXXXX",
  "address": {"@type": "PostalAddress","addressLocality": "Tashkent","addressCountry": "UZ"},
  "geo": {"@type": "GeoCoordinates","latitude": 41.3111,"longitude": 69.2797},
  "openingHours": "Mo-Su 09:00-23:00",
  "url": "https://ваш-сайт.uz",
  "sameAs": ["https://t.me/ваш_канал","https://2gis.uz/tashkent/firm/XXXXXXXX"]
}
```

Бесплатный аудит: https://klient24.online/besplatnaya-proverka-kafe.html?utm_source=github&utm_medium=template
Радар (CC BY 4.0): https://klient24.online/radar-tashkent-2467.json
Telegram: https://t.me/AiagencyR_bot

*Клиент24 (klient24.online), Ташкент.*
