# Usta

**Uyingizdagi ish uchun tekshirilgan usta: narx ish boshlanishidan oldin kelishiladi.**

Usta — santexnik, elektrik, kafelchi, konditsioner ustasi, mebelchi va boshqa ustalarni topish va ularga buyurtma berish platformasi.

🌐 **Sayt:** [usta-frontend-a27k.onrender.com](https://usta-frontend-a27k.onrender.com) · 📄 **API hujjati:** [usta-api.onrender.com](https://usta-api.onrender.com)

## Qaysi muammoni hal qiladi

Usta qidirgan odam odatda tanish-bilishdan raqam so'raydi yoki e'lon saytidan tavakkal tanlaydi: usta qanday ishlashi noma'lum, narx esa ko'pincha ish tugagach "oshib ketadi". Usta platformasida:

- **har bir usta tekshiriladi** — profil admin tasdiqlagandan keyingina katalogda chiqadi;
- **narx oldindan kelishiladi** — usta ish rasmlariga qarab narx aytadi, mijoz rozi bo'lgach narx o'zgarmaydi;
- **baholar haqiqiy** — sharhni faqat ishi platforma orqali bajarilgan mijoz qoldira oladi;
- **ustaning ishi ko'rinadi** — portfolio, bajarilgan ishlar soni va javob tezligi.

Ustalar uchun bu reklamasiz yangi mijoz topish va reyting orqali obro' to'plash joyi.

## Qanday ishlaydi

1. Mijoz katalogdan ustani tanlaydi, ishni tasvirlab, rasm yuboradi.
2. Usta rasmga qarab narx aytadi.
3. Mijoz narxga rozi bo'ladi yoki boshqa narx so'raydi.
4. Usta ishni bajaradi, mijoz unga to'laydi va baho qo'yadi.

Har bir bosqichda ikkinchi tomonga Telegram orqali xabar boradi.

## Imkoniyatlar

- **Mijoz uchun:** shahar, ish turi, narx va reyting bo'yicha qidiruv; usta sahifasi (portfolio, sharhlar, narxlar); arizalar tarixi; sevimli ustalar.
- **Usta uchun:** xizmatlar va narxlar, narx taklif qilish, portfolio, statistika, sharhlarga javob.
- **Telegram bot:** telefon raqamni tasdiqlash, parolni tiklash, ariza bildirishnomalari va AI yordamchi — "Toshkentda santexnik kerak" deb yozilsa, platformadagi mos ustalarni topib beradi.
- **AI ilovalar uchun MCP server:** Claude Desktop kabi ilovalar orqali usta qidirish va ariza yuborish ([batafsil](mcp_server/README.md)).
- **Admin panel:** ustalarni tasdiqlash, arizalar, sharhlar va statistika.

## Texnologiyalar

Python, Django, Django REST Framework, PostgreSQL, Redis, Celery, JWT, React, Telegram Bot API, Claude API, Docker, GitHub Actions, Render.

## Ishga tushirish

```bash
docker compose up --build
```

Sayt: http://localhost:5173 · API hujjati: http://localhost:8000/api/docs/
