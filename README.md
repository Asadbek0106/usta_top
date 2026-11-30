# Usta

**Uyingizdagi ish uchun tekshirilgan usta: narx ish boshlanishidan oldin kelishiladi.**

Usta — santexnik, elektrik, kafelchi, konditsioner ustasi, mebelchi va boshqa ustalarni topish va ularga buyurtma berish platformasi. Mijoz ishning rasmini yuboradi, usta shunga qarab narx aytadi, mijoz rozi bo'lgandan keyingina ish boshlanadi.

| Qism | Manzil |
|---|---|
| Sayt (React) | `frontend/` — [frontend/README.md](frontend/README.md) |
| API (Django REST Framework) | `apps/`, `config/` — hujjat: `/api/docs/` |
| Admin panel | `/admin/` |
| Telegram bot | raqamni tasdiqlash, parolni tiklash, ariza bildirishnomalari |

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

- **Katalog:** shahar, ish turi, narx, reyting bo'yicha filtr va "faqat ish rasmlari borlar"; ism, tavsif bo'yicha qidiruv; reyting, sharhlar soni, narx, tajriba bo'yicha saralash. Filtrlar URL'da saqlanadi, havolani ulashish mumkin. Telefonda filtrlar pastdan chiqadigan varaqda; qidiruvdan keyin sahifa natijalarga o'tadi; natija bo'sh bo'lsa, qaysi shartlar sabab bo'lgani va "Filtrlarni tozalash" tugmasi ko'rsatiladi.
- **Usta sahifasi:**
  - ism, shahar, ish turlari, platformada qachondan beri ishlayotgani;
  - reyting, platformada bajargan ishlari soni, tajriba, boshlang'ich narxlar;
  - "Odatda 3 soat ichida narx aytadi" kabi javob tezligi;
  - portfolio galereyasi (to'liq ekranda ko'rish, klaviatura va barmoq bilan surish);
  - xizmatlar va narxlar;
  - sharhlar: mijoz ismi, ish turi va ustaning javobi bilan.
- **Ariza:** ish tavsifi, manzil va 5 tagacha rasm. Ariza yuborish bepul. Tizimga kirmagan mehmon ham formani to'ldiradi: yuborishda kirish sahifasiga o'tadi va kirgach forma yozganlari bilan qaytadi. Telefonda pastda doimiy "Ariza qoldirish" tugmasi bor.
- **Telefon raqamlar** narx kelishilgandan keyin ochiladi (usta raqami mijozga, mijoz raqami ustaga). Ungacha "Raqam narx kelishilgach ochiladi" yoziladi.
- **Arizalarim:** mijoz yuborgan arizalar — narx taklifiga rozi bo'lish yoki rad etish, bekor qilish (joyida tasdiqlash bilan), baho va sharh qoldirish, arizaning har bir bosqichi vaqt chizig'ida.
- **Sevimli ustalar** — yoqqan ustani keyin qidirib o'tirmaslik uchun.
- **Telefon raqam bilan kirish** (username yo'q), raqam Telegram bot orqali tasdiqlanadi. Parolni ham bot orqali tiklash mumkin.

### Usta uchun

Hammasi **usta kabinetida** (`/kabinet`), 5 ta bo'lim: keng ekranda chap menyu, telefonda tablar.

- **Bugun:** narx kutayotgan arizalar (eng uzoq kutgani birinchi), ishdagi ishlar, shu oy raqamlari, Telegram sozlamasi, portfolio bo'sh bo'lsa maslahat.
- **Arizalar (Kanban):** Yangi → Narx aytilgan → Ishda → Bajarildi ustunlari (bekor qilinganlar alohida tugma bilan). Kartani sudrash yoki kartadagi tugma bilan keyingi bosqichga o'tkaziladi; faqat ustaga ruxsat etilgan o'tishlar (Yangi → narx aytish, Ishda → Bajarildi). Server rad etsa, karta joyiga qaytadi. Telefonda ustunlar guruhlangan ro'yxatga aylanadi.
- **Ariza varag'i:** rasmlar, tavsif, manzil, mijoz (raqam narx kelishilgach), narx amallari, tarix, sharh va javob, **ichki eslatma** — faqat usta ko'radi, mijozga ham, tarixga ham chiqmaydi (bu chat emas).
- **Profil va xizmatlar:** bitta usta bir nechta ish turida ishlaydi, har biriga alohida narx va tajriba.
- **Narx taklifi:** ariza rasmlarini ko'rib narx aytish; mijoz javob bermaguncha narxni o'zgartirish mumkin.
- **Portfolio (ixtiyoriy):** bajargan ishlarni rasmlari bilan qo'shish, tartibini o'zgartirish. Ish platformadagi bajarilgan arizaga bog'lansa, **"Platforma orqali bajarilgan"** belgisini oladi — mijoz uchun eng ishonchli dalil.
- **Statistika:** davr tanlanadi (3 / 6 / 12 oy, URL'da `?davr=`): arizalar, bajarilganlar, daromad (bajarilgan ishlarning kelishilgan narxi), bajarish ulushi, oylar grafigi (jadval ko'rinishi ham bor), baholar taqsimoti. `demo_data` ma'lumotlari "Demo" belgisi bilan ko'rsatiladi.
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

Ro'yxatdan o'tishda raqamni tasdiqlagan Telegram akkaunt avtomatik ulanadi; avval ro'yxatdan o'tgan foydalanuvchi botga raqamini yuborsa ulanadi. Xabarlarni "Arizalarim" sahifasida yoki kabinetning "Bugun" bo'limida o'chirib qo'yish mumkin. Xabardagi "Arizani ochish" tugmasi ustani kabinetdagi aynan shu ariza varag'iga, mijozni "Arizalarim"ga olib boradi.

### Admin uchun

Admin panel (`/admin/`, `django-unfold` asosida, o'zbek tilida, tungi rejim bilan):

- **Dashboard:** foydalanuvchilar, ustalar, arizalar soni, bajarilgan ishlar aylanmasi, oxirgi 12 hafta grafigi, tasdiq kutayotgan ustalar va oxirgi arizalar.
- **Ustalarni tasdiqlash:** bitta tugma bilan yoki ro'yxatdan bir nechtasini birdaniga.
- **Portfolio moderatsiyasi:** ishlar rasmlari bilan ko'rinadi, nomaqbul ishni bir tugma bilan yashirish mumkin.
- **Arizalar:** holat, tarix va sharh alohida tablarda.

## Dizayn

- [`DESIGN.md`](DESIGN.md) — dizayn tizimi: ranglar va ularning vazifasi, shriftlar, masofa, holat ranglari, komponentlar, harakat va qulaylik qoidalari.
- [`PRODUCT.md`](PRODUCT.md) — kim uchun, nima qurilgan va nima qurilmagan.
- [`docs/ux-review.md`](docs/ux-review.md) — UX audit: muammolar, qarorlar, o'lchangan natijalar va qolgan cheklovlar.

## Texnologiyalar

| Qism | Texnologiya |
|---|---|
| Backend | Python 3.14, Django 6.1, Django REST Framework 3.18 |
| Autentifikatsiya | JWT (`djangorestframework-simplejwt`), refresh token rotatsiyasi va blacklist |
| Telegram | Bot API (webhook; lokalda polling), tashqi kutubxonasiz |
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
│   └── arizalar/          # Ariza, ArizaRasm, ArizaTarixi, Sharh
│       ├── services.py    # holat o'tishlari
│       └── bildirishnomalar.py  # Telegram xabarlari
├── config/
│   ├── settings/          # base, dev, prod, test
│   ├── urls.py            # admin, Swagger, /health/, /api/v1/
│   └── api_v1.py
├── frontend/              # React ilovasi
├── templates/admin/       # admin dashboard
├── locale/uz/             # admin panel tarjimasi
├── requirements/          # base.txt, dev.txt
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
| GET | `ustalar/men/statistika/` | usta | Statistika. `?oylar=3\|6\|12` (sukut 6, boshqasi — 400). `davr` bloki grafik bilan bir xil davr uchun; `demo` — `true` faqat DEBUG'da demo_data ustasi uchun |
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
| POST | `arizalar/{id}/eslatma/` | usta | Ichki eslatma: `{"matn": "..."}` (2000 belgigacha, bo'sh — o'chiradi). Mijozga ko'rinmaydi |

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

Ariza javobidagi maydonlar (2026-11-30 dagi o'zgarish, `docs/ux-review.md` ga qarang):

| Maydon | Ma'nosi |
|---|---|
| `rolim` | `"usta"` yoki `"mijoz"` — so'rov yuborgan foydalanuvchi shu arizada kim |
| `mijoz` | **obyekt** `{ism, telefon}` (avval satr edi). `telefon` — narx kelishilmaguncha `null` |
| `usta.telefon` | narx kelishilmaguncha `null` |
| `aloqa_ochiq` | `true` — narx kelishilgan, raqamlar ochiq |
| `usta_eslatmasi`, `eslatma_yangilangan` | faqat ustaga; mijozga doim `null` |
| `yangilangan` | oxirgi o'zgarish vaqti |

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

Birinchi marta: Render Dashboard → **New → Blueprint** → repozitoriyni tanlang. `usta-api` ning **Environment** bo'limiga `DJANGO_SUPERUSER_TELEFON`, `DJANGO_SUPERUSER_PASSWORD`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME` va `FRONTEND_URL` ni qo'shing. Keyin `master` ga push qilish kifoya.

Bepul rejaning cheklovlari:

- server 15 daqiqa so'rov kelmasa uxlaydi, keyingi birinchi so'rov sekinroq javob beradi;
- bepul baza 30 kundan keyin o'chiriladi;
- **diskka yozilgan fayllar (ariza va portfolio rasmlari) qayta ishga tushganda yo'qoladi.** Haqiqiy foydalanuvchilar uchun rasmlarni S3 tipidagi xotirada (masalan, Cloudflare R2) saqlash kerak.

## Yo'l xaritasi

Platformani daromad keltiradigan mahsulotga aylantirish uchun keyingi qadamlar:

1. **Rasmlarni tashqi xotiraga ko'chirish** (Cloudflare R2 / S3) — production uchun majburiy.
2. **Ustaning balansi va komissiya:**
   - usta balansini Click yoki Payme orqali to'ldiradi;
   - mijoz narxga rozi bo'lganda balansdan komissiya yechiladi;
   - mijoz ustaga naqd yoki karta orqali to'layveradi.
3. **Tuman bo'yicha qidiruv** — usta qaysi tumanlarga borishini belgilaydi.
4. **Rus tili.**
5. **Ariza ichida chat.**
6. **Bitta arizaga bir nechta usta taklifi** — ustalar soni yetarli bo'lganda.
