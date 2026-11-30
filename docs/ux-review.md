# UX review — Usta

Branch: `ux-kabinet` (master'ga push qilinmaydi). Dizayn qoidalari: [DESIGN.md](../DESIGN.md).

## 1. Asosiy muammolar va qarorlar

| # | Muammo | Qaror |
|---|---|---|
| 1 | Usta uchun yagona uzun sahifa: arizalar, profil, statistika aralash | `/kabinet` ichki sahifalar: Bugun, Arizalar (Kanban), Statistika, Portfolio, Profil. `/usta-profilim` → `/kabinet/profil` |
| 2 | Arizalar ro'yxati holatni ko'rsatmaydi | Kanban (faqat ruxsat etilgan OTISHLAR), DnD + tugma muqobili, xato bo'lsa orqaga qaytish |
| 3 | Mehmon ariza yozolmay, kirgach matn yo'qolardi | Qoralama saqlanadi; kirishdan keyin shu usta sahifasiga qaytadi (rasmlar sahifa yangilansa yo'qoladi — formada aytilgan) |
| 4 | Katalog filtrlari mobilda joy egallaydi, natija bo'sh bo'lsa sabab noma'lum | Mobil filtr oynasi (bottom sheet), filtrlar URL da, bo'sh natija shartlarni nomlaydi |
| 5 | Telefon raqami hamma uchun ochiq | Telefon narx kelishilgach ochiladi (`aloqa_ochiq`); ariza kartasida `tel:` havola |

## 2. Backend va API o'zgarishlari

- **Buzuvchi o'zgarish:** ariza javobida `mijoz` endi satr emas, `{ism, telefon|null}` obyekti. Eski mijozlar (boshqa klientlar) bo'lsa moslang.
- Yangi: `usta.telefon` null bo'lishi mumkin; `rolim`, `aloqa_ochiq`, `usta_eslatmasi`, `eslatma_yangilangan`, `yangilangan`.
- Yangi amal: `eslatma` (ustaning ichki eslatmasi, chat emas). Migratsiya `0005_usta_eslatmasi`.
- Statistika: `?oylar=3|6|12`, javobda `demo` va `davr`.
- Telegram bildirishnoma ariza sahifasiga chuqur havola beradi.
- Demo ma'lumot faqat `demo_data` buyrug'i va `DEBUG` rejimida.

## 3. O'lchangan natijalar

**Testlar:** pytest 242 o'tdi, 15 subtest, qamrov 96 %; ruff va `npm run lint` toza; `npm run build` muvaffaqiyatli; `spectacular --validate --fail-on-warn` o'tdi; `check` va `makemigrations --check` toza.

**Bundle (asosiy indeks):**

| | JS | JS gzip | CSS | CSS gzip |
|---|---|---|---|---|
| Oldin | 287.28 kB | 91.12 kB | 44.55 kB | 11.45 kB |
| Keyin | 286.00 kB | 90.51 kB | 57.87 kB | 14.09 kB |

Kabinet sahifalari lazy chunk (eng kattasi Portfolio 12.2 kB, Arizalar 10.9 kB).

**Lighthouse** (desktop, lokal preview, bitta yurgizish):

| Sahifa | Oldin | Keyin | Izoh |
|---|---|---|---|
| `/` | perf 98 | perf 97 | LCP 1.9→2.0 s, CLS 0.027→0.025, TBT 50→0 ms |
| `/ustalar/1` | perf 90 | perf 97 | CLS 0.148→0.001 |

Accessibility va best-practices ikkala sahifada ham oldin va keyin 100.

**Tekshirilgan oqimlar (qo'lda, brauzerda):** DnD Yangi→Narx varaqni ochadi; narx yuboriladi; eslatma saqlanadi; `Esc` fokusni kartaga qaytaradi; "Bajarildi" tasdiq so'raydi; mobil filtr varag'i; qidiruv natijaga siljiydi; mehmon qoralamasi kirishdan keyin tiklanadi.

## 4. Qolgan cheklovlar (o'lchanmagan yoki qilinmagan)

- Kabinet sahifalari uchun Lighthouse **yurgizilmagan** (login kerak).
- 768 px skrinshotlar olingan, lekin batafsil ko'rib chiqilmagan; chuqur ko'rik 390 va 1440 da.
- Kanban ko'pi bilan 100 ta arizani ko'rsatadi (xabar chiqadi).
- Sensorli ekranda sudrab-tashlash ishlamaydi; tugmalar ishlatiladi.
- Mehmon qoralamasidagi rasmlar sahifa yangilansa yo'qoladi.
- Tuman bo'yicha qidiruv qilinmagan.
- Bosiladigan joy < 44 px istisnolari: `.kkarta__och`, bosh sahifa qidiruv maydonlari.
- Alohida "critique" sub-agent ishlatilmagan; audit shu ish ichida o'tkazilgan.
- Komissiya, balans, to'lov tugmalari qurilmagan.

## 5. Oldin / keyin skrinshotlar

`docs/ux-screens/` papkasida (har biri chapda OLDIN, o'ngda KEYIN):

1. `01_bosh-sahifa_390.png`
2. `02_bosh-natija_390.png`
3. `03_usta-sahifasi_390.png`
4. `04_usta-arizalar_1440.png`
5. `05_usta-kabinet_1440.png`
6. `06_statistika_390.png`
7. `07_mijoz-arizalarim_390.png`
