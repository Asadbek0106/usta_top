# Usta

**Uyingizdagi ish uchun tekshirilgan usta: narx ish boshlanishidan oldin kelishiladi.**

Usta — santexnik, elektrik, kafelchi, konditsioner ustasi, mebelchi va boshqa ustalarni topish va ularga buyurtma berish platformasi. Mijoz ishning rasmini yuboradi, usta shunga qarab narx aytadi, mijoz rozi bo'lgandan keyingina ish boshlanadi.

| Qism | Manzil |
|---|---|
| Sayt (React) | `frontend/` — [frontend/README.md](frontend/README.md) |
| API (Django REST Framework) | `apps/`, `config/` — hujjat: `/api/docs/` |
| Admin panel | `/admin/` |
| Telegram bot | raqamni tasdiqlash, parolni tiklash, ariza bildirishnomalari, AI yordamchi |

## Qaysi muammoni hal qiladi

Usta qidirgan odam odatda tanish-bilishdan raqam so'raydi yoki e'lon saytidan tavakkal tanlaydi: usta qanday ishlashi noma'lum, narx esa ko'pincha ish tugagach "oshib ketadi". Usta platformasida:

- **har bir usta tekshiriladi:** profil admin tasdiqlagandan keyingina katalogda chiqadi;
- **narx oldindan kelishiladi:** usta ariza va rasmlarga qarab narx aytadi, mijoz rozi bo'lgach narx o'zgarmaydi;
- **baholar haqiqiy:** sharhni faqat ishi platforma orqali bajarilgan mijoz qoldira oladi;
- **ustaning ishi ko'rinadi:** portfolio, bajarilgan ishlar soni va odatdagi javob tezligi.

Ustalar uchun bu reklama qilmasdan yangi mijoz topish, reyting va sharhlar orqali obro' to'plash joyi.

## Buyurtma qanday ishlaydi

```
Mijoz                          Usta                           Platforma
  │ 1. Ustani tanlaydi, ishni     │                               │
  │    tasvirlaydi, rasm yuboradi ├──────── Telegram xabari ──────┤
  │                               │ 2. Rasmga qarab narx aytadi   │
  ├──────── Telegram xabari ──────┤                               │
  │ 3. Rozi bo'ladi (yoki rad     │                               │
  │    etib, boshqa narx so'raydi)├──────── Telegram xabari ──────┤
  │                               │ 4. Ishni bajaradi va          │
  │                               │    "Bajarildi" deb belgilaydi │
  │ 5. Ustaga to'laydi va         │                               │
  │    baho qo'yadi               ├──────── Telegram xabari ──────┤
```

Mijoz ish bajarilgach ustaga o'zi to'laydi (naqd yoki karta orqali). Platforma oldindan pul olmaydi.

## Imkoniyatlar

### Mijoz uchun

- **Katalog:** shahar, ish turi, narx, reyting bo'yicha filtr va "faqat ish rasmlari borlar"; ism, tavsif bo'yicha qidiruv; reyting, sharhlar soni, narx, tajriba bo'yicha saralash. Filtrlar URL'da saqlanadi, havolani ulashish mumkin.
- **Usta sahifasi:**
  - ism, shahar, ish turlari, platformada qachondan beri ishlayotgani;
  - reyting, platformada bajargan ishlari soni, tajriba, boshlang'ich narxlar;
  - "Odatda 3 soat ichida narx aytadi" kabi javob tezligi;
  - portfolio galereyasi (to'liq ekranda ko'rish, klaviatura va barmoq bilan surish);
  - xizmatlar va narxlar;
  - sharhlar: mijoz ismi, ish turi va ustaning javobi bilan.
- **Ariza:** ish tavsifi, manzil va 5 tagacha rasm. Ariza yuborish bepul.
- **Arizalarim:** narx taklifiga rozi bo'lish yoki rad etish, bekor qilish, baho va sharh qoldirish, arizaning har bir bosqichi vaqt chizig'ida.
- **Sevimli ustalar** — yoqqan ustani keyin qidirib o'tirmaslik uchun.
- **Telefon raqam bilan kirish** (username yo'q), raqam Telegram bot orqali tasdiqlanadi. Parolni ham bot orqali tiklash mumkin.

### Usta uchun

- **Profil va xizmatlar:** bitta usta bir nechta ish turida ishlaydi, har biriga alohida narx va tajriba.
- **Narx taklifi:** ariza rasmlarini ko'rib narx aytish; mijoz javob bermaguncha narxni o'zgartirish mumkin.
- **Portfolio (ixtiyoriy):** bajargan ishlarni rasmlari bilan qo'shish, tartibini o'zgartirish. Ish platformadagi bajarilgan arizaga bog'lansa, **"Platforma orqali bajarilgan"** belgisini oladi — mijoz uchun eng ishonchli dalil.
- **Statistika:** arizalar, bajarilganlar, daromad, bajarish ulushi, oxirgi 6 oy grafigi, baholar taqsimoti, eng ko'p so'ralgan xizmatlar.
- **Sharhga ochiq javob** — usta sahifasida sharh ostida ko'rinadi.

### Telegram bildirishnomalari

| Hodisa | Kimga |
|---|---|
| Yangi ariza | ustaga |
| Narx taklifi | mijozga |
| Mijoz narxga rozi bo'ldi yoki rad etdi | ustaga |
| Ish bajarildi (baho qo'yish taklifi bilan) | mijozga |
| Ariza bekor qilindi | ikkinchi tomonga |
| Yangi sharh | ustaga |

Ro'yxatdan o'tishda raqamni tasdiqlagan Telegram akkaunt avtomatik ulanadi; avval ro'yxatdan o'tgan foydalanuvchi botga raqamini yuborsa ulanadi. Xabarlarni "Arizalarim" sahifasida o'chirib qo'yish mumkin.

### AI yordamchi (Telegram bot ichida)

Botga oddiy matn yozilsa, Claude javob beradi va **platformadagi haqiqiy ma'lumotdan** foydalanadi:

```
Mijoz: Toshkentda santexnik kerak
Bot:   Toshkentda 3 ta santexnik topildi:
       1. Akmal Karimov — ⭐ 4.9 (12 sharh), 80 000 so'mdan, 6 yil tajriba
          https://usta.uz/ustalar/7
       ...
```

- Ma'lumot promptga yozilmaydi: Claude asboblarni chaqiradi (`kategoriyalar_royxati`, `shaharlar_royxati`,
  `ustalarni_qidir`, `usta_haqida`), ular bazadan faqat **tasdiqlangan** ustalarni oladi (eng ko'pi 5 ta).
- **Telefon raqam hech qachon berilmaydi** (u narx kelishilgandan keyin saytda ochiladi). Usta tavsifi yoki
  sharhga yozib qo'yilgan raqam ham yashiriladi.
- Usta topilmasa, bot ustani o'ylab topmaydi; platformaga aloqasiz savollarni muloyim rad etadi.
- Suhbat tarixi bazada (`SuhbatXabari`, har chat uchun oxirgi 10 ta xabar), `/reset` tozalaydi.
- Har chatga soatiga 20 ta savol (API xarajatini cheklash), Claude 20 soniyada javob bermasa yoki xato bo'lsa,
  mijozga adminga murojaat qilish taklif qilinadi.
- Javob fonda tayyorlanadi: webhook Telegram'ga darhol javob qaytaradi.
- `ANTHROPIC_API_KEY` berilmasa yordamchi o'chiq, bot avvalgidek ishlaydi.
- Platforma bo'yicha savollarga (parolni tiklash, ro'yxatdan o'tish, usta bo'lish, arizalar) qadam-baqadam
  javob beradi va saytdagi sahifa havolasini ko'rsatadi.

Bot buyruqlari ("/" bosilganda menyuda chiqadi, server ishga tushganda `setMyCommands` bilan o'rnatiladi):

| Buyruq | Nima qiladi |
|---|---|
| `/start` | Salomlashuv va 📱 Raqamni yuborish tugmasi |
| `/kod` | Ro'yxatdan o'tish yoki parolni tiklash kodi |
| `/yordam` | Bot imkoniyatlari va saytdagi sahifalar havolalari |
| `/reset` | AI suhbat tarixini tozalash (faqat AI yoqilganda) |

### MCP server (Claude Desktop, Claude Code va boshqa AI ilovalar)

Platformani AI ilovalarga [MCP](https://modelcontextprotocol.io) orqali ulaydi: AI ustalarni qidiradi,
foydalanuvchi nomidan ariza yuboradi, narx taklifiga javob beradi va arizalar holatini kuzatadi.
Server REST API orqali ishlaydi, shuning uchun backend'dagi ruxsatlar va telefon qoidasi o'z kuchida qoladi.
O'rnatish, Claude Desktop sozlamasi va tool'lar ro'yxati: [`mcp_server/README.md`](mcp_server/README.md).

### Admin uchun

Admin panel (`/admin/`, `django-unfold` asosida, o'zbek tilida, tungi rejim bilan):

- **Dashboard:** foydalanuvchilar, ustalar, arizalar soni, bajarilgan ishlar aylanmasi, oxirgi 12 hafta grafigi, tasdiq kutayotgan ustalar va oxirgi arizalar.
- **Ustalarni tasdiqlash:** bitta tugma bilan yoki ro'yxatdan bir nechtasini birdaniga.
- **Portfolio moderatsiyasi:** ishlar rasmlari bilan ko'rinadi, nomaqbul ishni bir tugma bilan yashirish mumkin.
- **Arizalar:** holat, tarix va sharh alohida tablarda.

## Texnologiyalar

| Qism | Texnologiya |
|---|---|
| Backend | Python 3.14, Django 6.1, Django REST Framework 3.18 |
| Autentifikatsiya | JWT (`djangorestframework-simplejwt`), refresh token rotatsiyasi va blacklist |
| Telegram | Bot API (webhook; lokalda polling), tashqi kutubxonasiz |
| AI yordamchi | Anthropic Claude API (tool use), `anthropic` SDK |
| Rasmlar | Pillow: burilishni to'g'rilash, kichraytirish, EXIF'ni tozalash |
| Filtr va qidiruv | `django-filter`, DRF `SearchFilter`, `OrderingFilter` |
| API hujjati | OpenAPI 3 (`drf-spectacular`), Swagger UI va ReDoc |
| Baza | PostgreSQL (production, Docker), SQLite (lokal) |
| Admin panel | `django-unfold` |
| Frontend | React 19, Vite 8, React Router 7 |
| Sifat | `pytest` (200+ test), `ruff`, ESLint |
| Infratuzilma | Docker, Docker Compose, GitHub Actions, Render |

## Arxitektura

```
HTTP so'rov → View → Serializer → Service → Model → Baza
                                     └─→ Telegram bildirishnomasi (tranzaksiyadan keyin, fonda)
```

| Qatlam | Vazifasi |
|---|---|
| **View** | Faqat HTTP: autentifikatsiya, ruxsatlar, javob |
| **Serializer** | Kiruvchi ma'lumotni tekshirish, JSON'ga aylantirish |
| **Service** | Biznes mantiq: ariza holatlari va tarixi, portfolio, statistika, ishonch ko'rsatkichlari. Tranzaksiya va `select_for_update` shu yerda |
| **Model** | Ma'lumot va qoidalar (`OTISHLAR`, `clean()`), baza cheklovlari (`CheckConstraint`, `UniqueConstraint`) |

Reyting, eng arzon narx, tajriba, bajarilgan ishlar va portfolio soni katalog so'rovining o'zida (annotate va subquery) hisoblanadi. Ustalar soni qancha bo'lmasin, katalog sahifasi doimiy miqdordagi SQL so'rov bilan olinadi — bu testlarda tekshiriladi.

### Loyiha tuzilmasi

```
usta/
├── apps/
│   ├── core/              # umumiy: TimeStampedModel, xatolar, pagination, admin dashboard,
│   │                      # demo_data (namuna rasmlar bilan), ensure_superuser
│   ├── accounts/          # User (telefon), JWT, Telegram bot, parolni tiklash
│   ├── ustalar/           # Shahar, Kategoriya, Usta, Xizmat, Sevimli, Ish, IshRasm
│   │   ├── services.py    # statistika, javob tezligi
│   │   └── portfolio.py   # ishlar, rasmlarni tayyorlash, tartiblash
│   ├── arizalar/          # Ariza, ArizaRasm, ArizaTarixi, Sharh
│   │   ├── services.py    # holat o'tishlari
│   │   └── bildirishnomalar.py  # Telegram xabarlari
│   └── yordamchi/         # AI yordamchi (Claude tool use)
│       ├── asboblar.py    # bazadan qidiruv asboblari, telefonni yashirish
│       ├── prompt.py      # system prompt
│       ├── services.py    # suhbat, tarix, chegara, fonda javob
│       └── views.py       # asboblarning API ko'rinishi (MCP server uchun)
├── mcp_server/            # MCP server (python -m mcp_server), README ichida
├── config/
│   ├── settings/          # base, dev, prod, test
│   ├── urls.py            # admin, Swagger, /health/, /api/v1/
│   └── api_v1.py
├── frontend/              # React ilovasi
├── templates/admin/       # admin dashboard
├── locale/uz/             # admin panel tarjimasi
├── requirements/          # base.txt, dev.txt, mcp.txt
├── .github/workflows/     # CI/CD
├── Dockerfile, docker-compose.yml, render.yaml
└── .env.example
```

## Lokal ishga tushirish (Windows, PowerShell)

### 1. Backend

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements\dev.txt

Copy-Item .env.example .env      # SECRET_KEY ni o'zgartiring
python manage.py migrate
python manage.py createsuperuser
python manage.py demo_data       # namuna ma'lumotlar (faqat DEBUG=True da)
python manage.py runserver
```

| Manzil | Nima |
|---|---|
| http://127.0.0.1:8000/api/docs/ | Swagger UI |
| http://127.0.0.1:8000/api/redoc/ | ReDoc |
| http://127.0.0.1:8000/admin/ | Admin panel |
| http://127.0.0.1:8000/health/ | Server va baza holati |

### 2. Frontend

Alohida terminalda:

```powershell
cd frontend
npm install
npm run dev
```

Sayt: http://localhost:5173. Vite `/api` va `/media` so'rovlarini Django'ga yo'naltiradi, shuning uchun CORS sozlash shart emas.

### 3. Telegram bot (ixtiyoriy)

Bot sozlanmasa ham sayt ishlaydi: ro'yxatdan o'tish kodsiz bo'ladi, parolni tiklash va bildirishnomalar o'chiq turadi.

1. [@BotFather](https://t.me/BotFather) da test bot yarating va `.env` ga yozing:
   ```
   TELEGRAM_BOT_TOKEN=123456:ABC...
   TELEGRAM_BOT_USERNAME=usta_test_bot
   ```
2. Botni polling rejimida ishga tushiring (ochiq HTTPS manzil kerak emas):
   ```powershell
   python manage.py telegram_polling
   ```

Lokal sinov uchun alohida bot ishlating: polling serverdagi bot webhook'ini uzib qo'yadi.

AI yordamchini yoqish uchun `.env` ga kalit qo'shing va botga oddiy matn yozing (masalan, "santexnik kerak"):
```
ANTHROPIC_API_KEY=sk-ant-...
ADMIN_TELEGRAM=sizning_username
```

### Namuna ma'lumotlar

`demo_data` 10 ta usta, 5 ta mijoz, oxirgi 6 oyga tarqatilgan 60 ta ariza (tarixi, sharhlari, usta javoblari bilan) va rasmli portfolio ishlarini yaratadi. Qayta ishga tushirilsa, dublikat qilmaydi.

| Kim | Telefon | Parol |
|---|---|---|
| Ustalar | `+998900000001` … `+998900000010` | `Demo12345!` |
| Mijozlar | `+998910000001` … `+998910000005` | `Demo12345!` |

Portfolio rasmlari kod bilan chizilgan namunalar. Taqdimot uchun ularni haqiqiy ish fotosuratlariga almashtirish tavsiya qilinadi.

## Sozlamalar (`.env`)

| O'zgaruvchi | Majburiy | Nima uchun |
|---|---|---|
| `SECRET_KEY` | ha | Django maxfiy kaliti |
| `DEBUG` | — | Lokalda `True`, serverda `False` |
| `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` | serverda | Ruxsat etilgan domenlar |
| `DATABASE_URL` | serverda | `postgres://FOYDALANUVCHI:PAROL@HOST:5432/BAZA` |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME` | — | Raqamni tasdiqlash, parolni tiklash, bildirishnomalar |
| `ANTHROPIC_API_KEY` | — | AI yordamchi. Bo'sh bo'lsa o'chiq |
| `AI_MODEL`, `AI_SOATLIK_CHEGARA` | — | Claude modeli (sukut: `claude-haiku-5-5`), bitta chatga soatlik savollar soni |
| `BOT_NOMI`, `ADMIN_TELEGRAM` | — | Bot xabarlaridagi nom (sukut: `Usta`) va muammo bo'lsa yo'naltiriladigan admin (@siz) |
| `FRONTEND_URL` | — | Sayt manzili: Telegram xabaridagi "Arizani ochish" tugmasi (faqat `https://`) va admin paneldagi havola |
| `EMAIL_*`, `HTTPS`, `LOG_LEVEL` | — | Faqat production (`prod.py`) |

## API (`/api/v1/`)

To'liq va doim yangi hujjat: `/api/docs/`. Biznes xatolari bir xil ko'rinishda qaytadi: `{"detail": "...", "code": "notogri_otish"}`.

### Autentifikatsiya

| Metod | URL | Tavsif |
|---|---|---|
| POST | `auth/register/` | Ro'yxatdan o'tish (bot yoqilgan bo'lsa `kod` majburiy), javobda tokenlar |
| POST | `auth/login/` | `access` va `refresh` token |
| POST | `auth/refresh/` | Yangi `access` token (refresh rotatsiya qilinadi) |
| POST | `auth/logout/` | Refresh tokenni bekor qilish |
| GET, PATCH | `auth/me/` | Profil; `telegram_ulangan`, `bildirishnomalar` (yoqish/o'chirish) |
| POST | `auth/parol-tiklash/` | Bot bergan kod bilan yangi parol |
| GET | `auth/telegram/` | Frontend uchun: kod kerakmi va bot havolasi |
| POST | `auth/telegram/webhook/` | Faqat Telegram uchun (maxfiy kalit bilan) |

### Ustalar va portfolio

| Metod | URL | Kim | Tavsif |
|---|---|---|---|
| GET | `shaharlar/`, `kategoriyalar/` | hamma | Ma'lumotnomalar |
| GET | `ustalar/` | hamma | Katalog (parametrlar quyida) |
| GET | `ustalar/{id}/` | hamma | Batafsil: xizmatlar, reyting, `bajarilgan_soni`, `ishlar_soni`, `javob_vaqti` |
| GET | `ustalar/{id}/sharhlar/` | hamma | Sharhlar va usta javoblari |
| GET | `ustalar/{id}/ishlar/` | hamma | Portfolio |
| POST, DELETE | `ustalar/{id}/sevimli/` | foydalanuvchi | Sevimlilarga qo'shish / olib tashlash |
| GET | `ustalar/sevimlilar/` | foydalanuvchi | Sevimli ustalar |
| POST | `ustalar/` | foydalanuvchi | Usta bo'lish (xizmatlari bilan) |
| GET, PATCH | `ustalar/men/` | usta | O'z profili |
| GET | `ustalar/men/statistika/` | usta | Statistika |
| GET, POST, PATCH, DELETE | `xizmatlarim/` | usta | O'z xizmatlari |
| GET, POST, PATCH, DELETE | `ishlarim/` | usta | O'z portfoliosi. POST — `multipart/form-data`: `sarlavha`, `kategoriya_id` yoki `ariza_id`, ixtiyoriy `tavsif`, `narx`, `rasmlar` (1–10 ta) |
| POST | `ishlarim/{id}/rasmlar/` | usta | Ishga rasm qo'shish |
| DELETE | `ishlarim/{id}/rasmlar/{rasm_id}/` | usta | Rasmni o'chirish (kamida bittasi qoladi) |
| POST | `ishlarim/tartib/` | usta | Tartib: `{"idlar": [3, 1, 2]}` |
| GET | `ishlarim/arizalar/` | usta | Portfolioga bog'lash mumkin bo'lgan bajarilgan arizalar |

Katalog parametrlari:

| Parametr | Misol | Ma'nosi |
|---|---|---|
| `shahar` | `?shahar=1` | Shahar ID |
| `kategoriya` | `?kategoriya=santexnik` | Ish turi (slug) |
| `narx_max` | `?narx_max=150000` | Narxi shu summagacha boshlanadigan xizmat |
| `reyting_min` | `?reyting_min=4.5` | Minimal reyting |
| `ishlar_bor` | `?ishlar_bor=true` | Faqat portfoliosi bor ustalar |
| `search` | `?search=jasur` | Ism, familiya, tavsif bo'yicha qidiruv |
| `ordering` | `?ordering=eng_arzon` | `reyting`, `sharhlar_soni`, `eng_arzon`, `tajriba_yil`, `yaratilgan` (`-` — kamayish) |
| `page`, `page_size` | `?page=2` | Sahifalash (sukut 20, ko'pi bilan 100) |

`kategoriya` va `narx_max` birga berilsa, ikkalasi **bitta xizmatga** tegishli bo'lishi kerak ("santexnik xizmati 150 000 so'mgacha"). Reytingi hali yo'q ustalar har doim ro'yxat oxirida turadi.

### Arizalar

| Metod | URL | Kim | Tavsif |
|---|---|---|---|
| GET | `arizalar/` | ishtirokchilar | Mening arizalarim (tarixi bilan). `?rol=mijoz\|usta`, `?status=...` |
| POST | `arizalar/` | mijoz | Ariza: `multipart/form-data`, `rasmlar` — 5 tagacha, har biri 5 MB gacha |
| GET | `arizalar/{id}/` | ishtirokchilar | Batafsil |
| PATCH | `arizalar/{id}/` | mijoz | Tavsif va manzilni tahrirlash ("yangi" holatda) |
| POST | `arizalar/{id}/narx-taklif/` | usta | Narx taklifi: `narx`, ixtiyoriy `izoh` |
| POST | `arizalar/{id}/narx-rozi/` | mijoz | Rozilik (`narx` — mijoz ko'rgan narx; usta o'zgartirgan bo'lsa `narx_ozgargan`) |
| POST | `arizalar/{id}/narx-rad/` | mijoz | Rad etish, ixtiyoriy `sabab` |
| POST | `arizalar/{id}/bajarildi/` | usta | Bajarildi |
| POST | `arizalar/{id}/bekor/` | ishtirokchilar | Bekor qilish |
| POST | `arizalar/{id}/sharh/` | mijoz | Baho (1–5) va sharh, faqat bajarilgan arizaga |
| POST | `arizalar/{id}/sharh/javob/` | usta | Sharhga javob |

### AI asboblari (ommaviy, MCP server uchun)

| Metod | URL | Tavsif |
|---|---|---|
| GET | `yordamchi/ustalarni-qidir/` | `?kategoriya=` (majburiy), `shahar`, `narx_max`, `saralash=reyting\|arzon\|tajriba`. Eng mos 5 ta usta, telefonsiz |
| GET | `yordamchi/ustalar/{id}/` | Usta haqida: xizmatlar, narxlar, oxirgi sharhlar; matndagi raqamlar yashiriladi |

```
            usta narx aytadi          mijoz rozi
yangi ───────────────────► narx_taklif ──────────► qabul ──► bajarildi
  ▲                           │    ▲                 │
  └──── mijoz rad etadi ──────┘    └─ usta narxni    │
  │                           │       o'zgartiradi   │
  └───────────────────────────┴──────────┬───────────┘
                                         ▼
                                       bekor
```

Har bir o'tish `ArizaTarixi` ga yoziladi; ruxsat etilmagan o'tish rad etiladi va tarixga tushmaydi.

## Xavfsizlik va maxfiylik

- **Maxfiy sozlamalar** faqat `.env` da turadi va Git'ga tushmaydi.
- **Cheklovlar (throttling):** login, ro'yxatdan o'tish va parolni tiklash — daqiqasiga 5 ta urinish; ariza yuborish — soatiga 20 ta.
- **Telegram kodlari:**
  - bot faqat foydalanuvchining **o'z** kontaktini qabul qiladi;
  - kod 10 daqiqa amal qiladi va 5 ta xato urinishdan keyin bekor bo'ladi;
  - bitta chatdan 10 daqiqada ko'pi bilan 3 ta kod olish mumkin;
  - ro'yxatdan o'tish va parolni tiklash kodlari bir-birining o'rnida ishlamaydi.
- **Webhook** maxfiy kalit bilan tekshiriladi.
- **Parol tiklanganda** foydalanuvchining barcha sessiyalari yopiladi.
- **Bildirishnomalar:**
  - Telegram chat faqat bot tasdiqlagan raqam orqali ulanadi, uni API orqali o'zgartirib bo'lmaydi;
  - xabardagi foydalanuvchi matni HTML'dan tozalanadi;
  - botni bloklagan foydalanuvchi avtomatik uziladi.
- **Rasmlar:**
  - ariza va portfolio rasmlari tasodifiy nom bilan saqlanadi;
  - portfolio rasmlaridan **EXIF, shu jumladan GPS koordinata,** o'chiriladi: rasm orqali mijozning manzili ochilib qolmaydi;
  - portfolio rasmi o'chirilganda fayli ham diskdan o'chadi.
- **Ma'lumotlarga kirish:**
  - har kim faqat o'z arizalari va o'z portfoliosini ko'radi va o'zgartiradi;
  - begona obyekt uchun 404 qaytadi;
  - sharhda mijozning faqat ismi ko'rsatiladi.
- **Poyga holati (race condition)dan himoya:** holat o'zgarishlari `select_for_update` bilan qulflanadi; mijoz usta o'zgartirgan narxga bilmasdan rozi bo'lib qolmaydi.
- **Production** (`prod.py`): `DEBUG=False`, HTTPS redirect, xavfsiz cookie'lar, HSTS.

## Testlar

```powershell
pytest                # barcha testlar
pytest --cov          # qamrov hisoboti bilan
ruff check .          # linter

cd frontend
npm run lint
npm run build
```

200 dan ortiq test xotiradagi SQLite bilan bir necha soniyada o'tadi. Telegram'ga haqiqiy so'rov yuborilmaydi (mock). Testlar quyidagilarni tekshiradi:

- ariza holatlari va ruxsatlar;
- bildirishnoma qaysi holatda kimga borishi va xato bilan tugagan amal haqida xabar ketmasligi;
- rasmlardan EXIF o'chirilishi va fayllarning tozalanishi;
- javob tezligi hisobi;
- katalogda N+1 so'rov muammosi yo'qligi.

## Docker

```powershell
docker compose up --build
```

| Servis | Nima | Port |
|---|---|---|
| `db` | PostgreSQL 17 (`postgres_data` volume) | 5433 |
| `web` | Django + gunicorn, migratsiyalarni o'zi qo'llaydi | 8000 |
| `frontend` | Vite development serveri | 5173 |

```powershell
docker compose exec -e DJANGO_SETTINGS_MODULE=config.settings.dev -e DEBUG=True web python manage.py demo_data
docker compose exec web python manage.py createsuperuser
docker compose down        # to'xtatish (ma'lumotlar saqlanadi)
docker compose down -v     # bazani ham tozalash
```

## CI/CD

`.github/workflows/django-ci.yml` `master` ga har bir push va pull request'da ishlaydi:

1. **Frontend:** ESLint va production build.
2. **Lint:** `ruff check .`
3. **Testlar:** haqiqiy PostgreSQL bilan bajariladi. Avval `manage.py check` va yozilmay qolgan migratsiyalar tekshiriladi, keyin migratsiyalar qo'llanadi, OpenAPI sxemasi tekshiriladi va `pytest --cov` ishga tushadi.
4. **Docker:** image quriladi va smoke test (`/health/`) o'tkaziladi. `master` ga push bo'lganda image GitHub Container Registry'ga yuklanadi.

## Deploy (Render)

`render.yaml` (Blueprint) uchta servis yaratadi:

| Servis | Nima |
|---|---|
| `usta-api` | Django (Docker). Ishga tushganda `migrate`, `ensure_superuser`, `set_telegram_webhook` |
| `usta-frontend` | React statik sayt; `/api/*` va `/media/*` `usta-api` ga yo'naltiriladi |
| `usta-db` | PostgreSQL |

Birinchi marta: Render Dashboard → **New → Blueprint** → repozitoriyni tanlang. `usta-api` ning **Environment** bo'limiga `DJANGO_SUPERUSER_TELEFON`, `DJANGO_SUPERUSER_PASSWORD`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `FRONTEND_URL` va (AI yordamchi uchun) `ANTHROPIC_API_KEY`, `ADMIN_TELEGRAM` ni qo'shing. Keyin `master` ga push qilish kifoya.

Bepul rejaning cheklovlari:

- server 15 daqiqa so'rov kelmasa uxlaydi, keyingi birinchi so'rov sekinroq javob beradi;
- bepul baza 30 kundan keyin o'chiriladi;
- **diskka yozilgan fayllar (ariza va portfolio rasmlari) qayta ishga tushganda yo'qoladi.** Haqiqiy foydalanuvchilar uchun rasmlarni S3 tipidagi xotirada (masalan, Cloudflare R2) saqlash kerak.

## Yo'l xaritasi

Platformani daromad keltiradigan mahsulotga aylantirish uchun keyingi qadamlar:

1. **Rasmlarni tashqi xotiraga ko'chirish** (Cloudflare R2 / S3) — production uchun majburiy.
2. **Telefon raqamni narx kelishilgandan keyin ochish** — mijoz bilan usta platformani chetlab o'tmasligi uchun.
3. **Ustaning balansi va komissiya:**
   - usta balansini Click yoki Payme orqali to'ldiradi;
   - mijoz narxga rozi bo'lganda balansdan komissiya yechiladi;
   - mijoz ustaga naqd yoki karta orqali to'layveradi.
4. **Tuman bo'yicha qidiruv** — usta qaysi tumanlarga borishini belgilaydi.
5. **Rus tili.**
6. **Ariza ichida chat.**
7. **Bitta arizaga bir nechta usta taklifi** — ustalar soni yetarli bo'lganda.
